import asyncio
import traceback
from database import connection as db_conn
from database.operations import create_document

async def test():
    # Initialize the DB connection first
    await db_conn.init_db()
    print("DB Available:", db_conn.db_available)
    print("Engine:", db_conn.engine)
    
    try:
        doc = await create_document(
            user_id=1,
            filename="test.pdf",
            content_type="application/pdf",
            chunk_count=10
        )
        print("Doc:", doc)
    except Exception as e:
        print("Direct Exception:")
        traceback.print_exc()

# Since database operations catch exceptions and return None, let's run it with explicit session commits
async def test_explicit():
    from database.models import Document
    if not db_conn.db_available or db_conn.async_session_factory is None:
        print("DB not available for explicit test")
        return
        
    try:
        async with db_conn.async_session_factory() as session:
            doc = Document(user_id=1, filename="test.pdf", content_type="application/pdf", chunk_count=10)
            session.add(doc)
            await session.commit()
            print("Successfully inserted explicitly!")
    except Exception as e:
        print("Explicit Exception:")
        traceback.print_exc()

async def main():
    await test()
    await test_explicit()

asyncio.run(main())
