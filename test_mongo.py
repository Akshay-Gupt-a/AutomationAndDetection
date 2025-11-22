from pymongo import MongoClient, errors

# Replace this with your actual connection URI from environment or config
uri = "mongodb://localhost:27017/bug_detection"

try:
    client = MongoClient(uri, serverSelectionTimeoutMS=5000)
    # Force connection (will raise if it fails)
    client.server_info()
    print("✅ Connected to MongoDB successfully.")
except errors.ServerSelectionTimeoutError as err:
    print("❌ Unable to connect to MongoDB:", err)
except Exception as e:
    print("❌ Some other error:", e)
