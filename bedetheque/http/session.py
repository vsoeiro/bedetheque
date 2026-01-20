"""Async HTTP session module for the Bedetheque website."""

import asyncio
import os
import logging
from types import TracebackType
from typing import Self

import httpx
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)

class BedethequeSession:
    """Async HTTP client configured for the Bedetheque website.

    This class wraps an httpx.AsyncClient with appropriate headers
    and rate limiting to avoid blocking.
    """

    BASE_URL = "https://www.bedetheque.com"

    DEFAULT_HEADERS = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/131.0.0.0 Safari/537.36"
        ),
        "Accept": (
            "text/html,application/xhtml+xml,application/xml;"
            "q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8"
        ),
        "Accept-Language": "pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7,fr;q=0.6",
        "Accept-Encoding": "gzip, deflate, br",
        "Connection": "keep-alive",
        "Upgrade-Insecure-Requests": "1",
        "Sec-Fetch-Dest": "document",
        "Sec-Fetch-Mode": "navigate",
        "Sec-Fetch-Site": "none",
        "Sec-Fetch-User": "?1",
        "Cache-Control": "max-age=0",
    }

    def __init__(
        self,
        *,
        timeout: float = 30.0,
        follow_redirects: bool = True,
        extra_headers: dict[str, str] | None = None,
    ) -> None:
        """
        Initialize the HTTP session.

        Parameters
        ----------
        timeout : float, optional
            Request timeout in seconds. Default is 30.0.
        follow_redirects : bool, optional
            Whether to follow HTTP redirects. Default is True.
        extra_headers : dict[str, str], optional
            Additional headers to include in requests.
        """
        headers = self.DEFAULT_HEADERS.copy()
        if extra_headers:
            headers.update(extra_headers)

        self._client = httpx.AsyncClient(
            base_url=self.BASE_URL,
            headers=headers,
            timeout=httpx.Timeout(timeout),
            follow_redirects=follow_redirects,
        )
        
        # Rate limiting configuration
        rps = int(os.getenv("REQUESTS_PER_SECOND", "2"))
        self._delay = 1.0 / rps if rps > 0 else 0
        self._semaphore = asyncio.Semaphore(rps if rps > 0 else 1)
        self._last_request_time = 0

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        await self.close()

    async def close(self) -> None:
        """Close the HTTP client and release connections."""
        await self._client.aclose()

    async def get(
        self,
        path: str,
        *,
        params: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """
        Perform a GET request with rate limiting.

        Parameters
        ----------
        path : str
            The URL path to request.
        params : dict[str, str], optional
            Query parameters to include.
        headers : dict[str, str], optional
            Additional headers for this request.

        Returns
        -------
        httpx.Response
            The HTTP response object.
        """
        async with self._semaphore:
            # Simple rhythmic delay to spacing out requests
            await asyncio.sleep(self._delay)

            logger.debug(f"GET {path}")
            return await self._client.get(path, params=params, headers=headers)

    async def post(
        self,
        path: str,
        *,
        data: dict | None = None,
        json: dict | None = None,
        params: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """
        Perform a POST request with rate limiting.

        Parameters
        ----------
        path : str
            The URL path to request.
        data : dict, optional
            Form data to send.
        json : dict, optional
            JSON data to send.
        params : dict[str, str], optional
            Query parameters to include.
        headers : dict[str, str], optional
            Additional headers for this request.

        Returns
        -------
        httpx.Response
            The HTTP response object.
        """
        async with self._semaphore:
            await asyncio.sleep(self._delay)

            logger.debug(f"POST {path}")
            return await self._client.post(
                path, data=data, json=json, params=params, headers=headers
            )

    async def fetch_page(self, path: str) -> str:
        """
        Fetch a page and return its HTML content.

        Parameters
        ----------
        path : str
            The URL path to fetch.

        Returns
        -------
        str
            The HTML content of the page.

        Raises
        ------
        httpx.HTTPStatusError
            If the request fails or returns an error status.
        """
        response = await self.get(path)
        if response.status_code == 404:
            logger.warning(f"Page not found (404): {path}")
            raise httpx.HTTPStatusError("Not Found", request=response.request, response=response)

        response.raise_for_status()
        return response.text

    @property
    def client(self) -> httpx.AsyncClient:
        """Return the underlying httpx client."""
        return self._client
