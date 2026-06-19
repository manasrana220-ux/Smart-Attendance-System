import os
import requests
import zipfile
import threading
from datetime import datetime
import database

# Use same config as sync_manager
CLOUD_API_URL = os.getenv("CLOUD_API_URL", "http://127.0.0.1:5001")

def create_snapshot():
    """Zips the local SQLite DB and Face Dataset into a single snapshot"""
    snapshot_path = os.path.join(database.PERSISTENT_DIR, 'snapshot.zip')
    
    with zipfile.ZipFile(snapshot_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
        # 1. Add SQLite DB
        if os.path.exists(database.SQLITE_FILE):
            zipf.write(database.SQLITE_FILE, os.path.basename(database.SQLITE_FILE))
        
        # 2. Add Face Datasets
        dataset_dir = os.path.join(database.PERSISTENT_DIR, "Emp_img")
        if os.path.exists(dataset_dir):
            for root, dirs, files in os.walk(dataset_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, database.PERSISTENT_DIR)
                    zipf.write(file_path, arcname)
                    
    return snapshot_path

def upload_backup():
    """Pushes the snapshot.zip securely to the Cloud Backend"""
    try:
        snapshot_path = create_snapshot()
        
        with open(snapshot_path, 'rb') as f:
            files = {'backup_file': (os.path.basename(snapshot_path), f, 'application/zip')}
            response = requests.post(f"{CLOUD_API_URL}/api/cloud/backup/upload", files=files, timeout=30)
            
        if response.status_code == 200:
            print("[BACKUP] Successfully uploaded global snapshot to cloud.", flush=True)
        else:
            print(f"[BACKUP] Failed to upload snapshot: {response.text}", flush=True)
    except Exception as e:
        print(f"[BACKUP] Error uploading snapshot: {e}", flush=True)

def trigger_backup():
    """Starts the backup in a background thread so it doesn't block the UI"""
    threading.Thread(target=upload_backup, daemon=True).start()

def download_backup():
    """Downloads the latest snapshot from the Cloud Backend"""
    try:
        print("[RESTORE] Searching for Cloud Snapshot...", flush=True)
        response = requests.get(f"{CLOUD_API_URL}/api/cloud/backup/download", stream=True, timeout=10)
        
        if response.status_code == 200:
            snapshot_path = os.path.join(database.PERSISTENT_DIR, 'downloaded_snapshot.zip')
            with open(snapshot_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            print("[RESTORE] Successfully downloaded snapshot. Extracting...", flush=True)
            return snapshot_path
        else:
            print("[RESTORE] No Cloud Snapshot found on server.", flush=True)
            return None
    except Exception as e:
        print(f"[RESTORE] Error downloading snapshot: {e}", flush=True)
        return None

def restore_snapshot():
    """Extracts the downloaded snapshot into the persistent directory"""
    snapshot_path = download_backup()
    if snapshot_path and os.path.exists(snapshot_path):
        try:
            with zipfile.ZipFile(snapshot_path, 'r') as zipf:
                zipf.extractall(database.PERSISTENT_DIR)
            print("[RESTORE] Data successfully restored from cloud snapshot!", flush=True)
            os.remove(snapshot_path) # Clean up
            return True
        except Exception as e:
            print(f"[RESTORE] Failed to extract snapshot: {e}", flush=True)
            return False
    return False
