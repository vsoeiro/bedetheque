import asyncio
import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from bedetheque.http import BedethequeSession
from bedetheque.db.database import Database
from bedetheque.scraper.revue import RevueScraper

async def main() -> None:
    """
    Scrape a revue and its issues from bedetheque.com.

    This function initializes a session and database connection,
    configures the schema, and uses the RevueScraper to fetch
    and save data for a target revue URL.

    Returns
    -------
    None
    """
    url = "https://www.bedetheque.com/revue-Ames-Vaillantes.html"
    
    print(f"--- Scraping Revue: {url} ---")
    
    async with BedethequeSession() as session:
        with Database() as db:
            db.init_schema()
            scraper = RevueScraper(session, db)
            
            # Test listing
            print("\n--- Testing listing revues by letter 'A' ---")
            revues_a = await scraper.list_by_letter("A")
            print(f"Found {len(revues_a)} revues starting with 'A'.")
            if revues_a:
                print(f"First item: {revues_a[0].titre} ({revues_a[0].nb_numeros} numéros) -> {revues_a[0].url}")

            # Test scraping specific revue
            print(f"\n--- Scraping Revue Details: {url} ---")
            revue = await scraper.scrape(url)
            
            print(f"Parsed revue: {revue.titre}")
            print(f"Editor: {revue.editeur}")
            print(f"Found {revue.nb_numeros} theoretical issues.")
            
            # Check numbers in DB
            cursor = db.connection.cursor()
            cursor.execute("SELECT count(*) FROM revue_numeros WHERE identifiant_revue = ?", (url,))
            count = cursor.fetchone()[0]
            print(f"Saved issues count: {count}")
            
            if count > 0:
                cursor.execute("SELECT * FROM revue_numeros WHERE identifiant_revue = ? LIMIT 1", (url,))
                first = cursor.fetchone()
                print(f"First issue: {first['numero']}. {first['titre']} (ID: {first['identifiant']})")

if __name__ == "__main__":
    if sys.platform == "win32":
        import asyncio
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.run(main())
