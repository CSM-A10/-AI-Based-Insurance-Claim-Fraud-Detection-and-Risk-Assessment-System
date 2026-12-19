import type {
  Claim,
  Features,
  Meta,
  ModelID,
  Page,
  Prediction,
  User,
  Investigation,
  History,
  Explanation,
} from "./types";
export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}
export async function request<T>(
  path: string,
  init: RequestInit = {},
): Promise<T> {
  let response: Response;
  try {
    response = await fetch("/api/backend/" + path, {
      ...init,
      headers: { "Content-Type": "application/json", ...init.headers },
      cache: "no-store",
    });
  } catch {
    throw new ApiError(
      0,
      "Unable to connect. Please check your connection and try again.",
    );
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 401 && !path.startsWith("auth/"))
      window.dispatchEvent(new Event("session-expired"));
    throw new ApiError(
      response.status,
      data.error?.message || "The request could not be completed.",
    );
  }
  return data as T;
}
const post = (body: unknown) => ({
  method: "POST",
  body: JSON.stringify(body),
});
export const api = {
  me: () => request<User>("auth/me"),
  login: (email: string, password: string) =>
    request("auth/login", post({ email, password })),
  register: (email: string, password: string) =>
    request<User>("auth/register", post({ email, password })),
  logout: () => request("auth/logout", post({})),
  models: () => request<Record<ModelID, string>>("models"),
  meta: (id: ModelID) => request<Meta>("models/" + id),
  claims: (offset = 0, q = "", sort = "newest") =>
    request<Page<Claim>>(
      `claims?offset=${offset}&limit=12&q=${encodeURIComponent(q)}&sort=${sort}`,
    ),
  claim: (id: string) => request<Claim>("claims/" + id),
  createClaim: (features: Features, key?: string) =>
    request<Claim>("claims", {
      ...post({ features, details: {} }),
      headers: key ? { "Idempotency-Key": key } : {},
    }),
  predict: (claim_id: string, model_id: ModelID, key?: string) =>
    request<Prediction>("predictions", {
      ...post({ claim_id, model_id }),
      headers: key ? { "Idempotency-Key": key } : {},
    }),
  predictions: (offset = 0) =>
    request<Page<Prediction>>(`predictions?offset=${offset}&limit=12`),
  prediction: (id: string) => request<Prediction>("predictions/" + id),
  claimPredictions: (id: string, offset = 0) =>
    request<Page<Prediction>>(
      `claims/${id}/predictions?offset=${offset}&limit=12`,
    ),
  explanation: (id: string) =>
    request<Explanation>(`predictions/${id}/explanation`),
  investigations: (offset = 0) =>
    request<Page<Investigation>>(`investigations?offset=${offset}&limit=12`),
  investigation: (id: string) => request<Investigation>("investigations/" + id),
  history: (id: string) =>
    request<Page<History>>(`investigations/${id}/history?limit=100`),
  investigate: (claim_id: string, notes: string) =>
    request<Investigation>("investigations", post({ claim_id, notes })),
  updateInvestigation: (id: string, status: string, notes: string) =>
    request<Investigation>("investigations/" + id, {
      method: "PATCH",
      body: JSON.stringify({ status, notes }),
    }),
  analytics: <T>(metric: string, query = "") =>
    request<T>("analytics/" + metric + query),
};

// Server filtering avoids scanning unrelated investigations or prediction pages.
export async function latestPrediction(
  claimId: string,
): Promise<Prediction | null> {
  const page = await request<Page<Prediction>>(
    `claims/${claimId}/predictions?sort=newest&limit=1`,
  );
  return page.items[0] ?? null;
}
export async function investigationsForClaim(
  claimId: string,
): Promise<Investigation[]> {
  const matches: Investigation[] = [];
  for (let offset = 0; ; offset += 100) {
    const page = await request<Page<Investigation>>(
      `investigations?claim_id=${encodeURIComponent(claimId)}&offset=${offset}&limit=100`,
    );
    matches.push(...page.items);
    if (page.items.length < 100) return matches;
  }
}

/** One read only: successful creation now guarantees committed visibility. */
export async function waitForClaim(id: string): Promise<Claim> {
  return api.claim(id);
}
