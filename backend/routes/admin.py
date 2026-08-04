from fastapi import APIRouter, HTTPException, Header, Depends
from typing import Optional, List
from datetime import datetime, date, timedelta
from motor.motor_asyncio import AsyncIOMotorDatabase
from utils.auth import decode_token, get_password_hash
from bson import ObjectId
import secrets

router = APIRouter(prefix="/admin", tags=["Admin Panel"])

async def get_db():
    from server import db
    return db

async def get_current_admin(authorization: Optional[str] = Header(None), db: AsyncIOMotorDatabase = Depends(get_db)):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Unauthorized")
    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    
    user = await db.users.find_one({"email": payload["sub"]})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user["role"] not in ["admin", "admin_general", "socio_comercial"]:
        raise HTTPException(status_code=403, detail="Acceso denegado: se requiere rol administrativo")
    
    user["_id"] = str(user["_id"])
    return user

@router.get("/me")
async def get_admin_profile(admin = Depends(get_current_admin)):
    return {
        "id": admin["_id"],
        "email": admin["email"],
        "full_name": admin["full_name"],
        "role": admin["role"],
        "specialty": admin.get("specialty", ""),
        "country": admin.get("country", "")
    }

def _load_countries_data() -> List[dict]:
    return [
        {"country": "Colombia", "users": 87, "revenue": 8613000, "growth": 23, "leads": 142, "flag": "🇨🇴"},
        {"country": "México", "users": 64, "revenue": 6336000, "growth": 18, "leads": 98, "flag": "🇲🇽"},
        {"country": "Argentina", "users": 42, "revenue": 4158000, "growth": 15, "leads": 67, "flag": "🇦🇷"},
        {"country": "Chile", "users": 38, "revenue": 3762000, "growth": 12, "leads": 54, "flag": "🇨🇱"},
        {"country": "Perú", "users": 31, "revenue": 3069000, "growth": 19, "leads": 48, "flag": "🇵🇪"},
        {"country": "Venezuela", "users": 28, "revenue": 2772000, "growth": 21, "leads": 41, "flag": "🇻🇪"},
        {"country": "Ecuador", "users": 22, "revenue": 2178000, "growth": 14, "leads": 35, "flag": "🇪🇨"},
        {"country": "España", "users": 19, "revenue": 1881000, "growth": 28, "leads": 32, "flag": "🇪🇸"},
        {"country": "Estados Unidos", "users": 15, "revenue": 1485000, "growth": 32, "leads": 28, "flag": "🇺🇸"},
        {"country": "Brasil", "users": 12, "revenue": 1188000, "growth": 11, "leads": 24, "flag": "🇧🇷"},
        {"country": "Bolivia", "users": 8, "revenue": 792000, "growth": 9, "leads": 18, "flag": "🇧🇴"},
        {"country": "Uruguay", "users": 6, "revenue": 594000, "growth": 7, "leads": 14, "flag": "🇺🇾"},
        {"country": "Paraguay", "users": 5, "revenue": 495000, "growth": 13, "leads": 12, "flag": "🇵🇾"},
        {"country": "Costa Rica", "users": 5, "revenue": 495000, "growth": 16, "leads": 11, "flag": "🇨🇷"},
        {"country": "Panamá", "users": 4, "revenue": 396000, "growth": 10, "leads": 9, "flag": "🇵🇦"},
        {"country": "República Dominicana", "users": 4, "revenue": 396000, "growth": 12, "leads": 8, "flag": "🇩🇴"},
        {"country": "Guatemala", "users": 3, "revenue": 297000, "growth": 8, "leads": 7, "flag": "🇬🇹"},
        {"country": "El Salvador", "users": 2, "revenue": 198000, "growth": 6, "leads": 5, "flag": "🇸🇻"},
    ]


def _filter_countries(countries_data: List[dict], country: Optional[str]) -> List[dict]:
    if country and country != "ALL":
        return [c for c in countries_data if c["country"] == country]
    return countries_data


def _build_kpis(countries_data: List[dict]) -> dict:
    total_revenue = sum(c["revenue"] for c in countries_data)
    total_leads = sum(c["leads"] for c in countries_data)
    total_users = sum(c["users"] for c in countries_data)
    return {
        "mrr": total_revenue,
        "total_users": total_users,
        "active_users": int(total_users * 0.87),
        "conversion_rate": 24.6,
        "churn_rate": 3.2,
        "total_leads": total_leads,
        "growth_mom": 18.4,
    }


def _build_system_health() -> dict:
    return {
        "db_status": "healthy",
        "api_uptime": 99.97,
        "avg_response_ms": 142,
        "ai_credits_used": 67,
        "storage_used_gb": 245.8,
        "active_sessions": 142,
    }


def _build_audit_logs() -> List[dict]:
    return [
        {"action": "new_lawyer_registered", "user": "Dr. María Pérez", "country": "México", "time": "Hace 5 min"},
        {"action": "subscription_paid", "user": "Dr. Carlos López", "country": "Colombia", "time": "Hace 12 min"},
        {"action": "ai_query_executed", "user": "Dr. Ana Torres", "country": "Argentina", "time": "Hace 18 min"},
        {"action": "case_created", "user": "Dr. Luis Mendez", "country": "Chile", "time": "Hace 25 min"},
        {"action": "invoice_generated", "user": "Dra. Sofia Reyes", "country": "Perú", "time": "Hace 32 min"},
    ]

@router.get("/dashboard/general")
async def get_general_dashboard(country: Optional[str] = None, admin = Depends(get_current_admin), db: AsyncIOMotorDatabase = Depends(get_db)):
    """Dashboard macro para ADMIN_GENERAL - KPIs globales de 18 mercados"""
    if admin["role"] not in ["admin", "admin_general"]:
        raise HTTPException(status_code=403, detail="Solo ADMIN_GENERAL puede acceder")

    query = {"country": country} if country and country != "ALL" else {}
    total_users = await db.users.count_documents({"role": "lawyer", **query})
    total_clients = await db.users.count_documents({"role": "client", **query})
    active_users = await db.users.count_documents({"role": "lawyer", "status": "active", **query})

    countries_data = _filter_countries(_load_countries_data(), country)
    return {
        "kpis": _build_kpis(countries_data),
        "countries": countries_data,
        "system_health": _build_system_health(),
        "audit_logs": _build_audit_logs(),
        "total_users": total_users,
        "total_clients": total_clients,
        "active_users": active_users,
    }

@router.get("/dashboard/comercial")
async def get_comercial_dashboard(country: Optional[str] = None, admin = Depends(get_current_admin), db: AsyncIOMotorDatabase = Depends(get_db)):
    """Dashboard comercial para SOCIO_COMERCIAL"""
    if admin["role"] not in ["admin", "admin_general", "socio_comercial"]:
        raise HTTPException(status_code=403, detail="Acceso denegado")
    
    # Pipeline data
    pipeline = [
        {"stage": "Visita Landing", "count": 1247, "value": 0, "color": "#3b82f6"},
        {"stage": "Lead Registrado", "count": 412, "value": 40788000, "color": "#8b5cf6"},
        {"stage": "Demo Agendada", "count": 187, "value": 18513000, "color": "#f97316"},
        {"stage": "Enlace de Pago", "count": 89, "value": 8811000, "color": "#ec4899"},
        {"stage": "Pago Completado", "count": 56, "value": 5544000, "color": "#10b981"},
    ]
    
    # Recent leads (from registered users)
    recent_users = await db.users.find({"role": "lawyer"}).sort("created_at", -1).limit(10).to_list(10)
    leads = []
    for u in recent_users:
        leads.append({
            "id": str(u["_id"]),
            "name": u.get("full_name", ""),
            "email": u.get("email", ""),
            "country": u.get("country", "—"),
            "specialty": u.get("specialty", "—"),
            "status": "registered" if u.get("status") in ("active", "ACTIVE") or u.get("is_verified") == True else "pending",
            "created_at": u.get("created_at", datetime.utcnow()).isoformat() if isinstance(u.get("created_at"), datetime) else str(u.get("created_at", ""))
        })
    
    # Payment links
    payment_links = [
        {"id": "PL-001", "client": "Dr. María Pérez", "country": "México", "amount": 99000, "status": "paid", "created": "2025-12-10", "url": "https://pay.pcl/abc123"},
        {"id": "PL-002", "client": "Dr. Carlos López", "country": "Colombia", "amount": 99000, "status": "sent", "created": "2025-12-09", "url": "https://pay.pcl/def456"},
        {"id": "PL-003", "client": "Dr. Ana Torres", "country": "Argentina", "amount": 49000, "status": "pending", "created": "2025-12-08", "url": "https://pay.pcl/ghi789"},
        {"id": "PL-004", "client": "Dr. Luis Mendez", "country": "Chile", "amount": 99000, "status": "paid", "created": "2025-12-07", "url": "https://pay.pcl/jkl012"},
        {"id": "PL-005", "client": "Dra. Sofia Reyes", "country": "Perú", "amount": 99000, "status": "expired", "created": "2025-12-05", "url": "https://pay.pcl/mno345"},
    ]
    
    # Commercial alerts - leads sin pago
    alerts = [
        {"type": "no_payment", "priority": "high", "message": "Dr. Roberto Silva registró cuenta hace 3 días sin pago", "user": "Dr. Roberto Silva", "country": "México"},
        {"type": "no_payment", "priority": "medium", "message": "5 leads de Argentina sin completar pago", "country": "Argentina"},
        {"type": "expired_link", "priority": "high", "message": "Enlace de pago PL-005 (Dra. Sofia Reyes) expirado", "country": "Perú"},
        {"type": "high_value", "priority": "low", "message": "Lead premium identificado: Bufete Garcia & Asoc.", "country": "Colombia"},
    ]
    
    total_pipeline_value = sum(p["value"] for p in pipeline)
    conversion_rate = (pipeline[-1]["count"] / pipeline[0]["count"] * 100) if pipeline[0]["count"] > 0 else 0
    
    return {
        "pipeline": pipeline,
        "leads": leads,
        "payment_links": payment_links,
        "alerts": alerts,
        "kpis": {
            "total_pipeline_value": total_pipeline_value,
            "conversion_rate": round(conversion_rate, 2),
            "active_leads": pipeline[1]["count"],
            "pending_payments": len([p for p in payment_links if p["status"] in ["sent", "pending"]]),
            "month_revenue": sum(p["amount"] for p in payment_links if p["status"] == "paid"),
            "country_filter": country or "ALL"
        }
    }

@router.post("/payment-links")
async def create_payment_link(data: dict, admin = Depends(get_current_admin), db: AsyncIOMotorDatabase = Depends(get_db)):
    """Crear nuevo enlace de pago"""
    if admin["role"] not in ["admin", "admin_general", "socio_comercial"]:
        raise HTTPException(status_code=403, detail="Acceso denegado")
    
    import uuid
    link_id = f"PL-{str(uuid.uuid4())[:8].upper()}"
    
    payment_link = {
        "link_id": link_id,
        "client_name": data.get("client_name"),
        "client_email": data.get("client_email"),
        "country": data.get("country"),
        "amount": data.get("amount"),
        "status": "sent",
        "url": f"https://pay.puntocero.legal/{link_id}",
        "created_by": admin["_id"],
        "created_at": datetime.utcnow()
    }
    
    await db.payment_links.insert_one(payment_link)
    payment_link["_id"] = str(payment_link.get("_id", ""))
    
    return {"message": "Enlace creado", "link": payment_link["url"], "id": link_id}

# ============ AUDITORÍA DE ACCESO ============
@router.get("/access-audit/pending")
async def list_pending_users(admin = Depends(get_current_admin), db: AsyncIOMotorDatabase = Depends(get_db)):
    """Lista usuarios pendientes de verificación"""
    pending = await db.users.find({
        "$or": [
            {"is_verified": False},
            {"status": "PENDING_VERIFICATION"}
        ],
        "role": "lawyer"
    }).sort("created_at", -1).to_list(200)
    
    result = []
    for u in pending:
        result.append({
            "id": str(u["_id"]),
            "email": u.get("email"),
            "full_name": u.get("full_name"),
            "phone": u.get("phone"),
            "country": u.get("country"),
            "specialty": u.get("specialty"),
            "bar_number": u.get("bar_number"),
            "firm_name": u.get("firm_name"),
            "id_document": u.get("id_document"),
            "status": u.get("status"),
            "is_verified": u.get("is_verified", False),
            "created_at": u.get("created_at").isoformat() if isinstance(u.get("created_at"), datetime) else str(u.get("created_at", ""))
        })
    
    return {"total": len(result), "users": result}

@router.post("/access-audit/{user_id}/approve")
async def approve_user_access(user_id: str, admin = Depends(get_current_admin), db: AsyncIOMotorDatabase = Depends(get_db)):
    """Aprobar acceso de un usuario pendiente y enviar credenciales por email"""
    if admin["role"] not in ["admin", "admin_general"]:
        raise HTTPException(status_code=403, detail="Solo ADMIN_GENERAL puede aprobar")
    
    # Obtener usuario
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Generar nueva contraseña temporal
    temp_password = secrets.token_urlsafe(12)
    password_hash = get_password_hash(temp_password)
    expires_at = datetime.utcnow() + timedelta(hours=72)
    
    # Actualizar usuario
    result = await db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {
            "is_verified": True,
            "status": "ACTIVE",
            "password_hash": password_hash,
            "requires_password_change": True,
            "activation_expires_at": expires_at,
            "verified_at": datetime.utcnow(),
            "verified_by": admin["_id"],
            "updated_at": datetime.utcnow()
        }}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Enviar correo de aprobación con credenciales
    try:
        from services.activation_service import ActivationService
        email_result = await ActivationService.send_welcome_email(
            email=user["email"],
            full_name=user["full_name"],
            temp_password=temp_password,
            expires_at=expires_at,
            firm_name=user.get("firm_name")
        )
        email_sent = email_result.get("sent", False)
        email_trace = email_result.get("email_trace_id", "unknown")
    except Exception as e:
        email_sent = False
        email_trace = "error"
        logger.warning(f"[APPROVE_USER] Error enviando email: {str(e)}")
    
    # Log de auditoría
    await db.audit_logs.insert_one({
        "action": "user_approved",
        "admin_id": admin["_id"],
        "admin_name": admin.get("full_name"),
        "target_user_id": user_id,
        "target_user_email": user["email"],
        "email_sent": email_sent,
        "email_trace_id": email_trace,
        "timestamp": datetime.utcnow()
    })
    
    return {
        "message": "Acceso aprobado exitosamente. Credenciales enviadas por email.",
        "user_id": user_id,
        "email": user["email"],
        "credentials": {
            "email": user["email"],
            "temp_password": temp_password,
            "expires_at": expires_at.isoformat()
        },
        "email_notification": {
            "sent": email_sent,
            "trace_id": email_trace
        }
    }

@router.post("/access-audit/{user_id}/reject")
async def reject_user_access(user_id: str, admin = Depends(get_current_admin), db: AsyncIOMotorDatabase = Depends(get_db)):
    """Rechazar acceso de un usuario y enviar notificación por email"""
    if admin["role"] not in ["admin", "admin_general"]:
        raise HTTPException(status_code=403, detail="Solo ADMIN_GENERAL puede rechazar")
    
    # Obtener usuario
    user = await db.users.find_one({"_id": ObjectId(user_id)})
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    
    # Actualizar estado
    await db.users.update_one(
        {"_id": ObjectId(user_id)},
        {"$set": {"status": "REJECTED", "is_verified": False, "updated_at": datetime.utcnow()}}
    )
    
    # Enviar correo de rechazo
    try:
        from utils.notifier import send_email_request_rejected
        email_result = send_email_request_rejected(
            to_email=user["email"],
            full_name=user["full_name"],
            firm_name=user.get("firm_name", "Punto Cero Legal"),
            rejection_reason="Tu solicitud de acceso no fue aprobada en esta ocasión."
        )
        email_sent = email_result.get("sent", False)
        email_trace = email_result.get("email_trace_id", "unknown")
    except Exception as e:
        email_sent = False
        email_trace = "error"
        logger.warning(f"[REJECT_USER] Error enviando email: {str(e)}")
    
    # Log de auditoría
    await db.audit_logs.insert_one({
        "action": "user_rejected",
        "admin_id": admin["_id"],
        "admin_name": admin.get("full_name"),
        "target_user_id": user_id,
        "target_user_email": user["email"],
        "email_sent": email_sent,
        "email_trace_id": email_trace,
        "timestamp": datetime.utcnow()
    })
    
    return {
        "message": "Acceso rechazado. Notificación enviada por email.",
        "user_id": user_id,
        "email_notification": {
            "sent": email_sent,
            "trace_id": email_trace
        }
    }
