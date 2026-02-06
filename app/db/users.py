from sqlalchemy.exc import IntegrityError
from uuid import uuid4, UUID
from app.models import User
from app.exceptions import UserAlreadyExists


def create_user(
    database,
    *,
    email: str
) -> User:
    normalized_email = email.strip().lower()
    user = User(
        id=uuid4(),
        email=normalized_email,
    )

    database.add(user)

    try:
        database.commit()
    except IntegrityError:
        database.rollback()
        raise UserAlreadyExists(f"User with email {email} already exists")
    
    database.refresh(user)
    return user


def get_user(user_id: UUID, database) -> User:
    return database.query(User).filter(User.id == user_id).first()