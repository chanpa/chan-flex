from pydantic import BaseModel


class ProgramCreate(BaseModel):
    name: str
    description: str | None = None
    duration_weeks: int | None = None
