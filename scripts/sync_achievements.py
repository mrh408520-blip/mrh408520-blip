from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urljoin, urlparse
from html import escape
from bs4 import BeautifulSoup
import re

base = "https://github.com/mrh408520-blip"
req = Request(base + "?tab=achievements", headers={"User-Agent":"Mozilla/5.0"})
with urlopen(req, timeout=30) as response:
    soup = BeautifulSoup(response.read(), "html.parser")
badges = {}
for a in soup.select('a[href*="achievement="]'):
    img = a.find("img")
    if not img:
        continue
    src = urljoin(base, img.get("src", ""))
    href = urljoin(base, a["href"])
    if urlparse(src).hostname not in ("github.githubassets.com", "github.com") or urlparse(href).hostname != "github.com":
        continue
    name = img.get("alt") or "GitHub achievement"
    badges[href] = f'<a href="{escape(href, quote=True)}"><img src="{escape(src, quote=True)}" width="100" alt="{escape(name, quote=True)}"/></a>'
if not badges:
    raise SystemExit("No public achievements detected; preserving previous README")
p = Path("README.md")
old = p.read_text()
section = '<div align="center">\n\n' + "\n".join(badges.values()) + '\n\n</div>'
pattern = r'(?<=<!-- achievements:start -->).*?(?=<!-- achievements:end -->)'
new, count = re.subn(pattern, lambda _: "\n" + section + "\n", old, flags=re.S)
if count != 1:
    raise SystemExit("Expected exactly one achievements section")
p.write_text(new)
print(f"Detected {len(badges)} public achievements")
