# API integration

The browser calls `/api/backend/*` on the Next.js origin. The server forwards approved routes to BACKEND_API_URL, which must end in `/api/v1`. APP_ORIGIN must exactly match the browser origin. Both settings are server-side. `.env.example` contains placeholders only. No real credentials or database access are included in the frontend.

Login is forwarded to FastAPI. The Next.js server consumes its bearer-token response and returns only authenticated=true to the browser. Access and refresh tokens are placed in host-only HttpOnly SameSite=Strict cookies. HTTPS origins add Secure. Access expires after 15 minutes; refresh cookies have a seven-day maximum and remain subject to the backend's original session expiry. A 401 triggers a server-side refresh and retry. Refresh requests are coalesced per token within the Node process for concurrent requests. Logout revokes the backend session and clears both cookies. Client JavaScript never receives refresh-token values or stores tokens in localStorage.

Non-GET requests require a matching Origin header. Proxy routes are allowlisted. Request bodies are bounded, network calls have timeouts, upstream cache is disabled and errors are rendered as text. FastAPI remains authoritative for ownership and role enforcement. Client role checks only improve navigation and usability.

| Capability | Backend calls |
|---|---|
| Authentication | POST auth/register, auth/login, auth/refresh, auth/logout; GET auth/me |
| Claims | POST claims; GET claims, claims/{id}, claims/{id}/predictions |
| Prediction | POST predictions; GET predictions, predictions/{id} |
| Explanation | GET predictions/{id}/explanation |
| Investigations | GET/POST investigations; PATCH investigations/{id}; GET investigations/{id}/history |
| Analytics | GET analytics/overview, risk-distribution, fraud-trends, investigation-summary |
| Models | GET models, models/{model_id} |

The client includes the actual response shapes. Collection responses contain items, offset and limit. Error status and messages are preserved. Model selection uses only overall_selected or research_ann. Model-specific thresholds and calibration come from the backend. Original XGBoost probabilities are always labeled uncalibrated. ANN SHAP 501 produces the required unsupported message. Model 503 remains an explicit service error.

Claims contain features and a separate details object. Only 29 exact metadata keys enter features. The derived feature is never collected. Strict numeric and categorical validation happens before submission, and the backend wrapper validates again. Nulls are explicitly described as fitted-imputation inputs. If claim creation succeeds but inference fails, retry uses the same saved claim to prevent duplicate creation.

No endpoint is waiting for a fake implementation. Documented endpoints are wired now and local real API workflows have been exercised. Phase 3 still needs deployment-origin verification, HTTPS cookies, network routing, multi-process refresh coordination or a shared session store, and end-to-end operator acceptance. Multi-worker refresh coalescing is not provided by the current in-process map. Claim edit/delete and account recovery were outside the requested frontend screens and are not presented as working controls.

During final verification, one immediate prediction request returned 404 after claim creation returned 201. Later reads and predictions succeeded, and five subsequent immediate-create probes passed. The frontend now performs a bounded GET readiness check before the first prediction. It retries only 404 reads, up to four total attempts with short backoff. Other failures surface immediately. It never automatically retries a prediction POST or recreates the saved claim. Phase 3 should investigate backend transaction visibility; the precise cause of the transient response was not proven in this frontend phase.
