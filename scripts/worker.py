import asyncio
import logging
import sys
import os
from datetime import datetime
from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

# Add project root to path
sys.path.append(os.getcwd())

from bedetheque.http.session import BedethequeSession
from bedetheque.db.database import Database
from bedetheque.models.jobs import ScrapingJob, EntityType, JobStatus

# Scrapers and Repos
from bedetheque.scraper.auteur import AuteurScraper
from bedetheque.scraper.serie import SerieScraper
from bedetheque.scraper.revue import RevueScraper
from bedetheque.db.repositories.auteur import AuteurRepository
from bedetheque.db.repositories.serie import SerieRepository
from bedetheque.db.repositories.revue import RevueRepository

from dotenv import load_dotenv

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Load local env vars before reading settings
load_dotenv()

BATCH_SIZE = int(os.getenv("BATCH_SIZE", "200"))
MAX_RETRIES = 3

async def process_batch(session: BedethequeSession, db: Database):
    async with db.get_session() as db_session:
        # 1. Fetch pending jobs
        stmt = (
            select(ScrapingJob)
            .where(ScrapingJob.status == JobStatus.PENDING)
            .order_by(ScrapingJob.priority.asc(), ScrapingJob.created_at.asc())
            .limit(BATCH_SIZE)
            # Use with_for_update to handle concurrent workers if needed
            .with_for_update(skip_locked=True)
        )
        result = await db_session.execute(stmt)
        jobs = result.scalars().all()

        if not jobs:
            logger.info("No pending jobs found.")
            return False

        logger.info(f"Processing batch of {len(jobs)} jobs...")

        # 2. Initialize Repositories
        auteur_repo = AuteurRepository(db_session)
        serie_repo = SerieRepository(db_session)
        revue_repo = RevueRepository(db_session)

        # 3. Initialize Scrapers
        auteur_scraper = AuteurScraper(session, auteur_repo)
        serie_scraper = SerieScraper(session, serie_repo)
        revue_scraper = RevueScraper(session, revue_repo)

        for job in jobs:
            logger.info(f"Processing {job.entity_type} job: {job.url}")
            job.status = JobStatus.RUNNING
            await db_session.commit() # Mark as running early

            try:
                if job.entity_type == EntityType.AUTEUR:
                    await auteur_scraper.get_by_url(job.url)
                elif job.entity_type == EntityType.SERIE:
                    await serie_scraper.get_by_url(job.url)
                elif job.entity_type == EntityType.REVUE:
                    await revue_scraper.scrape(job.url)
                
                job.status = JobStatus.COMPLETED
                job.processed_at = datetime.utcnow()
                logger.info(f"Successfully processed: {job.url}")
            except Exception as e:
                await db_session.rollback() # Rollback immediately to clear aborted transaction
                logger.error(f"Error processing {job.url}: {e}")
                
                job.retries += 1
                job.last_error = str(e)
                if job.retries >= MAX_RETRIES:
                    job.status = JobStatus.FAILED
                else:
                    job.status = JobStatus.PENDING # Retry later
            
            await db_session.commit()
            
        return True

async def main():
    db = Database()
    # Ensure schema is up to date (safe and cheap if tables exist)
    await db.init_schema()
    
    async with BedethequeSession() as session:
        # Run one batch and exit (perfect for GHA)
        has_more = await process_batch(session, db)
        if not has_more:
            logger.info("Work finished for this run.")

if __name__ == "__main__":
    asyncio.run(main())
