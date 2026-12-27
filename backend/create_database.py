"""Create the PostgreSQL database named in DATABASE_URL if it does not exist."""
import psycopg
from sqlalchemy.engine import make_url

from app import config

url = make_url(config.DATABASE_URL)
with psycopg.connect(
    host=url.host, port=url.port or 5432, user=url.username, password=url.password,
    dbname="postgres", autocommit=True,
) as connection:
    exists = connection.execute("SELECT 1 FROM pg_database WHERE datname = %s", [url.database]).fetchone()
    if not exists:
        connection.execute(psycopg.sql.SQL("CREATE DATABASE {}").format(psycopg.sql.Identifier(url.database)))
    print(f"Database '{url.database}' is ready")
