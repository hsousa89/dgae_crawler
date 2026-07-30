"""
HTTP client used by the DGAE crawler.

This module encapsulates all network communication with the DGAE website.

Responsibilities
----------------
- Configure the requests.Session.
- Configure retry behaviour.
- Apply request delays.
- Handle redirects.
- Handle SSL fallback for legacy URLs.
- Log failed requests.

The rest of the application should never interact directly with the
requests library.
"""

from __future__ import annotations

import logging
import random
import time

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from app.config import (
    REQUEST_DELAY,
    RETRY_ALLOWED_METHODS,
    RETRY_BACKOFF_FACTOR,
    RETRY_STATUS_CODES,
    RETRY_TOTAL,
    TIMEOUT,
    USER_AGENT,
)


logger = logging.getLogger(__name__)


class HttpClient:
    """
    HTTP client responsible for all communication with the DGAE website.

    A single requests.Session is reused for every request in order to
    benefit from connection pooling and improved performance.
    """

    def __init__(self) -> None:
        """Create and configure the underlying HTTP session."""
        self._session = requests.Session()

        self._session.headers.update(
            {
                "User-Agent": USER_AGENT,
            }
        )

        retry = Retry(
            total=RETRY_TOTAL,
            backoff_factor=RETRY_BACKOFF_FACTOR,
            status_forcelist=RETRY_STATUS_CODES,
            allowed_methods=RETRY_ALLOWED_METHODS,
        )

        adapter = HTTPAdapter(
            max_retries=retry,
        )

        self._session.mount(
            "https://",
            adapter,
        )

    def get(self, url: str) -> tuple[str | None, str | None]:
        """
        Download an HTML page.

        Parameters
        ----------
        url:
            URL to request.

        Returns
        -------
        tuple[str | None, str | None]

            Returns:

            (resolved_url, html)

            If the request fails:

            (None, None)
        """

        self._respect_rate_limit()

        try:
            response = self._session.get(
                url,
                timeout=TIMEOUT,
                allow_redirects=True,
                verify=True,
            )

            response.raise_for_status()

            return response.url, response.text

        except requests.exceptions.SSLError:
            return self._retry_without_ssl(url)

        except Exception:
            logger.exception("Failed request: %s", url)

            return None, None

    def _respect_rate_limit(self) -> None:
        """
        Sleep for a random duration between requests.

        This reduces the likelihood of overwhelming the remote server.
        """

        time.sleep(
            random.uniform(
                *REQUEST_DELAY,
            )
        )

    def _retry_without_ssl(
        self,
        url: str,
    ) -> tuple[str | None, str | None]:
        """
        Retry a request without SSL verification.

        This exists solely for compatibility with legacy dgae.mec.pt
        archive pages whose certificates are no longer valid.
        """

        if "dgae.mec.pt" not in url:
            raise

        response = self._session.get(
            url,
            timeout=TIMEOUT,
            allow_redirects=True,
            verify=False,
        )

        response.raise_for_status()

        return response.url, response.text
