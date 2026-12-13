import re
from html import unescape
from urllib.parse import urldefrag, urljoin, urlparse


def squash(text: str) -> str:
    return " ".join(text.split())


def page_text(html: str) -> str:
    without_code = re.sub(r"(?is)<(script|style|noscript)\b.*?</\1>", " ", html)

    return squash(unescape(re.sub(r"<[^>]+>", " ", without_code)))


def same_site_links(html: str, page_url: str) -> list[str]:
    """Links on the page that stay on the page's own website, without repeats."""
    links: dict[str, None] = {}

    for href in re.findall(r"""(?i)<a\b[^>]*?\bhref=["']([^"']+)["']""", html):
        url = urldefrag(urljoin(page_url, href))[0]

        if urlparse(url).scheme in ("http", "https") and is_same_site(url, page_url):
            links[url] = None

    return list(links)


CONTACT_LINK = re.compile(
    r"(?i)^(mailto:|tel:|https?://(www\.)?(wa\.me|api\.whatsapp\.com|linkedin\.com|x\.com|twitter\.com))"
)


def contact_links(html: str) -> list[str]:
    """Email, phone, WhatsApp, LinkedIn and X links on the page, without repeats."""
    hrefs = re.findall(r"""(?i)<a\b[^>]*?\bhref=["']([^"']+)["']""", html)

    return list(dict.fromkeys(unescape(h).strip() for h in hrefs if CONTACT_LINK.match(h.strip())))


def is_same_site(url: str, other: str) -> bool:
    return _host(url) == _host(other)


def _host(url: str) -> str:
    return urlparse(url).netloc.lower().removeprefix("www.")
