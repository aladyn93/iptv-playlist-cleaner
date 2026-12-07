import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- SETTINGS ---
TIMEOUT = 6                       # Seconds to wait per channel (increase to 8-10 if the server is slow)
MAX_WORKERS = 20                  # Number of channels checked in parallel
OUTPUT_FILE = "working_playlist.m3u"

HEADERS = {
    "User-Agent": "VLC/3.0.20 LibVLC/3.0.20",
    "Accept": "*/*"
}

def load_playlist(source):
    if source.startswith("http://") or source.startswith("https://"):
        print("Downloading M3U playlist...")
        r = requests.get(source, headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.text.splitlines()
    else:
        with open(source, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().splitlines()

def parse_m3u(lines):
    channels = []
    header = "#EXTM3U"
    current_metadata = []

    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith("#EXTM3U"):
            header = line
        elif line.startswith("#"):
            current_metadata.append(line)
        else:
            # Stream URL
            channels.append((current_metadata, line))
            current_metadata = []

    return header, channels

def check_channel(index, metadata, url):
    try:
        with requests.get(url, headers=HEADERS, timeout=TIMEOUT, stream=True, allow_redirects=True) as r:
            if r.status_code == 200:
                # Attempt to read a small chunk to confirm the stream actually starts
                for chunk in r.iter_content(chunk_size=1024):
                    if chunk:
                        return index, True, metadata, url
                return index, False, metadata, url
    except Exception:
        pass
    return index, False, metadata, url

def main():
    source = input("Enter the .m3u playlist URL (or local file path): ").strip().strip('"')
    
    try:
        lines = load_playlist(source)
    except Exception as e:
        print(f"Error reading playlist: {e}")
        return

    header, channels = parse_m3u(lines)
    total = len(channels)
    print(f"Found {total} channels. Starting verification...\n")

    working = {}
    checked = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [
            executor.submit(check_channel, i, meta, url)
            for i, (meta, url) in enumerate(channels)
        ]

        for future in as_completed(futures):
            index, ok, meta, url = future.result()
            checked += 1
            if ok:
                working[index] = (meta, url)
            print(f"\rProgress: {checked}/{total} | Working: {len(working)}", end="", flush=True)

    print(f"\n\nDone! {len(working)} out of {total} channels are working.")

    # Save in the original playlist order
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(header + "\n")
        for i in sorted(working.keys()):
            meta, url = working[i]
            for m in meta:
                f.write(m + "\n")
            f.write(url + "\n")

    print(f"Cleaned playlist saved to: {OUTPUT_FILE}")

if __name__ == "__main__":
    main()
