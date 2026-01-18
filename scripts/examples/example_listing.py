"""
Example script demonstrating how to use the Listing Scrapers.

This script shows how to fetch lists of series and authors starting with a 
specific letter using `SerieListScraper` and `AuteurListScraper`.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.append(str(Path(__file__).parent.parent))

from bedetheque.http import BedethequeSession
from bedetheque.scraper import SerieListScraper, AuteurListScraper


async def main():
    """
    Fetch and display listings for series and authors.

    Specifically, it:
    1. Fetches series starting with 'T'.
    2. Fetches authors starting with 'H'.
    3. Prints the IDs and names/titles of the first 5 results for each.

    Returns
    -------
    None
    """
    async with BedethequeSession() as session:
        # --- 1. Fetch Series Series ---
        print("--- Fetching Series starting with 'T' ---")
        serie_scraper = SerieListScraper(session)
        
        # Get all series starting with "T"
        series_T = await serie_scraper.get_by_letter("T")
        print(f"Found {len(series_T)} series.")
        
        # Print first 5 results
        for s in series_T[:5]:
            print(f"- [ID: {s.identifiant}] {s.titre}")
            print(f"  URL: {s.url}")

        print("\n" + "="*50 + "\n")

        # --- 2. Fetch Authors ---
        print("--- Fetching Authors starting with 'H' ---")
        auteur_scraper = AuteurListScraper(session)
        
        # Get all authors starting with "H"
        auteurs_H = await auteur_scraper.get_by_letter("H")
        print(f"Found {len(auteurs_H)} authors.")
        
        # Print first 5 results
        for a in auteurs_H[:5]:
            print(f"- [ID: {a.identifiant}] {a.nom}")
            print(f"  URL: {a.url}")


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
