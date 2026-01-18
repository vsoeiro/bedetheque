"""Script to scrape and save author data from bedetheque.com."""

import asyncio
import sys
from pathlib import Path

# Add project root to path to allow imports from bedetheque package
sys.path.append(str(Path(__file__).parent.parent))

from bedetheque.db import Database, AuteurRepository
from bedetheque.http import BedethequeSession
from bedetheque.scraper import AuteurScraper


async def main():
    """
    Main execution logic for scraping an author.
    Edit the URL below to scrape a different author.
    """
    # Example URL: Arleston, Christophe
    url = "https://www.bedetheque.com/auteur-123-BD-Arleston-Christophe.html"
    db_path = "bedetheque.db"

    print(f"--- Scraping Author: {url} ---")
    
    async with BedethequeSession() as session:
        scraper = AuteurScraper(session)
        auteur = await scraper.get_by_url(url)
        
        with Database(db_path) as db:
            db.init_schema()
            repo = AuteurRepository(db)
            repo.save(auteur)
            
        print(f"[OK] Saved: {auteur.prenom or ''} {auteur.nom} (ID: {auteur.identifiant})")


if __name__ == "__main__":
    if sys.platform == "win32":
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
