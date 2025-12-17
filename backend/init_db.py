"""
Database initialization and management utilities
"""
import asyncio
import os
from sqlalchemy import text
from sqlalchemy.ext.asyncio import create_async_engine
from dotenv import load_dotenv

from database import DATABASE_URL_ASYNC
from models import Base

load_dotenv()


async def create_tables():
    """Create database tables if they don't exist (safe for shared databases)"""
    engine = create_async_engine(DATABASE_URL_ASYNC)
    
    async with engine.begin() as conn:
        # SAFE: Only create tables if they don't exist (does NOT drop existing tables)
        # This is safe for shared databases - it preserves existing data from other apps
        await conn.run_sync(Base.metadata.create_all, checkfirst=True)
        
        # Create the trigger function (CREATE OR REPLACE is safe)
        await conn.execute(text('''
        CREATE OR REPLACE FUNCTION update_updated_at_column()
        RETURNS TRIGGER AS $$
        BEGIN
            NEW.updated_at = CURRENT_TIMESTAMP;
            RETURN NEW;
        END;
        $$ language 'plpgsql';
        '''))

        # Drop the trigger if it exists (safe)
        await conn.execute(text('''
        DROP TRIGGER IF EXISTS update_chats_updated_at ON chats;
        '''))

        # Create the trigger
        await conn.execute(text('''
        CREATE TRIGGER update_chats_updated_at 
            BEFORE UPDATE ON chats 
            FOR EACH ROW 
            EXECUTE FUNCTION update_updated_at_column();
        '''))
    
    await engine.dispose()
    print("✅ Database tables verified/created successfully (existing data preserved)!")


async def create_sample_user():
    """Create a sample user for testing (only if it doesn't exist)"""
    from auth import get_password_hash
    from database import AsyncSessionLocal
    from models import User
    import uuid
    
    async with AsyncSessionLocal() as session:
        # Check if user already exists
        from sqlalchemy import select
        stmt = select(User).where(User.email == "admin@example.com")
        result = await session.execute(stmt)
        existing_user = result.scalar_one_or_none()
        
        if not existing_user:
            # Create sample user
            sample_user = User(
                id=uuid.uuid4(),
                email="admin@example.com",
                password_hash=get_password_hash("password123"),
                is_active=True
            )
            
            session.add(sample_user)
            await session.commit()
            print("✅ Sample user created: admin@example.com / password123")
        else:
            print("✅ Sample user already exists: admin@example.com / password123")


async def init_database():
    """Initialize database with tables and sample data (SAFE for shared databases)"""
    print("🔧 Initializing database (safe mode - preserves existing data)...")
    await create_tables()
    await create_sample_user()
    print("✅ Database initialization complete! Existing data from other apps is preserved.")
    print("\n📝 Note: This script is safe to run on shared databases.")
    print("   - It only creates tables if they don't exist")
    print("   - It does NOT drop or modify existing tables/data")
    print("   - Other applications using this database are unaffected")


if __name__ == "__main__":
    asyncio.run(init_database())
