import time
import threading
import queue
from datetime import datetime
from database import execute_query
from sync_manager import sync_manager

class SyncWorker(threading.Thread):
    def __init__(self, fallback_interval=30):
        super().__init__()
        self.fallback_interval = fallback_interval
        self.daemon = True
        self.running = True
        self.sync_queue = queue.Queue()

    def stop(self):
        self.running = False

    def trigger_sync(self, table_name=None, record_id=None):
        """ Add a specific record to the queue or trigger a general sync """
        self.sync_queue.put({"table": table_name, "record_id": record_id})

    def log_sync_event(self, action, status, message=""):
        execute_query(
            "INSERT INTO sync_logs (Action, Status, Error_Message) VALUES (%s, %s, %s)",
            (action, status, message),
            commit=True
        )

    def run(self):
        print("[SYNC WORKER] Cloud synchronization event-driven thread started...", flush=True)
        time.sleep(5)
        
        while self.running:
            try:
                # Block until an item is added to the queue, or fallback_interval is reached
                try:
                    event = self.sync_queue.get(timeout=self.fallback_interval)
                    print(f"[SYNC WORKER] Instant sync triggered by event: {event}", flush=True)
                except queue.Empty:
                    # Timeout reached, perform periodic fallback sync
                    pass
                
                self._run_sync_cycle()
                
            except Exception as e:
                print(f"[SYNC WORKER] Exception in sync cycle: {e}", flush=True)
                self.log_sync_event("Sync Cycle", "Failed", str(e))

    def _run_sync_cycle(self):
        # 1. Ensure we are authenticated
        if not sync_manager.token:
            return

        # 2. Upload Phase (Push)
        self._push_pending_records()

        # 3. Download Phase (Pull)
        self._pull_cloud_updates()

    def _push_pending_records(self):
        """ Scans local DB for pending records and pushes them to cloud """
        # Fetch pending metadata
        pending = execute_query(
            "SELECT * FROM sync_metadata WHERE Sync_Status = 'Pending'",
            fetch_all=True
        )
        
        if not pending:
            return

        print(f"[SYNC WORKER] Found {len(pending)} pending records to push.", flush=True)

        payload = []
        for meta in pending:
            table = meta["Table_Name"]
            record_id = meta["Record_ID"]
            
            # Dynamically fetch the actual record based on the table
            if table == "attendance":
                record = execute_query("SELECT * FROM attendance WHERE ID = %s", (record_id,), fetch_one=True)
            elif table == "employees":
                record = execute_query("SELECT * FROM employees WHERE Employee_ID = %s", (record_id,), fetch_one=True)
            elif table == "office_movements":
                record = execute_query("SELECT * FROM office_movements WHERE Movement_ID = %s", (record_id,), fetch_one=True)
            else:
                record = None
                
            if record:
                # Convert date/time objects to string for JSON serialization if necessary
                # (Assuming JSON serializer handles it, or we format it here)
                payload.append({
                    "meta_id": meta["Sync_ID"],
                    "table": table,
                    "record_id": record_id,
                    "data": self._serialize_record(record)
                })

        if payload:
            success, response = sync_manager.push_records(payload)
            if success:
                # Mark as Synced
                for item in payload:
                    execute_query(
                        "UPDATE sync_metadata SET Sync_Status = 'Synced', Last_Synced = CURRENT_TIMESTAMP WHERE Sync_ID = %s",
                        (item["meta_id"],),
                        commit=True
                    )
                self.log_sync_event("Push", "Success", f"Pushed {len(payload)} records")
                print(f"[SYNC WORKER] Successfully pushed {len(payload)} records.", flush=True)
            else:
                self.log_sync_event("Push", "Failed", response)
                print(f"[SYNC WORKER] Push failed: {response}", flush=True)

    def _pull_cloud_updates(self):
        """ Fetches updates from cloud and merges locally """
        # Find the latest sync timestamp we have
        last_sync = execute_query("SELECT MAX(Last_Synced) as last_ts FROM sync_metadata", fetch_one=True)
        last_ts = last_sync["last_ts"] if last_sync and last_sync["last_ts"] else "2000-01-01 00:00:00"

        success, response = sync_manager.pull_updates(last_ts)
        if success and "updates" in response:
            updates = response["updates"]
            total_updates = sum(len(records) for records in updates.values())
            if total_updates > 0:
                print(f"[SYNC WORKER] Received {total_updates} updates from Cloud.", flush=True)
                self._apply_cloud_updates(updates)
                self.log_sync_event("Pull", "Success", f"Pulled {total_updates} updates")
        elif not success:
            self.log_sync_event("Pull", "Failed", response)
            
    def _apply_cloud_updates(self, updates):
        # Implementation of conflict resolution and updating local sqlite
        pass

    def _sync_biometric_data(self):
        """ Uploads/downloads Face Recognition .npy files to cloud storage """
        import os
        import requests
        
        # Download Phase: Check if we are missing our local encoding
        profile = execute_query("SELECT Employee_ID FROM employee_auth LIMIT 1", fetch_one=True)
        if profile:
            emp_id = profile['Employee_ID']
            local_npy = os.path.join("Encodings", f"{emp_id}.npy")
            if not os.path.exists(local_npy):
                print(f"[SYNC WORKER] Missing local biometric data for {emp_id}. Attempting to download from cloud...", flush=True)
                try:
                    res = requests.get(
                        f"{sync_manager.base_url}/api/cloud/sync/biometrics/download/{emp_id}",
                        headers={"Authorization": f"Bearer {sync_manager.token}"},
                        stream=True
                    )
                    if res.status_code == 200:
                        os.makedirs("Encodings", exist_ok=True)
                        with open(local_npy, 'wb') as f:
                            for chunk in res.iter_content(chunk_size=8192):
                                f.write(chunk)
                        print(f"[SYNC WORKER] Successfully restored biometric data for {emp_id}", flush=True)
                except Exception as e:
                    print(f"[SYNC WORKER] Failed to download biometrics: {e}", flush=True)
        
        # Upload Phase: Look for unsynced local registrations (can be tracked in sync_metadata)
        # Assuming pending registrations push an event to the queue
        pass

    def _serialize_record(self, record):
        """ Helper to convert SQLite/MySQL Row dicts to JSON serializable dicts """
        import datetime
        serializable = {}
        for key, value in record.items():
            if isinstance(value, (datetime.date, datetime.datetime, datetime.time)):
                serializable[key] = str(value)
            else:
                serializable[key] = value
        return serializable

# Global instance
sync_worker = SyncWorker(fallback_interval=15) # Check every 15 seconds
