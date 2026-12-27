
import api from "./api";

import type {
  LoginData,
  SignupData,
  TokenResponse,
  UserProfile,
} from "../types";

export const authService = {
  async login(data: LoginData): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>(
      "/api/auth/login",
      data
    );

    return response.data;
  },

  async signup(data: SignupData): Promise<TokenResponse> {
    const response = await api.post<TokenResponse>(
      "/api/auth/signup",
      data
    );

    return response.data;
  },

  async getMe(): Promise<UserProfile> {
    const response = await api.get<UserProfile>(
      "/api/auth/me"
    );

    return response.data;
  },

  async getProfile(): Promise<UserProfile> {
    const response = await api.get<UserProfile>(
      "/api/profile"
    );

    return response.data;
  },

  async updateProfile(
    profile: UserProfile
  ): Promise<UserProfile> {
    const response = await api.put(
      "/api/profile",
      {
        diet: profile.diet,
        allergens: profile.allergens,
        city: profile.city,
        address: profile.address,
        budget: profile.budget,
        lat: profile.lat,
        lng: profile.lng,
      }
    );

    return response.data.profile;
  },
};
