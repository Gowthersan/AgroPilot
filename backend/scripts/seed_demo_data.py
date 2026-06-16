from __future__ import annotations

import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.core.config import get_settings
from app.core.database import close_mongo_connection, connect_to_mongo
from app.core.security import hash_password
from app.models.crop import Crop
from app.models.user import User


async def main() -> None:
    settings = get_settings()
    await connect_to_mongo(settings)
    user = await User.find_one(User.email == "morel@example.com")
    if user is None:
        user = User(
            full_name="Morel",
            email="morel@example.com",
            password_hash=hash_password("Password123"),
            location="Libreville",
        )
        await user.insert()
    crop = await Crop.find_one(Crop.user_id == user.user_id, Crop.name == "manioc")
    if crop is None:
        await Crop(user_id=user.user_id, name="manioc", location="Libreville", plot_name="Parcelle demo").insert()
    print("Demo data ready")
    await close_mongo_connection()


if __name__ == "__main__":
    asyncio.run(main())
