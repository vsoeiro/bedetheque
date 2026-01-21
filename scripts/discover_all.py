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
from bedetheque.parsers.serie import SerieParser
from bs4 import BeautifulSoup

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# PostgreSQL has a limit of ~32767 parameters per query
# With 7 fields per row, max ~4600 rows. Use 500 for safety.
BATCH_SIZE = 500


async def batch_insert_jobs(db_session, jobs: list[dict]) -> int:
    """Insert jobs in batches for better performance.
    
    Parameters
    ----------
    db_session
        The database session.
    jobs : list[dict]
        List of job dictionaries with url, entity_type, status, priority.
        
    Returns
    -------
    int
        Number of jobs inserted.
    """
    if not jobs:
        return 0
    
    # Split into batches to avoid PostgreSQL parameter limit
    for i in range(0, len(jobs), BATCH_SIZE):
        batch = jobs[i:i + BATCH_SIZE]
        stmt = insert(ScrapingJob).values(batch).on_conflict_do_nothing(index_elements=['url'])
        await db_session.execute(stmt)
    
    await db_session.commit()
    return len(jobs)


async def discover_revues(session: BedethequeSession, db: Database):
    logger.info("Discovering Revues...")
    scraper = RevueScraper(session)
    letters = "0ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    total_inserted = 0
    
    for letter in letters:
        logger.info(f"Fetching revues for letter: {letter}")
        try:
            items = await scraper.list_by_letter(letter)
            
            if items:
                jobs = [{
                    "url": item.url,
                    "entity_type": EntityType.REVUE,
                    "status": JobStatus.PENDING,
                    "priority": 1
                } for item in items]
                
                async with db.get_session() as db_session:
                    inserted = await batch_insert_jobs(db_session, jobs)
                    total_inserted += inserted
                    logger.info(f"  -> Inserted {inserted} revue jobs for letter {letter}")
        except Exception as e:
            logger.error(f"Error discovering revues for {letter}: {e}")
    
    logger.info(f"Total revue jobs inserted: {total_inserted}")


async def discover_series(session: BedethequeSession, db: Database):
    logger.info("Discovering Series...")
    letters = "0ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    total_inserted = 0
    
    for letter in letters:
        logger.info(f"Fetching series for letter: {letter}")
        try:
            url = f"https://www.bedetheque.com/bandes_dessinees_{letter}.html"
            html = await session.fetch_page(url)
            soup = BeautifulSoup(html, "lxml")
            
            links = soup.select("ul.nav-liste li a")
            jobs = []
            for link in links:
                href = link.get("href")
                if href:
                    if not href.startswith("http"):
                        href = f"https://www.bedetheque.com/{href.lstrip('/')}"
                    
                    jobs.append({
                        "url": href,
                        "entity_type": EntityType.SERIE,
                        "status": JobStatus.PENDING,
                        "priority": 2
                    })
            
            if jobs:
                async with db.get_session() as db_session:
                    inserted = await batch_insert_jobs(db_session, jobs)
                    total_inserted += inserted
                    logger.info(f"  -> Inserted {inserted} series jobs for letter {letter}")
        except Exception as e:
            logger.error(f"Error discovering series for {letter}: {e}")
    
    logger.info(f"Total series jobs inserted: {total_inserted}")


async def discover_auteurs(session: BedethequeSession, db: Database):
    logger.info("Discovering Authors...")
    letters = "0ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    total_inserted = 0
    
    for letter in letters:
        logger.info(f"Fetching auteurs for letter: {letter}")
        try:
            url = f"https://www.bedetheque.com/liste_auteurs_BD_{letter}.html"
            html = await session.fetch_page(url)
            soup = BeautifulSoup(html, "lxml")
            
            links = soup.select("ul.nav-liste li a")
            jobs = []
            for link in links:
                href = link.get("href")
                if href:
                    if not href.startswith("http"):
                        href = f"https://www.bedetheque.com/{href.lstrip('/')}"
                    
                    jobs.append({
                        "url": href,
                        "entity_type": EntityType.AUTEUR,
                        "status": JobStatus.PENDING,
                        "priority": 3
                    })
            
            if jobs:
                async with db.get_session() as db_session:
                    inserted = await batch_insert_jobs(db_session, jobs)
                    total_inserted += inserted
                    logger.info(f"  -> Inserted {inserted} auteur jobs for letter {letter}")
        except Exception as e:
            logger.error(f"Error discovering authors for {letter}: {e}")
    
    logger.info(f"Total auteur jobs inserted: {total_inserted}")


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
