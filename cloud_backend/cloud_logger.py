import os
import logging
from logging.handlers import RotatingFileHandler

LOG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'logs')
os.makedirs(LOG_DIR, exist_ok=True)

def setup_logger(name, log_file, level=logging.INFO):
    """Function to setup as many loggers as you want"""
    formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
    
    # 5MB max size, keep 5 backups
    handler = RotatingFileHandler(os.path.join(LOG_DIR, log_file), maxBytes=5*1024*1024, backupCount=5)
    handler.setFormatter(formatter)

    logger = logging.getLogger(name)
    logger.setLevel(level)
    logger.addHandler(handler)

    return logger

# Create the standard loggers
api_logger = setup_logger('api_logger', 'api.log')
sync_logger = setup_logger('sync_logger', 'sync.log')
security_logger = setup_logger('security_logger', 'security.log')
error_logger = setup_logger('error_logger', 'error.log', level=logging.ERROR)

def log_api_request(endpoint, ip, method, status):
    api_logger.info(f"[{method}] {endpoint} from {ip} - Status: {status}")

def log_sync_event(employee_id, action, records_count, status="Success"):
    sync_logger.info(f"Employee: {employee_id} | Action: {action} | Records: {records_count} | Status: {status}")

def log_security_alert(employee_id, ip, action, details):
    security_logger.warning(f"SECURITY ALERT | Employee: {employee_id} | IP: {ip} | Action: {action} | Details: {details}")

def log_error(context, error_msg):
    error_logger.error(f"[{context}] {error_msg}")
