"""
Script to recreate the database schema.

This script drops all existing tables and recreates them from scratch.
Use with caution as it will DELETE ALL DATA.

Usage
-----
    uv run python scripts/create_schema.py
"""

import asyncio
import logging
import sys
import os

# Add project root to path
sys.path.insert(0, os.getcwd())

from sqlalchemy import text
from bedetheque.db.database import Database, Base

# Import all models to register them with Base.metadata
# This is required for drop_all and create_all to work correctly
from bedetheque.models import serie, auteur, revue, jobs  # noqa: F401

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)

# Tables to drop (includes old table names that may still exist)
TABLES_TO_DROP = [
    "revue_numero_images",  # Old name
    "revue_issue_images",   # New name
    "revue_numeros",        # Old name
    "revue_issues",         # New name
    "revues",
    "album_infos",
    "album_composants",
    "album_auteurs",
    "albums",
    "serie_tags",
    "tags",
    "infos",
    "series",
    "auteurs",
    "scraping_jobs",
]


async def recreate_schema():
    """Drop all tables and recreate the database schema."""
    db = Database()
    
    logger.warning("Dropping all tables with CASCADE...")
    async with db.engine.begin() as conn:
        for table in TABLES_TO_DROP:
            try:
                await conn.execute(text(f"DROP TABLE IF EXISTS {table} CASCADE"))
                logger.info(f"Dropped table: {table}")
            except Exception as e:
                logger.warning(f"Could not drop {table}: {e}")
    logger.info("All tables dropped.")
    
    logger.info("Recreating schema...")
    await db.init_schema()
    
    await db.close()
    logger.info("Schema recreated successfully!")


if __name__ == "__main__":
    asyncio.run(recreate_schema())


