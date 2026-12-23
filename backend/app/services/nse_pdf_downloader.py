
import re
from pathlib import Path
from urllib.parse import urlparse

import requests


PROJECT_ROOT = Path(__file__).resolve().parents[3]

DOCUMENT_DIRECTORY = (
    PROJECT_ROOT / "data" / "raw" / "real_documents"
)

ALLOWED_HOSTS = {
    "nsearchives.nseindia.com",
}

MAX_DOWNLOAD_SIZE = 25 * 1024 * 1024


def download_nse_pdf(pdf_url: str) -> dict:
    """
    Download and validate a PDF hosted on the official NSE archive.
    """

    parsed_url = urlparse(pdf_url)

    if parsed_url.scheme != "https":
        raise ValueError("Only HTTPS PDF URLs are allowed.")

    if parsed_url.hostname not in ALLOWED_HOSTS:
        raise ValueError("PDF host is not an approved NSE archive.")

    filename = Path(parsed_url.path).name

    if not filename.lower().endswith(".pdf"):
        raise ValueError("The NSE attachment is not a PDF.")

    filename = re.sub(r"[^A-Za-z0-9._-]", "_", filename)

    DOCUMENT_DIRECTORY.mkdir(
        parents=True,
        exist_ok=True,
    )

    destination = DOCUMENT_DIRECTORY / filename

    if destination.exists():
        return {
            "status": "already_downloaded",
            "filename": filename,
            "file_path": str(destination),
        }

    temporary_path = destination.with_suffix(".pdf.part")
    downloaded_size = 0

    try:
        with requests.get(
            pdf_url,
            timeout=(10, 30),
            stream=True,
            headers={
                "User-Agent": "FINANCEAI-Research/0.1"
            },
        ) as response:

            response.raise_for_status()

            final_host = urlparse(response.url).hostname

            if final_host not in ALLOWED_HOSTS:
                raise ValueError(
                    "NSE PDF redirected to an unapproved host."
                )

            content_length = response.headers.get(
                "Content-Length"
            )

            if content_length and int(content_length) > MAX_DOWNLOAD_SIZE:
                raise ValueError("PDF exceeds the 25 MB limit.")

            with temporary_path.open("wb") as output_file:

                for chunk in response.iter_content(
                    chunk_size=64 * 1024
                ):
                    if not chunk:
                        continue

                    downloaded_size += len(chunk)

                    if downloaded_size > MAX_DOWNLOAD_SIZE:
                        raise ValueError(
                            "PDF exceeds the 25 MB limit."
                        )

                    output_file.write(chunk)

        with temporary_path.open("rb") as downloaded_file:
            signature = downloaded_file.read(5)

        if signature != b"%PDF-":
            raise ValueError(
                "Downloaded content is not a valid PDF."
            )

        temporary_path.replace(destination)

        return {
            "status": "downloaded",
            "filename": filename,
            "file_path": str(destination),
            "size_bytes": downloaded_size,
        }

    except Exception:
        temporary_path.unlink(missing_ok=True)
        raise
