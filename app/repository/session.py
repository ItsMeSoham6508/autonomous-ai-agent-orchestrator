import os

from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.orm import sessionmaker

load_dotenv()

database_url = URL.create(
    drivername="postgresql+psycopg2",
    database=os.getenv("DB_NAME"),
    username=os.getenv("DB_USER"),
    port=int(os.getenv("DB_PORT")),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
)

engine = create_engine(database_url)
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
