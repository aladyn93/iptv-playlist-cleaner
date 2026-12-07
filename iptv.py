import requests
from concurrent.futures import ThreadPoolExecutor, as_completed

# --- SETĂRI ---
TIMEOUT = 6          # Secunde de așteptare per canal (crește la 8-10 dacă serverul e lent)
MAX_WORKERS = 20     # Câte canale verifică în paralel
FISIER_IESIRE = "lista_functionala.m3u"

HEADERS = {
    "User-Agent": "VLC/3.0.20 LibVLC/3.0.20",
    "Accept": "*/*"
}

def descarca_lista(sursa):
    if sursa.startswith("http://") or sursa.startswith("https://"):
        print("Se descarcă lista M3U...")
        r = requests.get(sursa, headers=HEADERS, timeout=15)
        r.raise_for_status()
        return r.text.splitlines()
    else:
        with open(sursa, "r", encoding="utf-8", errors="ignore") as f:
            return f.read().splitlines()

def parseaza_m3u(linii):
    canale = []
    antet = "#EXTM3U"
    metadate_curente = []

    for linie in linii:
        linie = linie.strip()
        if not linie:
            continue
        if linie.startswith("#EXTM3U"):
            antet = linie
        elif linie.startswith("#"):
            metadate_curente.append(linie)
        else:
            # Este URL-ul stream-ului
            canale.append((metadate_curente, linie))
            metadate_curente = []

    return antet, canale

def verifica_canal(index, metadate, url):
    try:
        with requests.get(url, headers=HEADERS, timeout=TIMEOUT, stream=True, allow_redirects=True) as r:
            if r.status_code == 200:
                # Încearcă să citească un mic pachet de date pentru a confirma că fluxul chiar pornește
                for chunk in r.iter_content(chunk_size=1024):
                    if chunk:
                        return index, True, metadate, url
                return index, False, metadate, url
    except Exception:
        pass
    return index, False, metadate, url

def main():
    sursa = input("Introdu URL-ul listei .m3u (sau calea către fișierul local): ").strip().strip('"')
    
    try:
        linii = descarca_lista(sursa)
    except Exception as e:
        print(f"Eroare la citirea listei: {e}")
        return

    antet, canale = parseaza_m3u(linii)
    total = len(canale)
    print(f"Am găsit {total} canale. Încep verificarea...\n")

    functionale = {}
    verificate = 0

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = [
            executor.submit(verifica_canal, i, meta, url)
            for i, (meta, url) in enumerate(canale)
        ]

        for future in as_completed(futures):
            index, ok, meta, url = future.result()
            verificate += 1
            if ok:
                functionale[index] = (meta, url)
            print(f"\rProgres: {verificate}/{total} | Funcționale: {len(functionale)}", end="", flush=True)

    print(f"\n\nGata! Au rămas {len(functionale)} canale funcționale din {total}.")

    # Salvăm în ordinea originală din listă
    with open(FISIER_IESIRE, "w", encoding="utf-8") as f:
        f.write(antet + "\n")
        for i in sorted(functionale.keys()):
            meta, url = functionale[i]
            for m in meta:
                f.write(m + "\n")
            f.write(url + "\n")

    print(f"Lista curățată a fost salvată în: {FISIER_IESIRE}")

if __name__ == "__main__":
    main()