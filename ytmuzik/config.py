"""Configuration management for ytmuzik."""


class Config:
    """Configuration for ytmuzik."""

    # MPD connection defaults
    MPD_HOST = 'localhost'
    MPD_PORT = 6600
    MPD_TIMEOUT = 10

    # yt-dlp options
    YTDLP_FORMAT = 'bestaudio[ext=m4a]/bestaudio[ext=opus]/bestaudio'
    YTDLP_QUIET = True
    YTDLP_NO_WARNINGS = True
