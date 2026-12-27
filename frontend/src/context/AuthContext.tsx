
import {
  createContext,
  useContext,
  useEffect,
  useState,
} from "react";

import type { ReactNode } from "react";

import type {
  UserProfile,
  LoginData,
  SignupData,
} from "../types";

import { authService } from "../services/authService";

interface AuthContextType {
  user: UserProfile | null;
  loading: boolean;
  login: (data: LoginData) => Promise<void>;
  signup: (data: SignupData) => Promise<void>;
  logout: () => void;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<
  AuthContextType | undefined
>(undefined);

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [user, setUser] =
    useState<UserProfile | null>(null);

  const [loading, setLoading] = useState(true);

  const refreshUser = async () => {
    const profile = await authService.getMe();
    setUser(profile);
  };

  useEffect(() => {
    const initializeAuth = async () => {
      const token = localStorage.getItem(
        "twiggy_access_token"
      );

      try {
        if (token) {
          const profile = await authService.getMe();
          setUser(profile);
        }
      } catch {
        localStorage.removeItem("twiggy_access_token");
        setUser(null);
      } finally {
        setLoading(false);
      }
    };

    void initializeAuth();
  }, []);

  const login = async (data: LoginData) => {
    const result = await authService.login(data);

    localStorage.setItem(
      "twiggy_access_token",
      result.token
    );

    try {
      await refreshUser();
    } catch (error) {
      localStorage.removeItem("twiggy_access_token");
      setUser(null);
      throw error;
    }
  };

  const signup = async (data: SignupData) => {
    const result = await authService.signup(data);

    localStorage.setItem(
      "twiggy_access_token",
      result.token
    );

    try {
      await refreshUser();
    } catch (error) {
      localStorage.removeItem("twiggy_access_token");
      setUser(null);
      throw error;
    }
  };

  const logout = () => {
    localStorage.removeItem("twiggy_access_token");
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        login,
        signup,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error(
      "useAuth must be used inside AuthProvider"
    );
  }

  return context;
}
