"use client";
import { useState, useRef } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { motion } from "framer-motion";
import {
  ArrowUpRight,
  Plus,
  ShieldCheck,
  Activity,
  ClipboardCheck,
  Search,
  SlidersHorizontal,
  ArrowRight,
  Check,
  Info,
} from "lucide-react";
import {
  api,
  ApiError,
  latestPrediction,
  investigationsForClaim,
} from "@/lib/api";
import type {
  Prediction,
  Result,
  ModelID,
  Meta,
  Investigation,
  User,
} from "@/lib/types";
import { label, sections } from "@/lib/forms";
import { useUser, Logout } from "./Application";
import {
  Title,
  Panel,
  Button,
  Empty,
  ErrorState,
  DataState,
  Badge,
  ArrowLink,
  Pager,
  useLoad,
  short,
  date,
  NumberTick,
} from "./ui";
import Scene from "./Scene";
import { Chart } from "./Charts";
export const modelName = (id: string) =>
  id === "overall_selected" ? "Standard XGBoost" : "Cost-Sensitive ANN";
const chartData = (obj: Record<string, number>) =>
  Object.entries(obj).map(([name, value]) => ({ name, value }));
export function Dashboard() {
  const user = useUser();
  const { data, error, loading } = useLoad(async () => {
    const [claims, predictions] = await Promise.all([
      api.claims(),
      api.predictions(),
    ]);
    const stats =
      user.role === "customer"
        ? null
        : await Promise.all([
            api.analytics<{
              prediction_count: number;
              review_count: number;
              total_claims: number;
              assessed_claims: number;
              model_usage: Record<string, number>;
            }>("overview"),
            api.analytics<Record<string, number>>("risk-distribution"),
            api.analytics<{ daily_review_signals: Record<string, number> }>(
              "fraud-trends",
            ),
            api.analytics<Record<string, number>>("investigation-summary"),
          ]);
    return { claims, predictions, stats };
  }, user.id);
  const models = useLoad(api.models, "status");
  return (
    <>
      <Title
        eyebrow="A CLEARER PERSPECTIVE"
        title="Intelligence that protects."
        description={`Welcome back, ${user.email.split("@")[0]}. Every informed decision starts here.`}
        action={
          <Link className="button" href="/claims/new">
            <Plus size={17} /> New assessment
          </Link>
        }
      />
      <section className="hero">
        <div className="hero-copy">
          <span className="pill">
            <span /> AUTOMOTIVE CLAIM INTELLIGENCE
          </span>
          <h2>
            Confidence.
            <br />
            <em>From every angle.</em>
          </h2>
          <p>
            Bring clarity to complex claims with two verified models and a human
            perspective.
          </p>
          <Link href="/claims/new" className="text-link">
            Assess a new claim <ArrowRight size={17} />
          </Link>
          <div className="hero-notes">
            <span>
              <ShieldCheck size={16} /> Human-led decisions
            </span>
            <span>
              <Check size={16} /> Verified models
            </span>
          </div>
        </div>
        <Scene />
        <span className="hero-index">01 / PROTECTION IN PERSPECTIVE</span>
      </section>
      <DataState loading={loading} error={error} />
      {data && (
        <>
          {data.stats && (
            <p className="muted">
              {data.stats[0].total_claims} total active claims ·{" "}
              {data.stats[0].assessed_claims} distinct claims assessed. Review
              signals do not establish fraud.
            </p>
          )}
          <div className="kpi-grid">
            {[
              [
                data.stats?.[0].prediction_count ??
                  data.predictions.items.length,
                data.stats ? "Assessments recorded" : "Recent assessments",
                Activity,
              ],
              [
                data.stats?.[0].review_count ??
                  data.predictions.items.filter(
                    (p) => p.result.investigation_priority === "Review",
                  ).length,
                data.stats ? "Requiring review" : "Recent review signals",
                ClipboardCheck,
              ],
              [
                data.stats
                  ? (data.stats[1].High || 0) + (data.stats[1].Critical || 0)
                  : data.claims.items.length,
                data.stats ? "High / critical assessments" : "Recent claims",
                ShieldCheck,
              ],
              [
                data.stats
                  ? (data.stats[3].in_progress ?? 0)
                  : models.data
                    ? Object.values(models.data).filter((v) => v === "ready")
                        .length
                    : null,
                data.stats ? "Investigations in progress" : "Models available",
                SlidersHorizontal,
              ],
            ].map(([value, text, Icon], i) => {
              const I = Icon as typeof Activity;
              return (
                <motion.div whileHover={{ y: -3 }} className="kpi" key={i}>
                  <div className="kpi-top">
                    <I size={19} />
                    <span>0{i + 1}</span>
                  </div>
                  <strong>
                    {value === null ? (
                      "—"
                    ) : (
                      <NumberTick value={Number(value)} />
                    )}
                  </strong>
                  <p>{String(text)}</p>
                  <span className="kpi-line" />
                </motion.div>
              );
            })}
          </div>
          <div className="two-grid">
            <Panel
              title="Review signal activity"
              subtitle={
                data.stats
                  ? "Actual recorded review recommendations"
                  : "Investigator analytics require permission"
              }
            >
              {data.stats ? (
                <Chart
                  data={chartData(data.stats[2].daily_review_signals)}
                  kind="area"
                />
              ) : (
                <Empty
                  title="Your assessment workspace"
                  text="Create a claim to explore model-supported risk assessment."
                />
              )}
            </Panel>
            <Panel
              title="Risk distribution"
              subtitle="Signals for investigation, never proof of fraud"
            >
              {data.stats ? (
                <Chart data={chartData(data.stats[1])} />
              ) : (
                <Chart
                  data={chartData(
                    data.predictions.items.reduce<Record<string, number>>(
                      (a, p) => ({
                        ...a,
                        [p.result.risk_category]:
                          (a[p.result.risk_category] || 0) + 1,
                      }),
                      {},
                    ),
                  )}
                />
              )}
            </Panel>
          </div>
          <Panel
            title="Recent claims"
            subtitle="Your latest 12 submissions, including claims awaiting assessment"
          >
            {data.claims.items.length ? (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Claim reference</th>
                      <th>Submitted</th>
                      <th>Next action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.claims.items.map((c) => (
                      <tr key={c.id}>
                        <td>
                          <Link className="reference" href={"/claims/" + c.id}>
                            {short(c.id)}
                          </Link>
                        </td>
                        <td>{date(c.created_at)}</td>
                        <td>
                          <ArrowLink href={"/claims/" + c.id}>
                            Open claim dossier
                          </ArrowLink>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <Empty
                title="No claims submitted"
                text="Start a new assessment to create your first claim."
              />
            )}
          </Panel>
          <Panel
            title="Recent assessments"
            subtitle="A record of every model decision"
          >
            <PredictionTable rows={data.predictions.items.slice(0, 5)} />
            <div className="panel-footer">
              <ArrowLink href="/predictions">View prediction history</ArrowLink>
            </div>
          </Panel>
          <div className="two-grid">
            <Panel
              title="Model usage"
              subtitle={
                data.stats
                  ? "All recorded assessments, not accuracy estimates"
                  : "Within the latest 12 predictions"
              }
            >
              <Chart
                data={
                  data.stats
                    ? Object.entries(data.stats[0].model_usage).map(
                        ([id, value]) => ({ name: modelName(id), value }),
                      )
                    : chartData(
                        data.predictions.items.reduce<Record<string, number>>(
                          (a, p) => ({
                            ...a,
                            [modelName(p.result.model_id)]:
                              (a[modelName(p.result.model_id)] || 0) + 1,
                          }),
                          {},
                        ),
                      )
                }
              />
            </Panel>
            <Panel
              title="Investigation status"
              subtitle="Live workflow records"
            >
              {data.stats ? (
                <Chart data={chartData(data.stats[3])} />
              ) : (
                <Empty
                  title="Investigator access"
                  text="Investigation management is available to authorized investigators."
                />
              )}
            </Panel>
          </div>
        </>
      )}
    </>
  );
}
export function PredictionTable({ rows }: { rows: Prediction[] }) {
  return rows.length ? (
    <div className="table-wrap">
      <table>
        <thead>
          <tr>
            <th>Claim reference</th>
            <th>Model</th>
            <th>Probability</th>
            <th>Risk</th>
            <th>Priority</th>
            <th>Recorded</th>
            <th>
              <span className="sr-only">Details</span>
            </th>
          </tr>
        </thead>
        <tbody>
          {rows.map((p) => (
            <tr key={p.id}>
              <td>
                <Link href={"/claims/" + p.claim_id} className="reference">
                  {short(p.claim_id)}
                </Link>
                <small>Prediction {short(p.id)}</small>
              </td>
              <td>{modelName(p.result.model_id)}</td>
              <td>{(p.result.probability_for_decision * 100).toFixed(2)}%</td>
              <td>
                <Badge>{p.result.risk_category}</Badge>
              </td>
              <td>{p.result.investigation_priority}</td>
              <td>{date(p.created_at)}</td>
              <td>
                <Link
                  className="icon-button"
                  aria-label={"Open prediction " + short(p.id)}
                  href={"/predictions/" + p.id}
                >
                  <ArrowUpRight size={18} />
                </Link>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  ) : (
    <Empty
      title="No assessments yet"
      text="Your completed predictions will appear here."
    />
  );
}
export function Predictions() {
  const [offset, setOffset] = useState(0),
    [search, setSearch] = useState(""),
    [risk, setRisk] = useState(""),
    [model, setModel] = useState(""),
    [sort, setSort] = useState("newest");
  const { data, error, loading } = useLoad(
    () => api.predictions(offset),
    String(offset),
  );
  return (
    <>
      <Title
        eyebrow="AN AUDITABLE PERSPECTIVE"
        title="Prediction history."
        description="Every assessment. Every model. A clear record."
      />
      <Panel>
        <div className="toolbar">
          <label className="search">
            <Search size={17} />
            <input
              aria-label="Search current page"
              placeholder="Search claim or prediction on this page"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </label>
          <select
            aria-label="Filter current page by risk"
            value={risk}
            onChange={(e) => setRisk(e.target.value)}
          >
            <option value="">All risk categories</option>
            {["Low", "Medium", "High", "Critical"].map((r) => (
              <option key={r}>{r}</option>
            ))}
          </select>
          <select
            aria-label="Filter current page by model"
            value={model}
            onChange={(e) => setModel(e.target.value)}
          >
            <option value="">Both models</option>
            <option value="overall_selected">Standard XGBoost</option>
            <option value="research_ann">Cost-Sensitive ANN</option>
          </select>
          <select
            aria-label="Sort current prediction page"
            value={sort}
            onChange={(e) => setSort(e.target.value)}
          >
            <option value="newest">Newest first</option>
            <option value="risk">Highest risk first</option>
          </select>
        </div>
        <DataState loading={loading} error={error} />
        {data && (
          <>
            <PredictionTable
              rows={data.items
                .filter(
                  (p) =>
                    (!risk || p.result.risk_category === risk) &&
                    (!model || p.result.model_id === model) &&
                    (p.claim_id + p.id)
                      .toLowerCase()
                      .includes(search.toLowerCase()),
                )
                .sort((a, b) =>
                  sort === "risk"
                    ? b.result.risk_score - a.result.risk_score
                    : b.created_at.localeCompare(a.created_at),
                )}
            />
            <Pager
              offset={offset}
              count={data.items.length}
              onChange={setOffset}
            />
          </>
        )}
      </Panel>
    </>
  );
}
export function RiskCard({ result }: { result: Result }) {
  return (
    <div className="risk-card">
      <div className="gauge">
        <svg
          viewBox="0 0 220 220"
          aria-label={`Risk score ${result.risk_score.toFixed(2)} out of 100`}
          role="img"
        >
          <circle
            cx="110"
            cy="110"
            r="90"
            fill="none"
            stroke="#eee8d8"
            strokeWidth="10"
          />
          <motion.circle
            cx="110"
            cy="110"
            r="90"
            fill="none"
            stroke="#b88e32"
            strokeWidth="10"
            strokeLinecap="round"
            transform="rotate(-90 110 110)"
            strokeDasharray={565.49}
            initial={{ strokeDashoffset: 565.49 }}
            animate={{
              strokeDashoffset: 565.49 * (1 - result.risk_score / 100),
            }}
            transition={{ duration: 1 }}
          />
        </svg>
        <div>
          <strong>
            <NumberTick value={result.risk_score} decimals={2} />
          </strong>
          <span>RISK SCORE / 100</span>
        </div>
      </div>
      <Badge>{result.risk_category}</Badge>
      <h2>
        {result.investigation_priority === "Review"
          ? "A closer look is recommended."
          : "Ready for routine processing."}
      </h2>
      <p>
        The model recommends{" "}
        <strong>{result.investigation_priority.toLowerCase()}</strong> priority.
        A human investigator makes the final decision.
      </p>
    </div>
  );
}
export function ResultScreen({ id }: { id: string }) {
  const { data, error, loading } = useLoad(() => api.prediction(id), id);
  return (
    <>
      <Title
        eyebrow="ASSESSMENT COMPLETE"
        title="A clearer picture of risk."
        description="Evidence to inform the next human decision."
        action={
          data && (
            <ArrowLink href={"/claims/" + data.claim_id}>Open claim</ArrowLink>
          )
        }
      />
      <DataState loading={loading} error={error} />
      {data && (
        <>
          <div className="result-grid">
            <Panel>
              <RiskCard result={data.result} />
            </Panel>
            <Panel
              title="Assessment record"
              subtitle={modelName(data.result.model_id)}
            >
              <dl className="details">
                <dt>Decision probability</dt>
                <dd>
                  {(data.result.probability_for_decision * 100).toFixed(4)}%
                </dd>
                <dt>Original probability</dt>
                <dd>{(data.result.fraud_probability * 100).toFixed(4)}%</dd>
                <dt>Decision threshold</dt>
                <dd>{data.result.selected_decision_threshold}</dd>
                <dt>Calibration</dt>
                <dd>
                  {data.result.calibration_method === "original"
                    ? "Original · uncalibrated"
                    : "Platt scaling · calibrated"}
                </dd>
                <dt>Model version</dt>
                <dd>{data.result.model_version}</dd>
                <dt>Assessment date</dt>
                <dd>{date(data.created_at)}</dd>
                <dt>Prediction reference</dt>
                <dd>{short(data.id)}</dd>
              </dl>
              <Scene />
            </Panel>
          </div>
          <Notice />
          <Explain id={id} />
        </>
      )}
    </>
  );
}
export function Notice() {
  return (
    <div className="notice">
      <ShieldCheck size={23} />
      <p>
        AI-generated risk assessment is a decision-support tool. It does not
        establish fraud or automatically reject an insurance claim. Final
        decisions require human investigation.
      </p>
    </div>
  );
}
export function Explain({ id }: { id: string }) {
  const { data, error, loading } = useLoad(async () => {
    try {
      return await api.explanation(id);
    } catch (e) {
      if (e instanceof ApiError && e.status === 501) return null;
      throw e;
    }
  }, id);
  return (
    <Panel
      title="Behind the assessment"
      subtitle="Feature contributions · SHAP explainability"
    >
      <DataState loading={loading} error={error} />
      {data === null ? (
        <div className="notice">
          <Info />
          <p>SHAP explanation is currently unavailable for this model.</p>
        </div>
      ) : (
        data && (
          <>
            <Chart
              signed
              data={data.features.map((f) => ({
                name: label(
                  f.feature
                    .replace("categorical__", "")
                    .replace("numeric__", ""),
                ),
                value: f.contribution,
              }))}
            />
            <p className="muted">
              Positive contributions increase the model’s raw log odds. Negative
              contributions decrease them. Contributions do not establish
              causation.
            </p>
            <details>
              <summary>View exact contribution values</summary>
              <dl className="details">
                {data.features.map((f) => (
                  <div key={f.feature}>
                    <dt>{label(f.feature)}</dt>
                    <dd>
                      {f.contribution.toFixed(6)} · {f.direction}
                    </dd>
                  </div>
                ))}
              </dl>
            </details>
          </>
        )
      )}
    </Panel>
  );
}
export function ClaimDetail({ id }: { id: string }) {
  const router = useRouter();
  const user = useUser();
  const [offset, setOffset] = useState(0),
    [model, setModel] = useState<ModelID>("overall_selected"),
    [busy, setBusy] = useState(false),
    [error, setError] = useState(""),
    [note, setNote] = useState(""),
    [success, setSuccess] = useState(""),
    [explainId, setExplainId] = useState("");
  const load = useLoad(() => api.claim(id), id),
    preds = useLoad(() => api.claimPredictions(id, offset), id + offset);
  async function assess() {
    setBusy(true);
    setError("");
    try {
      const p = await api.predict(id, model);
      router.push("/predictions/" + p.id);
    } catch (e) {
      setError((e as Error).message);
      setBusy(false);
    }
  }
  return (
    <>
      <Title
        eyebrow="CLAIM DOSSIER"
        title={"Claim " + short(id)}
        description="Submitted information and the complete assessment trail."
      />
      <DataState loading={load.loading} error={load.error} />
      {error && <ErrorState message={error} />}
      <Panel title="Run an assessment">
        <div className="toolbar">
          <select
            aria-label="Select prediction model"
            value={model}
            onChange={(e) => setModel(e.target.value as ModelID)}
          >
            <option value="overall_selected">Standard XGBoost</option>
            <option value="research_ann">Cost-Sensitive ANN</option>
          </select>
          <Button disabled={busy || !load.data} onClick={assess}>
            {busy ? "Assessing…" : "Assess this claim"}
            <ArrowRight size={17} />
          </Button>
        </div>
        {busy && <Scene scanning />}
      </Panel>
      {load.data && (
        <Panel
          title="Claim information"
          subtitle={"Recorded " + date(load.data.created_at)}
        >
          {sections.map((section) => (
            <section className="claim-section" key={section.name}>
              <h3>{section.name} information</h3>
              <dl className="feature-grid">
                {section.fields.map((k) => (
                  <div key={k}>
                    <dt>{label(k)}</dt>
                    <dd>
                      {load.data!.features[k] === null
                        ? "Not provided · fitted imputation"
                        : String(load.data!.features[k])}
                    </dd>
                  </div>
                ))}
              </dl>
            </section>
          ))}
        </Panel>
      )}
      <Panel title="Prediction history">
        <DataState loading={preds.loading} error={preds.error} />
        {preds.data && (
          <>
            <PredictionTable rows={preds.data.items} />
            <label htmlFor="explanation-select">
              Explore a recorded risk assessment
            </label>
            <select
              id="explanation-select"
              value={explainId}
              onChange={(e) => setExplainId(e.target.value)}
            >
              <option value="">Choose an assessment from this page</option>
              {preds.data.items.map((p) => (
                <option key={p.id} value={p.id}>
                  {modelName(p.result.model_id)} · {date(p.created_at)} ·{" "}
                  {short(p.id)}
                </option>
              ))}
            </select>
            <Pager
              offset={offset}
              count={preds.data.items.length}
              onChange={setOffset}
            />
          </>
        )}
      </Panel>
      {explainId && <ClaimAssessment id={explainId} />}
      <ClaimInvestigations id={id} revision={success} />
      {user.role !== "customer" && (
        <Panel title="Open an investigation">
          <label htmlFor="investigation-note">
            Initial investigation notes
          </label>
          <textarea
            id="investigation-note"
            maxLength={10000}
            value={note}
            onChange={(e) => setNote(e.target.value)}
          />
          <Button
            disabled={busy}
            onClick={async () => {
              setBusy(true);
              try {
                await api.investigate(id, note);
                setSuccess(
                  "Investigation created. Open the queue to manage its status.",
                );
              } catch (e) {
                setError((e as Error).message);
              } finally {
                setBusy(false);
              }
            }}
          >
            Create investigation
          </Button>
          {success && <p role="status">{success}</p>}
          <ArrowLink href="/investigations">Investigation queue</ArrowLink>
        </Panel>
      )}
      <Notice />
    </>
  );
}
export function Investigations() {
  const user = useUser();
  const [offset, setOffset] = useState(0),
    [filter, setFilter] = useState(""),
    [search, setSearch] = useState(""),
    [revision, setRevision] = useState(0),
    [riskFilter, setRiskFilter] = useState(""),
    [priority, setPriority] = useState(""),
    [sort, setSort] = useState("newest"),
    [selected, setSelected] = useState<Investigation>(),
    [status, setStatus] = useState("open"),
    [notes, setNotes] = useState(""),
    [busy, setBusy] = useState(false),
    [error, setError] = useState("");
  const dialog = useRef<HTMLDialogElement>(null);
  const load = useLoad(
    () =>
      user.role === "customer"
        ? Promise.resolve({ items: [], offset: 0, limit: 12 })
        : api.investigations(offset),
    offset + ":" + revision,
  );
  const riskData = useLoad(
    async () => {
      const rows = load.data?.items || [];
      return Object.fromEntries(
        await Promise.all(
          [...new Set(rows.map((i) => i.claim_id))].map(
            async (id) => [id, await latestPrediction(id)] as const,
          ),
        ),
      );
    },
    JSON.stringify(load.data?.items.map((i) => i.claim_id) || []),
  );
  const history = useLoad(
    () =>
      selected
        ? api.history(selected.id)
        : Promise.resolve({ items: [], offset: 0, limit: 100 }),
    selected ? selected.id + ":" + revision : "none",
  );
  if (user.role === "customer")
    return (
      <Empty
        title="Investigator access required"
        text="Your account can submit and assess claims. Investigation management requires an investigator role."
      />
    );
  return (
    <>
      <Title
        eyebrow="HUMAN JUDGMENT, INFORMED"
        title="Investigation queue."
        description="From a model signal to a considered decision."
      />
      <Panel>
        <div className="toolbar">
          <label className="search">
            <Search size={18} />
            <input
              aria-label="Search current investigation page"
              placeholder="Search claim reference on this page"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
            />
          </label>
          <select
            aria-label="Filter investigation status"
            value={filter}
            onChange={(e) => setFilter(e.target.value)}
          >
            <option value="">All statuses</option>
            {["open", "in_progress", "closed"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
          <select
            aria-label="Filter current queue page by risk"
            value={riskFilter}
            onChange={(e) => setRiskFilter(e.target.value)}
          >
            <option value="">All risks</option>
            {["Low", "Medium", "High", "Critical"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
          <select
            aria-label="Filter current queue page by priority"
            value={priority}
            onChange={(e) => setPriority(e.target.value)}
          >
            <option value="">All priorities</option>
            <option>Review</option>
            <option>Routine</option>
          </select>
          <select
            aria-label="Sort current queue page"
            value={sort}
            onChange={(e) => setSort(e.target.value)}
          >
            <option value="newest">Newest first</option>
            <option value="risk">Highest risk first</option>
          </select>
        </div>
        {riskData.error && (
          <ErrorState
            message={"Assessment summaries could not load. " + riskData.error}
          />
        )}
        <DataState loading={load.loading} error={load.error} />
        {load.data && (
          <>
            {load.data.items.length ? (
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Claim</th>
                      <th>Risk</th>
                      <th>Priority</th>
                      <th>Status</th>
                      <th>Assigned investigator</th>
                      <th>Created</th>
                      <th>Action</th>
                    </tr>
                  </thead>
                  <tbody>
                    {load.data.items
                      .filter(
                        (i) =>
                          (!filter || i.status === filter) &&
                          i.claim_id
                            .toLowerCase()
                            .includes(search.toLowerCase()) &&
                          (!riskFilter ||
                            riskData.data?.[i.claim_id]?.result
                              .risk_category === riskFilter) &&
                          (!priority ||
                            riskData.data?.[i.claim_id]?.result
                              .investigation_priority === priority),
                      )
                      .sort((a, b) =>
                        sort === "risk"
                          ? (riskData.data?.[b.claim_id]?.result.risk_score ??
                              -1) -
                            (riskData.data?.[a.claim_id]?.result.risk_score ??
                              -1)
                          : b.created_at.localeCompare(a.created_at),
                      )
                      .map((i) => (
                        <tr key={i.id}>
                          <td>
                            <Link href={"/claims/" + i.claim_id}>
                              {short(i.claim_id)}
                            </Link>
                          </td>
                          <td>
                            {riskData.data?.[i.claim_id] ? (
                              <Badge>
                                {
                                  riskData.data[i.claim_id]!.result
                                    .risk_category
                                }
                              </Badge>
                            ) : riskData.loading ? (
                              "Loading…"
                            ) : riskData.error ? (
                              "Unavailable"
                            ) : (
                              "No assessment"
                            )}
                          </td>
                          <td>
                            {riskData.data?.[i.claim_id]?.result
                              .investigation_priority || "—"}
                          </td>
                          <td>
                            <Badge>{i.status.replace("_", " ")}</Badge>
                          </td>
                          <td>{short(i.investigator_id)}</td>
                          <td>{date(i.created_at)}</td>
                          <td>
                            <Button
                              secondary
                              onClick={() => {
                                setSelected(i);
                                setStatus(i.status);
                                setNotes(i.notes);
                                setError("");
                                dialog.current?.showModal();
                              }}
                            >
                              Review
                            </Button>
                          </td>
                        </tr>
                      ))}
                  </tbody>
                </table>
              </div>
            ) : (
              <Empty
                title="Your queue is clear"
                text="Open an investigation from a claim detail page."
              />
            )}
            <Pager
              offset={offset}
              count={load.data.items.length}
              onChange={setOffset}
            />
          </>
        )}
      </Panel>
      <dialog ref={dialog} className="modal">
        <div>
          <h2>Investigation review</h2>
          <p>{selected && short(selected.claim_id)}</p>
          <label htmlFor="status">Status</label>
          <select
            id="status"
            value={status}
            onChange={(e) => setStatus(e.target.value)}
          >
            {["open", "in_progress", "closed"].map((x) => (
              <option key={x}>{x}</option>
            ))}
          </select>
          <label htmlFor="notes">Investigation notes</label>
          <textarea
            id="notes"
            value={notes}
            maxLength={10000}
            onChange={(e) => setNotes(e.target.value)}
          />
          {error && <ErrorState message={error} />}
          <div className="toolbar">
            <Button
              disabled={busy}
              onClick={async () => {
                if (!selected) return;
                setBusy(true);
                try {
                  await api.updateInvestigation(selected.id, status, notes);
                  setRevision((v) => v + 1);
                  dialog.current?.close();
                } catch (e) {
                  setError((e as Error).message);
                } finally {
                  setBusy(false);
                }
              }}
            >
              Save review
            </Button>
            <Button secondary onClick={() => dialog.current?.close()}>
              Cancel
            </Button>
          </div>
          <h3>Status history</h3>
          <DataState loading={history.loading} error={history.error} />
          {history.data?.items.map((h) => (
            <div className="timeline" key={h.id}>
              <Badge>{h.status}</Badge>
              <p>{h.notes}</p>
              <small>{date(h.created_at)}</small>
            </div>
          ))}
        </div>
      </dialog>
    </>
  );
}
export function Models({ comparison = false }: { comparison?: boolean }) {
  const [claim, setClaim] = useState(""),
    [chosen, setChosen] = useState("");
  const load = useLoad(async () => {
    const states = await api.models();
    const metadata = await Promise.all(
      (["overall_selected", "research_ann"] as ModelID[]).map(async (id) => ({
        id,
        state: states[id],
        meta: states[id] === "ready" ? await api.meta(id) : null,
      })),
    );
    return metadata;
  }, "models");
  const predictions = useLoad(
    () =>
      chosen
        ? api.claimPredictions(chosen)
        : Promise.resolve({ items: [], offset: 0, limit: 12 }),
    chosen,
  );
  return (
    <>
      <Title
        eyebrow={
          comparison ? "TWO PERSPECTIVES, ONE PURPOSE" : "VERIFIED INTELLIGENCE"
        }
        title={comparison ? "A considered comparison." : "Meet your models."}
        description="Independent models. Preserved research. Transparent decisions."
      />
      <DataState loading={load.loading} error={load.error} />
      <div className="two-grid">
        {load.data?.map(({ id, state, meta }, i) => (
          <Panel key={id}>
            <div className="model-number">
              0{i + 1} <Badge>{state}</Badge>
            </div>
            <div className="eyebrow">
              {id === "overall_selected"
                ? "OVERALL SELECTED MODEL"
                : "CENTRAL RESEARCH MODEL"}
            </div>
            <h2 className="model-title">{modelName(id)}</h2>
            <p>
              {id === "overall_selected"
                ? "Gradient-boosted trees selected by the existing validation procedure."
                : "A cost-sensitive neural network representing the central research contribution."}
            </p>
            {meta && (
              <>
                <dl className="details">
                  <dt>Package version</dt>
                  <dd>{meta.package_version}</dd>
                  <dt>Probability method</dt>
                  <dd>
                    {meta.calibration_method === "original"
                      ? "Original · uncalibrated"
                      : "Platt scaling"}
                  </dd>
                  <dt>Saved threshold</dt>
                  <dd>{meta.threshold}</dd>
                  <dt>Input features</dt>
                  <dd>
                    {meta.raw_input_columns.length} raw ·{" "}
                    {meta.feature_names.length} transformed
                  </dd>
                  <dt>Explainability</dt>
                  <dd>
                    {id === "overall_selected"
                      ? "TreeSHAP · raw log odds"
                      : "Background artifact required"}
                  </dd>
                </dl>
                {!comparison && (
                  <details>
                    <summary>Explore input features & preprocessing</summary>
                    <p>
                      Numeric median imputation and standard scaling.
                      Categorical most-frequent imputation and one-hot encoding.
                      Unsupported categories are rejected before inference.
                    </p>
                    {meta.raw_input_columns.map((f) => (
                      <div className="schema-field" key={f}>
                        <strong>{label(f)}</strong>
                        <p>
                          {meta.numeric_columns.includes(f)
                            ? "Finite numeric value or null"
                            : meta.categories[f].join(" · ")}
                        </p>
                      </div>
                    ))}
                  </details>
                )}
              </>
            )}
          </Panel>
        ))}
      </div>
      {comparison && (
        <Panel
          title="Compare existing assessments"
          subtitle="Enter a claim reference to view its recorded predictions. No new predictions are generated."
        >
          <form
            className="toolbar"
            onSubmit={(e) => {
              e.preventDefault();
              setChosen(claim);
            }}
          >
            <input
              aria-label="Claim reference"
              placeholder="Full claim UUID"
              required
              value={claim}
              onChange={(e) => setClaim(e.target.value)}
            />
            <Button type="submit">Compare</Button>
          </form>
          <DataState loading={predictions.loading} error={predictions.error} />
          {predictions.data && (
            <PredictionTable rows={predictions.data.items} />
          )}
          <p className="muted">
            Showing up to 12 recorded predictions for this claim. Open the claim
            history for additional pages.
          </p>
        </Panel>
      )}
      <div className="notice">
        <Info size={23} />
        <p>
          Live accuracy, precision, recall and F1 metrics are unavailable until
          adjudicated labels exist. Model configuration is research metadata,
          not live performance.
        </p>
      </div>
    </>
  );
}
export function Profile() {
  const user: User = useUser();
  return (
    <>
      <Title
        eyebrow="YOUR WORKSPACE"
        title="Account & preferences."
        description="A clear view of your access and application information."
      />
      <div className="two-grid">
        <Panel title="Your profile">
          <div className="profile-avatar">{user.email[0].toUpperCase()}</div>
          <dl className="details">
            <dt>Email</dt>
            <dd>{user.email}</dd>
            <dt>Role</dt>
            <dd>
              <Badge>{user.role}</Badge>
            </dd>
            <dt>Account created</dt>
            <dd>{date(user.created_at)}</dd>
          </dl>
          <Logout />
        </Panel>
        <Panel title="About Aurelia">
          <p>
            Insurance claim intelligence designed for informed, human-led
            decisions.
          </p>
          <dl className="details">
            <dt>Appearance</dt>
            <dd>Warm ivory · light mode</dd>
            <dt>Session protection</dt>
            <dd>HttpOnly cookies</dd>
            <dt>Model packages</dt>
            <dd>Verified research artifacts</dd>
          </dl>
          <p className="muted">
            Password changes and profile editing are not currently supported by
            the backend. Contact your application administrator for account
            assistance.
          </p>
        </Panel>
      </div>
    </>
  );
}

function ClaimAssessment({ id }: { id: string }) {
  const load = useLoad(() => api.prediction(id), id);
  return (
    <>
      <DataState loading={load.loading} error={load.error} />
      {load.data && (
        <Panel
          title={modelName(load.data.result.model_id)}
          subtitle={
            "Version " +
            load.data.result.model_version +
            " · " +
            load.data.result.calibration_method
          }
        >
          <RiskCard result={load.data.result} />
          <ArrowLink href={"/predictions/" + id}>
            Full prediction record and threshold
          </ArrowLink>
        </Panel>
      )}
      <Explain id={id} />
    </>
  );
}
function ClaimInvestigations({
  id,
  revision,
}: {
  id: string;
  revision: string;
}) {
  const user = useUser();
  const load = useLoad(
    () =>
      user.role === "customer"
        ? Promise.resolve(null)
        : investigationsForClaim(id),
    id + revision,
  );
  if (user.role === "customer")
    return (
      <Panel title="Investigation status">
        <p>
          Your investigator manages the review process. Investigation records
          require investigator permissions.
        </p>
      </Panel>
    );
  return (
    <Panel title="Investigation status">
      <DataState loading={load.loading} error={load.error} />
      {load.data?.length
        ? load.data.map((i) => (
            <div key={i.id} className="timeline">
              <Badge>{i.status}</Badge>
              <p>{i.notes || "No notes recorded."}</p>
              <small>
                Investigator {short(i.investigator_id)} · {date(i.created_at)}
              </small>
            </div>
          ))
        : !load.loading &&
          !load.error && (
            <Empty
              title="No investigation opened"
              text="Create a review below when appropriate."
            />
          )}
      <ArrowLink href="/investigations">
        Manage in investigation queue
      </ArrowLink>
    </Panel>
  );
}
