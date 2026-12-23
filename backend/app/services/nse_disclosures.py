
import re

from backend.app.services.nifty50_universe import (
    load_nifty50_universe,
)
from backend.app.services.nse_rss import fetch_nse_feed


# Only the four disclosure categories selected for FINANCEAI.
NSE_DISCLOSURE_FEEDS = {
    "announcements": (
        "https://nsearchives.nseindia.com/content/RSS/"
        "Online_announcements.xml"
    ),
    "annual_reports": (
        "https://nsearchives.nseindia.com/content/RSS/"
        "Annual_Reports.xml"
    ),
    "board_meetings": (
        "https://nsearchives.nseindia.com/content/RSS/"
        "Board_Meetings.xml"
    ),
    "financial_results": (
        "https://nsearchives.nseindia.com/content/RSS/"
        "Financial_Results.xml"
    ),
}


def normalize_company_name(name: str) -> str:
    """
    Normalize company names to improve exact matching.
    """

    normalized = name.lower().replace("&", " and ")

    # Treat common legal suffix variations consistently.
    normalized = re.sub(r"\blimited\b|\bltd\b", " ", normalized)

    # Remove punctuation and normalize whitespace.
    normalized = re.sub(r"[^a-z0-9]+", " ", normalized)

    return " ".join(normalized.split())


def parse_filing_summary(summary: str) -> dict:
    """
    Convert NSE's pipe-separated summary into structured fields.
    """

    fields = {}

    for item in summary.split("|"):
        key, separator, value = item.partition(":")

        if separator:
            normalized_key = re.sub(
                r"[^a-z0-9]+",
                "_",
                key.strip().lower(),
            ).strip("_")

            fields[normalized_key] = value.strip()

    return fields


def build_nifty50_company_lookup() -> dict:
    """
    Build a normalized company-name lookup from the Nifty 50 CSV.
    """

    constituents = load_nifty50_universe()

    return {
        normalize_company_name(stock["company_name"]): stock
        for stock in constituents
    }


def fetch_nifty50_disclosures(category: str) -> dict:
    """
    Retrieve one NSE disclosure feed and retain Nifty 50 companies only.
    """

    if category not in NSE_DISCLOSURE_FEEDS:
        raise ValueError(
            f"Unsupported disclosure category: {category}"
        )

    company_lookup = build_nifty50_company_lookup()

    raw_feed = fetch_nse_feed(
        NSE_DISCLOSURE_FEEDS[category]
    )

    matched_entries = []
    unmatched_entries = []

    for entry in raw_feed["entries"]:

        company_name = entry.get("title", "")
        normalized_name = normalize_company_name(company_name)

        stock = company_lookup.get(normalized_name)

        if stock is None:
            unmatched_entries.append(company_name)
            continue

        matched_entries.append({
            "category": category,
            "company_name": stock["company_name"],
            "symbol": stock["symbol"],
            "published": entry.get("published", ""),
            "link": entry.get("link", ""),
            "entry_id": entry.get("entry_id", ""),
            "filing_details": parse_filing_summary(
                entry.get("summary", "")
            ),
        })

    return {
        "source": raw_feed["source"],
        "category": category,
        "feed_title": raw_feed["feed_title"],
        "total_feed_entries": raw_feed["total_entries"],
        "matched_nifty50_entries": len(matched_entries),
        "unmatched_entries_count": len(unmatched_entries),
        "entries": matched_entries,
        "unmatched_company_names": unmatched_entries,
    }
