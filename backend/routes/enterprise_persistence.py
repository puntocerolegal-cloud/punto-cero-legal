"""
Enterprise Persistence Routes — Punto Cero Legal.
Exposes CRUD for enterprise resources (workflows, scheduler, governance, etc.) via MongoDB.
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import JSONResponse
from typing import Any, Dict, Optional
from datetime import datetime
from bson import ObjectId

from models.enterprise_persistence import EnterprisePersistenceCreate, EnterprisePersistenceUpdate
from services.enterprise_persistence_service import EnterprisePersistenceService
from routes.auth import get_current_user


def _serialize(obj: Any) -> Any:
    if isinstance(obj, dict):
        return {k: _serialize(v) for k, v in obj.items() if k != "_id"}
    if isinstance(obj, list):
        return [_serialize(i) for i in obj]
    if isinstance(obj, ObjectId):
        return str(obj)
    if isinstance(obj, datetime):
        return obj.isoformat()
    return obj

router = APIRouter(prefix="/enterprise", tags=["Enterprise Persistence"])


async def get_db():
    from server import db
    return db


async def _get_service(db=Depends(get_db)) -> EnterprisePersistenceService:
    return EnterprisePersistenceService(db=db)


@router.post("/resources", status_code=201)
async def create_resource(
    body: EnterprisePersistenceCreate,
    current_user=Depends(get_current_user),
    service: EnterprisePersistenceService = Depends(_get_service),
):
    if current_user.get("role") not in ("firm_owner", "admin", "superadmin"):
        raise HTTPException(403, "Solo firm_owner o admin pueden crear recursos enterprise")
    user_firm = current_user.get("firm_id") or current_user.get("organization_id")
    if body.firm_id != user_firm and current_user.get("role") not in ("admin", "superadmin"):
        raise HTTPException(403, "No tiene acceso a esta firma")

    try:
        result = await service.create_resource(
            resource_type=body.resource_type,
            firm_id=body.firm_id,
            user_id=current_user.get("user_id") or current_user.get("sub"),
            payload=body.data,
        )
    except ValueError as e:
        raise HTTPException(422, str(e))
    return {"ok": True, "resource": _serialize(result)}


@router.get("/resources/{resource_type}")
async def list_resources(
    resource_type: str,
    firm_id: Optional[str] = Query(None),
    current_user=Depends(get_current_user),
    service: EnterprisePersistenceService = Depends(_get_service),
):
    user_firm = current_user.get("firm_id") or current_user.get("organization_id")
    target_firm = firm_id or user_firm
    if target_firm != user_firm and current_user.get("role") not in ("admin", "superadmin"):
        raise HTTPException(403, "No tiene acceso a esta firma")

    items = await service.list_resources(resource_type=resource_type, firm_id=target_firm)
    return {"ok": True, "items": _serialize(items), "total": len(items)}


@router.get("/resources/{resource_type}/{resource_id}")
async def get_resource(
    resource_type: str,
    resource_id: str,
    current_user=Depends(get_current_user),
    service: EnterprisePersistenceService = Depends(_get_service),
):
    rid = ObjectId(resource_id) if ObjectId.is_valid(resource_id) else resource_id
    item = await service.get_resource(resource_type=resource_type, resource_id=rid)
    if not item:
        raise HTTPException(404, "Recurso no encontrado")
    user_firm = current_user.get("firm_id") or current_user.get("organization_id")
    if item.get("firm_id") != user_firm and current_user.get("role") not in ("admin", "superadmin"):
        raise HTTPException(403, "No tiene acceso a este recurso")
    return {"ok": True, "resource": _serialize(item)}


@router.put("/resources/{resource_type}/{resource_id}")
async def update_resource(
    resource_type: str,
    resource_id: str,
    body: EnterprisePersistenceUpdate,
    current_user=Depends(get_current_user),
    service: EnterprisePersistenceService = Depends(_get_service),
):
    if current_user.get("role") not in ("firm_owner", "admin", "superadmin"):
        raise HTTPException(403, "Solo firm_owner o admin pueden actualizar recursos enterprise")
    rid = ObjectId(resource_id) if ObjectId.is_valid(resource_id) else resource_id
    existing = await service.get_resource(resource_type=resource_type, resource_id=rid)
    if not existing:
        raise HTTPException(404, "Recurso no encontrado")
    user_firm = current_user.get("firm_id") or current_user.get("organization_id")
    if existing.get("firm_id") != user_firm and current_user.get("role") not in ("admin", "superadmin"):
        raise HTTPException(403, "No tiene acceso a este recurso")

    updated = await service.update_resource(
        resource_type=resource_type,
        resource_id=rid,
        updates=body.model_dump(exclude_none=True),
    )
    return {"ok": True, "resource": _serialize(updated)}


@router.delete("/resources/{resource_type}/{resource_id}")
async def delete_resource(
    resource_type: str,
    resource_id: str,
    current_user=Depends(get_current_user),
    service: EnterprisePersistenceService = Depends(_get_service),
):
    if current_user.get("role") not in ("firm_owner", "admin", "superadmin"):
        raise HTTPException(403, "Solo firm_owner o admin pueden eliminar recursos enterprise")
    rid = ObjectId(resource_id) if ObjectId.is_valid(resource_id) else resource_id
    existing = await service.get_resource(resource_type=resource_type, resource_id=rid)
    if not existing:
        raise HTTPException(404, "Recurso no encontrado")
    user_firm = current_user.get("firm_id") or current_user.get("organization_id")
    if existing.get("firm_id") != user_firm and current_user.get("role") not in ("admin", "superadmin"):
        raise HTTPException(403, "No tiene acceso a este recurso")

    deleted = await service.delete_resource(resource_type=resource_type, resource_id=rid)
    if not deleted:
        raise HTTPException(500, "Error al eliminar recurso")
    return {"ok": True, "deleted": True}
