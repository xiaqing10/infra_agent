"""REST API — device listing and sync from MySQL mec_monitor."""
import logging
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import text
from typing import Optional
from db_mysql import get_mysql_db, check_mysql_connection
from models_db import PhysicalMachine, MecDevice

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/devices", tags=["devices"])


@router.get("/physical-machines")
def list_physical_machines(
    project: Optional[str] = Query(None),
    db: Session = Depends(get_mysql_db),
):
    if not check_mysql_connection():
        return {"success": False, "devices": [], "message": "MySQL connection unavailable"}
    q = db.query(PhysicalMachine)
    if project:
        q = q.filter(PhysicalMachine.project == project)
    machines = q.order_by(PhysicalMachine.project_order, PhysicalMachine.name).all()
    return {
        "success": True,
        "devices": [
            {
                "id": m.id,
                "name": m.name,
                "host": m.host,
                "port": m.port or 22,
                "username": m.username,
                "project": m.project,
                "project_order": m.project_order,
                "gpu_info": m.gpu_info,
                "cpu_cores": m.cpu_cores,
                "memory_total_gb": m.memory_total_gb,
                "disk_total_gb": m.disk_total_gb,
                "is_healthy": m.is_healthy,
            }
            for m in machines
        ],
    }


@router.get("/mec-devices")
def list_mec_devices(
    project: Optional[str] = Query(None),
    physical_machine_id: Optional[int] = Query(None),
    db: Session = Depends(get_mysql_db),
):
    if not check_mysql_connection():
        return {"success": False, "devices": [], "message": "MySQL connection unavailable"}
    q = db.query(MecDevice)
    if project:
        q = q.filter(MecDevice.project == project)
    if physical_machine_id is not None:
        q = q.filter(MecDevice.physical_machine_id == physical_machine_id)
    devices = q.order_by(MecDevice.name).all()
    return {
        "success": True,
        "devices": [
            {
                "id": d.id,
                "name": d.name,
                "host": d.host,
                "port": d.port or 22,
                "username": d.username,
                "project": d.project,
                "physical_machine_id": d.physical_machine_id,
                "device_type": d.device_type,
                "ssh_status": d.ssh_status,
                "cpu_usage": d.cpu_usage,
                "mem_usage": d.mem_usage,
            }
            for d in devices
        ],
    }


@router.post("/sync-to-local")
def sync_devices_to_local(db: Session = Depends(get_mysql_db)):
    """Sync physical machines from MySQL into local SQLite systems table."""
    if not check_mysql_connection():
        raise HTTPException(status_code=503, detail="MySQL connection unavailable")

    from db import SessionLocal
    from models_db import System
    import uuid

    machines = db.query(PhysicalMachine).all()
    local_db = SessionLocal()
    try:
        added = 0
        for m in machines:
            if not m.host or not m.username:
                continue
            existing = local_db.query(System).filter(
                System.host == m.host,
                System.username == m.username,
            ).first()
            if existing:
                continue
            sys = System(
                id=str(uuid.uuid4()),
                name=m.name or m.host,
                host=m.host,
                port=m.port or 22,
                username=m.username,
                password=m.password or None,
                description=f"Synced from MySQL project: {m.project}",
                tags=f'["mysql-sync", "{m.project or "unknown"}"]',
            )
            local_db.add(sys)
            added += 1
        local_db.commit()
        return {"success": True, "added": added, "message": f"Synced {added} new system(s) to local DB"}
    finally:
        local_db.close()
