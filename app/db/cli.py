import os

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from app.config import DEFAULT_DATABASE_URL

DATABASE_URL = os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)

engine = create_async_engine(DATABASE_URL, echo=False)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False,  # prevents lazy-load errors after commit
)
