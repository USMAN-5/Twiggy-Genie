
import { useState } from "react";
import type { FormEvent } from "react";

import {
  Link,
  useNavigate,
  Navigate,
} from "react-router-dom";

import { UtensilsCrossed } from "lucide-react";

import { useAuth } from "../context/AuthContext";
import { getApiError } from "../services/api";
import type { CityType, DietType } from "../types";

export default function Register() {
  const { signup, user } = useAuth();
  const navigate = useNavigate();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const [city, setCity] =
    useState<CityType>("Bengaluru");

  const [diet, setDiet] =
    useState<DietType>("veg");

  const [allergens, setAllergens] = useState("");
  const [address, setAddress] = useState("");
  const [budget, setBudget] = useState(500);

  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();

    setError("");
    setLoading(true);

    try {
      await signup({
        name: name.trim(),
        email: email.trim(),
        password,
        city,
        diet,

        allergens: allergens
          .split(",")
          .map((item) => item.trim().toLowerCase())
          .filter(Boolean),

        address: address.trim(),
        budget,
      });

      navigate("/", { replace: true });
    } catch (error) {
      setError(getApiError(error));
    } finally {
      setLoading(false);
    }
  };

  if (user) {
    return <Navigate to="/" replace />;
  }

  return (
    <div className="auth-page">
      <div className="auth-card register-card">
        <div className="brand-icon">
          <UtensilsCrossed size={30} />
        </div>

        <h1>Create your account</h1>

        <p className="subtitle">
          Personalize your food ordering experience
        </p>

        {error && (
          <div className="error-message" role="alert">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit}>
          <label htmlFor="name">Full name</label>

          <input
            id="name"
            placeholder="Enter your full name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            minLength={2}
            maxLength={100}
            required
          />

          <label htmlFor="email">Email address</label>

          <input
            id="email"
            type="email"
            placeholder="Enter your email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />

          <label htmlFor="password">Password</label>

          <input
            id="password"
            type="password"
            placeholder="Minimum 8 characters"
            value={password}
            onChange={(e) =>
              setPassword(e.target.value)
            }
            minLength={8}
            maxLength={128}
            autoComplete="new-password"
            required
          />

          <div className="form-grid">
            <div>
              <label htmlFor="city">City</label>

              <select
                id="city"
                value={city}
                onChange={(e) =>
                  setCity(e.target.value as CityType)
                }
              >
                {[
                  "Bengaluru",
                  "Mumbai",
                  "Delhi",
                  "Hyderabad",
                  "Chennai",
                  "Pune",
                ].map((item) => (
                  <option key={item} value={item}>
                    {item}
                  </option>
                ))}
              </select>
            </div>

            <div>
              <label htmlFor="diet">
                Dietary preference
              </label>

              <select
                id="diet"
                value={diet}
                onChange={(e) =>
                  setDiet(e.target.value as DietType)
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

          <label htmlFor="allergens">
            Food allergens
          </label>

          <input
            id="allergens"
            placeholder="peanut, dairy, gluten"
            value={allergens}
            onChange={(e) =>
              setAllergens(e.target.value)
            }
          />

          <small className="field-hint">
            Separate multiple allergens with commas.
          </small>

          <label htmlFor="address">
            Delivery address
          </label>

          <textarea
            id="address"
            placeholder="Enter your delivery address"
            value={address}
            onChange={(e) =>
              setAddress(e.target.value)
            }
            rows={2}
            required
          />

          <label htmlFor="budget">
            Maximum budget (₹)
          </label>

          <input
            id="budget"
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
            {loading
              ? "Creating account..."
              : "Create account"}
          </button>
        </form>

        <p className="auth-footer">
          Already registered?{" "}
          <Link to="/login">Sign in</Link>
        </p>
      </div>
    </div>
  );
}
