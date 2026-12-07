from pydantic import BaseModel


class User(BaseModel):
    user_id: str = "internal"
    full_name: str
    location: str | None = None
