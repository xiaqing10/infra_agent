"""REST API — project listing from MySQL mec_monitor."""
import logging
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text
from db_mysql import get_mysql_db, check_mysql_connection

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/projects", tags=["projects"])


@router.get("")
def list_projects(db: Session = Depends(get_mysql_db)):
    """Return distinct project names from physical_machine."""
    if not check_mysql_connection():
        return {"success": False, "projects": [], "message": "MySQL connection unavailable"}
    rows = db.execute(
        text("SELECT DISTINCT project FROM physical_machine WHERE project IS NOT NULL AND project != '' ORDER BY project")
    ).fetchall()
    projects = [row[0] for row in rows]
    return {"success": True, "projects": projects}
