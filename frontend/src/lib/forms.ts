import { z } from "zod";
import type { Meta, Features } from "./types";
export const credentials = z.object({
  email: z.email("Enter a valid email address."),
  password: z.string().min(12, "Use at least 12 characters.").max(128),
});
export function claimSchema(meta: Meta) {
  const fields: Record<string, z.ZodType> = {};
  for (const f of meta.raw_input_columns)
    fields[f] = meta.numeric_columns.includes(f)
      ? z.number().finite().nullable()
      : z
          .string()
          .refine(
            (v) => meta.categories[f]?.includes(v),
            "Choose a supported category.",
          )
          .nullable();
  return z.object(fields).strict();
}
export function claimPayload(values: Features, meta: Meta) {
  return claimSchema(meta).parse(values) as Features;
}
export function label(value: string) {
  return value.replace(/_/g, " ").replace(/([a-z])([A-Z])/g, "$1 $2");
}
export const sections = [
  {
    name: "Driver",
    fields: [
      "Age",
      "Sex",
      "MaritalStatus",
      "AgeOfPolicyHolder",
      "DriverRating",
    ],
  },
  {
    name: "Accident",
    fields: [
      "Month",
      "WeekOfMonth",
      "DayOfWeek",
      "AccidentArea",
      "Fault",
      "PoliceReportFiled",
      "WitnessPresent",
    ],
  },
  {
    name: "Vehicle",
    fields: [
      "Make",
      "VehicleCategory",
      "VehiclePrice",
      "AgeOfVehicle",
      "NumberOfCars",
    ],
  },
  {
    name: "Policy",
    fields: [
      "Deductible",
      "PolicyType",
      "BasePolicy",
      "AgentType",
      "Year",
      "Days_Policy_Accident",
      "Days_Policy_Claim",
    ],
  },
  {
    name: "Claim",
    fields: [
      "DayOfWeekClaimed",
      "MonthClaimed",
      "WeekOfMonthClaimed",
      "PastNumberOfClaims",
      "AddressChange_Claim",
    ],
  },
];
