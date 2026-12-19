import { afterEach, expect, it, vi } from "vitest";
import { waitForClaim } from "../src/lib/api";
afterEach(() => vi.unstubAllGlobals());
it("reads a newly committed claim once without retrying prediction", async () => {
  const fetcher = vi
    .fn()
    .mockResolvedValueOnce(
      new Response(JSON.stringify({ id: "synthetic-claim" }), { status: 200 }),
    );
  vi.stubGlobal("fetch", fetcher);
  expect((await waitForClaim("synthetic-claim")).id).toBe("synthetic-claim");
  expect(fetcher).toHaveBeenCalledTimes(1);
  expect(
    fetcher.mock.calls.every(
      (call) => call[0] === "/api/backend/claims/synthetic-claim",
    ),
  ).toBe(true);
});
it("does not retry service or authorization failures", async () => {
  const fetcher = vi.fn().mockResolvedValue(
    new Response(JSON.stringify({ error: { message: "Unavailable" } }), {
      status: 503,
    }),
  );
  vi.stubGlobal("fetch", fetcher);
  await expect(waitForClaim("synthetic-claim")).rejects.toMatchObject({
    status: 503,
  });
  expect(fetcher).toHaveBeenCalledTimes(1);
});
it("surfaces missing claims immediately without polling", async () => {
  const fetcher = vi
    .fn()
    .mockImplementation(
      async () =>
        new Response(
          JSON.stringify({ error: { message: "Claim not found" } }),
          { status: 404 },
        ),
    );
  vi.stubGlobal("fetch", fetcher);
  await expect(waitForClaim("synthetic-claim")).rejects.toMatchObject({
    status: 404,
  });
  expect(fetcher).toHaveBeenCalledTimes(1);
});
