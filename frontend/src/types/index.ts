export type GlobalRole = "admin" | "owner" | "reviewer" | "contributor" | "viewer";
export type DatasetRole = "owner" | "reviewer" | "contributor" | "viewer";
export type TaskType =
  | "translation"
  | "pos_tagging"
  | "sentiment_analysis"
  | "text_classification"
  | "other";
export type Visibility = "public" | "private";
export type DatasetStatus = "draft" | "active" | "archived";
export type DataType = "text" | "number" | "boolean" | "category";
export type ReviewStatus = "pending" | "approved" | "rejected";

export interface User {
  id: number;
  full_name: string;
  email: string;
  global_role: GlobalRole;
  is_active: boolean;
  created_at: string;
}

export interface Token {
  access_token: string;
  token_type: string;
}

export interface Dataset {
  id: number;
  name: string;
  description: string | null;
  task_type: TaskType;
  source_language: string | null;
  target_language: string | null;
  visibility: Visibility;
  status: DatasetStatus;
  owner_id: number;
  created_at: string;
  updated_at: string;
}

export interface DatasetColumn {
  id: number;
  dataset_id: number;
  name: string;
  display_name: string;
  data_type: DataType;
  is_required: boolean;
  min_length: number | null;
  max_length: number | null;
  regex_rule: string | null;
  allowed_values: string[] | null;
  order_index: number;
  created_at: string;
}

export interface DatasetRow {
  id: number;
  dataset_id: number;
  values_json: Record<string, unknown>;
  submitted_by: number | null;
  review_status: ReviewStatus;
  rejection_reason: string | null;
  reviewed_by: number | null;
  reviewed_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface Paginated<T> {
  items: T[];
  page: number;
  page_size: number;
  total: number;
  total_pages: number;
}

export interface ColumnCompleteness {
  column: string;
  completeness_percent: number;
}

export interface DatasetStats {
  dataset_id: number;
  total_rows: number;
  pending_rows: number;
  approved_rows: number;
  rejected_rows: number;
  contributors: number;
  columns: number;
  column_completeness: ColumnCompleteness[];
  created_at: string;
}

export interface ValidationErrorItem {
  field: string;
  message: string;
}

export interface ValidationResult {
  valid: boolean;
  errors: ValidationErrorItem[];
}

export interface BulkUploadResult {
  total_rows: number;
  valid_rows: number;
  invalid_rows: number;
  created_row_ids: number[];
  errors: { row: number; errors: ValidationErrorItem[] }[];
}
