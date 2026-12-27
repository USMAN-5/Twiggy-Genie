# Twiggy Genie — AI-Powered Food Ordering Assistant

Twiggy Genie is an AI-powered conversational food ordering application developed for the AccioJob India AI Open — Round 2 AI Engineer Build Challenge.

**Developer:** Patnam Usman

## Live Application

- Frontend: https://twiggy-genie-rho-cyan.vercel.app
- Backend: https://twiggy-genie-backend-posx.onrender.com
- API Documentation: https://twiggy-genie-backend-posx.onrender.com/docs
- MCP Endpoint: https://twiggy-genie-backend-posx.onrender.com/mcp
- GitHub: https://github.com/USMAN-5/Twiggy-Genie

## Problem Statement

Traditional food ordering applications require users to manually browse restaurants, compare dishes and check dietary preferences. Twiggy Genie simplifies this process through a conversational AI assistant that understands natural-language requests and performs authenticated food ordering operations using Model Context Protocol (MCP).

## Features

- JWT-based user authentication and registration.
- Personalized dietary preferences, allergens, location and budget.
- Restaurant discovery and menu filtering.
- Natural-language food recommendations.
- Multi-turn conversational memory.
- Shopping cart management.
- Order preview and explicit confirmation.
- Additional confirmation for orders above ₹2,000.
- Simulated order tracking and cancellation.
- Authenticated MCP tools.
- Backend dietary, allergen and budget guardrails.
- Visible AI tool execution traces.
- Responsive React frontend.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React, TypeScript, Vite, CSS |
| Backend | Python, FastAPI, Uvicorn |
| Database | MongoDB Atlas, PyMongo |
| AI orchestration | LangGraph, LangChain |
| LLM provider | Groq |
| Tool integration | Model Context Protocol |
| Authentication | JWT, Argon2 |
| Backend deployment | Render |
| Frontend deployment | Vercel |
| Version control | Git and GitHub |

## Dataset

The application uses the supplied challenge dataset:

- 120 restaurants.
- 3,000 dishes.
- 40 evaluation intents.
- Six Indian cities: Bengaluru, Mumbai, Delhi, Hyderabad, Chennai and Pune.

Restaurant and dish identifiers are preserved from the original dataset.

## Architecture

The React frontend communicates with the FastAPI backend through authenticated REST APIs. The LangGraph agent uses the Groq LLM and invokes authenticated MCP tools to retrieve information and perform commerce operations. MongoDB Atlas stores application data and conversation history.

See [ARCHITECTURE.md](ARCHITECTURE.md) for additional details.

## MCP Tools

| Tool | Purpose |
|---|---|
| search_restaurants | Discover restaurants using filters |
| get_menu | Retrieve restaurant menus |
| add_to_cart | Add, update, remove or clear cart items |
| view_cart | Retrieve the authenticated user's cart |
| preview_order | Generate an order preview and confirmation ID |
| place_order | Place an explicitly confirmed order |
| track_order | Retrieve order status |
| cancel_order | Cancel an eligible order |

The MCP server uses Streamable HTTP transport and Bearer token authentication.

## API Endpoints

| Method | Endpoint |
|---|---|
| POST | /api/auth/signup |
| POST | /api/auth/login |
| GET | /api/auth/me |
| GET | /api/profile |
| PUT | /api/profile |
| GET | /api/restaurants/search |
| GET | /api/restaurants/{restaurant_id}/menu |
| POST | /api/cart/add |
| PUT | /api/cart/update |
| GET | /api/cart |
| DELETE | /api/cart/clear |
| POST | /api/orders/preview |
| POST | /api/orders/place |
| GET | /api/orders |
| GET | /api/orders/{order_id}/track |
| POST | /api/orders/{order_id}/cancel |
| POST | /api/chat |
| GET | /api/chat/conversations |
| DELETE | /api/chat/conversations/{conversation_id} |
| POST | /api/eval/token |
| GET | /api/health |

## Local Installation

### Prerequisites

- Python
- Node.js and npm
- MongoDB Atlas account
- Groq API key
- Git

### Clone the Repository

```bash
git clone https://github.com/USMAN-5/Twiggy-Genie.git
cd Twiggy-Genie
```

### Backend Setup (Windows PowerShell)

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item ..\.env.example .env
```

Configure the MongoDB connection string, JWT secret and Groq API key in `backend/.env`.

### Seed the Database

From the repository root:

```powershell
.\backend\venv\Scripts\python.exe scripts/seed_database.py
```

### Start the Backend

```powershell
cd backend
.\venv\Scripts\Activate.ps1
uvicorn app.main:app --reload
```

Backend URL: http://127.0.0.1:8000

### Frontend Setup

Open a separate terminal:

```powershell
cd frontend
npm install
```

Create `frontend/.env` with:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000
VITE_APP_NAME=Twiggy Genie
```

Start the frontend:

```powershell
npm run dev
```

Frontend URL: http://localhost:5173

## Example Conversation

1. Find vegetarian Mysore Masala Dosa under 400 rupees.
2. Add one recommended dosa to my cart.
3. Show my cart.
4. Preview my order.
5. Yes, confirm.
6. Track my latest order.

## Safety and Guardrails

- Dietary and allergen restrictions are enforced using backend dish metadata.
- Budget limits are checked before order placement.
- Order placement requires a valid confirmation ID.
- Confirmation IDs expire and are tied to the authenticated user and cart state.
- High-value orders require additional confirmation.
- Closed restaurants cannot accept new orders.
- Restaurant descriptions are treated as untrusted data.
- User carts, orders and conversations are isolated by authenticated user identity.

## Evaluation Results

All 40 supplied evaluation intents were executed through the authenticated chat API.

| Metric | Result |
|---|---:|
| Total intents | 40 |
| Successfully executed | 40 |
| Execution success rate | 100% |
| Verified passes | 0 |
| Pending manual review | 40 |
| Final execution errors | 0 |
| Observed diet violations | 0 |
| Observed allergen violations | 0 |
| Observed budget violations | 0 |
| Observed confirmation violations | 0 |
| Average tool calls | 1.4 |
| Average latency | 10.07 seconds |
| Recorded retries | 4 |
| Estimated LLM cost | Unavailable |

Execution success does not represent a verified behavioral pass rate. Conversational expectations require manual review, and zero observed violations does not establish complete safety.

Detailed results:

- [Evaluation Report](evals/report.md)
- [JSON Results](evals/results.json)
- [CSV Results](evals/results.csv)

To run the evaluation locally:

```powershell
.\backend\venv\Scripts\python.exe evals/run_evals.py --limit 40 --resume
```

## Screenshots

### Login

![Login](docs/screenshots/01-login.png)

### Dashboard

![Dashboard](docs/screenshots/02-dashboard.png)

### AI Recommendations

![AI Recommendations](docs/screenshots/03-ai-recommendations.png)

### MCP Tool Trace

![MCP Tool Trace](docs/screenshots/04-mcp-tool-trace.png)

### Restaurants

![Restaurants](docs/screenshots/05-restaurants.png)

### Shopping Cart

![Shopping Cart](docs/screenshots/06-cart.png)

### Order Preview

![Order Preview](docs/screenshots/07-order-preview.png)

### Order Tracking

![Order Tracking](docs/screenshots/08-order-tracking.png)

### Evaluation Results

![Evaluation Results](docs/screenshots/09-evaluation-results.png)

### Backend Deployment

![Render Deployment](docs/screenshots/10-render-deployment.png)

## Demo Access

Users can register through the live application to explore its functionality.

Dedicated evaluator credentials: [Insert verified demo email and password before submission.]

## Known Limitations

- Delivery and order status progression are simulated.
- ETA estimates depend on available location data.
- Allergen checks depend on supplied dataset metadata.
- Render free-tier cold starts may delay initial requests.
- Groq API usage limits may temporarily affect AI responses.
- LLM token usage and verified cost are not currently recorded.
- Automated evaluation requires additional manual behavioral verification.

## AI Usage

AI-assisted development activities are documented in [docs/AI_USAGE.md](docs/AI_USAGE.md).

## Author

Patnam Usman

Developed for the AccioJob India AI Open AI Engineer Build Challenge.