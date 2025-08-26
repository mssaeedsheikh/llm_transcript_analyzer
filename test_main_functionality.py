import os
import sys
import requests
import time
from dotenv import load_dotenv

# Add the app directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'app'))

# Load environment variables
load_dotenv()

BASE_URL = "http://localhost:8000/api"


def test_transcript_upload():
    print("Testing transcript upload...")

    # Create a sample transcript file
    sample_transcript = """
[00:00:00] Welcome to this talk on startup fundraising. Today we'll discuss common mistakes founders make.
[00:01:30] One of the biggest mistakes founders make is focusing too much on the product and not enough on the market.
[00:02:10] Founders often overlook market research and validation before pitching to investors.
[00:03:45] Another issue is when founders don't have clear financial projections or understanding of unit economics.
[00:04:30] Being defensive during Q&A sessions is another common mistake. Investors want to see how you handle criticism.
"""

    with open("sample_transcript.txt", "w") as f:
        f.write(sample_transcript)

    # Upload the transcript
    files = {
        'file': open('sample_transcript.txt', 'rb')
    }
    data = {
        'title': 'Startup Fundraising Tips',
        'user_id': 'test_user'
    }

    try:
        response = requests.post(f"{BASE_URL}/transcripts/upload", files=files, data=data)
        if response.status_code == 200:
            print("✅ Transcript upload successful!")
            transcript_id = response.json()["id"]
            print(f"Transcript ID: {transcript_id}")
            return transcript_id
        else:
            print(f"❌ Transcript upload failed: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Transcript upload failed: {e}")
        return None


def wait_for_processing(transcript_id, user_id, max_wait=30):
    print("Waiting for transcript processing...")
    start_time = time.time()

    while time.time() - start_time < max_wait:
        try:
            response = requests.get(f"{BASE_URL}/transcripts/{user_id}")
            if response.status_code == 200:
                transcripts = response.json()
                for transcript in transcripts:
                    if transcript["id"] == transcript_id:
                        if transcript.get("processed", False):
                            print("✅ Transcript processing completed!")
                            return True
                        elif transcript.get("error"):
                            print(f"❌ Transcript processing failed: {transcript.get('error')}")
                            return False
                print("⏳ Transcript still processing...")
            time.sleep(2)
        except Exception as e:
            print(f"Error checking processing status: {e}")
            time.sleep(2)

    print("❌ Transcript processing timeout")
    return False


def test_query(transcript_id, user_id):
    print("Testing query functionality...")

    query_data = {
        "transcript_id": transcript_id,
        "query": "What are the biggest mistakes founders make while pitching investors?",
        "user_id": user_id
    }

    try:
        response = requests.post(f"{BASE_URL}/queries/ask", json=query_data)
        if response.status_code == 200:
            result = response.json()
            print("✅ Query successful!")
            print(f"Answer: {result['answer']}")
            print(f"Timestamps: {result['timestamps']}")
            return True
        else:
            print(f"❌ Query failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Query failed: {e}")
        return False


def test_query_history(transcript_id, user_id):
    print("Testing query history...")

    try:
        response = requests.get(f"{BASE_URL}/queries/history/{user_id}/{transcript_id}")
        if response.status_code == 200:
            history = response.json()
            print("✅ Query history retrieved!")
            print(f"Found {len(history)} queries in history")
            return True
        else:
            print(f"❌ Query history failed: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Query history failed: {e}")
        return False


def main():
    print("Starting comprehensive functionality test...")

    # Make sure the server is running
    try:
        health_response = requests.get(f"{BASE_URL}/health")
        if health_response.status_code != 200:
            print("❌ Server is not running. Please start the server first.")
            return
    except:
        print("❌ Server is not running. Please start the server first.")
        return

    # Test transcript upload
    transcript_id = test_transcript_upload()
    if not transcript_id:
        return

    # Wait for processing
    if not wait_for_processing(transcript_id, "test_user"):
        return

    # Test query
    if not test_query(transcript_id, "test_user"):
        return

    # Test query history
    if not test_query_history(transcript_id, "test_user"):
        return

    print("🎉 All tests passed! The application is working correctly.")


if __name__ == "__main__":
    main()