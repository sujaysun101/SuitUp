# clerk.py
# Simple Clerk server SDK wrapper for FastAPI backend
import requests

DEFAULT_TIMEOUT_SECONDS = 10


class ClerkClient:
    def __init__(self, secret_key, timeout: int = DEFAULT_TIMEOUT_SECONDS):
        if not secret_key or not str(secret_key).strip():
            raise ValueError("Clerk secret_key is required")
        self.secret_key = str(secret_key).strip()
        self.timeout = timeout
        self.base_url = "https://api.clerk.com/v1"
        self.headers = {
            "Authorization": f"Bearer {self.secret_key}",
            "Content-Type": "application/json",
        }

    def users(self):
        return self

    def get_user(self, user_id):
        resp = requests.get(
            f"{self.base_url}/users/{user_id}",
            headers=self.headers,
            timeout=self.timeout,
        )
        resp.raise_for_status()
        return ClerkUser(self, resp.json())


class ClerkUser:
    def __init__(self, client, data):
        self.client = client
        self.data = data
        self.id = data["id"]
        self.public_metadata = data.get("public_metadata", {})

    def save(self):
        resp = requests.patch(
            f"{self.client.base_url}/users/{self.id}",
            headers=self.client.headers,
            json={"public_metadata": self.public_metadata},
            timeout=self.client.timeout,
        )
        resp.raise_for_status()
        self.data = resp.json()
        return self
