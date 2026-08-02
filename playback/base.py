import time
import config


class BasePlayback:
    def __init__(self):
        self.name = None
        self.artists = []
        self.progress_ms = 0
        self.duration_ms = 0
        self.is_playing = None
        self.lyrics = None
        self.current_lyric = None
        self.current_lyric_key = None
        self._last_lyric_key = None
        self._last_name = None
        self._last_artists = None
        self.lyrics_provider = None
        self._fetched_at = None
        self._fetched_progress_ms = 0

    def fetch_playback(self):
        raise NotImplementedError("fetch_playback must be implemented in subclasses")

    def mark_fetched(self):
        """Snapshot the position the provider just reported, so advance() can
        extrapolate from it without accumulating drift."""
        self._fetched_at = time.monotonic()
        self._fetched_progress_ms = self.progress_ms

    def advance(self):
        """Extrapolate the playback position between provider fetches.

        Lets lyric timing be re-evaluated more often than the provider is
        queried, which is what makes a sub-second offset meaningful.
        """
        if self._fetched_at is None or not self.is_playing:
            return
        elapsed_ms = (time.monotonic() - self._fetched_at) * 1000
        self.progress_ms = self._fetched_progress_ms + elapsed_ms
        if self.duration_ms:
            self.progress_ms = min(self.progress_ms, self.duration_ms)
        self._update_current_lyric()

    def has_changed_track(self):
        result = (self.name, self.artists) != (self._last_name, self._last_artists)
        if result:
            self.current_lyric, self._last_lyric_key, self.current_lyric_key = None, None, None
            self._last_name = self.name
            self._last_artists = self.artists
        return result

    def is_instrumental(self):
        return "instrumental" in self.name.lower()

    def _update_current_lyric(self):
        if self.lyrics:
            # Positive offset shows each line earlier, i.e. pulls lyrics that lag
            # the music back into sync.
            position = self.progress_ms + config.get('lyric_offset_ms', 0)
            self.current_lyric_key = max((k for k in self.lyrics.keys() if k <= position), default=None)
            if self.current_lyric_key is not None and self.current_lyric_key != self._last_lyric_key:
                self.current_lyric = self.lyrics[self.current_lyric_key]
                self._last_lyric_key = self.current_lyric_key
