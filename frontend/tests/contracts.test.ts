import { describe, it, expect } from "vitest";
import {
  credentials,
  claimSchema,
  claimPayload,
  sections,
} from "../src/lib/forms";
import type { Meta } from "../src/lib/types";
import metadata from "./metadata.json";
const meta = metadata as Meta;
const valid = Object.fromEntries(meta.raw_input_columns.map((k) => [k, null]));
describe("Backend-aligned form contracts", () => {
  it("requires a valid email and a twelve-character password", () => {
    expect(
      credentials.safeParse({ email: "invalid", password: "short" }).success,
    ).toBe(false);
    expect(
      credentials.safeParse({
        email: "synthetic@example.test",
        password: "synthetic-password",
      }).success,
    ).toBe(true);
  });
  it("covers all 29 actual fields once in the five steps", () => {
    expect(sections.flatMap((s) => s.fields).sort()).toEqual(
      [...meta.raw_input_columns].sort(),
    );
    expect(new Set(sections.flatMap((s) => s.fields)).size).toBe(29);
  });
  it("keeps supported nulls and ordered feature keys", () => {
    expect(Object.keys(claimPayload(valid, meta))).toEqual(
      meta.raw_input_columns,
    );
  });
  it.each(["Age", "Deductible"])(
    "rejects invalid numeric values for %s",
    (field) => {
      for (const value of ["bad", Infinity, NaN, true])
        expect(
          claimSchema(meta).safeParse({ ...valid, [field]: value }).success,
        ).toBe(false);
    },
  );
  it("rejects invented categorical values", () => {
    expect(
      claimSchema(meta).safeParse({ ...valid, Month: "Invented" }).success,
    ).toBe(false);
  });
  it("rejects missing, extra and derived inputs", () => {
    const missing = { ...valid };
    delete missing.Age;
    expect(claimSchema(meta).safeParse(missing).success).toBe(false);
    for (const f of [
      "PolicyNumber",
      "FraudFound_P",
      "ClaimReportedSameNamedMonth",
      "ClaimAmount",
    ])
      expect(claimSchema(meta).safeParse({ ...valid, [f]: 1 }).success).toBe(
        false,
      );
  });
});
