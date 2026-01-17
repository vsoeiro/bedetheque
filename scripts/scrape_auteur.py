"""Script to scrape and save author data from bedetheque.com."""

import argparse
import asyncio

from bedetheque.db import Database, AuteurRepository
from bedetheque.http import BedethequeSession
from bedetheque.scraper import AuteurScraper


async def scrape_auteur(url: str, db_path: str = "bedetheque.db") -> None:
    """Scrape author from URL and save to database."""
    with Database(db_path) as db:
        db.init_schema()
        repo = AuteurRepository(db)

        async with BedethequeSession() as session:
            scraper = AuteurScraper(session)
            auteur = await scraper.get_by_url(url)
            repo.save(auteur)
            print(f"[OK] Saved: {auteur.prenom or ''} {auteur.nom} (ID: {auteur.identifiant})")


def main():
    parser = argparse.ArgumentParser(description="Scrape author from bedetheque.com")
    parser.add_argument("url", help="URL of the author page")
    parser.add_argument("--db", default="bedetheque.db", help="Database file path")
    args = parser.parse_args()

    asyncio.run(scrape_auteur(args.url, args.db))


if __name__ == "__main__":
    main()
