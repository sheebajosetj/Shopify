import os

# Option 1: If you're using environment variables
print("KEY from env:", os.getenv("GOOGLE_API_KEY"))

# Option 2: If you're hardcoding the key for now
YOUR_KEY = "AIzaSyDxxxxxxx"  # Replace with your actual key
print("Hardcoded key:", YOUR_KEY)
