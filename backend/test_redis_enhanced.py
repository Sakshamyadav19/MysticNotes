"""
Test script for enhanced Redis memory system.
Tests user profile generation, quiz performance tracking, and personalized content generation.
"""
import sys
sys.path.insert(0, '/Users/sakshamyadav/Development/test/studyBuddy/backend')

from services.redis_memory_service import redis_memory_service

def test_user_profile():
    """Test user profile generation and learning analytics."""
    print("=" * 60)
    print("Testing Enhanced Redis Memory System")
    print("=" * 60)
    
    test_user_id = "test_user_123"
    test_topic = "Binary Trees"
    
    # Test 1: Get initial user profile (should be empty)
    print("\n1. Getting initial user profile...")
    profile = redis_memory_service.get_user_profile(test_user_id)
    print(f"   User ID: {profile['user_id']}")
    print(f"   Topics Studied: {profile['topics_studied']}")
    print(f"   Learning Style: {profile['learning_style']}")
    
    # Test 2: Store quiz performance (poor performance)
    print("\n2. Storing quiz performance (poor: 3/10)...")
    redis_memory_service.store_quiz_performance(test_user_id, test_topic, 3, 10)
    print("   ✅ Quiz performance stored")
    
    # Test 3: Store topic studied
    print("\n3. Storing topic studied...")
    redis_memory_service.store_topic_studied(test_user_id, test_topic)
    print("   ✅ Topic studied stored")
    
    # Test 4: Store learning preference
    print("\n4. Storing learning preference (visual)...")
    redis_memory_service.store_learning_preference(test_user_id, "visual")
    print("   ✅ Learning preference stored")
    
    # Test 5: Generate user summary
    print(f"\n5. Generating user summary for '{test_topic}'...")
    summary = redis_memory_service.generate_user_summary(test_user_id, test_topic)
    print("\n" + "=" * 60)
    print("USER SUMMARY:")
    print("=" * 60)
    print(summary)
    print("=" * 60)
    
    # Test 6: Get updated user profile
    print("\n6. Getting updated user profile...")
    import time
    time.sleep(2)  # Wait for Redis to index
    profile = redis_memory_service.get_user_profile(test_user_id)
    print(f"   Topics Studied: {profile['topics_studied']}")
    print(f"   Weak Topics: {profile['weak_topics']}")
    print(f"   Quiz Performance: {profile['quiz_performance']}")
    print(f"   Learning Style: {profile['learning_style']}")
    
    # Test 7: Store better quiz performance
    print("\n7. Storing improved quiz performance (8/10)...")
    redis_memory_service.store_quiz_performance(test_user_id, "Recursion", 8, 10)
    print("   ✅ Quiz performance stored")
    
    # Test 8: Generate summary for new topic
    print("\n8. Generating user summary for 'Recursion'...")
    time.sleep(2)
    summary2 = redis_memory_service.generate_user_summary(test_user_id, "Recursion")
    print("\n" + "=" * 60)
    print("USER SUMMARY FOR RECURSION:")
    print("=" * 60)
    print(summary2)
    print("=" * 60)
    
    print("\n✅ All tests completed successfully!")

if __name__ == "__main__":
    test_user_profile()
