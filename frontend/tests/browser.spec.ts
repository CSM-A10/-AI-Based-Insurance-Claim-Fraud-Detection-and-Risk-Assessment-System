import { test, expect } from "@playwright/test";
const origin = process.env.FRONTEND_TEST_URL || "http://127.0.0.1:3100";
let cookies: Awaited<
  ReturnType<import("@playwright/test").APIRequestContext["storageState"]>
>["cookies"];
let predictionId: string;
let claimId: string;
test.beforeAll(async ({ request }) => {
  const credentials = {
    email: `frontend-${Date.now()}@example.test`,
    password: "Synthetic-test-password-123",
  };
  const registered = await request.post("/api/backend/auth/register", {
    data: credentials,
    headers: { Origin: origin },
  });
  expect(registered.status()).toBe(201);
  const login = await request.post("/api/backend/auth/login", {
    data: credentials,
    headers: { Origin: origin },
  });
  expect(login.status()).toBe(200);
  expect(await login.json()).toEqual({ authenticated: true });
  cookies = (await request.storageState()).cookies;
  const meta = await (
    await request.get("/api/backend/models/overall_selected")
  ).json();
  const features = Object.fromEntries(
    meta.raw_input_columns.map((f: string) => [f, null]),
  );
  const claim = await request.post("/api/backend/claims", {
    data: {
      features,
      details: { description: "Synthetic frontend verification" },
    },
    headers: { Origin: origin },
  });
  expect(claim.status()).toBe(201);
  claimId = (await claim.json()).id;
  expect((await request.get("/api/backend/claims/" + claimId)).status()).toBe(
    200,
  );
  const prediction = await request.post("/api/backend/predictions", {
    data: { claim_id: claimId, model_id: "overall_selected" },
    headers: { Origin: origin },
  });
  expect(prediction.status()).toBe(201);
  predictionId = (await prediction.json()).id;
});
test("authentication validation, cookie security and responsive login", async ({
  page,
}) => {
  await page.goto("/login");
  await page.getByRole("button", { name: "Sign in securely" }).click();
  await expect(page.getByText("Enter a valid email address.")).toBeVisible();
  await expect(page.getByText("Use at least 12 characters.")).toBeVisible();
  expect(cookies.every((c) => c.httpOnly)).toBe(true);
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(
    page.getByRole("heading", { name: "Welcome back." }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
});
test("all ten screens render against the real backend", async ({ page }) => {
  await page.context().addCookies(cookies);
  const errors: string[] = [];
  page.on("pageerror", (e) => errors.push(e.message));
  page.on("console", (m) => {
    if (m.type() === "error") errors.push(m.text());
  });
  for (const [route, heading] of [
    ["/", "Intelligence that protects."],
    ["/claims/new", "Build a clearer picture."],
    ["/predictions/" + predictionId, "A clearer picture of risk."],
    ["/investigations", "Investigator access required"],
    ["/claims/" + claimId, "Claim " + claimId.slice(0, 8).toUpperCase()],
    ["/predictions", "Prediction history."],
    ["/comparison", "A considered comparison."],
    ["/models", "Meet your models."],
    ["/settings", "Account & preferences."],
  ]) {
    await page.goto(route);
    await expect(
      page.getByRole("heading", { name: heading, exact: true }),
    ).toBeVisible();
  }
  expect(errors).toEqual([]);
});
test("guided claim form creates a real assessment", async ({ page }) => {
  await page.context().addCookies(cookies);
  await page.goto("/claims/new");
  await page.getByLabel("Age *", { exact: true }).fill("38");
  for (let i = 0; i < 5; i++)
    await page.getByRole("button", { name: "Continue", exact: true }).click();
  await page.getByRole("checkbox").check();
  await page
    .getByRole("button", { name: "Confirm & assess", exact: true })
    .click();
  await expect(
    page.getByRole("heading", { name: "A clearer picture of risk." }),
  ).toBeVisible({ timeout: 60000 });
  await expect(page.getByText("0.11645477", { exact: true })).toBeVisible();
  await expect(page.getByText("View exact contribution values")).toBeVisible();
  await page.waitForTimeout(1100);
  await page.screenshot({
    path: "test-results/assessment-result.png",
    fullPage: true,
  });
});
test("real SHAP values, ANN unsupported state and model comparison", async ({
  page,
  request,
}) => {
  await page.context().addCookies(cookies);
  await page.goto("/predictions/" + predictionId);
  await expect(page.getByText("View exact contribution values")).toBeVisible({
    timeout: 30000,
  });
  const ann = await request.post("/api/backend/predictions", {
    headers: {
      Origin: origin,
      Cookie: cookies.map((c) => c.name + "=" + c.value).join("; "),
    },
    data: { claim_id: claimId, model_id: "research_ann" },
  });
  expect(ann.status()).toBe(201);
  await page.goto("/predictions/" + (await ann.json()).id);
  await expect(
    page.getByText("SHAP explanation is currently unavailable for this model."),
  ).toBeVisible();
  await page.goto("/comparison");
  await page.getByLabel("Claim reference", { exact: true }).fill(claimId);
  await page.getByRole("button", { name: "Compare", exact: true }).click();
  await expect(
    page.getByRole("cell", { name: "Cost-Sensitive ANN", exact: true }),
  ).toBeVisible();
});
test("mobile navigation, fallback and actual screenshots", async ({ page }) => {
  await page.context().addCookies(cookies);
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = () => null;
  });
  await page.setViewportSize({ width: 390, height: 844 });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Intelligence that protects." }),
  ).toBeVisible();
  await expect(
    page.getByRole("img", { name: "Automobile outline" }),
  ).toBeVisible();
  expect(
    await page.evaluate(
      () => document.documentElement.scrollWidth <= innerWidth,
    ),
  ).toBe(true);
  await page.waitForTimeout(1100); // Let the deliberately animated KPI numerals settle for evidence.
  await page.screenshot({
    path: "test-results/mobile-overview.png",
    fullPage: true,
  });
  await page.getByRole("button", { name: "Toggle navigation" }).click();
  await page.getByRole("link", { name: "Account settings" }).click();
  await expect(
    page.getByRole("heading", { name: "Account & preferences." }),
  ).toBeVisible();
});
test("network error is explicit", async ({ page }) => {
  await page.context().addCookies(cookies);
  await page.route("**/api/backend/auth/me", (route) =>
    route.fulfill({
      status: 503,
      contentType: "application/json",
      body: JSON.stringify({ error: { message: "Test outage" } }),
    }),
  );
  await page.goto("/");
  await expect(page.locator(".error-state")).toContainText("Test outage");
});

test("interactive 3D scene and desktop evidence", async ({ page }) => {
  await page.context().addCookies(cookies);
  await page.setViewportSize({ width: 1440, height: 1000 });
  await page.goto("/");
  await expect(
    page.getByRole("heading", { name: "Intelligence that protects." }),
  ).toBeVisible();
  await expect(page.locator(".scene canvas")).toBeVisible({ timeout: 30000 });
  const scene = page.locator(".scene canvas");
  const box = await scene.boundingBox();
  if (!box) throw Error("Missing scene");
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2);
  await page.mouse.down();
  await page.mouse.move(box.x + box.width / 2 + 60, box.y + box.height / 2, {
    steps: 8,
  });
  await page.mouse.up();
  await expect(
    page.getByRole("button", { name: "Vehicle assessment information" }),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Vehicle assessment information" })
    .click();
  await expect(
    page.getByText(
      "Vehicle visual only. Assessment uses your submitted claim information.",
    ),
  ).toBeVisible();
  await page
    .getByRole("button", { name: "Vehicle assessment information" })
    .click();
  await page.screenshot({
    path: "test-results/desktop-overview.png",
    fullPage: true,
  });
});

test("investigator queue and review dialog use documented contracts", async ({
  page,
}) => {
  // Isolated API fixtures exercise investigator UI without changing real account privileges.
  const row = {
    id: "test-investigation",
    claim_id: "synthetic-claim",
    investigator_id: "test-investigator",
    status: "open",
    notes: "Synthetic test note",
    created_at: "2026-01-01T12:00:00Z",
  };
  await page.route("**/api/backend/auth/me", (r) =>
    r.fulfill({
      json: {
        id: "test-investigator",
        email: "fixture@example.test",
        role: "investigator",
        created_at: "2026-01-01T12:00:00Z",
      },
    }),
  );
  await page.route("**/api/backend/investigations?*", (r) =>
    r.fulfill({ json: { items: [row], offset: 0, limit: 12 } }),
  );
  await page.route(
    "**/api/backend/investigations/test-investigation/history?*",
    (r) => r.fulfill({ json: { items: [], offset: 0, limit: 100 } }),
  );
  await page.route("**/api/backend/claims/synthetic-claim/predictions?*", (r) =>
    r.fulfill({ json: { items: [], offset: 0, limit: 100 } }),
  );
  let saved = false;
  await page.route(
    "**/api/backend/investigations/test-investigation",
    async (r) => {
      expect(r.request().method()).toBe("PATCH");
      expect(r.request().postDataJSON()).toEqual({
        status: "in_progress",
        notes: "Reviewed synthetic record",
      });
      saved = true;
      await r.fulfill({ json: { ...row, status: "in_progress" } });
    },
  );
  await page.goto("/investigations");
  await expect(
    page.getByRole("heading", { name: "Investigation queue." }),
  ).toBeVisible();
  await page.getByRole("button", { name: "Review", exact: true }).click();
  await page.getByLabel("Status", { exact: true }).selectOption("in_progress");
  await page
    .getByLabel("Investigation notes")
    .fill("Reviewed synthetic record");
  await page.getByRole("button", { name: "Save review" }).click();
  await expect(page.locator("dialog")).not.toBeVisible();
  expect(saved).toBe(true);
});

test("responsive authenticated screens at mobile and tablet widths", async ({
  page,
}) => {
  await page.context().addCookies(cookies);
  await page.addInitScript(() => {
    HTMLCanvasElement.prototype.getContext = () => null;
  });
  for (const width of [375, 768]) {
    await page.setViewportSize({ width, height: 900 });
    for (const route of [
      "/",
      "/claims/new",
      "/predictions/" + predictionId,
      "/claims/" + claimId,
      "/predictions",
      "/comparison",
      "/models",
      "/settings",
    ]) {
      await page.goto(route);
      await expect(page.locator("main h1")).toBeVisible();
      await expect
        .poll(
          () =>
            page.evaluate(
              () => document.documentElement.scrollWidth <= innerWidth,
            ),
          { timeout: 10000 },
        )
        .toBe(true);
    }
  }
});

test("history filters and all risk labels preserve response values", async ({
  page,
}) => {
  await page.context().addCookies(cookies);
  const rows = ["Low", "Medium", "High", "Critical"].map(
    (risk_category, i) => ({
      id: `fixture-${i}`,
      claim_id: claimId,
      created_at: "2026-01-01T12:00:00Z",
      result: {
        model_id: i % 2 ? "research_ann" : "overall_selected",
        risk_category,
        risk_score: i * 30,
        probability_for_decision: i * 0.3,
        investigation_priority: i ? "Review" : "Routine",
      },
    }),
  );
  await page.route("**/api/backend/predictions?*", (r) =>
    r.fulfill({ json: { items: rows, offset: 0, limit: 12 } }),
  );
  await page.goto("/predictions");
  for (const name of ["Low", "Medium", "High", "Critical"])
    await expect(page.getByRole("cell", { name, exact: true })).toBeVisible();
  await page.getByLabel("Filter current page by risk").selectOption("High");
  await expect(
    page.getByRole("cell", { name: "High", exact: true }),
  ).toBeVisible();
  await expect(
    page.getByRole("cell", { name: "Critical", exact: true }),
  ).toHaveCount(0);
  await page.getByLabel("Filter current page by risk").selectOption("");
  await page
    .getByLabel("Filter current page by model")
    .selectOption("research_ann");
  await expect(
    page.getByRole("cell", { name: "Cost-Sensitive ANN", exact: true }),
  ).toHaveCount(2);
});

test("proxy rejects cross-origin mutation and refreshes expired access privately", async ({
  request,
}) => {
  const rejected = await request.post("/api/backend/claims", {
    data: {},
    headers: { Origin: "https://untrusted.example" },
  });
  expect(rejected.status()).toBe(403);
  const refresh = cookies.find((c) => c.name === "aurelia_refresh")!;
  const renewed = await request.get("/api/backend/auth/me", {
    headers: {
      Cookie: `aurelia_access=expired; aurelia_refresh=${refresh.value}`,
    },
  });
  expect(renewed.status()).toBe(200);
  const data = await renewed.json();
  expect(data).not.toHaveProperty("access_token");
  expect(data).not.toHaveProperty("refresh_token");
  expect(renewed.headers()["set-cookie"]).toContain("HttpOnly");
});

test("loading, empty records, and unavailable model states are explicit", async ({
  page,
}) => {
  await page.context().addCookies(cookies);
  await page.route("**/api/backend/auth/me", async (route) => {
    await new Promise((resolve) => setTimeout(resolve, 700));
    await route.continue();
  });
  await page.route("**/api/backend/predictions?*", (route) =>
    route.fulfill({ json: { items: [], offset: 0, limit: 12 } }),
  );
  await page.goto("/predictions");
  await expect(page.getByRole("status").first()).toBeVisible();
  await expect(
    page.getByRole("heading", { name: "No assessments yet" }),
  ).toBeVisible();
  await page.route("**/api/backend/models/overall_selected", (route) =>
    route.fulfill({
      status: 503,
      json: { error: { message: "Model unavailable" } },
    }),
  );
  await page.goto("/claims/new");
  await expect(page.locator(".error-state")).toContainText("Model unavailable");
  await expect(
    page.getByRole("button", { name: "Continue", exact: true }),
  ).toHaveCount(0);
});
