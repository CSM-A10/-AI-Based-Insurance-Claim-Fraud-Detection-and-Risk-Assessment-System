export type ModelID = "overall_selected" | "research_ann";
export type Features = Record<string, string | number | null>;
export interface User {
  id: string;
  email: string;
  role: "customer" | "investigator" | "admin";
  created_at: string;
}
export interface Claim {
  id: string;
  user_id: string;
  features: Features;
  details: Record<string, unknown>;
  created_at: string;
  deleted: boolean;
}
export interface Result {
  fraud_probability: number;
  calibrated_probability: number | null;
  probability_for_decision: number;
  risk_score: number;
  risk_category: "Low" | "Medium" | "High" | "Critical";
  selected_decision_threshold: number;
  model_identifier: string;
  model_id: ModelID;
  model_version: string;
  investigation_priority: "Review" | "Routine";
  calibration_method: string;
  calibration_status: string;
}
export interface Prediction {
  id: string;
  claim_id: string;
  result: Result;
  created_at: string;
  features_snapshot: Features;
}
export interface Meta {
  model_id: string;
  package_version: string;
  raw_input_columns: string[];
  numeric_columns: string[];
  categorical_columns: string[];
  categories: Record<string, string[]>;
  threshold: number;
  calibration_method: string;
  feature_names: string[];
}
export interface Page<T> {
  items: T[];
  offset: number;
  limit: number;
}
export interface Investigation {
  id: string;
  claim_id: string;
  investigator_id: string;
  status: string;
  notes: string;
  created_at: string;
}
export interface History {
  id: string;
  status: string;
  notes: string;
  created_at: string;
  actor_id: string;
}
export interface Explanation {
  method: string;
  output_space: string;
  base_value: number;
  features: { feature: string; contribution: number; direction: string }[];
  notice: string;
}
