"""MPD client wrapper for controlling Music Player Daemon."""

from mpd import MPDClient as BaseMPDClient
from contextlib import contextmanager
from typing import Optional, Dict, List
from .config import Config


class MPDClient:
    """Wrapper for MPD client operations."""

    def __init__(self, host: str = None, port: int = None, timeout: int = None):
        """
        Initialize MPD client.

        Args:
            host: MPD host (default: localhost)
            port: MPD port (default: 6600)
            timeout: Connection timeout in seconds (default: 10)
        """
        self.host = host or Config.MPD_HOST
        self.port = port or Config.MPD_PORT
        self.timeout = timeout or Config.MPD_TIMEOUT

    @contextmanager
    def connection(self):
        """
        Context manager for MPD connection.

        Yields:
            BaseMPDClient: Connected MPD client

        Raises:
            Exception: If connection fails
        """
        client = BaseMPDClient()
        client.timeout = self.timeout
        try:
            client.connect(self.host, self.port)
            yield client
        except ConnectionRefusedError:
            raise Exception(
                f"Could not connect to MPD at {self.host}:{self.port}. "
                "Is MPD running?"
            )
        except Exception as e:
            raise Exception(f"MPD connection error: {str(e)}")
        finally:
            try:
                client.close()
                client.disconnect()
            except:
                pass

    def play_stream(self, url: str, title: Optional[str] = None, clear: bool = True) -> int:
        """
        Add stream URL to MPD and play it.

        Args:
            url: Audio stream URL
            title: Optional title (not used by MPD, for logging)
            clear: Clear queue before playing (default: True)

        Returns:
            Track ID

        Raises:
            Exception: If operation fails
        """
        with self.connection() as client:
            if clear:
                client.clear()

            # Add URL to queue and get track ID
            track_id = client.addid(url)

            # Play the track
            client.playid(track_id)

            return int(track_id)

    def add_stream(self, url: str, title: Optional[str] = None) -> int:
        """
        Add stream URL to queue without playing.

        Args:
            url: Audio stream URL
            title: Optional title (not used by MPD, for logging)

        Returns:
            Track ID

        Raises:
            Exception: If operation fails
        """
        with self.connection() as client:
            track_id = client.addid(url)
            return int(track_id)

    def pause(self):
        """Pause playback."""
        with self.connection() as client:
            client.pause(1)

    def resume(self):
        """Resume playback."""
        with self.connection() as client:
            client.pause(0)

    def stop(self):
        """Stop playback."""
        with self.connection() as client:
            client.stop()

    def next(self):
        """Skip to next track."""
        with self.connection() as client:
            client.next()

    def previous(self):
        """Go to previous track."""
        with self.connection() as client:
            client.previous()

    def clear_queue(self):
        """Clear the entire queue."""
        with self.connection() as client:
            client.clear()

    def get_status(self) -> Dict[str, str]:
        """
        Get current MPD status.

        Returns:
            Dictionary with status information

        Raises:
            Exception: If operation fails
        """
        with self.connection() as client:
            return dict(client.status())

    def get_queue(self) -> List[Dict[str, str]]:
        """
        Get current playlist queue.

        Returns:
            List of tracks in queue

        Raises:
            Exception: If operation fails
        """
        with self.connection() as client:
            return [dict(song) for song in client.playlistinfo()]

    def get_current_song(self) -> Optional[Dict[str, str]]:
        """
        Get currently playing song.

        Returns:
            Dictionary with current song info, or None if nothing playing

        Raises:
            Exception: If operation fails
        """
        with self.connection() as client:
            current = client.currentsong()
            return dict(current) if current else None
