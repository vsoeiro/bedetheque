import asyncio
import logging
import os
import sys
from sqlalchemy import text
from dotenv import load_dotenv

# Add project root to path
sys.path.append(os.getcwd())

from bedetheque.db.database import Database

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def test_connection():
    """
    Test the connection to Supabase and check if the database is reachable.
    """
    load_dotenv()
    db_url = os.getenv("DATABASE_URL")
    
    if not db_url:
        logger.error("DATABASE_URL not found in .env file.")
        return

    logger.info(f"Testing connection to: {db_url.split('@')[-1]}") # Log host only for security
    
    try:
        db = Database()
        
        # 1. Basic Connection Test
        async with db.engine.connect() as conn:
            result = await conn.execute(text("SELECT version();"))
            row = result.fetchone()
            logger.info(f"Connection successful! PostgreSQL version: {row[0]}")

        # 2. Schema Initialization Test (Migrations)
        logger.info("Initializing schema (creating tables if they don't exist)...")
        await db.init_schema()
        logger.info("Schema initialization completed successfully.")
        
        await db.close()
        logger.info("Database connection closed cleanly.")
        
    except Exception as e:
        logger.error(f"Connection failed: {e}")
        logger.info("\nTips for Supabase Connection:")
        logger.info("1. Verify your DATABASE_URL in .env")
        logger.info("2. For Supabase, ensured you are using the 'Transaction' or 'Session' connection string ports (usually 5432 or 6543)")
        logger.info("3. Check if your IP is allowed in Supabase Database Settings (Network Restrictions)")

if __name__ == "__main__":
    asyncio.run(test_connection())
