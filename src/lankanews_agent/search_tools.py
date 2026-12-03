"""Official-domain web search, used only to find candidate pages."""

from dataclasses import asdict, dataclass
from urllib.parse import urlparse

from lankanews_agent.page_reader import ALLOWED_DOMAINS


@dataclass
class SearchHit:
    title: str
    url: str
    snippet: str
    domain: str


def _approved_domain(url: str) -> str | None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or not parsed.hostname:
        return None
    host = parsed.hostname.lower().rstrip(".")
    for domain in ALLOWED_DOMAINS:
        if host == domain or host.endswith("." + domain):
            return host
    return None


def search_official_sources(query: str, max_results: int = 6) -> list[SearchHit]:
    """Search for candidate pages and keep only results on approved domains.

    Search result titles and snippets are leads only. Read the source page
    separately before using it as evidence.
    """
    cleaned_query = query.strip()
    if not cleaned_query:
        raise ValueError("Search query cannot be empty")
    if not 1 <= max_results <= 8:
        raise ValueError("max_results must be between 1 and 8")

    try:
        from ddgs import DDGS
    except ImportError as exc:
        raise RuntimeError('Search needs the optional dependency. Install it with: python -m pip install -e ".[search]"') from exc

    scoped_query = (
        f'(site:srilankateaboard.lk OR site:cbsl.gov.lk OR site:customs.gov.lk) {cleaned_query}'
    )
    try:
        raw_results = DDGS(timeout=10).text(
            scoped_query,
            region="us-en",
            safesearch="moderate",
            max_results=max_results,
        )
    except Exception as exc:
        raise RuntimeError(f"Search provider failed: {exc}") from exc

    hits: list[SearchHit] = []
    for result in raw_results:
        url = str(result.get("href", ""))
        domain = _approved_domain(url)
        if not domain:
            continue
        hits.append(
            SearchHit(
                title=str(result.get("title", "Untitled result")),
                url=url,
                snippet=str(result.get("body", "")),
                domain=domain,
            )
        )
        if len(hits) >= max_results:
            break
    return hits


def hits_as_dicts(hits: list[SearchHit]) -> list[dict[str, str]]:
    return [asdict(hit) for hit in hits]
