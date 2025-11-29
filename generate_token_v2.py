import os
import time
import jwt
from dotenv import load_dotenv

load_dotenv("examples/.env")

def create_token():
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")
    
    if not api_key or not api_secret:
        print("Error: Credentials missing")
        return

    # Define the token payload
    payload = {
        "iss": api_key,
        "sub": "human_user",
        "nbf": int(time.time()),
        "exp": int(time.time()) + 3600,  # 1 hour expiration
        "name": "Human",
        "video": {
            "room": "my-test-room",
            "roomJoin": True,
        }
    }

    # Encode the token
    try:
        token = jwt.encode(payload, api_secret, algorithm="HS256")
        print("\n" + "="*50)
        print("NEW TOKEN GENERATED:")
        print("="*50 + "\n")
        print(token)
        print("\n" + "="*50)
    except Exception as e:
        print(f"Error generating token: {e}")

if __name__ == "__main__":
    create_token()
