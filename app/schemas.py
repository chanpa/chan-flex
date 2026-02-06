from pydantic import BaseModel
from uuid import UUID


class UserOut(BaseModel):
    id: UUID
    email: str

    class Config:
        orm_mode = True
