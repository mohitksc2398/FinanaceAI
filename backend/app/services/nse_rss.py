
import requests
import feedparser


def fetch_nse_feed(feed_url: str) -> dict:
    """
    Retrieve and normalize entries from an NSE RSS feed.
    """

    response = requests.get(
        feed_url,
        timeout=20,
        headers={
            "User-Agent": "FINANCEAI-Research/0.1"
        },
    )

    response.raise_for_status()

    parsed_feed = feedparser.parse(response.content)

    if parsed_feed.bozo and not parsed_feed.entries:
        raise ValueError("Unable to parse the NSE RSS feed.")

    entries = []

    for entry in parsed_feed.entries:
        entries.append({
            "title": entry.get("title", ""),
            "link": entry.get("link", ""),
            "published": entry.get("published", ""),
            "summary": entry.get("summary", ""),
            "entry_id": entry.get("id", ""),
        })

    return {
        "source": "NSE",
        "feed_title": parsed_feed.feed.get("title", ""),
        "total_entries": len(entries),
        "entries": entries,
    }
