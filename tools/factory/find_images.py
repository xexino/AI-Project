"""Find public-domain / CC0 photos on Wikimedia Commons for a factory spec (prints spec-ready JSON lines).

    python tools/factory/find_images.py "Mount St Helens 1980 eruption" [--n 15] [--min-width 1600] [--source commons|nasa|both] [--check]

--source nasa searches NASA's image library (images.nasa.gov: public domain, no rate limit); `both` (default) tries Commons
first and falls back to NASA when Commons answers HTTP 429. --check downloads a small preview of each hit and adds its
mean brightness, share of near-black pixels ("dark") and an image gate ("flags"): skip any image whose flags are not empty
(dark > 60, washed-out, black borders, multi-panel split). Still look at the description: tiny subjects and screenshots need a human eye.

Only files whose Commons licence field says public domain or CC0 are printed, landscape or portrait, at least
--min-width wide. Each line is an `image` object for a spec shot (check the picture itself before using it)."""
import argparse, json, re, sys, urllib.parse, urllib.request

UA = "ODDLIGHT-factory/1.0 (stills documentary engine; public-domain images only)"
API = "https://commons.wikimedia.org/w/api.php?"


def get(params):
    req = urllib.request.Request(API + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def brightness(url: str) -> dict:
    """Mean luma (0-255), % of near-black pixels and an image gate for a small preview; {} when unavailable.

    flags (skip the image when any is set; from watching renders, see factory/QUALITY.md):
      dark          > 60 % near-black pixels (can fail the black-segment QC)
      washed        mean luma > 225 (blown-out frame)
      black-border  > 8 % of columns or rows at an edge are pure black (raw orbiter strips, letterboxing)
      panel-split   a uniform near-white/near-black stripe inside the picture (multi-panel composites)
      flat          luma spread (std dev) < 18: near-blank beige/white/grey frames (f051 watch)"""
    try:
        import io
        from PIL import Image
        req = urllib.request.Request(url, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=40) as r:
            im = Image.open(io.BytesIO(r.read())).convert("L").resize((96, 96))
        h = im.histogram(); n = sum(h)
        luma = round(sum(i * c for i, c in enumerate(h)) / n); dark = round(100 * sum(h[:32]) / n)
        px = im.load(); W = H = 96
        col = [[px[x, y] for y in range(H)] for x in range(W)]
        row = [[px[x, y] for x in range(W)] for y in range(H)]
        black = lambda line: sum(v < 16 for v in line) > 0.9 * len(line)
        def edge_run(lines):
            a = next((i for i, l in enumerate(lines) if not black(l)), len(lines))
            b = next((i for i, l in enumerate(reversed(lines)) if not black(l)), len(lines))
            return max(a, b)
        border = round(100 * max(edge_run(col), edge_run(row)) / W)
        flat = lambda line: (max(line) - min(line) < 12) and (min(line) > 225 or max(line) < 14)
        split = any(flat(col[x]) for x in range(int(W * 0.2), int(W * 0.8))) or any(flat(row[y]) for y in range(int(H * 0.2), int(H * 0.8)))
        mean = sum(i * c for i, c in enumerate(h)) / n
        sd = (sum(c * (i - mean) ** 2 for i, c in enumerate(h)) / n) ** 0.5     # low spread = flat beige/white/grey frame
        flags = [f for f, on in (("dark", dark > 60), ("washed", luma > 225), ("black-border", border > 8), ("panel-split", split),
                                 ("flat", sd < 18)) if on]
        return {"luma": luma, "dark": dark, "border": border, "sd": round(sd), "flags": flags}
    except Exception:
        return {}


def nasa(query: str, n: int, check: bool) -> int:
    """NASA image library (public domain). Prints spec-ready image objects with a direct `url`."""
    u = "https://images-api.nasa.gov/search?" + urllib.parse.urlencode({"q": query, "media_type": "image"})
    with urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": UA}), timeout=40) as r:
        items = json.load(r)["collection"]["items"]
    out = 0
    for it in items[:n]:
        m = it["data"][0]; i = m["nasa_id"]
        row = {"url": f"https://images-assets.nasa.gov/image/{i}/{i}~large.jpg", "license": "Public domain (NASA)",
               "credit": (m.get("center") and f"NASA/{m['center']}") or "NASA", "page": f"https://images.nasa.gov/details/{i}",
               "desc": re.sub(r"\s+", " ", (m.get("title", "") + ": " + m.get("description", "")))[:160]}
        if check:
            row.update(brightness(f"https://images-assets.nasa.gov/image/{i}/{i}~small.jpg"))
        print(json.dumps(row, ensure_ascii=False)); out += 1
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("query"); ap.add_argument("--n", type=int, default=15)
    ap.add_argument("--min-width", type=int, default=1600)
    ap.add_argument("--source", choices=["commons", "nasa", "both"], default="both")
    ap.add_argument("--check", action="store_true", help="add preview brightness (luma, dark %%) to each hit")
    a = ap.parse_args(argv)
    if a.source == "nasa":
        if not nasa(a.query, a.n, a.check):
            print("no NASA results; try other words", file=sys.stderr)
        return
    try:
        r = get({"action": "query", "generator": "search", "gsrsearch": f"{a.query} filetype:bitmap", "gsrnamespace": 6,
             "gsrlimit": 40, "prop": "imageinfo", "iiprop": "size|extmetadata|url", "format": "json"})
    except urllib.error.HTTPError as e:
        if e.code == 429 and a.source == "both":
            print("Commons rate-limited (429): showing NASA image library results instead", file=sys.stderr)
            nasa(a.query, a.n, a.check); return
        raise
    out = 0
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        if not re.search(r"public domain|cc0|^pd", lic, re.I) or ii.get("width", 0) < a.min_width:
            continue
        clean = lambda k: re.sub(r"<[^>]+>|\s+", " ", md.get(k, {}).get("value", "")).strip()[:140]
        row = {"commons": p["title"].removeprefix("File:"), "license": f"Public domain ({lic})" if "cc0" not in lic.lower() else "CC0",
               "credit": clean("Artist") or "unknown", "page": ii.get("descriptionurl"), "size": f"{ii['width']}x{ii['height']}",
               "desc": clean("ImageDescription")}
        if a.check:
            name = urllib.parse.quote(row["commons"].replace(" ", "_"))
            row.update(brightness(f"https://commons.wikimedia.org/wiki/Special:FilePath/{name}?width=120"))
        print(json.dumps(row, ensure_ascii=False))
        out += 1
        if out >= a.n:
            break
    if not out:
        print("no public-domain/CC0 results; try other words", file=sys.stderr)


if __name__ == "__main__":
    main()
