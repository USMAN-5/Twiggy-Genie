import api from "./api";
import type { ChatResponse } from "../types";

export const chatService = {
  async sendMessage(
    message: string,
    conversationId?: string
  ): Promise<ChatResponse> {
    const response = await api.post<ChatResponse>(
      "/api/chat",
      {
        message,
        conversation_id: conversationId || null,
      }
    );

    return response.data;
  },
};