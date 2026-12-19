import { test, expect } from "@playwright/test";
import { readFileSync } from "node:fs";
const origin = process.env.FRONTEND_TEST_URL || "http://127.0.0.1:3101";
type Cookies = Awaited<
  ReturnType<import("@playwright/test").APIRequestContext["storageState"]>
>["cookies"];
let customer: Cookies,
  staff: Cookies,
  claimId: string,
  predictionId: string,
  investigationId: string;
const headers = (cookies: Cookies) => ({
  Origin: origin,
  Cookie: cookies.map((c) => `${c.name}=${c.value}`).join("; "),
});
const reviewAccount = JSON.parse(
  readFileSync(
    process.env.PHASE3_TEST_ACCOUNTS ||
      "/workspace/phase3-runtime/review-account.json",
    "utf8",
  ),
);
test.beforeAll(async ({ request }) => {
  const credentials = {
    email: `phase3-browser-${Date.now()}@example.test`,
    password: "Synthetic-phase3-browser-123",
  };
  expect(
    (
      await request.post("/api/backend/auth/register", {
        headers: { Origin: origin },
        data: credentials,
      })
    ).status(),
  ).toBe(201);
  expect(
    (
      await request.post("/api/backend/auth/login", {
        headers: { Origin: origin },
        data: credentials,
      })
    ).status(),
  ).toBe(200);
  customer = (await request.storageState()).cookies;
  expect(
    (
      await request.post("/api/backend/auth/login", {
        headers: { Origin: origin },
        data: reviewAccount,
      })
    ).status(),
  ).toBe(200);
  staff = (await request.storageState()).cookies;
});
test("actual model workflow preserves identities, calibration, risk and SHAP", async ({
  request,
}) => {
  const meta = await (
    await request.get("/api/backend/models/overall_selected", {
      headers: headers(customer),
    })
  ).json();
  const features = Object.fromEntries(
    meta.raw_input_columns.map((k: string) => [k, null]),
  );
  const key = `browser-${Date.now()}`;
  const created = await request.post("/api/backend/claims", {
    headers: { ...headers(customer), "Idempotency-Key": key },
    data: { features, details: { description: "Phase 3 synthetic workflow" } },
  });
  expect(created.status()).toBe(201);
  const claim = await created.json();
  claimId = claim.id;
  const read = await request.get("/api/backend/claims/" + claimId, {
    headers: headers(customer),
  });
  expect(read.status()).toBe(200);
  expect((await read.json()).user_id).toBe(claim.user_id);
  const repeated = await request.post("/api/backend/claims", {
    headers: { ...headers(customer), "Idempotency-Key": key },
    data: { features, details: { description: "Phase 3 synthetic workflow" } },
  });
  expect((await repeated.json()).id).toBe(claimId);
  for (const [model, threshold, method] of [
    ["overall_selected", 0.11645477, "original"],
    ["research_ann", 0.12340949170261721, "platt"],
  ] as const) {
    const response = await request.post("/api/backend/predictions", {
      headers: headers(customer),
      data: { claim_id: claimId, model_id: model },
    });
    expect(response.status()).toBe(201);
    const pred = await response.json(),
      r = pred.result,
      p = r.probability_for_decision;
    expect(pred.claim_id).toBe(claimId);
    expect(r.model_id).toBe(model);
    expect(r.model_version).toBe("2.0.0");
    expect(p).toBeGreaterThanOrEqual(0);
    expect(p).toBeLessThanOrEqual(1);
    expect(r.risk_score).toBeCloseTo(100 * p, 8);
    expect(r.risk_category).toBe(
      p < 0.3 ? "Low" : p < 0.6 ? "Medium" : p < 0.8 ? "High" : "Critical",
    );
    expect(r.investigation_priority).toBe(
      p >= threshold ? "Review" : "Routine",
    );
    expect(r.selected_decision_threshold).toBe(threshold);
    expect(r.calibration_method).toBe(method);
    expect(
      (
        await (
          await request.get("/api/backend/predictions/" + pred.id, {
            headers: headers(customer),
          })
        ).json()
      ).result,
    ).toEqual(r);
    const explanation = await request.get(
      `/api/backend/predictions/${pred.id}/explanation`,
      { headers: headers(customer) },
    );
    if (model === "research_ann") expect(explanation.status()).toBe(501);
    else {
      predictionId = pred.id;
      expect(explanation.status()).toBe(200);
      const e = await explanation.json();
      expect(e.output_space).toBe("raw_margin_log_odds");
      expect(e.features).toHaveLength(10);
      const abs = e.features.map((f: { contribution: number }) =>
        Math.abs(f.contribution),
      );
      expect(abs).toEqual([...abs].sort((a: number, b: number) => b - a));
    }
  }
  expect(
    (
      await (
        await request.get(`/api/backend/claims/${claimId}/predictions`, {
          headers: headers(customer),
        })
      ).json()
    ).items,
  ).toHaveLength(2);
});
test("real investigator creates and updates a review with persisted history", async ({
  page,
  request,
}) => {
  await page.context().addCookies(staff);
  await page.goto("/claims/" + claimId);
  await page
    .getByLabel("Initial investigation notes")
    .fill("Synthetic Phase 3 review");
  await page
    .getByRole("button", { name: "Create investigation", exact: true })
    .click();
  await expect(
    page.getByText(
      "Investigation created. Open the queue to manage its status.",
    ),
  ).toBeVisible();
  const list = await (
    await request.get(`/api/backend/investigations?claim_id=${claimId}`, {
      headers: headers(staff),
    })
  ).json();
  expect(list.items).toHaveLength(1);
  investigationId = list.items[0].id;
  await page.goto("/investigations");
  await page
    .getByLabel("Search current investigation page")
    .fill(claimId.slice(0, 8));
  await page.getByRole("button", { name: "Review", exact: true }).click();
  await page.getByLabel("Status", { exact: true }).selectOption("in_progress");
  await page
    .getByLabel("Investigation notes", { exact: true })
    .fill("Synthetic review in progress");
  await page.getByRole("button", { name: "Save review" }).click();
  await expect(page.locator("dialog")).not.toBeVisible();
  await expect(
    page.getByRole("cell", { name: "in progress", exact: true }),
  ).toBeVisible();
  const history = await (
    await request.get(
      `/api/backend/investigations/${investigationId}/history`,
      { headers: headers(staff) },
    )
  ).json();
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Model usage", exact: true }),
  ).toHaveCount(1);
  await expect(page.getByText(/total active claims/)).toBeVisible();
  await expect(
    page.getByText("All recorded assessments, not accuracy estimates"),
  ).toBeVisible();
  await page.screenshot({
    path: "test-results/phase3-investigator.png",
    fullPage: true,
  });
  expect(history.items).toHaveLength(2);
  expect(history.items.map((i: { status: string }) => i.status)).toContain(
    "in_progress",
  );
});
test("live role restrictions, analytics, invalid login and metadata", async ({
  request,
}) => {
  for (const path of [
    "analytics/overview",
    "investigations",
    `investigations/${investigationId}`,
  ])
    expect(
      (
        await request.get("/api/backend/" + path, {
          headers: headers(customer),
        })
      ).status(),
    ).toBe(403);
  const publicRequest = await request.get("/api/backend/claims", {
    headers: { Cookie: "" },
  });
  expect(publicRequest.status()).toBe(401);
  const invalid = await request.post("/api/backend/auth/login", {
    headers: { Origin: origin, Cookie: "" },
    data: { email: "absent@example.test", password: "invalid-password-123" },
  });
  expect(invalid.status()).toBe(401);
  for (const metric of [
    "overview",
    "fraud-trends",
    "risk-distribution",
    "investigation-summary",
    "model-performance",
  ])
    expect(
      (
        await request.get("/api/backend/analytics/" + metric, {
          headers: headers(staff),
        })
      ).status(),
    ).toBe(200);
  expect(
    (
      await (
        await request.get("/api/backend/analytics/model-performance", {
          headers: headers(staff),
        })
      ).json()
    ).status,
  ).toBe("unavailable");
  expect(
    (await (await request.get("/api/backend/health")).json()).database,
  ).toBe("ready");
});
test("parallel expired sessions refresh once and logout revokes access", async ({
  request,
}) => {
  expect(
    (
      await request.post("/api/backend/auth/login", {
        headers: { Origin: origin },
        data: reviewAccount,
      })
    ).status(),
  ).toBe(200);
  const cookies = (await request.storageState()).cookies;
  const refresh = cookies.find((c) => c.name === "aurelia_refresh")!;
  const results = await Promise.all(
    Array.from({ length: 8 }, () =>
      request.get("/api/backend/auth/me", {
        headers: {
          Cookie: `aurelia_access=expired; aurelia_refresh=${refresh.value}`,
        },
      }),
    ),
  );
  for (const r of results) {
    expect(r.status()).toBe(200);
    expect(await r.json()).not.toHaveProperty("access_token");
    expect(r.headers()["set-cookie"]).toContain("HttpOnly");
  }
  const refreshed = (await request.storageState()).cookies;
  expect(
    (
      await request.post("/api/backend/auth/logout", {
        headers: headers(refreshed),
        data: {},
      })
    ).status(),
  ).toBe(200);
  expect(
    (
      await request.get("/api/backend/auth/me", { headers: headers(refreshed) })
    ).status(),
  ).toBe(401);
});
test("six widths, reduced motion, keyboard navigation and scene fallback", async ({
  page,
}, info) => {
  test.setTimeout(180000);
  await page.context().addCookies(customer);
  await page.emulateMedia({ reducedMotion: "reduce" });
  for (const width of [375, 390, 768, 1024, 1440, 1920]) {
    await page.setViewportSize({ width, height: 1000 });
    for (const path of [
      "/",
      "/claims/new",
      "/predictions/" + predictionId,
      "/models",
    ]) {
      await page.goto(path);
      await expect(page.locator("main h1")).toBeVisible();
      expect(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth,
        ),
      ).toBe(true);
    }
  }
  await page.goto("/");
  await expect(page.locator(".scene canvas")).toBeVisible();
  await expect(
    page.getByRole("button", { name: "Pause motion" }),
  ).toBeDisabled();
  await page.getByRole("button", { name: "Static view", exact: true }).click();
  await expect(
    page.getByRole("img", { name: "Automobile outline" }),
  ).toBeVisible();
  await page.setViewportSize({ width: 390, height: 844 });
  await page.getByRole("button", { name: "Toggle navigation" }).click();
  await page.keyboard.press("Escape");
  await expect(
    page.getByRole("button", { name: "Toggle navigation" }),
  ).toBeFocused();
  await page.screenshot({
    path: "test-results/phase3-mobile.png",
    fullPage: true,
  });
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.getByRole("button", { name: "3D view", exact: true }).click();
  await expect(page.locator(".scene canvas")).toBeVisible();
  await page.screenshot({
    path: "test-results/phase3-desktop.png",
    fullPage: true,
  });
  const browserMetrics = await page.evaluate(() => ({
    navigation: performance
      .getEntriesByType("navigation")
      .map((e) => ({ duration: e.duration })),
    memory:
      (performance as Performance & { memory?: { usedJSHeapSize: number } })
        .memory?.usedJSHeapSize ?? null,
  }));
  await info.attach("browser-performance", {
    body: JSON.stringify(browserMetrics),
    contentType: "application/json",
  });
});
