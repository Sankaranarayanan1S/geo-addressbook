import logging
import os

from fastapi import Request
from sqlalchemy import create_engine

from models.address import Base

logger = logging.getLogger(__name__)

DEFAULT_DATABASE_URL = "sqlite:///./addresses.db"


def get_engine(database_url=None):
    url = database_url or os.environ.get("DATABASE_URL", DEFAULT_DATABASE_URL)
    connect_args = {} if "sqlite" not in url else {"check_same_thread": False}
    return create_engine(url, connect_args=connect_args, echo=False)


def create_tables(engine):
    Base.metadata.create_all(bind=engine)
    logger.info("Tables created or already exist.")


def get_db(request: Request):
    SessionLocal = request.app.state.SessionLocal
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()
