"""Async HTTP session module for the Bedetheque website."""

from types import TracebackType
from typing import Self

import httpx


class BedethequeSession:
    """Async HTTP client configured for the Bedetheque website.

    This class wraps an httpx.AsyncClient with appropriate headers
    to simulate a real browser and avoid blocking from the site.

    Example usage:
        async with BedethequeSession() as session:
            response = await session.get("/serie-12345.html")
            print(response.text)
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
            Whether to follow redirects automatically. Default is True.
        extra_headers : dict[str, str] or None, optional
            Additional headers to merge with defaults.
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

    async def __aenter__(self) -> Self:
        """Enter the async context."""
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit the context and close the client."""
        await self.close()

    async def close(self) -> None:
        """Close the HTTP client."""
        await self._client.aclose()

    async def get(
        self,
        path: str,
        *,
        params: dict[str, str] | None = None,
        headers: dict[str, str] | None = None,
    ) -> httpx.Response:
        """
        Perform a GET request.

        Parameters
        ----------
        path : str
            Path relative to the base URL.
        params : dict[str, str] or None, optional
            Query string parameters.
        headers : dict[str, str] or None, optional
            Additional headers for this request.

        Returns
        -------
        httpx.Response
            The HTTP response object.
        """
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
        Perform a POST request.

        Parameters
        ----------
        path : str
            Path relative to the base URL.
        data : dict or None, optional
            Data to send as form-urlencoded.
        json : dict or None, optional
            Data to send as JSON.
        params : dict[str, str] or None, optional
            Query string parameters.
        headers : dict[str, str] or None, optional
            Additional headers for this request.

        Returns
        -------
        httpx.Response
            The HTTP response object.
        """
        return await self._client.post(
            path, data=data, json=json, params=params, headers=headers
        )

    async def fetch_page(self, path: str) -> str:
        """
        Fetch a page and return its HTML content.

        Parameters
        ----------
        path : str
            Path relative to the base URL.

        Returns
        -------
        str
            HTML content of the page.

        Raises
        ------
        httpx.HTTPStatusError
            If the response indicates an HTTP error.
        """
        response = await self.get(path)
        response.raise_for_status()
        return response.text

    @property
    def client(self) -> httpx.AsyncClient:
        """Direct access to the httpx client for advanced operations."""
        return self._client
