
import {
  UtensilsCrossed,
  MessageSquare,
  Plus,
  LogOut,
  LayoutDashboard,
  MapPin,
  Wallet,
  Utensils,
  ShoppingCart,
  Package,
  UserRound,
} from "lucide-react";

import {
  NavLink,
  useNavigate,
} from "react-router-dom";

import { useAuth } from "../context/AuthContext";

interface SidebarProps {
  onNewChat?: () => void;
  busy?: boolean;
}

export default function Sidebar({
  onNewChat,
  busy = false,
}: SidebarProps) {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  const handleNewChat = () => {
    if (onNewChat) {
      onNewChat();
    } else {
      navigate("/chat");
    }
  };

  return (
    <aside className="app-sidebar">
      <div className="sidebar-brand">
        <UtensilsCrossed size={28} />
        <span>Twiggy Genie</span>
      </div>

      <button
        className="new-chat-button"
        onClick={handleNewChat}
        disabled={busy}
      >
        <Plus size={19} />
        New Chat
      </button>

      <div className="sidebar-label">
        WORKSPACE
      </div>

      <nav className="sidebar-nav">
        <NavLink to="/chat">
          <MessageSquare size={20} />
          AI Assistant
        </NavLink>

        <NavLink to="/" end>
          <LayoutDashboard size={20} />
          Dashboard
        </NavLink>

        <NavLink to="/restaurants">
          <Utensils size={20} />
          Restaurants
        </NavLink>

        <NavLink to="/cart">
          <ShoppingCart size={20} />
          My Cart
        </NavLink>

        <NavLink to="/orders">
          <Package size={20} />
          My Orders
        </NavLink>

        <NavLink to="/profile">
          <UserRound size={20} />
          My Profile
        </NavLink>
      </nav>

      <div className="sidebar-bottom">
        <div className="sidebar-profile">
          <strong>{user?.name}</strong>

          <span>
            <MapPin size={15} />
            {user?.city}
          </span>

          <span>
            <Wallet size={15} />
            Budget: ₹{user?.budget}
          </span>

          <span>Diet: {user?.diet}</span>
        </div>

        <button
          className="sidebar-logout"
          onClick={logout}
          disabled={busy}
        >
          <LogOut size={18} />
          Sign out
        </button>
      </div>
    </aside>
  );
}
