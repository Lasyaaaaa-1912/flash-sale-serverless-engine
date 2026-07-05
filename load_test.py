import asyncio
import aiohttp
import time

# Your exact live API endpoint
URL = "https://b4ij0bsfz2.execute-api.us-east-1.amazonaws.com/Prod/buy"
# Simulating 100 concurrent users hitting the sale at once
NUM_REQUESTS = 100

async def send_purchase_request(session, user_index):
    user_id = f"stress_user_{user_index}_{int(time.time())}"
    payload = {"userId": user_id}
    
    try:
        async with session.post(URL, json=payload, timeout=10) as response:
            status_code = response.status
            data = await response.json()
            print(f"[User {user_index}] Status: {status_code} -> {data.get('message', data)}")
            return data.get('status')
    except Exception as e:
        print(f"[User {user_index}] Connection failed: {str(e)}")
        return "FAILED"

async def main():
    print(f"🚀 Preparing to blast API with {NUM_REQUESTS} simultaneous requests...")
    
    # Create an open network session
    async with aiohttp.ClientSession() as session:
        # Build a queue of 100 tasks running instantly in parallel
        tasks = [send_purchase_request(session, i) for i in range(NUM_REQUESTS)]
        
        start_time = time.time()
        # Fire all 100 requests concurrently
        results = await asyncio.gather(*tasks)
        end_time = time.time()
        
        # Analyze results
        successes = results.count("SUCCESS")
        rejections = results.count("REJECTED")
        already_processed = results.count("ALREADY_PROCESSED")
        errors = results.count("ERROR") + results.count("FAILED")
        
        print("\n" + "="*40)
        print("📊 HIGH-CONCURRENCY STRESS TEST RESULTS")
        print("="*40)
        print(f"⏱️  Total Execution Time: {end_time - start_time:.2f} seconds")
        print(f"✅ Successful Orders Configured: {successes}")
        print(f"❌ Rejected (Sold Out) Requests: {rejections}")
        print(f"🔁 Blocked Duplicates: {already_processed}")
        print(f"⚠️  Network/System Crashes: {errors}")
        print("="*40)

if __name__ == "__main__":
    # Ensure Windows handles async loops cleanly
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nTest stopped.")