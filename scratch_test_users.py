import asyncio
from database import connection as db_conn
from sqlalchemy import select
from database.models import User

async def main():
    await db_conn.init_db()
    if not db_conn.db_available or db_conn.async_session_factory is None:
        print("DB not available")
        return
        
    async with db_conn.async_session_factory() as session:
        res = await session.execute(select(User))
        users = res.scalars().all()
        print("Total users in DB:", len(users))
        for u in users:
            print(f"ID: {u.id}, Username: {u.username}, Email: {u.email}")

asyncio.run(main())
