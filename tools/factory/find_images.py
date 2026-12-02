"""Find public-domain / CC0 photos on Wikimedia Commons for a factory spec (prints spec-ready JSON lines).

    python tools/factory/find_images.py "Mount St Helens 1980 eruption" [--n 15] [--min-width 1600]

Only files whose Commons licence field says public domain or CC0 are printed, landscape or portrait, at least
--min-width wide. Each line is an `image` object for a spec shot (check the picture itself before using it)."""
import argparse, json, re, sys, urllib.parse, urllib.request

UA = "ODDLIGHT-factory/1.0 (stills documentary engine; public-domain images only)"
API = "https://commons.wikimedia.org/w/api.php?"


def get(params):
    req = urllib.request.Request(API + urllib.parse.urlencode(params), headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("query"); ap.add_argument("--n", type=int, default=15)
    ap.add_argument("--min-width", type=int, default=1600)
    a = ap.parse_args(argv)
    r = get({"action": "query", "generator": "search", "gsrsearch": f"{a.query} filetype:bitmap", "gsrnamespace": 6,
             "gsrlimit": 40, "prop": "imageinfo", "iiprop": "size|extmetadata|url", "format": "json"})
    out = 0
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0)):
        ii = (p.get("imageinfo") or [{}])[0]; md = ii.get("extmetadata", {})
        lic = md.get("LicenseShortName", {}).get("value", "")
        if not re.search(r"public domain|cc0|^pd", lic, re.I) or ii.get("width", 0) < a.min_width:
            continue
        clean = lambda k: re.sub(r"<[^>]+>|\s+", " ", md.get(k, {}).get("value", "")).strip()[:140]
        print(json.dumps({"commons": p["title"].removeprefix("File:"), "license": f"Public domain ({lic})" if "cc0" not in lic.lower() else "CC0",
                          "credit": clean("Artist") or "unknown", "page": ii.get("descriptionurl"), "size": f"{ii['width']}x{ii['height']}",
                          "desc": clean("ImageDescription")}, ensure_ascii=False))
        out += 1
        if out >= a.n:
            break
    if not out:
        print("no public-domain/CC0 results; try other words", file=sys.stderr)


if __name__ == "__main__":
    main()
