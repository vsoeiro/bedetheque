import asyncio
import json
import sys
import os

# Add project root to path
sys.path.append(os.getcwd())

from bedetheque.http.session import BedethequeSession
from bedetheque.db.database import Database
from bedetheque.scraper.revue import RevueScraper

async def main() -> None:
    """
    Test scraping of Bedetheque revues and listing by letter.
    
    Returns
    -------
    None
    """
    url = "https://www.bedetheque.com/revue-Metal-Hurlant.html"
    
    print(f"--- Scraping Revue: {url} ---")
    
    async with BedethequeSession() as session:
        with Database() as db:
            db.init_schema()
            scraper = RevueScraper(session, db)
            
            # Test listing
            print("\n--- Testing listing revues by letter 'M' ---")
            revues_m = await scraper.list_by_letter("M")
            print(f"Found {len(revues_m)} revues starting with 'M'.")

            # Test scraping specific revue
            print(f"\n--- Scraping Revue Details: {url} ---")
            revue = await scraper.scrape(url)
            
            print(f"Parsed revue: {revue.titre}")
            print(f"Editor: {revue.editeur}")
            
            # Check numbers in DB
            cursor = db.connection.cursor()
            cursor.execute("SELECT count(*) FROM revue_numeros WHERE identifiant_revue = ?", ("revue-Metal-Hurlant",))
            count = cursor.fetchone()[0]
            print(f"Saved issues count: {count}")
            
            if count > 0:
                print("\n--- First Issue (424) ---")
                cursor.execute("SELECT * FROM revue_numeros WHERE identifiant = 424")
                first = cursor.fetchone()
                if first:
                    print(f"Issue: {first['numero']}. {first['titre']} (ID: {first['identifiant']})")
                    print(f"Cover: {first['couverture']}")
                    print(f"Created at: {first['cree_le']}")
                    images = json.loads(first['images_supplementaires']) if first['images_supplementaires'] else []
                    print(f"Supplementary images: {len(images)}")
                    for img in images:
                        print(f"  - {img}")
                
                print("\n--- Issue with Summary Images (573) ---")
                cursor.execute("SELECT * FROM revue_numeros WHERE identifiant = 573")
                target = cursor.fetchone()
                if target:
                    print(f"Issue: {target['numero']}. {target['titre']} (ID: {target['identifiant']})")
                    images = json.loads(target['images_supplementaires']) if target['images_supplementaires'] else []
                    print(f"Supplementary images: {len(images)}")
                    for img in images:
                        print(f"  - {img}")
                else:
                    print("Issue 573 not found in DB.")

if __name__ == "__main__":
    if sys.platform == "win32":
        import asyncio
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    
    asyncio.run(main())
