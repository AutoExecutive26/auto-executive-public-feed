# Read-only deep probe of one dealer inventory page. Changes nothing.
import os, re, json, requests
from bs4 import BeautifulSoup

BASE = os.environ.get("SITE", "").strip().rstrip("/")
if not BASE.startswith("http"):
    BASE = "https://" + BASE
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}

def get(u):
    try:
        return requests.get(u, headers=H, timeout=40)
    except Exception as e:
        print("ERROR", u, e); return None

# Try a few addresses and show the status code of each (a 403 = blocked).
r = None
for path in ["/inventory/", "/inventory", ""]:
    rr = get(BASE + path)
    if rr is None:
        continue
    print(f"{BASE + path} -> HTTP {rr.status_code} | server: {rr.headers.get('Server')} | {len(rr.text)} chars")
    if rr.status_code != 200:
        print("   reply starts:", " ".join(rr.text[:200].split()))
    elif r is None and path != "":
        r = rr
if r is None:
    print("\nNo inventory page loaded - stopping here.")
    raise SystemExit(0)
t = r.text
soup = BeautifulSoup(t, "html.parser")

print("\n--- result count text ---")
for m in re.findall(r"Results?\s*[\d,]+\s*-\s*[\d,]+\s*of\s*[\d,]+", t)[:2]:
    print(m)

print("\n--- JSON-LD blocks ---")
lds = soup.find_all("script", {"type": "application/ld+json"})
print("count:", len(lds))
for s in lds[:3]:
    print((s.string or "")[:1500]); print("...")

print("\n--- detail links ---")
det = []
for a in soup.find_all("a", href=True):
    if "/details/" in a["href"] or "/vehicle" in a["href"]:
        det.append(a["href"])
det = list(dict.fromkeys(det))
print("unique detail links:", len(det), det[:6])

print("\n--- pagination links ---")
pg = [a["href"] for a in soup.find_all("a", href=True) if re.search(r"page=|/page/|[?&]p=", a["href"])]
print(list(dict.fromkeys(pg))[:10])

print("\n--- one vehicle block (HTML) ---")
i = t.find("/details/")
if i > 0:
    print(t[max(0, i-1200): i+2200])

print("\n--- vehicle photo urls on listing ---")
imgs = [u for u in re.findall(r'https?://[^"\')\s]+\.(?:jpg|jpeg|png|webp)', t) if "480x360" in u or "/images/" not in u]
print(len(imgs), imgs[:6])

if det:
    d = BASE + det[0] if det[0].startswith("/") else det[0]
    r2 = get(d)
    print("\n=== detail page", d, "->", r2.status_code if r2 else None)
    if r2:
        t2 = r2.text
        s2 = BeautifulSoup(t2, "html.parser")
        print("title:", s2.title.string.strip()[:120] if s2.title and s2.title.string else None)
        photos = list(dict.fromkeys(re.findall(r'https?://cdn\d*\.carsforsale\.com/[^"\')\s]+\.(?:jpg|jpeg)', t2)))
        print("photo urls on detail:", len(photos), photos[:8])
        for s in s2.find_all("script", {"type": "application/ld+json"})[:2]:
            print((s.string or "")[:1200])
