"use client";
import { useState, useRef } from "react";
import { useForm } from "react-hook-form";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { motion } from "framer-motion";
import { ArrowLeft, ArrowRight, Check, ShieldCheck } from "lucide-react";
import { api, waitForClaim } from "@/lib/api";
import type { Features, Meta, ModelID } from "@/lib/types";
import { sections, label, claimSchema, claimPayload } from "@/lib/forms";
import { Title, Panel, Button, DataState, ErrorState, useLoad } from "./ui";
import Scene from "./Scene";
export default function ClaimForm() {
  const [model, setModel] = useState<ModelID>("overall_selected");
  const { data, error, loading } = useLoad(() => api.meta(model), model);
  return (
    <>
      <Title
        eyebrow="A THOUGHTFUL FIRST STEP"
        title="Build a clearer picture."
        description="A guided claim assessment using the exact information your model needs."
      />
      <div className="model-select">
        <label htmlFor="model">Assessment model</label>
        <select
          id="model"
          value={model}
          onChange={(e) => setModel(e.target.value as ModelID)}
        >
          <option value="overall_selected">
            Standard XGBoost · overall selected
          </option>
          <option value="research_ann">
            Cost-Sensitive ANN · research model
          </option>
        </select>
      </div>
      <DataState loading={loading} error={error} />
      {data && !loading && <Form key={model} meta={data} model={model} />}
    </>
  );
}
function Form({ meta, model }: { meta: Meta; model: ModelID }) {
  const router = useRouter();
  const requestKeys = useRef<{ claim: string; prediction: string } | null>(
    null,
  );
  const [step, setStep] = useState(0),
    [error, setError] = useState(""),
    [claimId, setClaimId] = useState<string>(),
    [busy, setBusy] = useState(false),
    [confirmed, setConfirmed] = useState(false);
  const {
    register,
    getValues,
    setError: fieldError,
    clearErrors,
    formState: { errors },
  } = useForm<Features>({
    defaultValues: Object.fromEntries(
      meta.raw_input_columns.map((f) => [f, null]),
    ),
  });
  function validate() {
    clearErrors();
    const parsed = claimSchema(meta).safeParse(getValues());
    if (!parsed.success) {
      parsed.error.issues.forEach((i) =>
        fieldError(String(i.path[0]), { message: i.message }),
      );
      setError("Please review the highlighted fields.");
      return false;
    }
    setError("");
    return true;
  }
  async function submit() {
    if (!confirmed || busy || !validate()) return;
    setBusy(true);
    requestKeys.current ??= {
      claim: crypto.randomUUID(),
      prediction: crypto.randomUUID(),
    };
    try {
      const id =
        claimId ||
        (
          await api.createClaim(
            claimPayload(getValues(), meta),
            requestKeys.current.claim,
          )
        ).id;
      setClaimId(id);
      await waitForClaim(id);
      const p = await api.predict(id, model, requestKeys.current.prediction);
      router.push("/predictions/" + p.id);
    } catch (e) {
      setError((e as Error).message);
      setBusy(false);
    }
  }
  return (
    <div className="form-layout">
      <aside className="form-steps">
        <div className="eyebrow">YOUR ASSESSMENT</div>
        {[...sections.map((s) => s.name), "Review"].map((s, i) => (
          <button
            key={s}
            disabled={busy || !!claimId}
            className={step === i ? "current" : step > i ? "complete" : ""}
            onClick={() => {
              if (i < step || validate()) setStep(i);
            }}
          >
            <span>
              {step > i ? <Check size={15} /> : String(i + 1).padStart(2, "0")}
            </span>
            <div>
              {s}
              <small>
                {i === 5 ? "Confirm & assess" : "Claim information"}
              </small>
            </div>
          </button>
        ))}
        <div className="form-help">
          <ShieldCheck size={24} />
          <p>
            Only your model’s 29 supported fields enter inference. Unknown
            values are handled by its fitted imputers.
          </p>
        </div>
      </aside>
      <Panel>
        <div className="form-progress">
          <span>STEP {step + 1} OF 6</span>
          <span>
            {Math.round(((step + 1) / 6) * 100)}% through the workflow
          </span>
        </div>
        <div className="progress-track">
          <div style={{ width: `${((step + 1) / 6) * 100}%` }} />
        </div>
        {busy ? (
          <div className="scanning">
            <h2>Bringing your assessment into focus.</h2>
            <p role="status">The selected model is processing your claim.</p>
            <Scene scanning />
          </div>
        ) : (
          <motion.div
            key={step}
            initial={{ opacity: 0, x: 8 }}
            animate={{ opacity: 1, x: 0 }}
          >
            {step < 5 ? (
              <>
                <h2 className="form-heading">
                  {sections[step].name} information
                </h2>
                <p className="muted">
                  Provide the available details. “Not provided” is passed as
                  null to the fitted imputer.
                </p>
                <div className="form-grid">
                  {sections[step].fields.map((f) => (
                    <div className="field" key={f}>
                      <label htmlFor={f}>
                        {label(f)}{" "}
                        <span aria-label="Required field key">*</span>
                      </label>
                      {meta.numeric_columns.includes(f) ? (
                        <input
                          id={f}
                          type="number"
                          step="any"
                          disabled={!!claimId}
                          placeholder="Not provided"
                          {...register(f, {
                            setValueAs: (v) =>
                              v === "" || v === null || v === undefined
                                ? null
                                : Number(v),
                          })}
                          aria-invalid={!!errors[f]}
                        />
                      ) : (
                        <select
                          id={f}
                          disabled={!!claimId}
                          {...register(f, {
                            setValueAs: (v) => (v === "" ? null : v),
                          })}
                          aria-invalid={!!errors[f]}
                        >
                          <option value="">
                            Not provided · use fitted imputation
                          </option>
                          {meta.categories[f]?.map((v) => (
                            <option key={v} value={v}>
                              {v}
                            </option>
                          ))}
                        </select>
                      )}
                      {errors[f] && (
                        <span className="field-error">
                          {String(errors[f]?.message)}
                        </span>
                      )}
                    </div>
                  ))}
                </div>
              </>
            ) : (
              <>
                <h2 className="form-heading">
                  Ready for a considered assessment?
                </h2>
                <p className="muted">
                  Review the information below before creating your claim.
                </p>
                <dl className="feature-grid">
                  {meta.raw_input_columns.map((f) => (
                    <div key={f}>
                      <dt>{label(f)}</dt>
                      <dd>
                        {getValues(f) === null || getValues(f) === ""
                          ? "Not provided"
                          : String(getValues(f))}
                      </dd>
                    </div>
                  ))}
                </dl>
                <label className="checkbox">
                  <input
                    type="checkbox"
                    checked={confirmed}
                    onChange={(e) => setConfirmed(e.target.checked)}
                  />{" "}
                  I have reviewed this information and understand that this
                  assessment supports human investigation.
                </label>
              </>
            )}
          </motion.div>
        )}
        {error && <ErrorState message={error} />}
        <div className="form-actions">
          <Button
            secondary
            disabled={step === 0 || busy || !!claimId}
            onClick={() => setStep(step - 1)}
          >
            <ArrowLeft size={16} /> Previous
          </Button>
          {step < 5 ? (
            <Button
              disabled={busy}
              onClick={() => {
                if (validate()) setStep(step + 1);
              }}
            >
              Continue <ArrowRight size={16} />
            </Button>
          ) : (
            <Button disabled={busy || !confirmed} onClick={submit}>
              {busy
                ? "Assessing…"
                : claimId
                  ? "Retry assessment"
                  : "Confirm & assess"}
              <ArrowRight size={16} />
            </Button>
          )}
        </div>
        {claimId && (
          <p className="muted">
            Claim saved. A retry will assess the same claim.{" "}
            <Link className="text-link" href={"/claims/" + claimId}>
              Open saved claim
            </Link>
          </p>
        )}
      </Panel>
    </div>
  );
}
