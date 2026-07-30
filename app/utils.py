"""
General utility functions for the DGAE crawler.

This module contains small, reusable helper functions that are independent
of the crawler's business logic. Utilities should be stateless, have no side
effects, and be reusable across multiple modules.
"""

from urllib.parse import urldefrag, urlparse


def normalize_url(url: str) -> str:
    """
    Normalize a URL for consistent comparison and storage.

    The normalization process performs the following steps:

    - Removes leading and trailing whitespace.
    - Removes any URL fragment (the part after '#').
    - Removes a trailing '/' from the path.

    Examples
    --------
    >>> normalize_url("https://example.com/file.pdf#page=2")
    'https://example.com/file.pdf'

    >>> normalize_url("https://example.com/path/")
    'https://example.com/path'

    Parameters
    ----------
    url:
        The URL to normalize.

    Returns
    -------
    str
        The normalized URL.
    """
    cleaned_url, _ = urldefrag(url.strip())

    parsed_url = urlparse(cleaned_url)

    normalized_url = parsed_url._replace(
        path=parsed_url.path.rstrip("/")
    )

    return normalized_url.geturl()