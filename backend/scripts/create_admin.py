from __future__ import annotations

import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings
from app.core.database import close_mongo_connection, connect_to_mongo
from app.core.security import hash_password
from app.models.user import User, UserRole


async def main() -> None:
    settings = get_settings()
    await connect_to_mongo(settings)
    email = os.getenv("ADMIN_EMAIL", "admin@agropilot.local").lower()
    password = os.getenv("ADMIN_PASSWORD", "AdminPassword123")
    full_name = os.getenv("ADMIN_FULL_NAME", "AgroPilot Admin")

    user = await User.find_one(User.email == email)
    if user is None:
        user = User(
            full_name=full_name,
            email=email,
            password_hash=hash_password(password),
            role=UserRole.admin,
            preferred_language="fr",
        )
        await user.insert()
        print(f"Admin created: {email}")
    else:
        user.role = UserRole.admin
        await user.save()
        print(f"Admin role ensured: {email}")
    await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(main())
