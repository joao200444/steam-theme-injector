import gzip
import re
import urllib.request
import zlib
from urllib.parse import urljoin, urlparse

from colors import recolor_css

ALLOWED_HOST_SUFFIXES = (
    "steamstatic.com",
    "steampowered.com",
    "steamcommunity.com",
)
FETCH_TIMEOUT_SECONDS = 15
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
RELATIVE_URL_PATTERN = re.compile(r"url\(\s*(['\"]?)(?!data:|https?:|//|#)([^)'\"]+)\1\s*\)")
CACHE = {}


def is_allowed(url):
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    host = parsed.hostname.lower()
    return any(host == suffix or host.endswith("." + suffix) for suffix in ALLOWED_HOST_SUFFIXES)


def absolutize(css, base):
    return RELATIVE_URL_PATTERN.sub(lambda m: "url(%s%s%s)" % (m.group(1), urljoin(base, m.group(2)), m.group(1)), css)


def decode_body(raw, encoding):
    if encoding == "gzip" or raw[:2] == b"\x1f\x8b":
        raw = gzip.decompress(raw)
    elif encoding == "deflate":
        raw = zlib.decompress(raw)
    return raw.decode("utf-8-sig", errors="strict")


def download(url):
    headers = {"User-Agent": USER_AGENT, "Accept-Encoding": "gzip, deflate"}
    request = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(request, timeout=FETCH_TIMEOUT_SECONDS) as response:
        encoding = (response.headers.get("Content-Encoding") or "").lower()
        return decode_body(response.read(), encoding)


def load_recolored(url):
    if not is_allowed(url):
        return None
    if url in CACHE:
        return CACHE[url]
    try:
        css = recolor_css(absolutize(download(url), url))
    except (OSError, ValueError, zlib.error, EOFError):
        css = None
    CACHE[url] = css
    return css
