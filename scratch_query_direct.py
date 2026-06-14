import asyncio
from sqlalchemy import text
from database import connection as db_conn

async def main():
    await db_conn.init_db()
    if not db_conn.db_available or db_conn.async_session_factory is None:
        print("DB not available")
        return
        
    async with db_conn.async_session_factory() as session:
        # Run raw select query
        res = await session.execute(text("SELECT id, username, email FROM users"))
        rows = res.all()
        print("Raw users rows count:", len(rows))
        for r in rows:
            print("Row:", r)
            
        # Run duplicate check
        res2 = await session.execute(text("SELECT count(*) FROM users WHERE email = 'demo@example.com'"))
        count = res2.scalar()
        print("Count of demo@example.com:", count)

asyncio.run(main())
