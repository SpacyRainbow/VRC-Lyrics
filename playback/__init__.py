from .base import BasePlayback
from .spotify import SpotifyPlayback


def __getattr__(name):
    # winsdk is Windows-only; import lazily so the app starts on other platforms
    # as long as the Windows playback provider isn't the one actually selected.
    if name == "WindowsPlayback":
        from .windows import WindowsPlayback
        return WindowsPlayback
    raise AttributeError(name)
