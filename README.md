# Media Player

A CLI-based media player for local audio and video files, built with Python.

## Install

```bash
pip install -e .
```

## Usage

```bash
# Play a specific file
mediaplayer play /path/to/song.mp3

# Scan a directory and list available media
mediaplayer scan /path/to/music

# Launch interactive mode
mediaplayer interactive
```

### Interactive Commands

| Command             | Description                        |
|---------------------|------------------------------------|
| `play <file/index>` | Play a file or track by index      |
| `pause`             | Pause playback                     |
| `resume`            | Resume playback                    |
| `stop`              | Stop playback                      |
| `next`              | Play next track                    |
| `prev`              | Play previous track                |
| `volume <0-100>`    | Set volume                         |
| `list`              | Show current playlist              |
| `scan <directory>`  | Scan directory for media files     |
| `status`            | Show current playback status       |
| `quit`              | Exit the player                    |
