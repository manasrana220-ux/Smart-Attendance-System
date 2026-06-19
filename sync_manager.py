import os
import requests
import json
import sqlite3
import time

# Load Cloud API URL
# Default to localhost for testing, but can be configured via .env
CLOUD_API_URL = os.getenv("CLOUD_API_URL", "http://127.0.0.1:5001")
TOKEN_FILE = "cloud_token.json"

class SyncManager:
    """
    Handles all communication with the central Cloud API.
    Responsible for cloud authentication and secure token management.
    """
    def __init__(self):
        self.base_url = CLOUD_API_URL
        self.token = self._load_token()

    def _load_token(self):
        if os.path.exists(TOKEN_FILE):
            try:
                with open(TOKEN_FILE, 'r') as f:
                    data = json.load(f)
                    return data.get("token")
            except Exception:
                pass
        return None

    def _save_token(self, token, profile):
        with open(TOKEN_FILE, 'w') as f:
            json.dump({"token": token, "profile": profile}, f)
        self.token = token

    def authenticate(self, username, password):
        """ Authenticates with the Cloud Server and receives a JWT token """
        try:
            response = requests.post(
                f"{self.base_url}/api/cloud/auth/login",
                json={"username": username, "password": password},
                timeout=5
            )
            data = response.json()
            if data.get("success"):
                self._save_token(data["token"], data["profile"])
                return True, data["profile"]
            return False, data.get("message", "Cloud authentication failed")
        except requests.exceptions.RequestException as e:
            return False, f"Could not connect to Cloud Server: {str(e)}"

    def get_headers(self):
        if not self.token:
            return {"Content-Type": "application/json"}
        return {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.token}"
        }

    def push_records(self, records):
        """ Uploads pending local records to the cloud """
        if not self.token:
            return False, "Not authenticated with Cloud"
        
        try:
            response = requests.post(
                f"{self.base_url}/api/cloud/sync/push",
                headers=self.get_headers(),
                json={"records": records},
                timeout=10
            )
            return response.status_code == 200, response.json()
        except requests.exceptions.RequestException as e:
            return False, str(e)

    def pull_updates(self, last_sync_timestamp):
        """ Downloads modified records from the cloud """
        if not self.token:
            return False, "Not authenticated with Cloud"

        try:
            response = requests.post(
                f"{self.base_url}/api/cloud/sync/pull",
                headers=self.get_headers(),
                json={"last_sync_timestamp": last_sync_timestamp},
                timeout=10
            )
            return response.status_code == 200, response.json()
        except requests.exceptions.RequestException as e:
            return False, str(e)

# Singleton instance
sync_manager = SyncManager()
