import { api } from "./client";
import type {
  BulkUploadResult,
  Dataset,
  DatasetColumn,
  DatasetRow,
  DatasetStats,
  Paginated,
  Token,
  User,
  ValidationResult,
  ReviewStatus,
} from "../types";

export interface RegisterResponse {
  user: User;
  token: Token;
}

// --- Auth ---
export const authApi = {
  register: (full_name: string, email: string, password: string) =>
    api
      .post<RegisterResponse>("/auth/register", { full_name, email, password })
      .then((r) => r.data),
  login: (email: string, password: string) => {
    const body = new URLSearchParams();
    body.append("username", email);
    body.append("password", password);
    return api
      .post<Token>("/auth/login", body, {
        headers: { "Content-Type": "application/x-www-form-urlencoded" },
      })
      .then((r) => r.data);
  },
  me: () => api.get<User>("/auth/me").then((r) => r.data),
};

// --- Datasets ---
export interface DatasetPayload {
  name: string;
  description?: string;
  task_type: string;
  source_language?: string;
  target_language?: string;
  visibility: string;
  status?: string;
}

export const datasetApi = {
  list: () => api.get<Dataset[]>("/datasets").then((r) => r.data),
  get: (id: number) => api.get<Dataset>(`/datasets/${id}`).then((r) => r.data),
  create: (payload: DatasetPayload) =>
    api.post<Dataset>("/datasets", payload).then((r) => r.data),
  update: (id: number, payload: Partial<DatasetPayload>) =>
    api.patch<Dataset>(`/datasets/${id}`, payload).then((r) => r.data),
  remove: (id: number) => api.delete(`/datasets/${id}`).then((r) => r.data),
  stats: (id: number) =>
    api.get<DatasetStats>(`/datasets/${id}/stats`).then((r) => r.data),
};

// --- Columns ---
export interface ColumnPayload {
  name: string;
  display_name: string;
  data_type: string;
  is_required: boolean;
  min_length?: number | null;
  max_length?: number | null;
  regex_rule?: string | null;
  allowed_values?: string[] | null;
  order_index?: number;
}

export const columnApi = {
  list: (datasetId: number) =>
    api.get<DatasetColumn[]>(`/datasets/${datasetId}/columns`).then((r) => r.data),
  create: (datasetId: number, payload: ColumnPayload) =>
    api.post<DatasetColumn>(`/datasets/${datasetId}/columns`, payload).then((r) => r.data),
  update: (datasetId: number, columnId: number, payload: Partial<ColumnPayload>) =>
    api
      .patch<DatasetColumn>(`/datasets/${datasetId}/columns/${columnId}`, payload)
      .then((r) => r.data),
  remove: (datasetId: number, columnId: number) =>
    api.delete(`/datasets/${datasetId}/columns/${columnId}`).then((r) => r.data),
};

// --- Rows ---
export const rowApi = {
  list: (
    datasetId: number,
    params: { review_status?: ReviewStatus; search?: string; page?: number; page_size?: number } = {}
  ) =>
    api
      .get<Paginated<DatasetRow>>(`/datasets/${datasetId}/rows`, { params })
      .then((r) => r.data),
  get: (datasetId: number, rowId: number) =>
    api.get<DatasetRow>(`/datasets/${datasetId}/rows/${rowId}`).then((r) => r.data),
  create: (datasetId: number, values: Record<string, unknown>) =>
    api.post<DatasetRow>(`/datasets/${datasetId}/rows`, { values }).then((r) => r.data),
  validate: (datasetId: number, values: Record<string, unknown>) =>
    api
      .post<ValidationResult>(`/datasets/${datasetId}/rows/validate`, { values })
      .then((r) => r.data),
  update: (datasetId: number, rowId: number, values: Record<string, unknown>) =>
    api
      .patch<DatasetRow>(`/datasets/${datasetId}/rows/${rowId}`, { values })
      .then((r) => r.data),
  remove: (datasetId: number, rowId: number) =>
    api.delete(`/datasets/${datasetId}/rows/${rowId}`).then((r) => r.data),
  approve: (datasetId: number, rowId: number) =>
    api
      .post<DatasetRow>(`/datasets/${datasetId}/rows/${rowId}/approve`)
      .then((r) => r.data),
  reject: (datasetId: number, rowId: number, reason: string) =>
    api
      .post<DatasetRow>(`/datasets/${datasetId}/rows/${rowId}/reject`, { reason })
      .then((r) => r.data),
  bulkUpload: (datasetId: number, file: File) => {
    const form = new FormData();
    form.append("file", file);
    return api
      .post<BulkUploadResult>(`/datasets/${datasetId}/rows/bulk-upload`, form, {
        headers: { "Content-Type": "multipart/form-data" },
      })
      .then((r) => r.data);
  },
};

// --- Export (returns a Blob download URL) ---
export const exportApi = {
  download: async (datasetId: number, format: "csv" | "jsonl") => {
    const resp = await api.get(`/datasets/${datasetId}/export/${format}`, {
      responseType: "blob",
    });
    return resp.data as Blob;
  },
};
