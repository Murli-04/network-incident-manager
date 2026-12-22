from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# Database address. For now we use SQLite, which stores data in a file
# called app.db. Later we will change this to PostgreSQL.
DATABASE_URL = "sqlite:///./app.db"

# Engine = connection to the database.
# check_same_thread is needed only for SQLite with FastAPI.
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# SessionLocal is used to create a new database session for each request.
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)

# Base class. All our table classes will inherit from this.
Base = declarative_base()


# Helper function. FastAPI will call this to give each API request
# its own database session, and close it after the request is done.
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()