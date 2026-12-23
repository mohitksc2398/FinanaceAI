
import csv
from pathlib import Path


# Resolve the project root independently of the terminal's working directory.
PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_CSV_PATH = (
    PROJECT_ROOT / "data" / "reference" / "nifty50_constituents.csv"
)

EXPECTED_CONSTITUENT_COUNT = 50


def load_nifty50_universe(
    csv_path: Path = DEFAULT_CSV_PATH,
) -> list[dict]:
    """
    Load and validate the Nifty 50 constituent reference data.
    """

    if not csv_path.exists():
        raise FileNotFoundError(
            f"Nifty 50 constituent file not found: {csv_path}"
        )

    constituents = []

    with csv_path.open(
        mode="r",
        encoding="utf-8-sig",
        newline="",
    ) as csv_file:

        reader = csv.DictReader(csv_file)

        required_columns = {
            "Company Name",
            "Industry",
            "Symbol",
            "Series",
            "ISIN Code",
        }

        if not reader.fieldnames or not required_columns.issubset(
            set(reader.fieldnames)
        ):
            raise ValueError(
                "Nifty 50 CSV is missing required columns."
            )

        for row in reader:
            company = row["Company Name"].strip()
            symbol = row["Symbol"].strip()
            industry = row["Industry"].strip()
            series = row["Series"].strip()
            isin = row["ISIN Code"].strip()

            if not all([company, symbol, industry, series, isin]):
                raise ValueError(
                    "Nifty 50 CSV contains an incomplete record."
                )

            constituents.append({
                "company_name": company,
                "industry": industry,
                "symbol": symbol,
                "series": series,
                "isin": isin,
            })

    symbols = [
        constituent["symbol"]
        for constituent in constituents
    ]

    if len(constituents) != EXPECTED_CONSTITUENT_COUNT:
        raise ValueError(
            f"Expected {EXPECTED_CONSTITUENT_COUNT} constituents, "
            f"but found {len(constituents)}."
        )

    if len(symbols) != len(set(symbols)):
        raise ValueError(
            "Duplicate stock symbols found in Nifty 50 CSV."
        )

    return constituents
