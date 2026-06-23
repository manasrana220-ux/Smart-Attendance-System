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

    def queue_unsynced_records(self):
        """ Checks all key local tables for untracked records and logs them into sync_metadata """
        try:
            import database
            # 1. Scan attendance
            local_att = database.execute_query("SELECT ID FROM attendance", fetch_all=True)
            tracked_att = database.execute_query("SELECT Record_ID FROM sync_metadata WHERE Table_Name = 'attendance'", fetch_all=True)
            
            local_att_ids = {str(r["ID"]) for r in local_att} if local_att else set()
            tracked_att_ids = {str(r["Record_ID"]) for r in tracked_att} if tracked_att else set()
            
            pending_att = local_att_ids - tracked_att_ids
            for rid in pending_att:
                database.execute_query(
                    "INSERT INTO sync_metadata (Table_Name, Record_ID, Action, Sync_Status) VALUES (%s, %s, %s, %s)",
                    ('attendance', rid, 'Upload', 'Pending'),
                    commit=True
                )
                
            # 2. Scan employees
            local_emp = database.execute_query("SELECT Employee_ID FROM employees", fetch_all=True)
            tracked_emp = database.execute_query("SELECT Record_ID FROM sync_metadata WHERE Table_Name = 'employees'", fetch_all=True)
            
            local_emp_ids = {str(r["Employee_ID"]) for r in local_emp} if local_emp else set()
            tracked_emp_ids = {str(r["Record_ID"]) for r in tracked_emp} if tracked_emp else set()
            
            pending_emp = local_emp_ids - tracked_emp_ids
            for rid in pending_emp:
                database.execute_query(
                    "INSERT INTO sync_metadata (Table_Name, Record_ID, Action, Sync_Status) VALUES (%s, %s, %s, %s)",
                    ('employees', rid, 'Upload', 'Pending'),
                    commit=True
                )
                
            # 3. Scan office_movements
            local_mov = database.execute_query("SELECT Movement_ID FROM office_movements", fetch_all=True)
            tracked_mov = database.execute_query("SELECT Record_ID FROM sync_metadata WHERE Table_Name = 'office_movements'", fetch_all=True)
            
            local_mov_ids = {str(r["Movement_ID"]) for r in local_mov} if local_mov else set()
            tracked_mov_ids = {str(r["Record_ID"]) for r in tracked_mov} if tracked_mov else set()
            
            pending_mov = local_mov_ids - tracked_mov_ids
            for rid in pending_mov:
                database.execute_query(
                    "INSERT INTO sync_metadata (Table_Name, Record_ID, Action, Sync_Status) VALUES (%s, %s, %s, %s)",
                    ('office_movements', rid, 'Upload', 'Pending'),
                    commit=True
                )
        except Exception as e:
            print(f"[SYNC] Error queuing unsynced records: {e}", flush=True)

    def push_sync(self):
        """ Queues unsynced local records and notifies the worker thread to trigger sync immediately """
        try:
            self.queue_unsynced_records()
            from sync_worker import sync_worker
            sync_worker.trigger_sync()
        except Exception as e:
            print(f"[SYNC] Failed to trigger sync: {e}", flush=True)

# Singleton instance
sync_manager = SyncManager()
