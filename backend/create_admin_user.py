#!/usr/bin/env python3
"""
Create admin user for ITSM CoPilot
Creates a user with email: admin@itsm.com and password: admin
"""

import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import select
from dotenv import load_dotenv
from models import User
from auth import get_password_hash
from database import AsyncSessionLocal

# Load environment variables
load_dotenv()

async def create_admin_user():
    """Create admin user with specified credentials"""
    try:
        admin_email = "admin@itsm.com"
        admin_password = "admin"
        
        async with AsyncSessionLocal() as session:
            # Check if user already exists
            result = await session.execute(
                select(User).where(User.email == admin_email)
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                print(f"✅ Admin user already exists: {admin_email}")
                print("   User ID:", str(existing_user.id))
                print("   Created at:", existing_user.created_at)
                return existing_user
            
            # Create new admin user
            hashed_password = get_password_hash(admin_password)
            admin_user = User(
                email=admin_email,
                password_hash=hashed_password,
                is_active=True
            )
            
            session.add(admin_user)
            await session.commit()
            await session.refresh(admin_user)
            
            print("✅ Admin user created successfully!")
            print(f"   Email: {admin_email}")
            print(f"   Password: {admin_password}")
            print("   User ID:", str(admin_user.id))
            print("   Created at:", admin_user.created_at)
            
            return admin_user
            
    except Exception as e:
        print(f"❌ Failed to create admin user: {e}")
        raise

async def main():
    """Main function"""
    print("🚀 Creating ITSM CoPilot Admin User")
    print("=" * 40)
    
    try:
        admin_user = await create_admin_user()
        print("\n🎉 Admin user setup completed successfully!")
        print("\nYou can now login with these credentials:")
        print("   Email: admin@itsm.com")
        print("   Password: admin")
        
    except Exception as e:
        print(f"\n❌ Setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
