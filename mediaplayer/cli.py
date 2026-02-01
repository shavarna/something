"""CLI entry point — subcommands and interactive REPL."""

import argparse
import sys
from pathlib import Path

from mediaplayer.player import MediaPlayer
from mediaplayer.scanner import scan_directory


def _print(msg: str) -> None:
    print(msg, flush=True)


# ── Interactive REPL ─────────────────────────────────────────

def _interactive(player: MediaPlayer) -> None:
    _print("Media Player — interactive mode  (type 'help' for commands)")
    while True:
        try:
            line = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            _print("\nBye.")
            break

        if not line:
            continue

        parts = line.split(maxsplit=1)
        cmd = parts[0].lower()
        arg = parts[1] if len(parts) > 1 else ""

        if cmd in ("quit", "exit", "q"):
            _print("Bye.")
            break
        elif cmd == "help":
            _print(_help_text())
        elif cmd == "play":
            if arg:
                # If arg is a digit treat it as playlist index (1-based)
                if arg.isdigit():
                    idx = int(arg) - 1
                    pl = player.playlist
                    if 0 <= idx < len(pl):
                        player._playlist_index = idx
                        _print(player.play())
                    else:
                        _print(f"Invalid index. Playlist has {len(pl)} tracks.")
                else:
                    _print(player.play(Path(arg)))
            else:
                _print(player.play())
        elif cmd == "pause":
            _print(player.pause())
        elif cmd in ("resume", "unpause", "continue"):
            _print(player.resume())
        elif cmd == "stop":
            _print(player.stop())
        elif cmd == "next":
            _print(player.next_track())
        elif cmd in ("prev", "previous"):
            _print(player.prev_track())
        elif cmd == "volume" or cmd == "vol":
            if arg.isdigit():
                _print(player.set_volume(int(arg)))
            else:
                _print(f"Volume: {player.volume}%")
        elif cmd == "status":
            _print(player.status())
        elif cmd in ("list", "ls", "playlist"):
            _show_playlist(player)
        elif cmd == "scan":
            if not arg:
                _print("Usage: scan <directory>")
            else:
                files = scan_directory(arg)
                if files:
                    player.load_playlist(files)
                    _print(f"Loaded {len(files)} tracks.")
                    _show_playlist(player)
                else:
                    _print("No supported media files found.")
        else:
            _print(f"Unknown command: {cmd}  (type 'help')")


def _show_playlist(player: MediaPlayer) -> None:
    pl = player.playlist
    if not pl:
        _print("Playlist is empty. Use 'scan <dir>' to load tracks.")
        return
    idx = player.playlist_index
    for i, p in enumerate(pl):
        marker = " >> " if i == idx else "    "
        _print(f"{marker}{i + 1}. {p.name}")


def _help_text() -> str:
    return (
        "Commands:\n"
        "  play [file|index]  Play a file or playlist track\n"
        "  pause              Pause playback\n"
        "  resume             Resume playback\n"
        "  stop               Stop playback\n"
        "  next               Next track\n"
        "  prev               Previous track\n"
        "  volume <0-100>     Set volume\n"
        "  status             Show playback status\n"
        "  list               Show playlist\n"
        "  scan <directory>   Scan directory for media\n"
        "  quit               Exit"
    )


# ── Argument parser ──────────────────────────────────────────

def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="mediaplayer",
        description="CLI media player for local audio files",
    )
    sub = parser.add_subparsers(dest="command")

    # play
    p_play = sub.add_parser("play", help="Play a media file")
    p_play.add_argument("file", help="Path to media file")

    # scan
    p_scan = sub.add_parser("scan", help="List media files in a directory")
    p_scan.add_argument("directory", help="Directory to scan")

    # interactive
    sub.add_parser("interactive", help="Launch interactive mode")

    args = parser.parse_args(argv)
    player = MediaPlayer()

    try:
        if args.command == "play":
            _print(player.play(Path(args.file)))
            _print("Press Ctrl+C to stop.")
            try:
                while player.state.name == "PLAYING":
                    pygame_wait()
            except KeyboardInterrupt:
                player.stop()
        elif args.command == "scan":
            files = scan_directory(args.directory)
            if files:
                for i, f in enumerate(files, 1):
                    _print(f"  {i}. {f.name}")
                _print(f"\n{len(files)} files found.")
            else:
                _print("No supported media files found.")
        elif args.command == "interactive":
            _interactive(player)
        else:
            parser.print_help()
    finally:
        player.shutdown()


def pygame_wait() -> None:
    """Block briefly so we don't spin the CPU."""
    import time
    time.sleep(0.25)


if __name__ == "__main__":
    main()
