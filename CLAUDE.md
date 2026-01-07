# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

ytmuzik is a Python CLI tool that streams YouTube audio directly to MPD (Music Player Daemon) without downloading files to disk. It uses yt-dlp to extract direct audio stream URLs and passes them to MPD via the `addid` command for immediate playback.

## Development Setup

```bash
cd /home/pi/ytmuzik
python3 -m venv venv
source venv/bin/activate
pip install -e .
```

For development with testing and linting tools:
```bash
pip install -e ".[dev]"
```

## Common Commands

### Running the application
```bash
# After installation, run directly:
ytmuzik play "https://www.youtube.com/watch?v=VIDEO_ID"

# Or run as a module:
python -m ytmuzik play "URL"
```

### Code quality
```bash
# Format code with Black
black ytmuzik/

# Lint with Ruff
ruff check ytmuzik/
```

### Testing
```bash
# Run tests (if pytest tests exist)
pytest

# Run specific test file
pytest tests/test_filename.py
```

## Architecture

The codebase follows a simple three-layer architecture:

### 1. CLI Layer (`cli.py`)
- Uses Click for command-line interface
- Implements commands: play, add, pause, resume, stop, next, prev, status, queue, clear
- Each command receives an MPD client and YouTube extractor via Click's context object
- `--host` and `--port` options allow connecting to remote MPD instances
- Two main workflows:
  - **play**: Clears queue, adds URLs, starts playback
  - **add**: Adds URLs to queue without clearing existing items

### 2. YouTube Extraction Layer (`youtube.py`)
- `YouTubeExtractor` class wraps yt-dlp functionality
- `get_audio_url()`: Extracts direct audio stream URL from a single video
- `get_playlist_videos()`: Gets all video URLs from a playlist (using `extract_flat='in_playlist'`)
- `validate_url()`: Checks if URL is from YouTube
- `is_playlist()`: Detects playlist URLs vs single videos
- Returns dictionaries with: url, title, duration, video_id

### 3. MPD Control Layer (`mpd_client.py`)
- `MPDClient` class wraps python-mpd2 library
- Uses context manager pattern for connection handling (`connection()` method)
- `play_stream()`: Adds URL to queue and plays it (optionally clears queue first)
- `add_stream()`: Adds URL to queue without playing
- All MPD operations create a fresh connection via context manager
- Connection errors are caught and re-raised with helpful messages

### Configuration (`config.py`)
Simple class-based configuration with defaults:
- MPD connection: localhost:6600, 10s timeout
- yt-dlp format preference: m4a > opus > any bestaudio

## Important Implementation Details

### YouTube Stream URL Lifecycle
- YouTube direct URLs expire after ~6 hours
- URLs are extracted on-demand, not cached
- This is acceptable for immediate playback but not for long-term queueing

### Error Handling Pattern
- CLI commands catch exceptions and display colored error messages using Click's `secho()`
- MPD connection errors are caught in the context manager and re-raised with context
- YouTube extraction errors propagate from yt-dlp and are caught at CLI level
- Playlist processing continues on individual video failures (logged but not fatal)

### MPD Integration
- Uses `addid` command to add URLs directly to MPD queue
- Requires MPD to have `curl` input plugin enabled
- MPD streams audio directly; ytmuzik only provides the URL
- Track metadata (titles) may not display in all MPD clients since we're adding raw URLs

## Dependencies

Core runtime dependencies:
- `yt-dlp>=2024.0.0`: YouTube URL extraction
- `python-mpd2>=3.1.0`: MPD protocol client
- `click>=8.1.0`: CLI framework

Development dependencies (optional):
- `pytest>=7.4.0`: Testing framework
- `black>=23.0.0`: Code formatter
- `ruff>=0.1.0`: Linter

## MPD Requirements

The target MPD instance must:
1. Be running and accessible (default: localhost:6600)
2. Have the `curl` input plugin enabled
3. Have network access to YouTube servers
