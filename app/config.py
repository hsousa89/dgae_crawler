"""
Configuration for the DGAE crawler.

This module centralizes all configurable values used throughout the
application, including:

- Base URLs
- Landing pages
- File locations
- HTTP settings
- Retry configuration

Keeping configuration separate from the application logic makes the
crawler easier to maintain, test, and customize.
"""

from pathlib import Path

# =============================================================================
# URLs
# =============================================================================

#: Base URL for the DGAE website.
BASE_URL: str = "https://www.dgae.medu.pt"

#: Landing pages for each recruitment category.
LANDING_PAGES: dict[str, str] = {
    "concurso-interno":
        "/informacao-consolidada/concurso-interno",

    "concurso-externo":
        "/informacao-consolidada/concurso-externo",

    "concurso-externo-extraordinario":
        "/informacao-consolidada/concurso-externo-extraordinario",

    "contratacao-inicial":
        "/informacao-consolidada/contratacao-inicial",

    "mobilidade-interna":
        "/informacao-consolidada/mobilidade-interna",

    "reserva-de-recrutamento":
        "/informacao-consolidada/reserva-de-recrutamento",
}


# =============================================================================
# Directories
# =============================================================================

#: Root directory used to store crawler output.
DATA_DIR: Path = Path("data")


# =============================================================================
# Output files
# =============================================================================

CSV_FILE: Path = DATA_DIR / "dgae_pdfs.csv"

DONE_FILE: Path = DATA_DIR / "processed_sections.txt"

FAILED_FILE: Path = DATA_DIR / "failed_urls.csv"

LOG_FILE: Path = DATA_DIR / "crawler.log"


# =============================================================================
# HTTP configuration
# =============================================================================

#: User-Agent sent with every HTTP request.
USER_AGENT: str = "Mozilla/5.0 (DGAE archival crawler)"

#: Timeout (seconds) for every HTTP request.
TIMEOUT: int = 30

#: Minimum and maximum delay between requests.
REQUEST_DELAY: tuple[float, float] = (0.5, 1.5)


# =============================================================================
# Retry configuration
# =============================================================================

#: Number of retries for failed requests.
RETRY_TOTAL: int = 4

#: Exponential backoff factor.
RETRY_BACKOFF_FACTOR: int = 2

#: HTTP status codes that should trigger a retry.
RETRY_STATUS_CODES: tuple[int, ...] = (
    429,
    500,
    502,
    503,
    504,
)

#: HTTP methods eligible for retries.
RETRY_ALLOWED_METHODS: tuple[str, ...] = (
    "GET",
)