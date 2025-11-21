import sys
import os
import time

# Add backend to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from services.redis_memory_service import redis_memory_service

def verify_redis_service():
    print("Verifying Redis Memory Service...")
    user_id = "test_user_123"
    
    # 1. Store Memory
    print("1. Storing Memory...")
    success = redis_memory_service.store_user_memory(
        user_id=user_id,
        conversation=[
            {"role": "user", "content": "I love learning about Quantum Physics."},
            {"role": "assistant", "content": "Quantum Physics is fascinating!"}
        ],
        metadata={"topic": "Quantum Physics"}
    )
    
    if success:
        print("SUCCESS: Memory stored.")
    else:
        print("FAILURE: Could not store memory. Is Redis server running?")
        return

    # Wait a bit for indexing (if any)
    time.sleep(1)

    # 2. Retrieve Memory
    print("2. Retrieving Memory...")
    memory = redis_memory_service.get_user_memory(user_id, "Quantum Physics")
    
    if "Quantum Physics" in memory:
        print("SUCCESS: Retrieved relevant memory.")
        print(f"Memory Content: {memory}")
    else:
        print(f"FAILURE: Could not retrieve expected memory. Got: {memory}")

if __name__ == "__main__":
    verify_redis_service()
