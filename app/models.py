"""
Data models used throughout the DGAE crawler.

These dataclasses represent the core entities exchanged between the
different layers of the application.

The goal is to avoid passing anonymous tuples or dictionaries between
functions, making the code more readable, type-safe, and maintainable.
"""

from dataclasses import dataclass


@dataclass(slots=True, frozen=True)
class Link:
    """
    Represents a hyperlink extracted from an HTML page.

    Attributes
    ----------
    text:
        Human-readable text associated with the hyperlink.

    url:
        Absolute, normalized URL.
    """

    text: str
    url: str


@dataclass(slots=True, frozen=True)
class PdfRecord:
    """
    Represents a discovered PDF document.

    This object contains all information required to write one row to the
    output CSV file.
    """

    category: str
    school_year: str
    section: str
    source_page: str
    resolved_page: str
    pdf_text: str
    pdf_url: str
    resolved_pdf_url: str
