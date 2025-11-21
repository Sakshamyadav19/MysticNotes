import sys
import os

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.notion_mcp_service import notion_service

def verify_connection():
    print("Verifying Notion MCP Connection...")
    try:
        # Try to fetch notes for a generic topic
        result = notion_service.get_related_notes("test")
        if result:
            print("SUCCESS: Fetched notes from Notion.")
            print(f"Content preview: {result[:100]}...")
        else:
            print("WARNING: No notes returned (or connection failed). Check logs.")
    except Exception as e:
        print(f"ERROR: {e}")

if __name__ == "__main__":
    verify_connection()
