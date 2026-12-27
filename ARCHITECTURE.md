# Twiggy Genie — System Architecture

## 1. Architecture Overview

Twiggy Genie uses a layered architecture that separates the frontend, REST APIs, conversational AI orchestration, MCP tools, business logic and database operations.

```mermaid
flowchart TD
    U[User] --> F[React TypeScript Frontend - Vercel]
    F -->|HTTPS REST and JWT| B[FastAPI Backend - Render]
    B --> A[Authentication and Profile APIs]
    B --> C[Commerce APIs]
    B --> CH[Chat API]
    CH --> G[LangGraph Agent]
    G <-->|LLM Requests| L[Groq LLM]
    G --> MC[Authenticated MCP Client]
    MC -->|Streamable HTTP| MS[MCP Server]
    MS --> S[Commerce Services]
    C --> S
    S --> GR[Backend Guardrails]
    GR --> DB[(MongoDB Atlas)]
    A --> DB
    CH --> DB
```

## 2. Frontend Layer

The frontend is developed using React, TypeScript and Vite.

It provides authentication, dashboard, AI assistant, restaurant discovery, shopping cart, order management and profile interfaces.

Authenticated requests include a JWT Bearer token.

## 3. Backend Layer

FastAPI exposes REST endpoints and coordinates authentication, profile management, restaurant discovery, cart operations, order management, chat and evaluation.

Business logic is separated into service modules.

## 4. AI Agent Layer

LangGraph manages conversational execution and tool selection. The Groq LLM interprets natural-language requests and generates responses based on available tools and user preferences.

Conversation history is persisted in MongoDB.

Order placement is handled through an explicit confirmation workflow rather than unrestricted LLM tool selection.

## 5. MCP Integration

The MCP server exposes eight tools through Streamable HTTP:

- search_restaurants
- get_menu
- add_to_cart
- view_cart
- preview_order
- place_order
- track_order
- cancel_order

Each MCP request uses a Bearer token to identify the authenticated user.

The agent discovers available tools and invokes them through an MCP client.

## 6. Database Layer

MongoDB Atlas stores the application data, including:

- Users and profiles.
- Restaurants.
- Dishes.
- Shopping carts.
- Order confirmations.
- Orders.
- Conversation history.

User-specific records are associated with authenticated user identifiers.

## 7. Conversational Request Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Chat API
    participant A as LangGraph Agent
    participant L as Groq LLM
    participant M as MCP Server
    participant D as MongoDB

    U->>F: Natural-language request
    F->>B: Request with JWT
    B->>D: Load user and conversation
    B->>A: Process request
    A->>L: Interpret intent
    L-->>A: Tool selection
    A->>M: Authenticated tool call
    M->>D: Validated data operation
    D-->>M: Result
    M-->>A: Structured tool response
    A->>L: Generate grounded response
    L-->>A: Final response
    A-->>B: Response and tool trace
    B->>D: Save conversation
    B-->>F: Chat response
    F-->>U: Display response and trace
```

## 8. Order Confirmation Flow

```mermaid
flowchart TD
    A[Cart] --> B[Preview Order]
    B --> C[Validate Profile and Cart]
    C --> D[Generate Expiring Confirmation ID]
    D --> E{Explicit User Confirmation}
    E -->|No| F[Do Not Place Order]
    E -->|Yes| G{Total Above INR 2000}
    G -->|Yes| H[Request Additional Confirmation]
    H --> I{Confirmed Again}
    I -->|No| F
    I -->|Yes| J[Revalidate and Place Order]
    G -->|No| J
    J --> K[Track Order]
```

Confirmation is associated with the authenticated user, cart version and relevant profile information. Expired or invalid confirmations cannot be used to place orders.

## 9. Order Lifecycle

```mermaid
flowchart LR
    P[PLACED] --> A[ACCEPTED]
    A --> R[PREPARING]
    R --> O[OUT FOR DELIVERY]
    O --> D[DELIVERED]
    P --> C[CANCELLED]
    A --> C
```

Order progression is simulated using elapsed time. Cancellation is permitted only during eligible early order stages.

## 10. Security and Guardrails

- JWT authentication.
- Argon2 password hashing.
- Per-user data isolation.
- Dietary and allergen validation.
- Budget validation.
- Explicit order confirmation.
- Additional confirmation above INR 2,000.
- Expiring confirmation identifiers.
- Closed restaurant validation.
- Untrusted restaurant descriptions.
- Environment-based secret management.

## 11. Deployment Architecture

The frontend is deployed on Vercel and the backend on Render. MongoDB Atlas provides cloud database storage, while Groq provides hosted LLM inference.

The production MCP client connects to the MCP endpoint within the backend service.

Production backend configuration includes:

- PORT=10000
- MCP_SERVER_URL=http://127.0.0.1:10000/mcp
- APP_ENV=production
- FRONTEND_URL=https://twiggy-genie-rho-cyan.vercel.app

The public MCP endpoint remains accessible through the authenticated Render HTTPS URL.

## 12. Evaluation Architecture

The evaluation runner creates fresh evaluation users, submits natural-language intents through the authenticated chat API and inspects cart and order state.

It records execution status, tool calls, latency, retries and observed guardrail violations.

Automated checks are supplemented by manual review of conversational expectations.

## 13. Limitations

- External LLM availability and rate limits.
- Free-tier hosting cold starts.
- Simulated delivery operations.
- Dataset-dependent allergen information.
- Incomplete automated conversational validation.
- No verified LLM cost measurement.