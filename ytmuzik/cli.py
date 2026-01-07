"""Command-line interface for ytmuzik."""

import click
from .youtube import YouTubeExtractor
from .mpd_client import MPDClient
from .config import Config


@click.group()
@click.option('--host', default=Config.MPD_HOST, help='MPD host')
@click.option('--port', default=Config.MPD_PORT, help='MPD port')
@click.pass_context
def cli(ctx, host, port):
    """ytmuzik - Stream YouTube audio to MPD."""
    ctx.ensure_object(dict)
    ctx.obj['mpd'] = MPDClient(host=host, port=port)
    ctx.obj['youtube'] = YouTubeExtractor()


@cli.command()
@click.argument('url')
@click.pass_context
def play(ctx, url):
    """Play a YouTube video or playlist (clears queue)."""
    mpd = ctx.obj['mpd']
    youtube = ctx.obj['youtube']

    try:
        # Validate URL
        if not youtube.validate_url(url):
            click.secho("Error: Invalid YouTube URL", fg='red')
            raise click.Abort()

        # Check if playlist or single video
        if youtube.is_playlist(url):
            click.echo(f"Extracting playlist from {url}...")

            try:
                videos = youtube.get_playlist_videos(url)
            except Exception as e:
                click.secho(f"Error: {str(e)}", fg='red')
                raise click.Abort()

            if not videos:
                click.secho("Error: No videos found in playlist", fg='red')
                raise click.Abort()

            click.echo(f"Found {len(videos)} videos in playlist")

            # Clear queue first
            try:
                mpd.clear_queue()
            except Exception as e:
                click.secho(f"Error clearing queue: {str(e)}", fg='red')
                raise click.Abort()

            # Add all videos with progress bar
            with click.progressbar(videos, label='Adding to queue') as bar:
                for i, video in enumerate(bar):
                    try:
                        audio_info = youtube.get_audio_url(video['url'])
                        mpd.add_stream(audio_info['url'], audio_info['title'])
                    except Exception as e:
                        click.echo(f"\nSkipping '{video.get('title', 'Unknown')}': {str(e)}")
                        continue

            # Start playing
            try:
                mpd.resume()
                click.secho(f"\nPlaylist playing! ({len(videos)} videos)", fg='green')
            except Exception as e:
                click.secho(f"\nError starting playback: {str(e)}", fg='red')
                raise click.Abort()

        else:
            # Single video
            click.echo(f"Extracting audio from {url}...")

            try:
                audio_info = youtube.get_audio_url(url)
            except Exception as e:
                click.secho(f"Error: {str(e)}", fg='red')
                raise click.Abort()

            try:
                mpd.play_stream(audio_info['url'], audio_info['title'])
                click.secho(f"Now playing: {audio_info['title']}", fg='green')
            except Exception as e:
                click.secho(f"Error: {str(e)}", fg='red')
                raise click.Abort()

    except click.Abort:
        raise
    except Exception as e:
        click.secho(f"Unexpected error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.argument('url')
@click.pass_context
def add(ctx, url):
    """Add a YouTube video or playlist to queue (doesn't clear)."""
    mpd = ctx.obj['mpd']
    youtube = ctx.obj['youtube']

    try:
        # Validate URL
        if not youtube.validate_url(url):
            click.secho("Error: Invalid YouTube URL", fg='red')
            raise click.Abort()

        # Check if playlist or single video
        if youtube.is_playlist(url):
            click.echo(f"Extracting playlist from {url}...")

            try:
                videos = youtube.get_playlist_videos(url)
            except Exception as e:
                click.secho(f"Error: {str(e)}", fg='red')
                raise click.Abort()

            if not videos:
                click.secho("Error: No videos found in playlist", fg='red')
                raise click.Abort()

            click.echo(f"Found {len(videos)} videos in playlist")

            # Add all videos with progress bar
            with click.progressbar(videos, label='Adding to queue') as bar:
                for video in bar:
                    try:
                        audio_info = youtube.get_audio_url(video['url'])
                        mpd.add_stream(audio_info['url'], audio_info['title'])
                    except Exception as e:
                        click.echo(f"\nSkipping '{video.get('title', 'Unknown')}': {str(e)}")
                        continue

            click.secho(f"\nAdded {len(videos)} videos to queue", fg='green')

        else:
            # Single video
            click.echo(f"Extracting audio from {url}...")

            try:
                audio_info = youtube.get_audio_url(url)
            except Exception as e:
                click.secho(f"Error: {str(e)}", fg='red')
                raise click.Abort()

            try:
                mpd.add_stream(audio_info['url'], audio_info['title'])
                click.secho(f"Added to queue: {audio_info['title']}", fg='green')
            except Exception as e:
                click.secho(f"Error: {str(e)}", fg='red')
                raise click.Abort()

    except click.Abort:
        raise
    except Exception as e:
        click.secho(f"Unexpected error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.pass_context
def pause(ctx):
    """Pause playback."""
    mpd = ctx.obj['mpd']
    try:
        mpd.pause()
        click.secho("Paused", fg='yellow')
    except Exception as e:
        click.secho(f"Error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.pass_context
def resume(ctx):
    """Resume playback."""
    mpd = ctx.obj['mpd']
    try:
        mpd.resume()
        click.secho("Resumed", fg='green')
    except Exception as e:
        click.secho(f"Error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.pass_context
def stop(ctx):
    """Stop playback."""
    mpd = ctx.obj['mpd']
    try:
        mpd.stop()
        click.secho("Stopped", fg='yellow')
    except Exception as e:
        click.secho(f"Error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.pass_context
def next(ctx):
    """Skip to next track."""
    mpd = ctx.obj['mpd']
    try:
        mpd.next()
        click.secho("Skipped to next track", fg='green')
    except Exception as e:
        click.secho(f"Error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.pass_context
def prev(ctx):
    """Go to previous track."""
    mpd = ctx.obj['mpd']
    try:
        mpd.previous()
        click.secho("Skipped to previous track", fg='green')
    except Exception as e:
        click.secho(f"Error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.pass_context
def clear(ctx):
    """Clear the queue."""
    mpd = ctx.obj['mpd']
    try:
        mpd.clear_queue()
        click.secho("Queue cleared", fg='yellow')
    except Exception as e:
        click.secho(f"Error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.pass_context
def status(ctx):
    """Show current playback status."""
    mpd = ctx.obj['mpd']
    try:
        status = mpd.get_status()
        current = mpd.get_current_song()

        click.echo("\nMPD Status:")
        click.echo(f"  State: {status.get('state', 'unknown')}")
        click.echo(f"  Volume: {status.get('volume', 'unknown')}")

        if current:
            click.echo("\nCurrent Track:")
            click.echo(f"  File: {current.get('file', 'unknown')}")
            if 'title' in current:
                click.echo(f"  Title: {current.get('title')}")
            if 'time' in status:
                elapsed, total = status['time'].split(':')
                click.echo(f"  Time: {elapsed}s / {total}s")

        queue_length = status.get('playlistlength', '0')
        if queue_length != '0':
            click.echo(f"\nQueue: {queue_length} track(s)")

    except Exception as e:
        click.secho(f"Error: {str(e)}", fg='red')
        raise click.Abort()


@cli.command()
@click.pass_context
def queue(ctx):
    """Show current queue."""
    mpd = ctx.obj['mpd']
    try:
        queue_items = mpd.get_queue()

        if not queue_items:
            click.echo("Queue is empty")
            return

        click.echo(f"\nQueue ({len(queue_items)} track(s)):\n")

        for i, item in enumerate(queue_items, 1):
            title = item.get('title', item.get('file', 'Unknown'))
            click.echo(f"  {i}. {title}")

    except Exception as e:
        click.secho(f"Error: {str(e)}", fg='red')
        raise click.Abort()


if __name__ == '__main__':
    cli()
