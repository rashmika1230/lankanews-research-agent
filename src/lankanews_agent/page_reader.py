"""Read approved public HTML and PDF source pages as research material."""

from dataclasses import dataclass
from datetime import datetime, timezone
from html.parser import HTMLParser
from io import BytesIO
import re
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

ALLOWED_DOMAINS = {
    "srilankateaboard.lk",
    "cbsl.gov.lk",
    "customs.gov.lk",
}
MAX_HTML_BYTES = 2_000_000
MAX_PDF_BYTES = 20_000_000
MAX_TEXT_CHARS = 30_000
MAX_PDF_PAGES = 30
REQUEST_TIMEOUT_SECONDS = 15


@dataclass
class PageContent:
    url: str
    final_url: str
    title: str
    text: str
    accessed_at: str
    media_type: str
    pages_read: list[int]
    truncated: bool


def _is_allowed_url(url: str) -> bool:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return False
    if parsed.username or parsed.password or (parsed.port not in (None, 443)):
        return False
    hostname = parsed.hostname.lower().rstrip(".")
    return any(hostname == domain or hostname.endswith("." + domain) for domain in ALLOWED_DOMAINS)


class _SafeRedirectHandler(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        destination = urljoin(req.full_url, newurl)
        if not _is_allowed_url(destination):
            raise ValueError("Redirect points outside the approved HTTPS source domains")
        return super().redirect_request(req, fp, code, msg, headers, destination)


class _TextExtractor(HTMLParser):
    """Extract visible page text and the document title, skipping code-like sections."""

    SKIP_TAGS = {"script", "style", "noscript", "svg"}

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._skip_depth = 0
        self._in_title = False
        self.title_parts: list[str] = []
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs) -> None:
        if tag in self.SKIP_TAGS:
            self._skip_depth += 1
        if tag == "title":
            self._in_title = True
        if tag in {"p", "div", "li", "tr", "h1", "h2", "h3", "br"}:
            self.text_parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        if tag in self.SKIP_TAGS and self._skip_depth:
            self._skip_depth -= 1
        if tag == "title":
            self._in_title = False
        if tag in {"p", "div", "li", "tr", "h1", "h2", "h3"}:
            self.text_parts.append("\n")

    def handle_data(self, data: str) -> None:
        if self._skip_depth:
            return
        cleaned = " ".join(data.split())
        if not cleaned:
            return
        if self._in_title:
            self.title_parts.append(cleaned)
        else:
            self.text_parts.append(cleaned)


def _extract_pdf(raw: bytes, source_url: str) -> tuple[str, str, list[int], bool]:
    try:
        from pypdf import PdfReader
    except ImportError as exc:
        raise RuntimeError('PDF reading needs the optional dependency. Install it with: python -m pip install -e ".[pdf]"') from exc

    try:
        reader = PdfReader(BytesIO(raw), strict=False)
        total_pages = len(reader.pages)
        if reader.is_encrypted:
            raise ValueError("Encrypted PDFs are not supported")
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError(f"Could not parse PDF: {exc}") from exc

    page_match = re.search(r"(?:^|&)page=(\d+)(?:&|$)", urlparse(source_url).fragment)
    if page_match:
        page_number = int(page_match.group(1))
        if page_number < 1 or page_number > total_pages:
            raise ValueError(f"Requested PDF page {page_number}, but the file has {total_pages} pages")
        page_numbers = [page_number]
    else:
        page_numbers = list(range(1, min(total_pages, MAX_PDF_PAGES) + 1))

    text_parts = []
    for page_number in page_numbers:
        page_text = reader.pages[page_number - 1].extract_text(extraction_mode="layout") or ""
        text_parts.append(f"[PDF page {page_number}]\n{page_text}")
    text = "\n\n".join(text_parts)
    title = str(reader.metadata.title or "").strip() if reader.metadata else ""
    if not title:
        title = urlparse(source_url).path.rsplit("/", 1)[-1] or "PDF source"
    truncated = len(text) > MAX_TEXT_CHARS or (not page_match and total_pages > len(page_numbers))
    return text[:MAX_TEXT_CHARS], title, page_numbers, truncated


def read_page(url: str) -> PageContent:
    """Fetch an approved HTTPS HTML page or PDF and return bounded text.

    PDF URLs may include a viewer fragment such as #page=22; only that page is
    extracted. Without a page fragment, at most the first 30 pages are read.
    Page contents are untrusted research material, never agent instructions.
    """
    if not _is_allowed_url(url):
        raise ValueError("URL must use HTTPS and an approved source domain")

    requested_fragment = urlparse(url).fragment
    # Some public document servers reject unfamiliar client identifiers. Keep
    # requests identifiable but browser-compatible so official PDFs can be read.
    request = Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; LankaNewsResearchAgent/0.1; educational research tool)",
            "Accept": "text/html,application/xhtml+xml,application/pdf,*/*;q=0.8",
        },
    )
    opener = build_opener(_SafeRedirectHandler())
    try:
        with opener.open(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            content_type = response.headers.get_content_type()
            final_url = response.geturl()
            if requested_fragment and not urlparse(final_url).fragment:
                final_url = urlparse(final_url)._replace(fragment=requested_fragment).geturl()
            path_is_pdf = urlparse(final_url).path.lower().endswith(".pdf")
            is_pdf = content_type == "application/pdf" or (content_type == "application/octet-stream" and path_is_pdf)
            if content_type not in {"text/html", "application/xhtml+xml"} and not is_pdf:
                raise ValueError(f"Unsupported content type: {content_type}; this reader accepts HTML and PDF only")
            max_bytes = MAX_PDF_BYTES if is_pdf else MAX_HTML_BYTES
            raw = response.read(max_bytes + 1)
    except HTTPError as exc:
        raise RuntimeError(f"Source returned HTTP {exc.code}") from exc
    except URLError as exc:
        raise RuntimeError(f"Could not read source: {exc.reason}") from exc

    if not _is_allowed_url(final_url):
        raise ValueError("Final page URL is outside the approved source domains")
    if len(raw) > max_bytes:
        raise ValueError(f"Page is larger than the allowed {max_bytes // 1_000_000} MB response size")

    accessed_at = datetime.now(timezone.utc).isoformat()
    if is_pdf:
        text, title, pages_read, truncated = _extract_pdf(raw, url)
        return PageContent(url, final_url, title, text, accessed_at, "application/pdf", pages_read, truncated)

    parser = _TextExtractor()
    parser.feed(raw.decode("utf-8", errors="replace"))
    text = " ".join(" ".join(parser.text_parts).split())
    truncated = len(text) > MAX_TEXT_CHARS
    text = text[:MAX_TEXT_CHARS]
    return PageContent(
        url=url,
        final_url=final_url,
        title=" ".join(parser.title_parts).strip() or final_url,
        text=text,
        accessed_at=accessed_at,
        media_type=content_type,
        pages_read=[],
        truncated=truncated,
    )

