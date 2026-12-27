
import { useState, useEffect } from "react";

import {
  ShoppingCart,
  Plus,
  Minus,
  Trash2,
  ShieldCheck,
} from "lucide-react";

import {
  Link,
  useNavigate,
} from "react-router-dom";

import AppLayout from "../components/AppLayout";

import { cartService } from "../services/cartService";
import { orderService } from "../services/orderService";
import { getApiError } from "../services/api";

import type { Cart as CartData } from "../types";

import type {
  OrderPreview,
} from "../services/orderService";

export default function Cart() {
  const navigate = useNavigate();

  const [cart, setCart] =
    useState<CartData | null>(null);

  const [preview, setPreview] =
    useState<OrderPreview | null>(null);

  const [extraConfirmation, setExtraConfirmation] =
    useState(false);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    cartService
      .getCart()
      .then(setCart)
      .catch((error) =>
        setError(getApiError(error))
      )
      .finally(() => setLoading(false));
  }, []);

  const resetPreview = () => {
    setPreview(null);
    setExtraConfirmation(false);
  };

  const updateQuantity = async (
    dishId: string,
    quantity: number
  ) => {
    setBusy(true);
    setError("");
    setSuccess("");
    resetPreview();

    try {
      await cartService.updateItem(
        dishId,
        quantity
      );

      setCart(await cartService.getCart());
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setBusy(false);
    }
  };

  const clearCart = async () => {
    if (!window.confirm("Clear your shopping cart?")) {
      return;
    }

    setBusy(true);
    setError("");
    setSuccess("");
    resetPreview();

    try {
      await cartService.clearCart();

      setCart(await cartService.getCart());
      setSuccess("Cart cleared.");
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setBusy(false);
    }
  };

  const previewOrder = async () => {
    setBusy(true);
    setError("");
    setSuccess("");
    resetPreview();

    try {
      const result = await orderService.preview();

      setPreview(result);
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setBusy(false);
    }
  };

  const confirmOrder = async () => {
    if (!preview || busy) return;

    setBusy(true);
    setError("");

    try {
      const result = await orderService.place(
        preview.confirmation_id,
        extraConfirmation
      );

      if (
        result.status ===
        "EXTRA_CONFIRMATION_REQUIRED"
      ) {
        setExtraConfirmation(true);
        setSuccess(result.message);
        return;
      }

      if (result.order_placed) {
        resetPreview();

        navigate("/orders", {
          state: {
            message:
              `Order ${result.order_id} placed successfully.`,
          },
        });
      } else {
        setError(result.message);
      }
    } catch (error) {
      resetPreview();

      setError(
        getApiError(error) +
          " Check your orders before retrying."
      );
    } finally {
      setBusy(false);
    }
  };

  return (
    <AppLayout
      title="My Shopping Cart"
      subtitle="Review your items before ordering"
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

      {loading ? (
        <div className="empty-state">
          Loading cart...
        </div>
      ) : !cart ? (
        <div className="empty-state">
          Unable to load your cart.
        </div>
      ) : !cart.items?.length ? (
        <div className="empty-state">
          <ShoppingCart size={48} />

          <h2>Your cart is empty</h2>

          <p>
            Explore restaurants or ask Genie
            for recommendations.
          </p>

          <Link
            to="/restaurants"
            className="launch-chat-button"
          >
            Explore restaurants
          </Link>
        </div>
      ) : (
        <div className="checkout-grid">
          <section className="content-card">
            <h2>Cart items</h2>

            {cart.items.map((item) => (
              <div
                className="cart-item"
                key={item.dish_id}
              >
                <div className="cart-item-info">
                  <h3>
                    {item.name ||
                      item.dish_name ||
                      item.dish_id}
                  </h3>

                  <p>
                    ₹{item.price ?? 0} per item
                  </p>

                  <strong>
                    ₹
                    {item.subtotal ??
                      (item.price ?? 0) *
                        item.quantity}
                  </strong>
                </div>

                <div className="quantity-control">
                  <button
                    disabled={busy}
                    aria-label="Decrease quantity"
                    onClick={() =>
                      void updateQuantity(
                        item.dish_id,
                        item.quantity - 1
                      )
                    }
                  >
                    <Minus size={16} />
                  </button>

                  <strong>{item.quantity}</strong>

                  <button
                    disabled={busy}
                    aria-label="Increase quantity"
                    onClick={() =>
                      void updateQuantity(
                        item.dish_id,
                        item.quantity + 1
                      )
                    }
                  >
                    <Plus size={16} />
                  </button>

                  <button
                    className="danger-icon"
                    disabled={busy}
                    aria-label="Remove item"
                    onClick={() =>
                      void updateQuantity(
                        item.dish_id,
                        0
                      )
                    }
                  >
                    <Trash2 size={16} />
                  </button>
                </div>
              </div>
            ))}

            <button
              className="danger-button"
              disabled={busy}
              onClick={() => void clearCart()}
            >
              Clear cart
            </button>
          </section>

          <section className="content-card">
            <h2>Order summary</h2>

            <div className="summary-row">
              <span>Items</span>
              <strong>{cart.item_count}</strong>
            </div>

            <div className="summary-row">
              <span>Profile budget</span>
              <strong>
                ₹{cart.budget ?? "Not set"}
              </strong>
            </div>

            <div className="summary-row">
              <span>Estimated delivery</span>
              <strong>
                {cart.estimated_eta} min
              </strong>
            </div>

            <div className="summary-row">
              <span>Total</span>
              <strong className="card-price">
                ₹{cart.total}
              </strong>
            </div>

            <p className="muted-text">
              <ShieldCheck size={17} />
              Backend dietary, allergen and
              budget checks apply.
            </p>

            {!cart.within_budget && (
              <div className="error-message">
                Your cart exceeds your budget.
              </div>
            )}

            <button
              className="action-button"
              disabled={
                busy || !cart.within_budget
              }
              onClick={() => void previewOrder()}
            >
              Preview order
            </button>
          </section>
        </div>
      )}

      {preview && (
        <section className="confirmation-panel">
          <h3>
            {extraConfirmation
              ? "Additional confirmation required"
              : "Review and confirm your order"}
          </h3>

          {preview.cart?.items?.map((item) => (
            <div
              className="summary-row"
              key={item.dish_id}
            >
              <span>
                {item.name ||
                  item.dish_name ||
                  item.dish_id}
                {" × "}
                {item.quantity}
              </span>

              <strong>
                ₹
                {item.subtotal ??
                  (item.price ?? 0) *
                    item.quantity}
              </strong>
            </div>
          ))}

          <p>
            Total: <strong>₹{preview.total}</strong>
          </p>

          <p>
            Delivery address:{" "}
            {preview.delivery_address}
          </p>

          <p>
            Confirmation expires:{" "}
            {new Date(
              preview.expires_at
            ).toLocaleTimeString()}
          </p>

          {preview.extra_confirmation_required && (
            <p>
              Orders above ₹2,000 require two
              explicit confirmations.
            </p>
          )}

          <p>All orders are simulated.</p>

          <div className="confirmation-actions">
            <button
              className="confirm-button"
              disabled={busy}
              onClick={() => void confirmOrder()}
            >
              {extraConfirmation
                ? "Confirm again"
                : "Confirm order"}
            </button>

            <button
              className="cancel-button"
              disabled={busy}
              onClick={resetPreview}
            >
              Decline
            </button>
          </div>
        </section>
      )}
    </AppLayout>
  );
}
