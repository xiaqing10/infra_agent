"""MySQL (mec_monitor) connection — read-only session for project/device data."""
import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from config import settings

logger = logging.getLogger(__name__)

MYSQL_URL = (
    f"mysql+pymysql://{settings.mysql_user}:{settings.mysql_password}"
    f"@{settings.mysql_host}:{settings.mysql_port}/{settings.mysql_database}"
)

mysql_engine = create_engine(MYSQL_URL, pool_pre_ping=True, pool_recycle=3600)
MySQLSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=mysql_engine)
MySQLBase = declarative_base()


def get_mysql_db():
    db = MySQLSessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_mysql_connection() -> bool:
    try:
        with mysql_engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.warning("MySQL connection failed: %s", e)
        return False
