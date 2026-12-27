
import { useState, useEffect } from "react";

import {
  Package,
  RefreshCw,
  CheckCircle2,
  Circle,
} from "lucide-react";

import {
  Link,
  useLocation,
} from "react-router-dom";

import AppLayout from "../components/AppLayout";

import { orderService } from "../services/orderService";
import { getApiError } from "../services/api";

import type { Order } from "../types";

import type {
  TrackingResult,
} from "../services/orderService";

const stages = [
  "PLACED",
  "ACCEPTED",
  "PREPARING",
  "OUT_FOR_DELIVERY",
  "DELIVERED",
];

export default function Orders() {
  const location = useLocation();

  const [orders, setOrders] =
    useState<Order[]>([]);

  const [tracking, setTracking] =
    useState<TrackingResult | null>(null);

  const [selectedId, setSelectedId] =
    useState<string | null>(null);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  const [success, setSuccess] = useState(
    location.state?.message || ""
  );

  const loadOrders = async () => {
    setError("");

    try {
      setOrders(await orderService.getOrders());
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    void loadOrders();
  }, []);

  useEffect(() => {
    if (!selectedId) return;

    let active = true;

    const refreshTracking = async () => {
      try {
        const result =
          await orderService.track(selectedId);

        if (!active) return;

        setTracking(result);

        setOrders((previous) =>
          previous.map((order) =>
            order.id === selectedId
              ? {
                  ...order,
                  status: result.status,
                }
              : order
          )
        );
      } catch (error) {
        if (active) {
          setError(getApiError(error));
        }
      }
    };

    void refreshTracking();

    const timer = window.setInterval(
      () => void refreshTracking(),
      5000
    );

    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [selectedId]);

  const cancelOrder = async (
    orderId: string
  ) => {
    if (
      !window.confirm(
        "Are you sure you want to cancel this order?"
      )
    ) {
      return;
    }

    setBusy(true);
    setError("");
    setSuccess("");

    try {
      const result =
        await orderService.cancel(orderId);

      setSuccess(
        result.message || "Order cancelled."
      );

      setSelectedId(null);
      setTracking(null);

      await loadOrders();
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setBusy(false);
    }
  };

  return (
    <AppLayout
      title="My Orders"
      subtitle="Track and manage your simulated food orders"
    >
      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {success && (
        <div className="success-message">
          {success}
        </div>
      )}

      <button
        className="secondary-button"
        disabled={loading || busy}
        onClick={() => void loadOrders()}
      >
        <RefreshCw size={17} />
        Refresh orders
      </button>

      {loading ? (
        <div className="empty-state">
          Loading orders...
        </div>
      ) : !orders.length ? (
        <div className="empty-state">
          <Package size={48} />
          <h2>No orders yet</h2>

          <Link
            to="/restaurants"
            className="launch-chat-button"
          >
            Explore restaurants
          </Link>
        </div>
      ) : (
        <div className="orders-grid">
          {orders.map((order) => (
            <article
              className="content-card"
              key={order.id}
            >
              <div className="order-heading">
                <Package size={25} />

                <span className="status-tag">
                  {order.status.replaceAll("_", " ")}
                </span>
              </div>

              <h3 className="order-id">
                {order.id}
              </h3>

              <p className="muted-text">
                {new Date(
                  order.created_at
                ).toLocaleString()}
              </p>

              {order.items?.map((item, index) => (
                <div
                  className="summary-row"
                  key={index}
                >
                  <span>
                    {item.name ||
                      item.dish_name ||
                      item.dish_id}
                  </span>

                  <strong>
                    ×{item.quantity}
                  </strong>
                </div>
              ))}

              <div className="summary-row">
                <span>Total</span>
                <strong>₹{order.total}</strong>
              </div>

              <p className="muted-text">
                {order.delivery_address}
              </p>

              <div className="order-actions">
                <button
                  className="action-button"
                  onClick={() => {
                    setTracking(null);
                    setSelectedId(order.id);
                  }}
                >
                  Track order
                </button>

                {["PLACED", "ACCEPTED"].includes(
                  order.status
                ) && (
                  <button
                    className="danger-button"
                    disabled={busy}
                    onClick={() =>
                      void cancelOrder(order.id)
                    }
                  >
                    Cancel order
                  </button>
                )}
              </div>
            </article>
          ))}
        </div>
      )}

      {selectedId && (
        <section className="content-card tracking-card">
          <div className="order-heading">
            <h2>Live order tracking</h2>

            <button
              className="secondary-button"
              onClick={() => {
                setSelectedId(null);
                setTracking(null);
              }}
            >
              Close
            </button>
          </div>

          {!tracking ? (
            <p>Loading tracking information...</p>
          ) : (
            <>
              <p className="order-id">
                {tracking.order_id}
              </p>

              {tracking.status === "CANCELLED" ? (
                <div className="error-message">
                  This order has been cancelled.
                </div>
              ) : (
                <div className="tracking-timeline">
                  {stages.map((stage, index) => {
                    const completed =
                      index <= stages.indexOf(
                        tracking.status
                      );

                    return (
                      <div
                        className={
                          "tracking-step " +
                          (completed
                            ? "completed"
                            : "")
                        }
                        key={stage}
                      >
                        {completed ? (
                          <CheckCircle2 size={24} />
                        ) : (
                          <Circle size={24} />
                        )}

                        <span>
                          {stage.replaceAll("_", " ")}
                        </span>
                      </div>
                    );
                  })}
                </div>
              )}

              <p>
                Current status:{" "}
                <strong>
                  {tracking.status.replaceAll(
                    "_",
                    " "
                  )}
                </strong>
              </p>

              <small className="muted-text">
                Simulated delivery status refreshes
                every 5 seconds.
              </small>
            </>
          )}
        </section>
      )}
    </AppLayout>
  );
}
