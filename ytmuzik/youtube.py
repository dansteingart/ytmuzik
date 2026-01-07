"""YouTube URL extraction using yt-dlp."""

import yt_dlp
from typing import Dict, List, Optional
from .config import Config


class YouTubeExtractor:
    """Extract audio URLs from YouTube videos and playlists."""

    def __init__(self):
        """Initialize the YouTube extractor."""
        self.ydl_opts = {
            'format': Config.YTDLP_FORMAT,
            'quiet': Config.YTDLP_QUIET,
            'no_warnings': Config.YTDLP_NO_WARNINGS,
            'extract_flat': False,
        }

    def validate_url(self, url: str) -> bool:
        """
        Validate if the URL is a YouTube URL.

        Args:
            url: URL to validate

        Returns:
            True if valid YouTube URL, False otherwise
        """
        youtube_domains = ['youtube.com', 'youtu.be', 'www.youtube.com']
        return any(domain in url for domain in youtube_domains)

    def get_audio_url(self, video_url: str) -> Dict[str, any]:
        """
        Extract direct audio URL from a YouTube video.

        Args:
            video_url: YouTube video URL

        Returns:
            Dictionary containing:
                - url: Direct audio stream URL
                - title: Video title
                - duration: Duration in seconds
                - video_id: YouTube video ID

        Raises:
            Exception: If extraction fails
        """
        try:
            with yt_dlp.YoutubeDL(self.ydl_opts) as ydl:
                info = ydl.extract_info(video_url, download=False)
                return {
                    'url': info['url'],
                    'title': info.get('title', 'Unknown'),
                    'duration': info.get('duration', 0),
                    'video_id': info.get('id', ''),
                }
        except Exception as e:
            raise Exception(f"Failed to extract audio URL: {str(e)}")

    def get_playlist_videos(self, playlist_url: str) -> List[Dict[str, any]]:
        """
        Extract all videos from a YouTube playlist.

        Args:
            playlist_url: YouTube playlist URL

        Returns:
            List of dictionaries, each containing:
                - url: YouTube video URL
                - title: Video title
                - video_id: YouTube video ID

        Raises:
            Exception: If extraction fails
        """
        try:
            opts = self.ydl_opts.copy()
            opts['extract_flat'] = 'in_playlist'

            with yt_dlp.YoutubeDL(opts) as ydl:
                playlist_info = ydl.extract_info(playlist_url, download=False)
                videos = []

                for entry in playlist_info.get('entries', []):
                    if entry:  # Skip None entries (deleted/private videos)
                        videos.append({
                            'url': f"https://www.youtube.com/watch?v={entry['id']}",
                            'title': entry.get('title', 'Unknown'),
                            'video_id': entry['id'],
                        })

                return videos
        except Exception as e:
            raise Exception(f"Failed to extract playlist: {str(e)}")

    def is_playlist(self, url: str) -> bool:
        """
        Check if URL is a playlist URL.

        Args:
            url: YouTube URL

        Returns:
            True if URL is a playlist, False otherwise
        """
        return 'playlist' in url or 'list=' in url
