import type {
  AlertsResponse,
  GeneratorState,
  ModelInfo,
  ReviewAction,
  ReviewActionResponse,
  ReviewHistoryResponse,
  TransactionDetail,
  TransactionsResponse,
} from "./types";

const API_BASE = "http://localhost:8000/api/v1";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, {
    headers: {
      "Content-Type": "application/json",
    },
    ...init,
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export const apiClient = {
  getTransactions: () => request<TransactionsResponse>("/transactions"),
  getTransaction: (transactionId: string) => request<TransactionDetail>(`/transactions/${transactionId}`),
  getAlerts: () => request<AlertsResponse>("/alerts"),
  getGeneratorState: () => request<GeneratorState>("/generator/state"),
  getCurrentModelInfo: () => request<ModelInfo>("/model/current"),
  getReviewHistory: (transactionId: string) =>
    request<ReviewHistoryResponse>(`/review-history/transaction/${transactionId}`),
  startGenerator: (interval_ms: number, batch_size: number) =>
    request<GeneratorState>("/generator/start", {
      method: "POST",
      body: JSON.stringify({ interval_ms, batch_size }),
    }),
  stopGenerator: () =>
    request<GeneratorState>("/generator/stop", {
      method: "POST",
    }),
  reviewTransaction: (transactionId: string, action: ReviewAction) =>
    request<ReviewActionResponse>(`/reviews/${transactionId}`, {
      method: "POST",
      body: JSON.stringify({ action }),
    }),
};
