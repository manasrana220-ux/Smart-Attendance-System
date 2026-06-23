import sys
import os

# Add root directory to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    print("Testing backend database initialization...")
    import database
    database.init_db()
    print("Database initialization: SUCCESS")

    print("Testing notices insertion directly...")
    # Add a temporary notice
    notice_id = database.execute_query(
        "INSERT INTO notices (Title, Message, Created_By) VALUES (%s, %s, %s)",
        ("Test Title", "Test Message details", "Test Admin"),
        commit=True
    )
    print(f"Notice inserted. ID: {notice_id}")

    # Fetch notices
    notices = database.execute_query("SELECT * FROM notices", fetch_all=True)
    print(f"Fetched notices: {notices}")
    assert len(notices) >= 1, "Should have at least 1 notice"
    assert notices[-1]["Title"] == "Test Title", "Notice Title should match"
    
    # Delete the test notice
    database.execute_query("DELETE FROM notices WHERE Notice_ID = %s", (notice_id,), commit=True)
    print("Notice deleted: SUCCESS")
    
    print("Testing Flask app import...")
    import app
    print("Flask app import: SUCCESS")
    
    print("ALL BACKEND CHECKS PASSED!")
    sys.exit(0)
except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
