"""Core media player engine using pygame mixer."""

from pathlib import Path
from enum import Enum, auto

import pygame


class PlayerState(Enum):
    STOPPED = auto()
    PLAYING = auto()
    PAUSED = auto()


class MediaPlayer:
    """Handles audio playback using pygame.mixer."""

    def __init__(self):
        pygame.mixer.init()
        self._state = PlayerState.STOPPED
        self._current_file: Path | None = None
        self._volume = 70  # 0-100

        self._playlist: list[Path] = []
        self._playlist_index = -1

        self.set_volume(self._volume)

    @property
    def state(self) -> PlayerState:
        # Auto-detect when a track finishes naturally
        if self._state == PlayerState.PLAYING and not pygame.mixer.music.get_busy():
            self._state = PlayerState.STOPPED
        return self._state

    @property
    def current_file(self) -> Path | None:
        return self._current_file

    @property
    def volume(self) -> int:
        return self._volume

    @property
    def playlist(self) -> list[Path]:
        return list(self._playlist)

    @property
    def playlist_index(self) -> int:
        return self._playlist_index

    # ── Playlist management ──────────────────────────────────

    def load_playlist(self, files: list[Path]) -> None:
        self._playlist = list(files)
        self._playlist_index = 0 if files else -1

    def clear_playlist(self) -> None:
        self.stop()
        self._playlist.clear()
        self._playlist_index = -1

    # ── Playback controls ────────────────────────────────────

    def play(self, filepath: Path | None = None) -> str:
        """Play a file directly, or the current playlist track."""
        if filepath is not None:
            target = Path(filepath)
        elif 0 <= self._playlist_index < len(self._playlist):
            target = self._playlist[self._playlist_index]
        else:
            return "Nothing to play. Provide a file or load a playlist."

        if not target.exists():
            return f"File not found: {target}"

        try:
            pygame.mixer.music.load(str(target))
            pygame.mixer.music.play()
            self._current_file = target
            self._state = PlayerState.PLAYING
            return f"Playing: {target.name}"
        except pygame.error as exc:
            return f"Cannot play {target.name}: {exc}"

    def pause(self) -> str:
        if self._state != PlayerState.PLAYING:
            return "Nothing is playing."
        pygame.mixer.music.pause()
        self._state = PlayerState.PAUSED
        return "Paused."

    def resume(self) -> str:
        if self._state != PlayerState.PAUSED:
            return "Not paused."
        pygame.mixer.music.unpause()
        self._state = PlayerState.PLAYING
        return "Resumed."

    def stop(self) -> str:
        pygame.mixer.music.stop()
        self._state = PlayerState.STOPPED
        return "Stopped."

    def next_track(self) -> str:
        if not self._playlist:
            return "Playlist is empty."
        self._playlist_index = (self._playlist_index + 1) % len(self._playlist)
        return self.play()

    def prev_track(self) -> str:
        if not self._playlist:
            return "Playlist is empty."
        self._playlist_index = (self._playlist_index - 1) % len(self._playlist)
        return self.play()

    def set_volume(self, level: int) -> str:
        self._volume = max(0, min(100, level))
        pygame.mixer.music.set_volume(self._volume / 100)
        return f"Volume: {self._volume}%"

    def status(self) -> str:
        state = self.state.name.lower()
        track = self._current_file.name if self._current_file else "—"
        pos = ""
        if self.state in (PlayerState.PLAYING, PlayerState.PAUSED):
            secs = pygame.mixer.music.get_pos() // 1000
            mins, secs = divmod(max(secs, 0), 60)
            pos = f" [{mins}:{secs:02d}]"
        idx = ""
        if self._playlist:
            idx = f"  ({self._playlist_index + 1}/{len(self._playlist)})"
        return f"[{state}] {track}{pos}{idx}  vol:{self._volume}%"

    def shutdown(self) -> None:
        pygame.mixer.quit()
