from telethon import TelegramClient
import json
import asyncio

API_ID = 39501667
API_HASH = "cd464910bb9cd52d7b6f99bef80a8a18"
CHANNEL_ID = -1002197944817
TOPIC_ID = 28676

photo_ids = []
video_ids = []
gif_ids = []

async def main():
    async with TelegramClient("user_session", API_ID, API_HASH) as client:
        await client.start()
        print("Logged in! Scanning channel...")
        async for msg in client.iter_messages(CHANNEL_ID, limit=10000, reply_to=TOPIC_ID):
            if msg.photo:
                photo_ids.append(msg.id)
            elif msg.gif:
                gif_ids.append(msg.id)
            elif msg.video:
                video_ids.append(msg.id)

    with open("media_cache.json", "w") as f:
        json.dump({"photos": photo_ids, "videos": video_ids, "gifs": gif_ids}, f)

    print(f"Done! {len(photo_ids)} photos, {len(video_ids)} videos, {len(gif_ids)} GIFs saved!")

asyncio.run(main())