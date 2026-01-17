"""Script to scrape and save series data from bedetheque.com."""

import argparse
import asyncio

from bedetheque.db import Database, SerieRepository
from bedetheque.http import BedethequeSession
from bedetheque.scraper import SerieScraper


async def scrape_serie(url: str, db_path: str = "bedetheque.db") -> None:
    """Scrape series from URL and save to database."""
    with Database(db_path) as db:
        db.init_schema()
        repo = SerieRepository(db)

        async with BedethequeSession() as session:
            scraper = SerieScraper(session)
            serie = await scraper.get_by_url(url)
            repo.save(serie)
            print(f"[OK] Saved: {serie.titre} (ID: {serie.identifiant})")


def main():
    parser = argparse.ArgumentParser(description="Scrape series from bedetheque.com")
    parser.add_argument("url", help="URL of the series page")
    parser.add_argument("--db", default="bedetheque.db", help="Database file path")
    args = parser.parse_args()

    asyncio.run(scrape_serie(args.url, args.db))


if __name__ == "__main__":
    main()
