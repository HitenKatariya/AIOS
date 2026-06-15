import sys
import os
from sqlalchemy import create_engine, select, text
from sqlalchemy.orm import sessionmaker

# Ensure backend can be imported
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from backend.config import get_settings
from database.models import User, Conversation, Message, Document

def migrate():
    settings = get_settings()
    sqlite_db_path = "./data/aios.db"
    
    if not os.path.exists(sqlite_db_path):
        print(f"SQLite database not found at {sqlite_db_path}. Nothing to migrate.")
        return
        
    print("Connecting to SQLite database...")
    sqlite_engine = create_engine(f"sqlite:///{sqlite_db_path}")
    SQLiteSession = sessionmaker(bind=sqlite_engine)
    sqlite_session = SQLiteSession()
    
    print("Connecting to PostgreSQL database...")
    pg_url = settings.database_url_sync
    print(f"Target PG URL: {pg_url}")
    pg_engine = create_engine(pg_url)
    PgSession = sessionmaker(bind=pg_engine)
    pg_session = PgSession()
    
    # 1. Migrate Users
    print("\n--- Migrating Users ---")
    sqlite_users = sqlite_session.query(User).all()
    print(f"Found {len(sqlite_users)} users in SQLite.")
    
    user_id_map = {}
    for sq_user in sqlite_users:
        # Check if user exists in Postgres by email or username
        existing_user = pg_session.query(User).filter(
            (User.email == sq_user.email) | (User.username == sq_user.username)
        ).first()
        
        if existing_user:
            print(f"User {sq_user.username} ({sq_user.email}) already exists in PG (ID: {existing_user.id}). Mapping ID.")
            user_id_map[sq_user.id] = existing_user.id
        else:
            print(f"Migrating user: {sq_user.username} ({sq_user.email})...")
            # Create a new User object copy
            new_user = User(
                id=sq_user.id,
                username=sq_user.username,
                email=sq_user.email,
                hashed_password=sq_user.hashed_password,
                is_active=sq_user.is_active,
                created_at=sq_user.created_at,
                updated_at=sq_user.updated_at
            )
            pg_session.add(new_user)
            # Flush to database so PostgreSQL generates/handles ID
            pg_session.flush()
            user_id_map[sq_user.id] = new_user.id
            print(f"Migrated user {sq_user.username} (SQLite ID {sq_user.id} -> PG ID {new_user.id})")
            
    pg_session.commit()
    
    # 2. Migrate Conversations
    print("\n--- Migrating Conversations ---")
    sqlite_convs = sqlite_session.query(Conversation).all()
    print(f"Found {len(sqlite_convs)} conversations in SQLite.")
    
    conv_id_map = {}
    for sq_conv in sqlite_convs:
        mapped_user_id = user_id_map.get(sq_conv.user_id)
        if not mapped_user_id:
            print(f"Skipping conversation {sq_conv.id} as user ID {sq_conv.user_id} was not migrated.")
            continue
            
        # Check if conversation already exists in Postgres (by matching user_id, title, and created_at)
        existing_conv = pg_session.query(Conversation).filter(
            Conversation.user_id == mapped_user_id,
            Conversation.title == sq_conv.title,
            Conversation.created_at == sq_conv.created_at
        ).first()
        
        if existing_conv:
            print(f"Conversation '{sq_conv.title}' already exists in PG (ID: {existing_conv.id}). Mapping ID.")
            conv_id_map[sq_conv.id] = existing_conv.id
        else:
            new_conv = Conversation(
                id=sq_conv.id,
                user_id=mapped_user_id,
                title=sq_conv.title,
                created_at=sq_conv.created_at,
                updated_at=sq_conv.updated_at
            )
            pg_session.add(new_conv)
            pg_session.flush()
            conv_id_map[sq_conv.id] = new_conv.id
            print(f"Migrated conversation '{sq_conv.title}' (SQLite ID {sq_conv.id} -> PG ID {new_conv.id})")
            
    pg_session.commit()
    
    # 3. Migrate Messages
    print("\n--- Migrating Messages ---")
    sqlite_msgs = sqlite_session.query(Message).all()
    print(f"Found {len(sqlite_msgs)} messages in SQLite.")
    
    for sq_msg in sqlite_msgs:
        mapped_conv_id = conv_id_map.get(sq_msg.conversation_id)
        if not mapped_conv_id:
            print(f"Skipping message {sq_msg.id} as conversation ID {sq_msg.conversation_id} was not migrated.")
            continue
            
        # Check if message already exists in Postgres (matching conversation, role, content, and created_at)
        existing_msg = pg_session.query(Message).filter(
            Message.conversation_id == mapped_conv_id,
            Message.role == sq_msg.role,
            Message.content == sq_msg.content,
            Message.created_at == sq_msg.created_at
        ).first()
        
        if existing_msg:
            continue
            
        new_msg = Message(
            id=sq_msg.id,
            conversation_id=mapped_conv_id,
            role=sq_msg.role,
            content=sq_msg.content,
            metadata_=sq_msg.metadata_,
            created_at=sq_msg.created_at
        )
        pg_session.add(new_msg)
        print(f"Migrated message {sq_msg.id} to PG Conversation {mapped_conv_id}")
        
    pg_session.commit()
    
    # 4. Migrate Documents
    print("\n--- Migrating Documents ---")
    sqlite_docs = sqlite_session.query(Document).all()
    print(f"Found {len(sqlite_docs)} documents in SQLite.")
    
    for sq_doc in sqlite_docs:
        mapped_user_id = user_id_map.get(sq_doc.user_id)
        if not mapped_user_id:
            print(f"Skipping document {sq_doc.id} as user ID {sq_doc.user_id} was not migrated.")
            continue
            
        # Check if document already exists
        existing_doc = pg_session.query(Document).filter(
            Document.user_id == mapped_user_id,
            Document.filename == sq_doc.filename,
            Document.created_at == sq_doc.created_at
        ).first()
        
        if existing_doc:
            print(f"Document '{sq_doc.filename}' already exists in PG (ID: {existing_doc.id}).")
        else:
            new_doc = Document(
                id=sq_doc.id,
                user_id=mapped_user_id,
                filename=sq_doc.filename,
                content_type=sq_doc.content_type,
                chunk_count=sq_doc.chunk_count,
                created_at=sq_doc.created_at
            )
            pg_session.add(new_doc)
            print(f"Migrated document '{sq_doc.filename}' (SQLite ID {sq_doc.id} -> PG ID {sq_doc.id})")
            
    pg_session.commit()
    
    # 5. Reset primary key sequences in PostgreSQL to prevent ID conflicts on future registrations
    print("\n--- Syncing PostgreSQL Sequence IDs ---")
    for table_name in ["users", "conversations", "messages", "documents"]:
        try:
            seq_name = f"{table_name}_id_seq"
            # Query the max ID
            res = pg_session.execute(text(f"SELECT COALESCE(MAX(id), 0) FROM {table_name}"))
            max_id = res.scalar()
            
            # Reset sequence to start from max_id + 1 for next inserts
            # In PostgreSQL: SELECT setval('seq_name', val, true) sets the sequence's last_value to val, next nextval returns val+1
            if max_id > 0:
                pg_session.execute(text(f"SELECT setval('{seq_name}', {max_id}, true)"))
                print(f"Reset sequence '{seq_name}' to {max_id}")
        except Exception as e:
            print(f"Could not reset sequence for table '{table_name}': {e}")
            
    pg_session.commit()
    
    print("\nMigration completed successfully!")
    sqlite_session.close()
    pg_session.close()

if __name__ == "__main__":
    migrate()
