import os
import json
from dotenv import load_dotenv
from datetime import date
from typing import Any

from youtube_client import YouTubeClient, YouTubeAPIError
from youtube_service import YouTubeService

load_dotenv(dotenv_path="./.env")

def main():
    api_key = os.getenv("API_KEY")
    channel = "MrBeast"

    if not api_key:
        raise ValueError("API_KEY no encontrada en el entorno")

    client = YouTubeClient(api_key)
    service = YouTubeService(client)

    try:
        playlist_id = service.get_uploads_playlist_id(channel)
        print(f"Playlist ID de uploads de {channel}: {playlist_id}")

        videos_ids = service.get_videos_for_playlist(playlist_id)
        print(f"{len(videos_ids)} videos encontrados para {channel}")
        
        extracted_data = service.extract_video_data(videos_ids)
        save_to_json(extracted_data)
    except YouTubeAPIError as e:
        print(f"Error al obtener datos de YouTube: {e}")

def save_to_json(extracted_data: list[dict[str, Any]]):
    file_path = f"./data/YT_data_{date.today()}.json"  

    with open(file_path, "w", encoding="utf-8") as json_outfile:
        json.dump(extracted_data, json_outfile, indent = 4, ensure_ascii = False)   

if __name__ == "__main__":
    main()
