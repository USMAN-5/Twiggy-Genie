
export type DietType =
  | "veg"
  | "jain"
  | "eggetarian"
  | "nonveg";

export type CityType =
  | "Bengaluru"
  | "Mumbai"
  | "Delhi"
  | "Hyderabad"
  | "Chennai"
  | "Pune";

export interface UserProfile {
  id?: string;
  name?: string;
  email?: string;
  diet: DietType;
  allergens: string[];
  city: CityType;
  address: string;
  budget: number;
  lat?: number | null;
  lng?: number | null;
}

export interface SignupData extends UserProfile {
  name: string;
  email: string;
  password: string;
}

export interface LoginData {
  email: string;
  password: string;
}

export interface TokenResponse {
  token: string;
  token_type?: string;
}

export interface ToolTrace {
  tool: string;
  arguments: Record<string, unknown>;
  success: boolean;
  latency_ms: number;
}

export interface ChatResponse {
  conversation_id: string;
  response: string;
  tool_trace: ToolTrace[];
  tool_calls: number;
  latency_ms: number;
  confirmation_required: boolean;
  extra_confirmation_required: boolean;
  pending_total?: number | null;
}

export interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  toolTrace?: ToolTrace[];
  latency?: number;
}

export interface CartItem {
  dish_id: string;
  name?: string;
  dish_name?: string;
  quantity: number;
  price?: number;
  subtotal?: number;
}

export interface Cart {
  user_id: string;
  restaurant_id: string | null;
  items: CartItem[];
  item_count: number;
  total: number;
  budget: number | null;
  within_budget: boolean;
  estimated_eta: number;
  extra_confirmation_required: boolean;
  currency: string;
}

export interface Order {
  id: string;
  restaurant_id: string;
  items: CartItem[];
  total: number;
  status: string;
  delivery_address: string;
  estimated_eta: number;
  created_at: string;
}
