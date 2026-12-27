
import {
  UtensilsCrossed,
  LogOut,
  MapPin,
  Wallet,
  Leaf,
  ShieldCheck,
  Bot,
  UserRound,
  ArrowRight,
} from "lucide-react";

import { Link } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const dietLabels: Record<string, string> = {
  veg: "Vegetarian",
  jain: "Jain",
  eggetarian: "Eggetarian",
  nonveg: "Non-vegetarian",
};

export default function Dashboard() {
  const { user, logout } = useAuth();

  return (
    <div className="dashboard-page">
      {/* Dashboard header */}

      <header className="dashboard-header">
        <div className="dashboard-brand">
          <div className="small-brand-icon">
            <UtensilsCrossed size={23} />
          </div>

          <span>Twiggy Genie</span>
        </div>

        <button
          className="logout-button"
          onClick={logout}
        >
          <LogOut size={18} />
          Sign out
        </button>
      </header>

      {/* Main dashboard content */}

      <main className="dashboard-content">
        {/* Welcome banner */}

        <section className="welcome-banner">
          <div>
            <span className="welcome-label">
              YOUR AI FOOD ASSISTANT
            </span>

            <h1>
              Welcome, {user?.name || "Food Lover"}!
            </h1>

            <p>
              Discover delicious food tailored to your
              preferences, dietary needs and budget.
            </p>
          </div>

          <Bot
            size={76}
            className="welcome-icon"
          />
        </section>

        {/* User food preferences */}

        <h2>Your food preferences</h2>

        <div className="preferences-grid">
          <div className="preference-card">
            <MapPin size={24} />

            <span>Delivery city</span>

            <strong>
              {user?.city || "Not specified"}
            </strong>
          </div>

          <div className="preference-card">
            <Leaf size={24} />

            <span>Dietary preference</span>

            <strong>
              {user?.diet
                ? dietLabels[user.diet] || user.diet
                : "Not specified"}
            </strong>
          </div>

          <div className="preference-card">
            <Wallet size={24} />

            <span>Maximum budget</span>

            <strong>
              ₹{(user?.budget ?? 0).toLocaleString("en-IN")}
            </strong>
          </div>

          <div className="preference-card">
            <ShieldCheck size={24} />

            <span>Food allergens</span>

            <strong>
              {user?.allergens?.join(", ") ||
                "None specified"}
            </strong>
          </div>
        </div>

        {/* AI chatbot section */}

        <section className="integration-notice">
          <Bot size={30} />

          <div>
            <strong>AI Food Assistant</strong>

            <p>
              Discover restaurants, explore menus,
              receive personalized recommendations,
              manage your cart and order food using
              natural language.
            </p>

            <p>
              Genie uses your dietary preferences,
              food allergens and budget when searching
              for suitable food options.
            </p>

            <Link
              to="/chat"
              className="launch-chat-button"
            >
              <span
                style={{
                  display: "inline-flex",
                  alignItems: "center",
                  gap: "8px",
                }}
              >
                Start chatting with Genie
                <ArrowRight size={18} />
              </span>
            </Link>
          </div>
        </section>

        {/* Account details */}

        <section className="profile-card">
          <div className="section-heading">
            <UserRound size={22} />
            <h2>Account details</h2>
          </div>

          <div className="profile-row">
            <span>Full name</span>

            <strong>
              {user?.name || "Not provided"}
            </strong>
          </div>

          <div className="profile-row">
            <span>Email address</span>

            <strong>
              {user?.email || "Not provided"}
            </strong>
          </div>

          <div className="profile-row">
            <span>Delivery address</span>

            <strong>
              {user?.address || "Not provided"}
            </strong>
          </div>

          <div className="profile-row">
            <span>Delivery city</span>

            <strong>
              {user?.city || "Not specified"}
            </strong>
          </div>
        </section>

        {/* Safety information */}

        <section className="integration-notice">
          <ShieldCheck size={25} />

          <div>
            <strong>Safety-first food ordering</strong>

            <p>
              Twiggy Genie checks dietary restrictions,
              listed allergens and budget limits.
              Orders require explicit confirmation
              before placement.
            </p>

            <p>
              This application uses simulated food
              orders. Allergen information is based
              on the available menu dataset.
            </p>
          </div>
        </section>
      </main>
    </div>
  );
}
