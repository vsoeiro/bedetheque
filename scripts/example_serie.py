"""
Script to scrape and save series data from bedetheque.com.

This script fetches information about a specific series from bedetheque.com
using the SerieScraper class and prints the result.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path to allow imports from bedetheque package
sys.path.append(str(Path(__file__).parent.parent))

from bedetheque.http import BedethequeSession
from bedetheque.scraper import SerieScraper


async def main():
    """
    Scrape series data from a specific URL.

    The series's title and ID are printed to the console.
    Edit the `url` variable inside this function to scrape a different series.

    Returns
    -------
    None
    """
    url = "https://www.bedetheque.com/serie-17-BD-Tintin.html"

    print(f"--- Scraping Series with Albums: {url} ---")

    async with BedethequeSession() as session:
        scraper = SerieScraper(session)
        serie = await scraper.get_by_url(url)
        
        print(f"Parsed series: {serie.titre} (ID: {serie.identifiant})")
        print(f"Found {len(serie.albums)} albums.")

        print(serie)

        if len(serie.albums) > 0:
            first = serie.albums[0]
            print(f"First album: {first.numero}. {first.titre} (ID: {first.identifiant})")
            if first.scenario:
                print(f"Scenario: {', '.join([a.nom for a in first.scenario])}")
            if first.editeur:
                print(f"Editeur: {first.editeur}")
            if first.isbn:
                print(f"ISBN: {first.isbn}")


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
