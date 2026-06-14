import asyncio
import aiosqlite

async def main():
    try:
        async with aiosqlite.connect("data/aios.db") as db:
            async with db.execute("SELECT id, username, email FROM users") as cursor:
                rows = await cursor.fetchall()
                print("SQLite users count:", len(rows))
                for r in rows:
                    print("User:", r)
                    
            async with db.execute("SELECT id, user_id, filename FROM documents") as cursor:
                doc_rows = await cursor.fetchall()
                print("SQLite documents count:", len(doc_rows))
                for r in doc_rows:
                    print("Document:", r)
    except Exception as e:
        print("SQLite Query Error:", e)

asyncio.run(main())
