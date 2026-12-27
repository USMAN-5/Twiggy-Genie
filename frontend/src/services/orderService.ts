
import api from "./api";
import type { Cart, Order } from "../types";

export interface OrderPreview {
  confirmation_id: string;
  confirmation_required: boolean;
  extra_confirmation_required: boolean;
  expires_at: string;
  total: number;
  currency: string;
  delivery_address: string;
  cart: Cart;
  message: string;
}

export interface PlaceOrderResult {
  message: string;
  order_placed: boolean;
  order_id?: string;
  status: string;
  total: number;
  order?: Order;
}

export interface TrackingResult {
  order_id: string;
  status: string;
  estimated_eta: number;
  status_history: {
    status: string;
    timestamp?: string;
  }[];
  order: Order;
}

export const orderService = {
  async preview(): Promise<OrderPreview> {
    const response = await api.post<OrderPreview>(
      "/api/orders/preview"
    );

    return response.data;
  },

  async place(
    confirmationId: string,
    extraConfirmed = false
  ): Promise<PlaceOrderResult> {
    const response = await api.post<PlaceOrderResult>(
      "/api/orders/place",
      {
        confirmation_id: confirmationId,
        confirmed: true,
        extra_confirmed: extraConfirmed,
      }
    );

    return response.data;
  },

  async getOrders(): Promise<Order[]> {
    const response = await api.get("/api/orders");

    return Array.isArray(response.data)
      ? response.data
      : response.data.orders ?? [];
  },

  async track(
    orderId: string
  ): Promise<TrackingResult> {
    const response = await api.get<TrackingResult>(
      `/api/orders/${orderId}/track`
    );

    return response.data;
  },

  async cancel(orderId: string) {
    const response = await api.post(
      `/api/orders/${orderId}/cancel`
    );

    return response.data;
  },
};
