import httpx

from config import BASE_URL


class EvaluationClient:

    def __init__(self):

        self.client = httpx.Client(
            base_url=BASE_URL,
            timeout=httpx.Timeout(
                connect=15.0,
                read=180.0,
                write=30.0,
                pool=30.0
            )
        )

        self.token = None

    def check_response(self, response):

        if response.is_error:

            print("\n========== API ERROR ==========")
            print("Method:", response.request.method)
            print("URL:", response.request.url)
            print("Status code:", response.status_code)
            print("Response:", response.text[:1000])

            retry_after = response.headers.get(
                "Retry-After"
            )

            if retry_after:
                print("Retry after:", retry_after)

            print("===============================\n")

        response.raise_for_status()

    def create_user(self, profile):

        response = self.client.post(
            "/api/eval/token",
            json=profile
        )

        self.check_response(response)

        self.token = response.json()["token"]

        return True

    def headers(self):

        if not self.token:

            raise RuntimeError(
                "Evaluation user not authenticated"
            )

        return {
            "Authorization": f"Bearer {self.token}"
        }

    def chat(self, message, conversation_id=None):

        try:

            response = self.client.post(
                "/api/chat",
                headers=self.headers(),
                json={
                    "message": message,
                    "conversation_id": conversation_id
                }
            )

            self.check_response(response)

            return response.json()

        except httpx.ReadTimeout:

            print("\n========== TIMEOUT ERROR ==========")
            print("Endpoint: POST /api/chat")
            print("Read timeout: 180 seconds")
            print("AI response was not received in time.")
            print("===================================\n")

            raise

        except httpx.ConnectError:

            print("\n========== CONNECTION ERROR ==========")
            print("Unable to connect to backend.")
            print("Backend URL:", BASE_URL)
            print("Check whether Uvicorn is running.")
            print("======================================\n")

            raise

    def get_cart(self):

        response = self.client.get(
            "/api/cart",
            headers=self.headers()
        )

        self.check_response(response)

        return response.json()

    def get_orders(self):

        response = self.client.get(
            "/api/orders",
            headers=self.headers()
        )

        self.check_response(response)

        return response.json()

    def get_profile(self):

        response = self.client.get(
            "/api/profile",
            headers=self.headers()
        )

        self.check_response(response)

        return response.json()

    def close(self):

        self.client.close()
