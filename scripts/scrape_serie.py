"""Script to scrape and save series data from bedetheque.com."""

import asyncio
import sys
from pathlib import Path

# Add project root to path to allow imports from bedetheque package
sys.path.append(str(Path(__file__).parent.parent))

from bedetheque.db import Database, SerieRepository
from bedetheque.http import BedethequeSession
from bedetheque.scraper import SerieScraper


async def main():
    """
    Main execution logic for scraping a series.
    Edit the URL below to scrape a different series.
    """
    # Example URL: Tintin (automatically handles __10000 suffix for all albums if configured in scraper/parser)
    url = "https://www.bedetheque.com/serie-17-BD-Tintin.html"
    db_path = "bedetheque.db"

    print(f"--- Scraping Series: {url} ---")

    async with BedethequeSession() as session:
        scraper = SerieScraper(session)
        serie = await scraper.get_by_url(url)
        
        with Database(db_path) as db:
            db.init_schema()
            repo = SerieRepository(db)
            repo.save(serie)
            
        print(f"[OK] Saved: {serie.titre} (ID: {serie.identifiant})")


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
