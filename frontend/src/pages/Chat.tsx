
import {
  useState,
  useEffect,
  useRef,
} from "react";

import type { FormEvent } from "react";

import {
  Bot,
  Send,
  UserRound,
  Sparkles,
  ShieldCheck,
  LoaderCircle,
} from "lucide-react";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import Sidebar from "../components/Sidebar";
import ToolTrace from "../components/ToolTrace";

import { useAuth } from "../context/AuthContext";
import { chatService } from "../services/chatService";
import { getApiError } from "../services/api";

import type {
  ChatMessage,
  ChatResponse,
} from "../types";

const suggestions = [
  "Find vegetarian food under ₹400",
  "Suggest something spicy for dinner",
  "Find food that arrives within 30 minutes",
  "Show my shopping cart",
];

export default function Chat() {
  const { user } = useAuth();

  const [messages, setMessages] =
    useState<ChatMessage[]>([]);

  const [input, setInput] = useState("");

  const [conversationId, setConversationId] =
    useState<string>();

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  const [confirmation, setConfirmation] =
    useState<ChatResponse | null>(null);

  const bottomRef = useRef<HTMLDivElement>(null);
  const busyRef = useRef(false);

  // Automatically scroll to the latest message

  useEffect(() => {
    bottomRef.current?.scrollIntoView({
      behavior: "smooth",
    });
  }, [messages, loading, confirmation]);

  // Start a new conversation

  const newChat = () => {
    if (busyRef.current) return;

    setMessages([]);
    setConversationId(undefined);
    setConfirmation(null);
    setError("");
    setInput("");
  };

  // Send a message to the backend AI agent

  const sendMessage = async (text: string) => {
    const message = text.trim();

    if (!message || busyRef.current) return;

    busyRef.current = true;

    setError("");
    setLoading(true);
    setInput("");
    setConfirmation(null);

    const userMessage: ChatMessage = {
      id: crypto.randomUUID(),
      role: "user",
      content: message,
    };

    setMessages((previous) => [
      ...previous,
      userMessage,
    ]);

    try {
      const result = await chatService.sendMessage(
        message,
        conversationId
      );

      setConversationId(result.conversation_id);

      const assistantMessage: ChatMessage = {
        id: crypto.randomUUID(),
        role: "assistant",
        content: result.response,
        toolTrace: result.tool_trace || [],
        latency: result.latency_ms,
      };

      setMessages((previous) => [
        ...previous,
        assistantMessage,
      ]);

      if (result.confirmation_required) {
        setConfirmation(result);
      }
    } catch (error) {
      setError(
        getApiError(error) +
          " Check your cart or orders before retrying an ordering request."
      );
    } finally {
      busyRef.current = false;
      setLoading(false);
    }
  };

  // Handle chat form submission

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault();
    void sendMessage(input);
  };

  return (
    <div className="app-layout">
      {/* Sidebar navigation */}

      <Sidebar
        onNewChat={newChat}
        busy={loading}
      />

      <main className="chat-main">
        {/* Chat header */}

        <header className="chat-header">
          <div>
            <h2>AI Food Assistant</h2>

            <p>
              Personalized recommendations and
              intelligent ordering
            </p>
          </div>

          <div className="assistant-status">
            <ShieldCheck size={18} />
            Profile-aware ordering
          </div>
        </header>

        {/* Chat messages */}

        <div className="chat-messages">
          {/* Welcome screen */}

          {messages.length === 0 && (
            <section className="chat-welcome">
              <div className="chat-welcome-icon">
                <Bot size={42} />
              </div>

              <h1>
                Hello,{" "}
                {user?.name?.split(" ")[0] ||
                  "Food Lover"}
                !
              </h1>

              <p>
                What would you like to eat today?
                I'll help you discover food based
                on your preferences and budget.
              </p>

              <div className="suggestion-grid">
                {suggestions.map((suggestion) => (
                  <button
                    key={suggestion}
                    disabled={loading}
                    onClick={() =>
                      void sendMessage(suggestion)
                    }
                  >
                    <Sparkles size={18} />

                    {suggestion}
                  </button>
                ))}
              </div>
            </section>
          )}

          {/* Conversation messages */}

          {messages.map((message) => (
            <div
              key={message.id}
              className={
                "message-row " + message.role
              }
            >
              <div className="message-avatar">
                {message.role === "assistant" ? (
                  <Bot size={22} />
                ) : (
                  <UserRound size={22} />
                )}
              </div>

              <div className="message-content">
                <span className="message-author">
                  {message.role === "assistant"
                    ? "Twiggy Genie"
                    : "You"}
                </span>

                <div className="message-bubble">
                  {message.role === "assistant" ? (
                    <ReactMarkdown
                      remarkPlugins={[remarkGfm]}
                    >
                      {message.content}
                    </ReactMarkdown>
                  ) : (
                    <p>{message.content}</p>
                  )}
                </div>

                {/* MCP tool execution trace */}

                {message.toolTrace && (
                  <ToolTrace
                    traces={message.toolTrace}
                    latency={message.latency}
                  />
                )}
              </div>
            </div>
          ))}

          {/* Loading indicator */}

          {loading && (
            <div className="chat-loading">
              <LoaderCircle
                size={22}
                className="rotating"
              />

              Genie is processing your request...
            </div>
          )}

          {/* API error message */}

          {error && (
            <div
              className="error-message"
              role="alert"
            >
              {error}
            </div>
          )}

          {/* Order confirmation panel */}

          {confirmation && !loading && (
            <section className="confirmation-panel">
              <h3>
                {confirmation.extra_confirmation_required
                  ? "Additional confirmation required"
                  : "Confirm your order"}
              </h3>

              {confirmation.pending_total != null && (
                <p>
                  Order total:{" "}
                  <strong>
                    ₹
                    {confirmation.pending_total.toLocaleString(
                      "en-IN"
                    )}
                  </strong>
                </p>
              )}

              <p>
                Review the order details above before
                confirming. Orders are simulated.
              </p>

              {confirmation.extra_confirmation_required && (
                <p>
                  This order requires an additional
                  confirmation because of its value.
                </p>
              )}

              <div className="confirmation-actions">
                <button
                  className="confirm-button"
                  disabled={loading}
                  onClick={() =>
                    void sendMessage(
                      confirmation.extra_confirmation_required
                        ? "Yes, confirm again"
                        : "Yes, confirm"
                    )
                  }
                >
                  {confirmation.extra_confirmation_required
                    ? "Confirm again"
                    : "Confirm order"}
                </button>

                <button
                  className="cancel-button"
                  disabled={loading}
                  onClick={() =>
                    void sendMessage(
                      "No, do not place the order"
                    )
                  }
                >
                  Decline
                </button>
              </div>
            </section>
          )}

          <div ref={bottomRef} />
        </div>

        {/* Chat input section */}

        <footer className="chat-footer">
          <form
            className="chat-input-form"
            onSubmit={handleSubmit}
          >
            <input
              value={input}
              onChange={(event) =>
                setInput(event.target.value)
              }
              placeholder="Ask Genie about food..."
              disabled={loading}
              aria-label="Chat message"
              autoComplete="off"
            />

            <button
              type="submit"
              disabled={loading || !input.trim()}
              aria-label="Send message"
            >
              {loading ? (
                <LoaderCircle
                  size={21}
                  className="rotating"
                />
              ) : (
                <Send size={21} />
              )}
            </button>
          </form>

          <small>
            AI-powered recommendations · MCP tools ·
            Dietary and budget checks
          </small>
        </footer>
      </main>
    </div>
  );
}
