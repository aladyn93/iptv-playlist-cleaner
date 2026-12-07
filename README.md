[readme.md](https://github.com/user-attachments/files/36008072/readme.md)
# IPTV M3U Playlist Checker

A lightweight, multi-threaded Python script that validates IPTV `.m3u` playlists by testing each stream URL in parallel, removing dead or unresponsive channels, and exporting a clean, working `.m3u` playlist.

## Features

- **URL & Local File Support:** Accepts both remote `.m3u` URLs and local `.m3u` file paths.
- **Fast Parallel Checking:** Uses `ThreadPoolExecutor` to test multiple streams simultaneously.
- **Real Stream Validation:** Goes beyond simple HTTP status checks by attempting to read an initial data chunk from each stream.
- **VLC User-Agent Spoofing:** Mimics a VLC Media Player request to avoid blocks from IPTV servers that reject default Python requests.
- **Order Preservation:** Keeps all working channels and their metadata (`#EXTINF`, etc.) in their original playlist order.

## Prerequisites

- **Python 3.7+** installed on your system.
- The `requests` library.

## Installation

1. Clone this repository or download the script:
   ```bash
   git clone https://github.com/aladyn93/iptv-playlist-cleaner.git
   cd iptv-playlist-cleaner
   ```

2. Install the required dependency:
   ```bash
   pip install requests
   ```

## Usage

1. Run the script from your terminal or command prompt:
   ```bash
   python verifica_iptv.py
   ```

2. When prompted, paste the URL of your `.m3u` playlist (or the path to a local `.m3u` file) and press **Enter**:
   ```text
   Introdu URL-ul listei .m3u (sau calea către fișierul local): https://example.com/playlist.m3u
   ```

3. Wait for the script to finish checking all channels. Once complete, the cleaned playlist will be saved in the same directory as `lista_functionala.m3u`.

## Configuration

You can customize the script's behavior by editing the constants at the top of `verifica_iptv.py`:

```python
TIMEOUT = 6          # Seconds to wait for each channel to respond (increase to 8-10 for slow servers)
MAX_WORKERS = 20     # Number of channels checked simultaneously
FISIER_IESIRE = "lista_functionala.m3u"  # Output filename
```

> **Note for Single-Connection IPTV Providers:**  
> If your IPTV provider restricts your account to a single simultaneous connection, set `MAX_WORKERS = 1` (or `2`). Running too many parallel checks on a single-connection account may cause the server to temporarily reject requests and falsely mark working channels as dead.

## Disclaimer

This tool is intended for testing and organizing your own legally obtained IPTV playlists. The author is not responsible for how this script is used or for the content of any third-party playlists.
