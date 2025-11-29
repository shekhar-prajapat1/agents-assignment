import os
import asyncio
from dotenv import load_dotenv
from livekit import api

load_dotenv("examples/.env")

async def main():
    api_key = os.getenv("LIVEKIT_API_KEY")
    api_secret = os.getenv("LIVEKIT_API_SECRET")
    
    if not api_key or not api_secret:
        print("Error: Could not find API credentials in .env file")
        return

    token = api.AccessToken(api_key, api_secret) \
        .with_identity("human_user") \
        .with_name("Human") \
        .with_grants(api.VideoGrants(
            room_join=True,
            room="my-test-room",
        ))
    
    print("\n" + "="*50)
    print("HERE IS YOUR CONNECTION TOKEN:")
    print("="*50 + "\n")
    print(token.to_jwt())
    print("\n" + "="*50)

if __name__ == "__main__":
    asyncio.run(main())
