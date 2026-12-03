# Reusable read-only probe. Reads the site address from the SITE env var
# and prints what the site is built like. It changes nothing.
import os, re, requests
from bs4 import BeautifulSoup

BASE = os.environ.get("SITE", "").strip().rstrip("/")
if not BASE.startswith("http"):
    BASE = "https://" + BASE
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/124 Safari/537.36"}
PATHS = ["", "/inventory", "/inventory/", "/used-inventory", "/vehicles", "/cars",
         "/search", "/used-cars", "/robots.txt", "/sitemap.xml", "/feed", "/inventory.json"]

def get(u):
    try:
        return requests.get(u, headers=H, timeout=30)
    except Exception as e:
        print("  ERROR", e); return None

print("Probing", BASE)
for p in PATHS:
    url = BASE + p
    r = get(url)
    if r is None: continue
    print(f"\n=== {url} -> {r.status_code}, {len(r.text)} chars")
    if r.status_code != 200: continue
    t = r.text
    if p == "/robots.txt":
        print(t[:800]); continue
    if p == "/sitemap.xml":
        print(re.findall(r"<loc>(.*?)</loc>", t)[:15]); continue
    soup = BeautifulSoup(t, "html.parser")
    print("  title:", soup.title.string.strip()[:100] if soup.title and soup.title.string else None)
    gen = soup.find("meta", {"name": "generator"})
    print("  generator:", gen.get("content") if gen else None)
    low = t.lower()
    for k in ["dealer.com","dealeron","dealerinspire","carsforsale","dealercenter","wordpress","squarespace","wix","shopify","autotrader","homenet","vauto","cloudflare"]:
        if k in low: print("  hint:", k)
    links = {a["href"] for a in soup.find_all("a", href=True)
             if re.search(r"/(vehicle|inventory|used|detail|vdp)/", a["href"])}
    print("  vehicle-like links:", len(links), sorted(links)[:8])
    imgs = re.findall(r'https?://[^"\')\s]+\.(?:jpg|jpeg|png|webp)', t)
    print("  image urls:", len(imgs), imgs[:4])
    print("  JSON-LD:", "application/ld+json" in low)
