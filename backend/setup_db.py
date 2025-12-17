#!/usr/bin/env python3
"""
Interactive database setup script for ITSM CoPilot
This script will help you configure the database connection and initialize tables.
"""

import os
import asyncio
import getpass
from sqlalchemy import create_engine, text
from sqlalchemy.ext.asyncio import create_async_engine
from dotenv import load_dotenv, set_key
from models import Base
from auth import get_password_hash
from database import AsyncSessionLocal

# Load environment variables
load_dotenv()

def update_env_file(db_password: str):
    """Update the .env file with the correct database password"""
    env_file = ".env"
    
    # Update both database URLs
    sync_url = f"postgresql://postgres:{db_password}@localhost:5432/itsm_copilot"
    async_url = f"postgresql+asyncpg://postgres:{db_password}@localhost:5432/itsm_copilot"
    
    set_key(env_file, "DATABASE_URL", sync_url)
    set_key(env_file, "DATABASE_URL_ASYNC", async_url)
    
    print(f"✅ Updated {env_file} with database credentials")

async def test_connection(db_password: str) -> bool:
    """Test the database connection"""
    try:
        async_url = f"postgresql+asyncpg://postgres:{db_password}@localhost:5432/itsm_copilot"
        engine = create_async_engine(async_url)
        
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"✅ Database connection successful!")
            print(f"   PostgreSQL version: {version}")
            
        await engine.dispose()
        return True
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False

async def create_tables():
    """Create all database tables"""
    try:
        from database import async_engine
        
        async with async_engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        
        print("✅ Database tables created successfully!")
        
    except Exception as e:
        print(f"❌ Failed to create tables: {e}")
        raise

async def create_sample_user():
    """Create a sample user for testing"""
    try:
        from models import User
        
        async with AsyncSessionLocal() as session:
            # Check if user already exists
            from sqlalchemy import select
            result = await session.execute(
                select(User).where(User.email == "admin@example.com")
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print("✅ Sample user already exists: admin@example.com")
                return
            
            # Create new user
            hashed_password = get_password_hash("password123")
            sample_user = User(
                email="admin@example.com",
                password_hash=hashed_password
            )
            
            session.add(sample_user)
            await session.commit()
            
            print("✅ Sample user created successfully!")
            print("   Email: admin@example.com")
            print("   Password: password123")
            
    except Exception as e:
        print(f"❌ Failed to create sample user: {e}")
        raise

async def main():
    """Main setup function"""
    print("🚀 ITSM CoPilot Database Setup")
    print("=" * 40)
    
    # Get PostgreSQL password
    print("\n📋 PostgreSQL Configuration")
    db_password = getpass.getpass("Enter PostgreSQL password for user 'postgres': ")
    
    # Test connection
    print("\n🔍 Testing database connection...")
    if not await test_connection(db_password):
        print("\n❌ Setup failed. Please check your PostgreSQL installation and password.")
        return
    
    # Update .env file
    print("\n📝 Updating configuration...")
    update_env_file(db_password)
    
    # Reload environment variables
    load_dotenv(override=True)
    
    # Create tables
    print("\n🏗️  Creating database tables...")
    await create_tables()
    
    # Create sample user
    print("\n👤 Creating sample user...")
    await create_sample_user()
    
    print("\n✅ Database setup completed successfully!")
    print("\n🎉 You can now start the FastAPI server with:")
    print("   python main.py")
    print("\n🔗 Frontend connection:")
    print("   Your React app should be able to connect to the API at http://localhost:8000")

if __name__ == "__main__":
    asyncio.run(main())
