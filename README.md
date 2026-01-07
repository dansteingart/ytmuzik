# ytmuzik

Stream YouTube audio directly to your MPD instance.

## Features

- Stream single YouTube videos to MPD
- Play entire YouTube playlists
- Control MPD playback from the command line
- No audio files saved to disk (streaming only)

## Requirements

- Python 3.8 or higher
- MPD (Music Player Daemon) running and accessible
- MPD must have the `curl` input plugin enabled

## Installation

```bash
cd /home/pi/ytmuzik
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

## Usage

### Play a YouTube video

```bash
ytmuzik play "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Play a YouTube playlist

```bash
ytmuzik play "https://www.youtube.com/playlist?list=PLAYLIST_ID"
```

### Add to queue without clearing

```bash
ytmuzik add "https://www.youtube.com/watch?v=VIDEO_ID"
```

### Control playback

```bash
ytmuzik pause     # Pause playback
ytmuzik resume    # Resume playback
ytmuzik stop      # Stop playback
ytmuzik next      # Skip to next track
ytmuzik prev      # Go to previous track
ytmuzik status    # Show current status
ytmuzik queue     # Show current queue
ytmuzik clear     # Clear the queue
```

### Connect to remote MPD

```bash
ytmuzik --host 192.168.1.100 --port 6600 play "URL"
```

## How it works

1. yt-dlp extracts the direct audio stream URL from YouTube (without downloading)
2. The URL is passed to MPD via the `addid` command
3. MPD streams the audio directly using its `curl` plugin

## Limitations

- YouTube URLs expire after ~6 hours (fine for immediate playback)
- MPD clients may show the URL instead of the video title in metadata
- Requires internet connection (no offline mode)

## License

MIT
