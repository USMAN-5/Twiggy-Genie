
import { useState, useEffect } from "react";
import type { FormEvent } from "react";

import {
  Search,
  Star,
  Store,
  Clock,
  ShoppingCart,
  ArrowLeft,
  Leaf,
  Utensils,
} from "lucide-react";

import { Link } from "react-router-dom";

import AppLayout from "../components/AppLayout";

import {
  restaurantService,
} from "../services/restaurantService";

import type {
  Restaurant,
  MenuResult,
  Dish,
} from "../services/restaurantService";

import { cartService } from "../services/cartService";
import { getApiError } from "../services/api";
import { useAuth } from "../context/AuthContext";

export default function Restaurants() {
  const { user } = useAuth();

  const [restaurants, setRestaurants] =
    useState<Restaurant[]>([]);

  const [menu, setMenu] =
    useState<MenuResult | null>(null);

  const [query, setQuery] = useState("");
  const [cuisine, setCuisine] = useState("");
  const [maxPrice, setMaxPrice] = useState("");
  const [vegOnly, setVegOnly] = useState(false);

  const [loading, setLoading] = useState(true);
  const [adding, setAdding] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  useEffect(() => {
    restaurantService
      .search()
      .then((result) =>
        setRestaurants(result.restaurants)
      )
      .catch((error) =>
        setError(getApiError(error))
      )
      .finally(() => setLoading(false));
  }, []);

  const searchRestaurants = async (
    event: FormEvent
  ) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setSuccess("");
    setMenu(null);

    try {
      const result = await restaurantService.search({
        query: query.trim() || undefined,
        cuisine: cuisine.trim() || undefined,
        max_price: maxPrice
          ? Number(maxPrice)
          : undefined,
        veg_only: vegOnly,
      });

      setRestaurants(result.restaurants);
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setLoading(false);
    }
  };

  const openMenu = async (
    restaurantId: string
  ) => {
    setLoading(true);
    setError("");
    setSuccess("");

    try {
      const result =
        await restaurantService.getMenu(restaurantId);

      setMenu(result);
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setLoading(false);
    }
  };

  const addDish = async (dish: Dish) => {
    setAdding(true);
    setError("");
    setSuccess("");

    try {
      await cartService.addItem(dish.id, 1);

      setSuccess(
        `${dish.name} added to your cart.`
      );
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setAdding(false);
    }
  };

  return (
    <AppLayout
      title="Explore Restaurants"
      subtitle={`Discover food in ${user?.city || "your city"}`}
    >
      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      {success && (
        <div className="success-message">
          {success}{" "}
          <Link to="/cart">View cart</Link>
        </div>
      )}

      {!menu && (
        <form
          className="filter-panel"
          onSubmit={searchRestaurants}
        >
          <input
            placeholder="Search food or restaurants"
            value={query}
            onChange={(e) =>
              setQuery(e.target.value)
            }
          />

          <input
            placeholder="Cuisine"
            value={cuisine}
            onChange={(e) =>
              setCuisine(e.target.value)
            }
          />

          <input
            type="number"
            min={1}
            placeholder="Maximum price ₹"
            value={maxPrice}
            onChange={(e) =>
              setMaxPrice(e.target.value)
            }
          />

          <label className="checkbox-label">
            <input
              type="checkbox"
              checked={vegOnly}
              onChange={(e) =>
                setVegOnly(e.target.checked)
              }
            />
            Vegetarian only
          </label>

          <button
            className="action-button"
            disabled={loading}
          >
            <Search size={18} />
            Search
          </button>
        </form>
      )}

      {loading ? (
        <div className="empty-state">
          <div className="spinner" />
          <p>Loading restaurants and menus...</p>
        </div>
      ) : menu ? (
        <>
          <button
            className="secondary-button"
            onClick={() => {
              setMenu(null);
              setError("");
              setSuccess("");
            }}
            disabled={adding}
          >
            <ArrowLeft size={18} />
            Back to restaurants
          </button>

          <section className="content-card">
            <h2>{menu.restaurant.name}</h2>

            <p>{menu.restaurant.cuisine}</p>

            <p>
              {menu.dishes.length} matching menu items
            </p>

            {!menu.can_order && (
              <div className="error-message">
                This restaurant is currently
                unavailable for ordering.
              </div>
            )}
          </section>

          <div className="restaurant-grid">
            {menu.dishes.map((dish) => (
              <article
                className="restaurant-card"
                key={dish.id}
              >
                <div className="food-card-icon">
                  <Utensils size={30} />
                </div>

                <h3>{dish.name}</h3>

                <span className="food-tag">
                  <Leaf size={14} />
                  {dish.veg_type}
                </span>

                <div className="card-meta">
                  <span>
                    <Star size={15} />
                    {dish.rating}
                  </span>

                  <span>
                    <Clock size={15} />
                    {dish.estimated_eta ??
                      dish.prep_minutes} min
                  </span>
                </div>

                <p className="muted-text">
                  Listed allergens:{" "}
                  {dish.allergens?.join(", ") ||
                    "None listed"}
                </p>

                <div className="card-price">
                  ₹{dish.price}
                </div>

                <button
                  className="action-button"
                  disabled={
                    adding || !menu.can_order
                  }
                  onClick={() => void addDish(dish)}
                >
                  <ShoppingCart size={17} />
                  Add to cart
                </button>
              </article>
            ))}
          </div>

          {!menu.dishes.length && (
            <div className="empty-state">
              No dishes match your profile.
            </div>
          )}
        </>
      ) : (
        <>
          <h3>
            {restaurants.length} restaurants found
          </h3>

          <div className="restaurant-grid">
            {restaurants.map((restaurant) => (
              <article
                className="restaurant-card"
                key={restaurant.id}
              >
                <div className="food-card-icon">
                  <Store size={32} />
                </div>

                <h3>{restaurant.name}</h3>

                <p className="muted-text">
                  {restaurant.cuisine}
                </p>

                <div className="card-meta">
                  <span>
                    <Star size={15} />
                    {restaurant.rating}
                  </span>

                  {restaurant.estimated_eta != null && (
                    <span>
                      <Clock size={15} />
                      {restaurant.estimated_eta} min
                    </span>
                  )}
                </div>

                <p>
                  {restaurant.is_open
                    ? "Open"
                    : "Closed"}
                </p>

                {restaurant.minimum_price != null && (
                  <div className="card-price">
                    From ₹{restaurant.minimum_price}
                  </div>
                )}

                <button
                  className="action-button"
                  onClick={() =>
                    void openMenu(restaurant.id)
                  }
                >
                  View menu
                </button>
              </article>
            ))}
          </div>

          {!restaurants.length && (
            <div className="empty-state">
              No matching restaurants found.
            </div>
          )}
        </>
      )}
    </AppLayout>
  );
}
