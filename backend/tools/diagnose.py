"""Diagnostic tools for MEC devices — CPU, memory, disk, processes, events."""
import json
import logging
from typing import Any, Dict, Optional

from ssh_toolkit import ssh_toolkit

logger = logging.getLogger(__name__)


def diagnose_system_resources(host: str, username: str, password: Optional[str] = None, port: int = 22) -> Dict[str, Any]:
    """Connect to a host and collect CPU, memory, disk, and uptime."""
    conn = ssh_toolkit.connect(host, username, password=password, port=port)
    if not conn.get("success"):
        return {"success": False, "error": conn.get("message", "Connection failed")}
    cid = conn["connection_id"]
    try:
        cpu = ssh_toolkit.execute_command(cid, "top -bn1 | grep 'Cpu(s)' | head -1")
        mem = ssh_toolkit.execute_command(cid, "free -h | grep Mem")
        disk = ssh_toolkit.execute_command(cid, "df -h / | tail -1")
        uptime = ssh_toolkit.execute_command(cid, "uptime -p")
        return {
            "success": True,
            "cpu": cpu.get("stdout", "").strip(),
            "memory": mem.get("stdout", "").strip(),
            "disk": disk.get("stdout", "").strip(),
            "uptime": uptime.get("stdout", "").strip(),
        }
    finally:
        ssh_toolkit.disconnect(cid)


def diagnose_supervisor_processes(host: str, username: str, password: Optional[str] = None, port: int = 22) -> Dict[str, Any]:
    """Check supervisorctl status on the remote host."""
    conn = ssh_toolkit.connect(host, username, password=password, port=port)
    if not conn.get("success"):
        return {"success": False, "error": conn.get("message", "Connection failed")}
    cid = conn["connection_id"]
    try:
        result = ssh_toolkit.execute_command(cid, "supervisorctl status 2>/dev/null || echo 'supervisor not found'")
        return {"success": True, "processes": result.get("stdout", "").strip()}
    finally:
        ssh_toolkit.disconnect(cid)


def diagnose_disk_usage(host: str, username: str, password: Optional[str] = None, port: int = 22) -> Dict[str, Any]:
    """Show disk usage for all mounted filesystems."""
    conn = ssh_toolkit.connect(host, username, password=password, port=port)
    if not conn.get("success"):
        return {"success": False, "error": conn.get("message", "Connection failed")}
    cid = conn["connection_id"]
    try:
        result = ssh_toolkit.execute_command(cid, "df -h | grep -v tmpfs | grep -v overlay")
        return {"success": True, "disk_usage": result.get("stdout", "").strip()}
    finally:
        ssh_toolkit.disconnect(cid)


def diagnose_network(host: str, username: str, password: Optional[str] = None, port: int = 22) -> Dict[str, Any]:
    """Check network interfaces and routing."""
    conn = ssh_toolkit.connect(host, username, password=password, port=port)
    if not conn.get("success"):
        return {"success": False, "error": conn.get("message", "Connection failed")}
    cid = conn["connection_id"]
    try:
        ip_addr = ssh_toolkit.execute_command(cid, "ip addr show 2>/dev/null || ifconfig")
        route = ssh_toolkit.execute_command(cid, "ip route show 2>/dev/null || route -n")
        return {
            "success": True,
            "interfaces": ip_addr.get("stdout", "").strip(),
            "routing": route.get("stdout", "").strip(),
        }
    finally:
        ssh_toolkit.disconnect(cid)


def diagnose_gpu(host: str, username: str, password: Optional[str] = None, port: int = 22) -> Dict[str, Any]:
    """Check NVIDIA GPU status if available."""
    conn = ssh_toolkit.connect(host, username, password=password, port=port)
    if not conn.get("success"):
        return {"success": False, "error": conn.get("message", "Connection failed")}
    cid = conn["connection_id"]
    try:
        result = ssh_toolkit.execute_command(cid, "nvidia-smi --query-gpu=name,temperature.gpu,memory.used,memory.total,utilization.gpu --format=csv,noheader 2>/dev/null || echo 'nvidia-smi not found'")
        return {"success": True, "gpu_info": result.get("stdout", "").strip()}
    finally:
        ssh_toolkit.disconnect(cid)
