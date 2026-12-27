
import { useState } from "react";
import type { FormEvent } from "react";

import {
  Save,
  UserRound,
  ShieldCheck,
} from "lucide-react";

import AppLayout from "../components/AppLayout";

import { useAuth } from "../context/AuthContext";
import { authService } from "../services/authService";
import { getApiError } from "../services/api";

import type {
  CityType,
  DietType,
} from "../types";

const cities: CityType[] = [
  "Bengaluru",
  "Mumbai",
  "Delhi",
  "Hyderabad",
  "Chennai",
  "Pune",
];

export default function Profile() {
  const { user, refreshUser } = useAuth();

  const [city, setCity] = useState<CityType>(
    user?.city || "Bengaluru"
  );

  const [diet, setDiet] = useState<DietType>(
    user?.diet || "veg"
  );

  const [allergens, setAllergens] = useState(
    user?.allergens?.join(", ") || ""
  );

  const [address, setAddress] = useState(
    user?.address || ""
  );

  const [budget, setBudget] = useState(
    user?.budget || 500
  );

  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const saveProfile = async (
    event: FormEvent
  ) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setSuccess("");

    try {
      const locationChanged =
        city !== user?.city ||
        address.trim() !== user?.address;

      await authService.updateProfile({
        city,
        diet,
        address: address.trim(),
        budget,

        allergens: allergens
          .split(",")
          .map((item) =>
            item.trim().toLowerCase()
          )
          .filter(Boolean),

        lat: locationChanged
          ? null
          : user?.lat ?? null,

        lng: locationChanged
          ? null
          : user?.lng ?? null,
      });

      await refreshUser();

      setSuccess(
        "Your preferences have been updated successfully."
      );
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setLoading(false);
    }
  };

  return (
    <AppLayout
      title="My Profile"
      subtitle="Manage your food preferences and delivery details"
    >
      <section className="content-card profile-form-card">
        <div className="section-heading">
          <UserRound size={28} />
          <h2>Account information</h2>
        </div>

        <div className="profile-row">
          <span>Full name</span>
          <strong>{user?.name}</strong>
        </div>

        <div className="profile-row">
          <span>Email address</span>
          <strong>{user?.email}</strong>
        </div>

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

        <form onSubmit={saveProfile}>
          <h2>Food preferences</h2>

          <div className="form-grid">
            <div>
              <label htmlFor="profile-city">
                Delivery city
              </label>

              <select
                id="profile-city"
                value={city}
                onChange={(e) =>
                  setCity(
                    e.target.value as CityType
                  )
                }
              >
                {cities.map((item) => (
                  <option
                    value={item}
                    key={item}
                  >
                    {item}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="profile-diet">
                Dietary preference
              </label>

              <select
                id="profile-diet"
                value={diet}
                onChange={(e) =>
                  setDiet(
                    e.target.value as DietType
                  )
                }
              >
                <option value="veg">
                  Vegetarian
                </option>

                <option value="jain">
                  Jain
                </option>

                <option value="eggetarian">
                  Eggetarian
                </option>

                <option value="nonveg">
                  Non-vegetarian
                </option>
              </select>
            </div>
          </div>

          <label htmlFor="profile-allergens">
            Food allergens
          </label>

          <input
            id="profile-allergens"
            value={allergens}
            placeholder="peanut, dairy, gluten"
            onChange={(e) =>
              setAllergens(e.target.value)
            }
          />

          <small className="field-hint">
            Separate allergens with commas.
          </small>

          <label htmlFor="profile-address">
            Delivery address
          </label>

          <textarea
            id="profile-address"
            rows={3}
            value={address}
            onChange={(e) =>
              setAddress(e.target.value)
            }
            required
          />

          <label htmlFor="profile-budget">
            Maximum order budget (₹)
          </label>

          <input
            id="profile-budget"
            type="number"
            min={1}
            step={1}
            value={budget}
            onChange={(e) =>
              setBudget(Number(e.target.value))
            }
            required
          />

          <button
            type="submit"
            className="primary-button"
            disabled={loading}
          >
            <Save size={18} />

            {loading
              ? "Saving preferences..."
              : "Save preferences"}
          </button>
        </form>

        <div className="integration-notice">
          <ShieldCheck size={24} />

          <div>
            <strong>Profile-aware recommendations</strong>

            <p>
              Your updated preferences will be used
              for subsequent food searches and
              order validation. Existing carts may
              need to be reviewed again.
            </p>
          </div>
        </div>
      </section>
    </AppLayout>
  );
}
