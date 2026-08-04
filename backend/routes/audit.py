"""
Audit Log Routes — Punto Cero Legal Enterprise.
Exposes audit log querying and activity timelines.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional

from services.audit_service import AuditService
from routes.auth import get_current_user

router = APIRouter(prefix="/audit", tags=["Audit Log"])


async def get_db():
    from server import db
    return db


@router.get("/logs")
async def get_audit_logs(
    resource_type: Optional[str] = Query(None),
    resource_id: Optional[str] = Query(None),
    user_id: Optional[str] = Query(None),
    action: Optional[str] = Query(None),
    limit: int = Query(100, ge=1, le=500),
    offset: int = Query(0, ge=0),
    current_user=Depends(get_current_user),
    db=Depends(get_db),
):
    if current_user.get("role") not in ("firm_owner", "admin", "superadmin"):
        raise HTTPException(403, "Solo firm_owner o admin pueden ver audit logs")
    firm_id = current_user.get("firm_id") or current_user.get("organization_id")
    if not firm_id:
        raise HTTPException(400, "No se pudo determinar la firma del usuario")

    logs = await AuditService.get_logs(
        db,
        firm_id=firm_id,
        resource_type=resource_type,
        resource_id=resource_id,
        user_id=user_id,
        action=action,
        limit=limit,
        offset=offset,
    )
    return {"ok": True, "logs": logs, "total": len(logs)}


@router.get("/timeline/{entity_type}/{entity_id}")
async def get_activity_timeline(
    entity_type: str,
    entity_id: str,
    limit: int = Query(50, ge=1, le=200),
    current_user=Depends(get_current_user),
    db=Depends(get_db),
):
    firm_id = current_user.get("firm_id") or current_user.get("organization_id")
    if not firm_id:
        raise HTTPException(400, "No se pudo determinar la firma del usuario")

    timeline = await AuditService.get_activity_timeline(
        db,
        firm_id=firm_id,
        entity_type=entity_type,
        entity_id=entity_id,
        limit=limit,
    )
    return {"ok": True, "timeline": timeline, "total": len(timeline)}


@router.get("/stats")
async def get_audit_stats(
    current_user=Depends(get_current_user),
    db=Depends(get_db),
):
    if current_user.get("role") not in ("firm_owner", "admin", "superadmin"):
        raise HTTPException(403, "Solo firm_owner o admin pueden ver estadísticas de auditoría")
    firm_id = current_user.get("firm_id") or current_user.get("organization_id")
    if not firm_id:
        raise HTTPException(400, "No se pudo determinar la firma del usuario")

    stats = await AuditService.get_stats(db, firm_id=firm_id)
    return {"ok": True, "stats": stats}
