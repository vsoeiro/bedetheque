"""
Script to scrape and save author data from bedetheque.com.

This script fetches information about a specific author from bedetheque.com
using the AuteurScraper class and prints the result.
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path to allow imports from bedetheque package
sys.path.append(str(Path(__file__).parent.parent))

from bedetheque.http import BedethequeSession
from bedetheque.scraper import AuteurScraper


async def main():
    """
    Scrape author data from a specific URL.

    The author's details (name and ID) are printed to the console.
    Edit the `url` variable inside this function to scrape a different author.

    Returns
    -------
    None
    """
    url = "https://www.bedetheque.com/auteur-123-BD-Arleston-Christophe.html"

    print(f"--- Scraping Author: {url} ---")
    
    async with BedethequeSession() as session:
        scraper = AuteurScraper(session)
        auteur = await scraper.get_by_url(url)       
           
        print(f"[OK] {auteur.prenom or ''} {auteur.nom} (ID: {auteur.identifiant})")


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
