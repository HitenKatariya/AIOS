import asyncio
import traceback
from database import connection as db_conn
from database.operations import create_user

async def main():
    await db_conn.init_db()
    if not db_conn.db_available or db_conn.async_session_factory is None:
        print("DB not available")
        return
        
    try:
        user = await create_user("demo", "demo@example.com", "demo123")
        print("Created User Result:", user)
        if not user:
            # Let's try explicitly to see the exception
            from database.models import User
            from backend.auth import get_password_hash
            async with db_conn.async_session_factory() as session:
                hashed = get_password_hash("demo123")
                u = User(username="demo", email="demo@example.com", hashed_password=hashed)
                session.add(u)
                await session.commit()
                print("Explicitly created!")
    except Exception as e:
        print("Exception:")
        traceback.print_exc()

asyncio.run(main())
