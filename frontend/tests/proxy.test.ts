import { afterEach, beforeEach, expect, it, vi } from "vitest";
import { NextRequest } from "next/server";
import { GET, POST } from "../src/app/api/backend/[...path]/route";
const origin = "https://preview.example.test";
beforeEach(() => {
  vi.stubEnv("APP_ORIGIN", origin);
  vi.stubEnv("BACKEND_API_URL", "http://backend.example.test/api/v1");
});
afterEach(() => {
  vi.unstubAllGlobals();
  vi.unstubAllEnvs();
});
const context = (path: string) => ({
  params: Promise.resolve({ path: path.split("/") }),
});
it("keeps authentication tokens server-side and sets HTTPS cookie flags", async () => {
  vi.stubGlobal(
    "fetch",
    vi
      .fn()
      .mockResolvedValue(
        Response.json({
          access_token: "synthetic-access",
          refresh_token: "synthetic-refresh",
        }),
      ),
  );
  const response = await POST(
    new NextRequest(origin + "/api/backend/auth/login", {
      method: "POST",
      headers: { origin },
      body: "{}",
    }),
    context("auth/login"),
  );
  expect(await response.json()).toEqual({ authenticated: true });
  for (const cookie of response.cookies.getAll()) {
    expect(cookie.httpOnly).toBe(true);
    expect(cookie.secure).toBe(true);
    expect(cookie.sameSite).toBe("strict");
  }
});
it("rejects mismatched origin before contacting backend", async () => {
  const fetcher = vi.fn();
  vi.stubGlobal("fetch", fetcher);
  const r = await POST(
    new NextRequest(origin + "/api/backend/claims", {
      method: "POST",
      headers: { origin: "https://other.example" },
      body: "{}",
    }),
    context("claims"),
  );
  expect(r.status).toBe(403);
  expect(fetcher).not.toHaveBeenCalled();
});
it("preserves session cookies when refresh service temporarily fails", async () => {
  const fetcher = vi
    .fn()
    .mockResolvedValueOnce(Response.json({}, { status: 401 }))
    .mockResolvedValueOnce(Response.json({}, { status: 503 }));
  vi.stubGlobal("fetch", fetcher);
  const r = await GET(
    new NextRequest(origin + "/api/backend/auth/me", {
      headers: {
        cookie:
          "aurelia_access=expired; aurelia_refresh=synthetic-outage-refresh",
      },
    }),
    context("auth/me"),
  );
  expect(r.status).toBe(503);
  expect(r.headers.get("set-cookie")).toBeNull();
});
it("forwards explicit idempotency keys without retrying a failed mutation", async () => {
  const fetcher = vi.fn().mockRejectedValue(new Error("network"));
  vi.stubGlobal("fetch", fetcher);
  const r = await POST(
    new NextRequest(origin + "/api/backend/predictions", {
      method: "POST",
      headers: { origin, "Idempotency-Key": "synthetic-key" },
      body: "{}",
    }),
    context("predictions"),
  );
  expect(r.status).toBe(503);
  expect(fetcher).toHaveBeenCalledTimes(1);
  expect(fetcher.mock.calls[0][1].headers["Idempotency-Key"]).toBe(
    "synthetic-key",
  );
});
it("rejects unknown proxy destinations", async () => {
  const r = await GET(
    new NextRequest(origin + "/api/backend/private"),
    context("private"),
  );
  expect(r.status).toBe(404);
});
