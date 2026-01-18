import asyncio
import logging
import sys
import os
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert

# Add project root to path
sys.path.append(os.getcwd())

from bedetheque.http.session import BedethequeSession
from bedetheque.db.database import Database
from bedetheque.models.jobs import ScrapingJob, EntityType, JobStatus
from bedetheque.scraper.revue import RevueScraper
from bedetheque.parsers.serie import SerieParser # We need index parsers
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def discover_revues(session: BedethequeSession, db: Database):
    logger.info("Discovering Revues...")
    scraper = RevueScraper(session)
    letters = "0ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    
    async with db.get_session() as db_session:
        for letter in letters:
            logger.info(f"Listing revues for letter: {letter}")
            try:
                items = await scraper.list_by_letter(letter)
                for item in items:
                    # Use upsert to avoid duplicates and preserve status if already exists
                    stmt = insert(ScrapingJob).values(
                        url=item.url,
                        entity_type=EntityType.REVUE,
                        status=JobStatus.PENDING,
                        priority=1
                    ).on_conflict_do_nothing(index_elements=['url'])
                    await db_session.execute(stmt)
                await db_session.commit()
            except Exception as e:
                logger.error(f"Error discovering revues for {letter}: {e}")

async def discover_series(session: BedethequeSession, db: Database):
    logger.info("Discovering Series...")
    letters = "0ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    
    async with db.get_session() as db_session:
        for letter in letters:
            logger.info(f"Listing series for letter: {letter}")
            try:
                url = f"https://www.bedetheque.com/liste_series_{letter}.html"
                html = await session.fetch_page(url)
                soup = BeautifulSoup(html, "lxml")
                
                # Extract series links from the index page
                # Based on observation of Bedetheque index pages
                links = soup.select("ul.lista-series li a")
                for link in links:
                    href = link.get("href")
                    if href:
                        if not href.startswith("http"):
                            href = f"https://www.bedetheque.com/{href.lstrip('/')}"
                            
                        stmt = insert(ScrapingJob).values(
                            url=href,
                            entity_type=EntityType.SERIE,
                            status=JobStatus.PENDING,
                            priority=2
                        ).on_conflict_do_nothing(index_elements=['url'])
                        await db_session.execute(stmt)
                await db_session.commit()
            except Exception as e:
                logger.error(f"Error discovering series for {letter}: {e}")

async def discover_auteurs(session: BedethequeSession, db: Database):
    logger.info("Discovering Authors...")
    letters = "0ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    
    async with db.get_session() as db_session:
        for letter in letters:
            logger.info(f"Listing auteurs for letter: {letter}")
            try:
                url = f"https://www.bedetheque.com/liste_auteurs_{letter}.html"
                html = await session.fetch_page(url)
                soup = BeautifulSoup(html, "lxml")
                
                links = soup.select("ul.liste-auteurs li a")
                for link in links:
                    href = link.get("href")
                    if href:
                        if not href.startswith("http"):
                            href = f"https://www.bedetheque.com/{href.lstrip('/')}"
                        
                        stmt = insert(ScrapingJob).values(
                            url=href,
                            entity_type=EntityType.AUTEUR,
                            status=JobStatus.PENDING,
                            priority=3
                        ).on_conflict_do_nothing(index_elements=['url'])
                        await db_session.execute(stmt)
                await db_session.commit()
            except Exception as e:
                logger.error(f"Error discovering authors for {letter}: {e}")

async def main():
    db = Database()
    await db.init_schema()
    
    async with BedethequeSession() as session:
        # Run discovery in sequence to be nice to the server
        await discover_revues(session, db)
        await discover_series(session, db)
        await discover_auteurs(session, db)

if __name__ == "__main__":
    asyncio.run(main())
