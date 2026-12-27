
import api from "./api";
import type { Cart } from "../types";

export const cartService = {
  async getCart(): Promise<Cart> {
    const response = await api.get("/api/cart");

    return response.data.cart ?? response.data;
  },

  async addItem(
    dishId: string,
    quantity = 1
  ): Promise<Cart> {
    const response = await api.post(
      "/api/cart/add",
      {
        dish_id: dishId,
        quantity,
      }
    );

    return response.data.cart ?? response.data;
  },

  async updateItem(
    dishId: string,
    quantity: number
  ): Promise<Cart> {
    const response = await api.put(
      "/api/cart/update",
      {
        dish_id: dishId,
        quantity,
      }
    );

    return response.data.cart ?? response.data;
  },

  async removeItem(dishId: string): Promise<Cart> {
    return this.updateItem(dishId, 0);
  },

  async clearCart(): Promise<Cart> {
    const response = await api.delete(
      "/api/cart/clear"
    );

    return response.data.cart ?? response.data;
  },
};
