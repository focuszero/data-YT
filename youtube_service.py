# youtube_service.py
from typing import Any
from youtube_client import YouTubeClient, YouTubeAPIError


class YouTubeService:
    """Capa de servicio que usa YouTubeClient para orquestar operaciones más complejas."""

    MAX_RESULTS = 50

    def __init__(self, client: YouTubeClient):
        self.client = client

    def get_uploads_playlist_id(self, channel_handle: str) -> str:
        """Devuelve el ID del playlist de uploads de un canal."""
        data = self.client.get_channel_details(channel_handle)
        items = data.get("items")
        if not items:
            raise YouTubeAPIError(f"No se encontraron datos para el canal '{channel_handle}'")

        try:
            return items[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        except KeyError as e:
            raise YouTubeAPIError(f"Estructura inesperada en la respuesta de la API: {e}") from e

    def get_videos_for_playlist(self, playlist_id: str) -> list[str]:
        """Devuelve todos los IDs de videos de un playlist."""
        videos_ids = []
        page_token = None

        while True:
            data = self.client.get_playlist_items(playlist_id, self.MAX_RESULTS, page_token)
            items = data.get("items", [])

            for item in items:
                video_id = item["contentDetails"].get("videoId")
                if video_id:
                    videos_ids.append(video_id)

            page_token = data.get("nextPageToken")
            if not page_token:
                break

        return videos_ids

    def extract_video_data(self, videos_ids: list[str]) -> list[dict[str, Any]]:
        """Extrae información detallada de una lista de videos (por lotes)."""
        extracted_data = []

        for batch in self._batch_list(videos_ids, self.MAX_RESULTS):
            videos = self.client.get_videos(batch)

            for item in videos.get("items", []):
                snippet = item.get("snippet", {})
                content_details = item.get("contentDetails", {})
                statistics = item.get("statistics", {})

                video_data = {
                    "video_id": item.get("id"),
                    "title": snippet.get("title"),
                    "publishedAt": snippet.get("publishedAt"),
                    "duration": content_details.get("duration"),
                    "viewCount": statistics.get("viewCount"),
                    "likeCount": statistics.get("likeCount"),
                    "commentCount": statistics.get("commentCount"),
                }

                extracted_data.append(video_data)

        return extracted_data

    @staticmethod
    def _batch_list(videos_lst: list[str], batch_size: int):
        """Divide una lista en lotes de tamaño batch_size."""
        for i in range(0, len(videos_lst), batch_size):
            yield videos_lst[i : i + batch_size]
