"""
Simple test script to verify the API is working
Run this after starting the application
"""
import requests
import json

BASE_URL = "http://127.0.0.1:8000"


def test_health():
    """Test health check endpoint"""
    print("1. Testing health check...")
    response = requests.get(f"{BASE_URL}/health")
    print(f"   Status: {response.status_code}")
    print(f"   Response: {response.json()}\n")
    return response.status_code == 200


def test_chat_flow():
    """Test complete chat conversation flow"""
    print("2. Testing chat flow...\n")

    session_id = None

    # Step 1: Greeting
    print("   Step 1: Sending greeting...")
    response = requests.post(
        f"{BASE_URL}/chat/message",
        json={"message": "Hi"}
    )
    data = response.json()
    session_id = data.get("session_id")
    print(f"   Bot: {data.get('bot_response')}")
    print(f"   Session ID: {session_id}\n")

    if not session_id:
        print("   ❌ Failed to get session ID")
        return False

    # Step 2: Provide location
    print("   Step 2: Providing PIN code...")
    response = requests.post(
        f"{BASE_URL}/chat/message",
        json={"message": "500033"},
        headers={"X-Session-ID": session_id}
    )
    data = response.json()
    print(f"   Bot: {data.get('bot_response')}\n")

    # Step 3: Search for product
    print("   Step 3: Searching for Nike shoes...")
    response = requests.post(
        f"{BASE_URL}/chat/message",
        json={"message": "I need Nike running shoes size 9"},
        headers={"X-Session-ID": session_id}
    )
    data = response.json()
    print(f"   Bot: {data.get('bot_response')[:200]}...\n")

    # Step 4: Get conversation history
    print("   Step 4: Getting conversation history...")
    response = requests.get(
        f"{BASE_URL}/chat/history",
        headers={"X-Session-ID": session_id}
    )
    history = response.json()
    print(f"   Messages in history: {len(history.get('conversation_history', []))}")
    print(f"   Cart items: {len(history.get('cart', []))}\n")

    return True


def test_inventory():
    """Test inventory endpoints"""
    print("3. Testing inventory endpoints...\n")

    # Get nearby stores
    print("   Checking nearby stores for PIN 500033...")
    response = requests.get(f"{BASE_URL}/inventory/stores/nearby?pin_code=500033")

    if response.status_code == 200:
        data = response.json()
        print(f"   Found {data.get('stores_found')} stores")
        if data.get('stores'):
            for store in data['stores'][:3]:
                print(f"   - {store['store_name']} ({store['distance_km']} km)")
        print()
        return True
    else:
        print(f"   ❌ Failed: {response.status_code}\n")
        return False


def test_product_search():
    """Test product search"""
    print("4. Testing product search...\n")

    response = requests.get(f"{BASE_URL}/inventory/products/search?query=nike")

    if response.status_code == 200:
        data = response.json()
        print(f"   Found {data.get('results')} products for 'nike'")
        if data.get('products'):
            for product in data['products'][:3]:
                print(f"   - {product['product_name']} (₹{product['base_price']})")
        print()
        return True
    else:
        print(f"   ❌ Failed: {response.status_code}\n")
        return False


def main():
    print("=" * 60)
    print("Retail Chatbot API Test Suite")
    print("=" * 60)
    print()

    try:
        results = []

        results.append(("Health Check", test_health()))
        results.append(("Chat Flow", test_chat_flow()))
        results.append(("Inventory", test_inventory()))
        results.append(("Product Search", test_product_search()))

        print("\n" + "=" * 60)
        print("Test Results Summary")
        print("=" * 60)

        for test_name, passed in results:
            status = "✅ PASSED" if passed else "❌ FAILED"
            print(f"{test_name:20} {status}")

        all_passed = all(result[1] for result in results)

        print("\n" + "=" * 60)
        if all_passed:
            print("🎉 All tests passed! Your system is working correctly.")
        else:
            print("⚠️  Some tests failed. Check the output above for details.")
        print("=" * 60)

    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to the API.")
        print("Make sure the application is running on http://127.0.0.1:8000")
        print("Run: python run.py")
    except Exception as e:
        print(f"\n❌ ERROR: {e}")


if __name__ == "__main__":
    main()
