
import api from "./api";

export interface Restaurant {
  id: string;
  name: string;
  cuisine: string;
  city: string;
  rating: number;
  is_open: boolean;
  description?: string;
  minimum_price?: number;
  estimated_eta?: number;
  matching_dishes_count?: number;
}

export interface Dish {
  id: string;
  name: string;
  price: number;
  rating: number;
  veg_type: string;
  allergens: string[];
  prep_minutes: number;
  estimated_eta?: number;
  jain_friendly?: boolean;
}

export interface RestaurantFilters {
  query?: string;
  cuisine?: string;
  veg_only?: boolean;
  min_rating?: number;
  max_price?: number;
  max_eta?: number;
  limit?: number;
}

export interface SearchResult {
  count: number;
  restaurants: Restaurant[];
}

export interface MenuResult {
  restaurant: Restaurant;
  dishes: Dish[];
  can_order: boolean;
  safe_menu_items: number;
  total_menu_items: number;
}

export const restaurantService = {
  async search(
    filters: RestaurantFilters = {}
  ): Promise<SearchResult> {
    const response = await api.get<SearchResult>(
      "/api/restaurants/search",
      {
        params: {
          limit: 30,
          ...filters,
        },
      }
    );

    return response.data;
  },

  async getMenu(
    restaurantId: string
  ): Promise<MenuResult> {
    const response = await api.get<MenuResult>(
      `/api/restaurants/${restaurantId}/menu`
    );

    return response.data;
  },
};
