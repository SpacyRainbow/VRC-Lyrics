<p align="center">
   <img src="https://github.com/user-attachments/assets/91024f40-60e3-4a60-80e5-3b2ec1b4d0e4" alt="Banner" />
</p>

<p align="center">
   <a href="https://github.com/SpacyRainbow/VRC-Lyrics/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg?style=for-the-badge" alt="MIT License"></a>
   <a href="https://github.com/SpacyRainbow/VRC-Lyrics/releases/latest"><img src="https://img.shields.io/github/v/release/SpacyRainbow/VRC-Lyrics?include_prereleases&style=for-the-badge&label=Fork%20Build&logo=github" alt="Latest Fork Release"></a>
   <a href="https://github.com/AtomikkuLabs/VRC-Lyrics"><img src="https://img.shields.io/badge/Fork%20of-AtomikkuLabs%2FVRC--Lyrics-purple?style=for-the-badge&logo=github" alt="Upstream"></a>
   <a href="https://ko-fi.com/bigatomikku"><img alt="Ko-Fi" src="https://img.shields.io/badge/Support%20the%20original%20author-F16061?style=for-the-badge&logo=ko-fi&logoColor=white" alt="Ko-fi"></a>
</p>

<p align="center">
  <img src="https://github.com/user-attachments/assets/6d673fc7-d85e-49de-997d-b101650360c7" width="45%" alt="Home Screen" />
   &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="https://github.com/user-attachments/assets/e9ab95e4-802b-4b92-8e05-bebef4443307" width="37%" alt="Settings Screen" />
</p>

# VRC Lyrics — unofficial fork

**Display your currently playing song and synchronized lyrics in the VRChat chatbox.**
Integrates with TTS Voice Wizard! (requires pre-release v1.6.8.5+).

> ### This is a personal fork of [AtomikkuLabs/VRC-Lyrics](https://github.com/AtomikkuLabs/VRC-Lyrics)
>
> All the original design and functionality is theirs — go support them. This fork exists
> because I hit two bugs that stopped the app mid-session, fixed them, and then kept adding
> the things I personally wanted. **Builds here are unofficial and unsigned.**
>
> If you just want the app and you're on Windows, the [upstream release](https://github.com/AtomikkuLabs/VRC-Lyrics/releases/latest)
> is the one to trust. Use this fork if you want the stability fixes before they're merged,
> the lyric offset slider, or Linux support.

<p align="center">
   <img src="https://github.com/user-attachments/assets/ee597119-ca1c-4f62-9e4f-fb4bfba87b94" width="33%" alt="Chatbox Example" />
   &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
  <img src="https://github.com/user-attachments/assets/2cbb0a0b-2ff3-4ca1-8b1b-5bae44540fef" width="26%" alt="TTSVoiceWizard Example" />
</p>

## Table of Contents

- [What's different in this fork](#whats-different-in-this-fork)
- [Features](#features)
- [Installation](#installation)
  - [Windows](#windows)
  - [Linux](#linux)
  - [Running from source](#running-from-source)
- [Configuration](#configuration)
  - [OSC](#osc)
  - [Playback Providers](#playback-providers)
  - [Lyric Providers](#lyric-providers)
  - [Lyric Timing](#lyric-timing)
- [Usage](#usage)
- [Known Issues](#known-issues)
- [Credits](#credits)
- [License](#license)

## What's different in this fork

### Stability fixes

Two separate bugs could kill a worker thread partway through a session. Both look identical
from the user's side — "lyrics just stop" — and both need an app restart. They're submitted
upstream as [PR #17](https://github.com/AtomikkuLabs/VRC-Lyrics/pull/17); if that merges,
these stop being fork-specific.

- **The OSC thread died silently on a transient send failure.** `BaseOSCManager.run()` had no
  exception handling around `client.send_message()`. One `OSError` — on Windows most often
  `WinError 10054` when VRChat briefly isn't listening during a world load — killed the sending
  thread permanently. The app kept running and looked fine; the chatbox just froze on the last
  message forever.
- **The LRC thread died on a lyrics result with no duration.** LRCLIB search results can come
  back with `duration = None`, and `abs(r.duration - duration)` then raised `TypeError`, which
  took the whole service down. This one is not exotic — Numb, Faded and Say So all trigger it.

Both are field-tested: roughly three hours of live use across three machines (one Linux, two
Windows) with no recurrence.

### Lyric offset slider

Settings → **Lyric Timing**, `-2000ms` to `+2000ms` in 50ms steps. Positive values show lyrics
*earlier*. Applies live — no restart, no save button.

Worth knowing how it behaves: with the offset at `0` the app polls once per second exactly like
upstream. Set a non-zero offset and it additionally interpolates position between polls every
250ms, so the offset actually resolves finer than one second. **The number of requests to your
playback provider is unchanged either way**, so there's no added rate-limit risk.

### Linux support

Upstream is Windows-only — `winsdk` is a hard dependency and `playback/windows.py` is imported
at startup. Here that import is lazy, so the app runs anywhere as long as you're not using the
**Windows** playback provider. On Linux, use the **Spotify** provider.

## Features

- 🎵 Shows current Spotify or Windows-detected track
- 📝 Synchronized lyrics display in VRChat Chatbox
- 🎚️ Adjustable lyric timing offset *(fork)*
- 🐧 Runs on Linux *(fork)*
- 🔊 TTS Voice Wizard integration (pre-release v1.6.8.5+)
- 🔌 Supports multiple lyric backends (Spotify, LRCLib)

## Installation

### Windows

1. **Download** `VRCLyrics.exe` from the [latest fork release](https://github.com/SpacyRainbow/VRC-Lyrics/releases/latest).
2. **Run** it. It's a single-file PyInstaller bundle, so the first launch is slow while it unpacks.
3. **Open** the Settings window (⚙️ icon) to begin configuring.
4. **Close** the Settings window (⚙️ icon again) to refresh the app with your changes.

> **SmartScreen will warn you.** These builds are unsigned, and a single-file PyInstaller
> executable is a shape that antivirus heuristics dislike. If that's a dealbreaker — entirely
> reasonable — run from source instead, or use the signed upstream release.

### Linux

1. **Download** `VRCLyrics-linux` from the [latest fork release](https://github.com/SpacyRainbow/VRC-Lyrics/releases/latest).
2. `chmod +x VRCLyrics-linux && ./VRCLyrics-linux`
3. In Settings, set **Playback Provider** to **Spotify** — the Windows provider can't work here.

### Running from source

Works on both platforms and is the option I'd actually recommend if you're comfortable with it.

```bash
git clone https://github.com/SpacyRainbow/VRC-Lyrics.git
cd VRC-Lyrics
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt   # see note below on Linux
.venv/bin/python app.py
```

On Linux, `winsdk` will not install — drop it from the install line, since nothing imports it
unless you select the Windows playback provider:

```bash
.venv/bin/pip install $(grep -v winsdk requirements.txt)
./run-linux.sh
```

## Configuration

### OSC
#### IP Address:
- Default: `127.0.0.1`
#### Port:
- `9000` → VRChat Chatbox (default)
- `4026` → TTS Voice Wizard
  - Requires [TTS Voice Wizard v1.6.8.5](https://github.com/VRCWizard/TTS-Voice-Wizard/releases/v1.6.8.5) or later
  - See [setup instructions](https://ttsvoicewizard.com/docs/MediaIntegration/VRCLyrics)
#### Chatbox Output Format (Port `9000` only)
 - Sends formatted output to the VRChat chatbox.
 - You can customize the output using the following placeholders:
   - `{status}` - Current playback icon (▶️ for playing, ⏸️ for paused)
   - `{name}` - Track name
   - `{artist}` - Main artist (may add `{artists}` in the future if requested)
   - `{mic}` - Microphone emoji for added flair (only shows when lyrics are displayed)
   - `{lyrics}` - Current line of lyrics
 - All text is available and inserted according to your selected output format.
 - Default: `{status} {name} - {artist}\n{mic} {lyrics}`

### Playback Providers
#### Windows
   - Uses the Windows Media Session API to detect any playing audio.
   - **Windows only** — not selectable in a meaningful way on Linux.
   - Limitations:
     - Only syncs from the beginning of a changed track.
     - Scrubbing is not supported.
#### Spotify
   - Connects via Spotify Web API. **This is the provider to use on Linux.**
   - **Requires** a Spotify Developer Application:
     1. Visit the [Spotify Developer Dashboard](https://developer.spotify.com/dashboard)
     2. Create a new app
     3. Add `http://127.0.0.1:5000/callback` as a **Redirect URI**
     4. Copy the **Client ID** into the corresponding field
     5. Once the program starts (by clicking the **⚙️ icon** again to exit settings), approve Spotify request in browser

### Lyric Providers
#### Spotify
  - Fetches lyrics directly from Spotify's internal endpoint.
  - Only compatible with Spotify playback.
  - **Requires** your `sp_dc` cookie (see [Syrics Wiki](https://github.com/akashrchandran/syrics/wiki/Finding-sp_dc)).
  - **Requires** Microsoft Edge at `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`.
     - Most Windows computers will already have this installed by default.
     - **Effectively Windows-only for that reason** — on Linux, use LRCLib.
  - **It will take a few seconds** once starting the program to get Spotify lyrics initially. Be patient.
#### LRCLib
  - Uses the LRCLib open database for lyrics.
  - Works on every platform, no credentials needed. The default here.

### Lyric Timing

*(fork only)* Slider, `-2000ms` to `+2000ms`, 50ms steps. Positive = lyrics appear earlier.
Changes apply immediately. If your lyrics consistently lag the music by a beat, this is the knob.

## Usage

1. Make sure VRChat (or TTS Voice Wizard) is running.
2. Launch the app.
3. If needed, update settings by clicking the **⚙️ icon**, then click it again to refresh the app.
4. Lyrics will automatically display in your VRChat chatbox while music plays.

## Known Issues

- **Fast-paced lyrics** may time out the VRChat chatbox.
  - Check for time-out by opening the VRChat launchpad.
- **Windows builds are unsigned** and will trip SmartScreen (see [Installation](#windows)).
- The screenshots above are upstream's and predate the **Lyric Timing** slider.

## Credits

Everything that makes this app good is [BigAtomikku / AtomikkuLabs](https://github.com/AtomikkuLabs/VRC-Lyrics)'
work — the design, the OSC and lyrics plumbing, the UI. This fork is a handful of patches on
top. If you get use out of it, [support the original author](https://ko-fi.com/bigatomikku).

## License

This project is licensed under the [MIT License](LICENSE).
> **Note:** Versions prior to **2.0.0** included GPLv3-licensed code; all dependencies are MIT as of **v2.0.0**.
