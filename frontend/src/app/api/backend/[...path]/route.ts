import { NextRequest, NextResponse } from "next/server";
import { createHash } from "node:crypto";
export const runtime = "nodejs";
type Tokens = { access_token: string; refresh_token: string };
const refreshes = new Map<string, Promise<Tokens | null | "unavailable">>();
async function handle(
  req: NextRequest,
  { params }: { params: Promise<{ path: string[] }> },
) {
  const base = process.env.BACKEND_API_URL,
    origin = process.env.APP_ORIGIN;
  if (!base || !origin)
    return NextResponse.json(
      { error: { message: "The application connection is not configured." } },
      { status: 503 },
    );
  if (req.method !== "GET" && req.headers.get("origin") !== origin)
    return NextResponse.json(
      { error: { message: "Request origin rejected" } },
      { status: 403 },
    );
  const path = (await params).path.join("/");
  if (
    !/^(auth\/(login|register|logout|me)|claims(\/[a-zA-Z0-9-]+)?(\/predictions)?|predictions(\/[a-zA-Z0-9-]+)?(\/explanation)?|investigations(\/[a-zA-Z0-9-]+)?(\/history)?|analytics\/[a-z-]+|models(\/[a-z_]+)?|health(\/models)?)$/.test(
      path,
    )
  )
    return NextResponse.json(
      { error: { message: "Route not found" } },
      { status: 404 },
    );
  const body = req.method === "GET" ? undefined : await req.text();
  if (body && body.length > 65536)
    return NextResponse.json(
      { error: { message: "Request too large" } },
      { status: 413 },
    );
  let access = req.cookies.get("aurelia_access")?.value;
  const refresh = req.cookies.get("aurelia_refresh")?.value;
  let tokens: Tokens | null = null;
  const call = (token?: string) =>
    fetch(base.replace(/\/$/, "") + "/" + path + req.nextUrl.search, {
      method: req.method,
      headers: {
        "Content-Type": "application/json",
        ...(req.headers.get("idempotency-key")
          ? { "Idempotency-Key": req.headers.get("idempotency-key")! }
          : {}),
        ...(token ? { Authorization: "Bearer " + token } : {}),
      },
      body,
      cache: "no-store",
      signal: AbortSignal.timeout(60000),
    });
  try {
    let upstream = await call(access);
    if (
      upstream.status === 401 &&
      refresh &&
      !["auth/login", "auth/register"].includes(path)
    ) {
      const key = createHash("sha256").update(refresh).digest("hex");
      if (!refreshes.has(key)) {
        const promise = fetch(base + "/auth/refresh", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ refresh_token: refresh }),
          cache: "no-store",
          signal: AbortSignal.timeout(10000),
        })
          .then(async (r): Promise<Tokens | null | "unavailable"> =>
            r.ok
              ? ((await r.json()) as Tokens)
              : r.status === 401
                ? null
                : "unavailable",
          )
          .catch(() => "unavailable" as const);
        refreshes.set(key, promise);
        void promise.finally(() =>
          setTimeout(() => refreshes.delete(key), 5000),
        );
      }
      const refreshed = await refreshes.get(key)!;
      if (refreshed === "unavailable")
        throw new Error("Refresh temporarily unavailable");
      tokens = refreshed;
      if (tokens) {
        access = tokens.access_token;
        upstream = await call(access);
      }
    }
    const data = await upstream.json();
    if (path === "auth/login" && upstream.ok) tokens = data as Tokens;
    const response = NextResponse.json(
      path === "auth/login" && upstream.ok ? { authenticated: true } : data,
      { status: upstream.status, headers: { "Cache-Control": "no-store" } },
    );
    if (tokens)
      for (const [name, value, age] of [
        ["aurelia_access", tokens.access_token, 900],
        ["aurelia_refresh", tokens.refresh_token, 604800],
      ] as const)
        response.cookies.set(name, value, {
          httpOnly: true,
          secure: origin.startsWith("https:"),
          sameSite: "strict",
          path: "/",
          maxAge: age,
        });
    if (path === "auth/logout" || upstream.status === 401) {
      response.cookies.delete("aurelia_access");
      response.cookies.delete("aurelia_refresh");
    }
    return response;
  } catch {
    return NextResponse.json(
      {
        error: {
          message: "The backend is temporarily unavailable. Please retry.",
        },
      },
      { status: 503 },
    );
  }
}
export { handle as GET, handle as POST, handle as PATCH, handle as DELETE };
