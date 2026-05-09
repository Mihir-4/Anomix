import { useEffect, useState } from "react";

import { apiClient } from "../api/client";
import type {
  GeneratorState,
  ModelInfo,
  ReviewAction,
  ReviewHistoryItem,
  Transaction,
  TransactionDetail,
  TransactionSummary,
} from "../api/types";
import { GeneratorControls } from "../components/dashboard/GeneratorControls";
import { HeldQueue } from "../components/dashboard/HeldQueue";
import { ModelInfoPanel } from "../components/dashboard/ModelInfoPanel";
import { ReviewHistoryPanel } from "../components/dashboard/ReviewHistoryPanel";
import { SummaryCards } from "../components/dashboard/SummaryCards";
import { TransactionDetailPanel } from "../components/dashboard/TransactionDetailPanel";
import { TransactionsTable } from "../components/dashboard/TransactionsTable";
import { Shell } from "../components/layout/Shell";

const emptySummary: TransactionSummary = {
  total_transactions: 0,
  fraud_count: 0,
  marked_fraud_count: 0,
  held_count: 0,
  approved_count: 0,
  rejected_count: 0,
};

export function DashboardPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [summary, setSummary] = useState<TransactionSummary>(emptySummary);
  const [generatorState, setGeneratorState] = useState<GeneratorState | null>(null);
  const [selectedTransactionId, setSelectedTransactionId] = useState<string | null>(null);
  const [selectedTransaction, setSelectedTransaction] = useState<TransactionDetail | null>(null);
  const [reviewHistory, setReviewHistory] = useState<ReviewHistoryItem[]>([]);
  const [modelInfo, setModelInfo] = useState<ModelInfo | null>(null);
  const [isReviewSubmitting, setIsReviewSubmitting] = useState(false);
  const [connectionStatus, setConnectionStatus] = useState<"connecting" | "connected" | "reconnecting" | "disconnected">(
    "connecting",
  );

  useEffect(() => {
    const loadInitial = async () => {
      const [txnResponse, stateResponse, modelInfoResponse] = await Promise.all([
        apiClient.getTransactions(),
        apiClient.getGeneratorState(),
        apiClient.getCurrentModelInfo().catch(() => null),
      ]);
      setTransactions(txnResponse.items);
      setSummary(txnResponse.summary);
      setGeneratorState(stateResponse);
      if (modelInfoResponse) {
        setModelInfo(modelInfoResponse);
      }
      setSelectedTransactionId((current) => current ?? txnResponse.items[0]?.id ?? null);
    };

    loadInitial().catch(console.error);
  }, []);

  useEffect(() => {
    const protocol = window.location.protocol === "https:" ? "wss" : "ws";
    const socketUrl = `${protocol}://${window.location.hostname}:8000/api/v1/live/dashboard`;
    let socket: WebSocket | null = null;
    let reconnectTimer: number | null = null;
    let reconnectAttempt = 0;
    let disposed = false;

    const connect = () => {
      if (disposed) {
        return;
      }

      setConnectionStatus(reconnectAttempt === 0 ? "connecting" : "reconnecting");
      socket = new WebSocket(socketUrl);

      socket.onopen = () => {
        reconnectAttempt = 0;
        setConnectionStatus("connected");
      };

      socket.onmessage = (event) => {
        const message = JSON.parse(event.data) as {
          type: string;
          data: {
            transactions?: Transaction[];
            summary?: TransactionSummary;
            is_running?: boolean;
            interval_ms?: number;
            batch_size?: number;
            generated_count?: number;
          };
        };

        if (message.type === "dashboard_snapshot") {
          if (message.data.transactions) {
            setTransactions(message.data.transactions);
            setSelectedTransactionId((current) => current ?? message.data.transactions?.[0]?.id ?? null);
          }
          if (message.data.summary) {
            setSummary(message.data.summary);
          }
        }

        if (message.type === "generator_state") {
          setGeneratorState(message.data as GeneratorState);
        }
      };

      socket.onclose = () => {
        if (disposed) {
          return;
        }
        setConnectionStatus("reconnecting");
        reconnectAttempt += 1;
        const delay = Math.min(1000 * 2 ** (reconnectAttempt - 1), 8000);
        reconnectTimer = window.setTimeout(connect, delay);
      };

      socket.onerror = () => {
        socket?.close();
      };
    };

    connect();

    return () => {
      disposed = true;
      setConnectionStatus("disconnected");
      if (reconnectTimer !== null) {
        window.clearTimeout(reconnectTimer);
      }
      socket?.close();
    };
  }, []);

  useEffect(() => {
    if (!selectedTransactionId) {
      setSelectedTransaction(null);
      return;
    }

    Promise.all([
      apiClient.getTransaction(selectedTransactionId),
      apiClient.getReviewHistory(selectedTransactionId),
    ])
      .then(([detail, history]) => {
        setSelectedTransaction(detail);
        setReviewHistory(history.items);
      })
      .catch(console.error);
  }, [selectedTransactionId]);

  const handleStart = async () => {
    const state = await apiClient.startGenerator(1000, 1);
    setGeneratorState(state);
  };

  const handleStop = async () => {
    const state = await apiClient.stopGenerator();
    setGeneratorState(state);
  };

  const handleSelectTransaction = (transactionId: string) => {
    setSelectedTransactionId(transactionId);
  };

  const handleReview = async (action: ReviewAction) => {
    if (!selectedTransactionId) {
      return;
    }

    setIsReviewSubmitting(true);
    try {
      await apiClient.reviewTransaction(selectedTransactionId, action);
      const [detail, history] = await Promise.all([
        apiClient.getTransaction(selectedTransactionId),
        apiClient.getReviewHistory(selectedTransactionId),
      ]);
      setSelectedTransaction(detail);
      setReviewHistory(history.items);
    } finally {
      setIsReviewSubmitting(false);
    }
  };

  const heldTransactions = transactions.filter((transaction) => transaction.decision_status === "held");

  return (
    <Shell>
      <section className="hero">
        <p className="eyebrow">Behavioral Fraud Detection</p>
        <h2>Streaming anomaly review for high-risk payments and account activity.</h2>
      </section>
      <SummaryCards summary={summary} />
      <GeneratorControls
        connectionStatus={connectionStatus}
        onStart={handleStart}
        onStop={handleStop}
        state={generatorState}
      />
      <div className="review-grid">
        <HeldQueue items={heldTransactions} onSelect={handleSelectTransaction} selectedId={selectedTransactionId} />
        <TransactionDetailPanel
          isSubmitting={isReviewSubmitting}
          onReview={handleReview}
          transaction={selectedTransaction}
        />
      </div>
      <div className="insight-grid">
        <ModelInfoPanel modelInfo={modelInfo} />
        <ReviewHistoryPanel items={reviewHistory} />
      </div>
      <TransactionsTable
        onSelect={handleSelectTransaction}
        selectedId={selectedTransactionId}
        transactions={transactions}
      />
    </Shell>
  );
}
