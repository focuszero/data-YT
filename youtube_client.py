# youtube_client.py
import requests
from typing import Any, Optional
from youtube_endpoints import YouTubeEndpoints


class YouTubeAPIError(Exception):
    """Error general de la API de YouTube."""
    pass


class YouTubeClient:
    """Cliente HTTP para la API de YouTube."""

    def __init__(self, api_key: str):
        self.api_key = api_key

    def _get(self, url: str, params: dict[str, Any]) -> dict[str, Any]:
        """Realiza una solicitud GET genérica a la API de YouTube."""
        params["key"] = self.api_key
        try:
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            raise YouTubeAPIError(f"Error al llamar a {url}: {e}") from e

    def get_channel_details(self, channel_handle: str) -> dict[str, Any]:
        """Obtiene los detalles de un canal por su handle."""
        params = {"part": "contentDetails", "forHandle": channel_handle}
        return self._get(YouTubeEndpoints.CHANNELS, params)

    def get_playlist_items(
        self, playlist_id: str, max_results: int, page_token: Optional[str] = None
    ) -> dict[str, Any]:
        """Obtiene los videos de un playlist, con paginación."""
        params = {
            "part": "contentDetails",
            "maxResults": max_results,
            "playlistId": playlist_id,
        }
        if page_token:
            params["pageToken"] = page_token

        return self._get(YouTubeEndpoints.PLAYLIST_ITEMS, params)

    def get_videos(self, videos_ids: list[str]) -> dict[str, Any]:
        """Obtiene información detallada de uno o varios videos."""
        videos_ids = ",".join(videos_ids)
        params = {
            "part": "contentDetails,snippet,statistics",
            "id": videos_ids,
        }
        return self._get(YouTubeEndpoints.VIDEOS, params)
