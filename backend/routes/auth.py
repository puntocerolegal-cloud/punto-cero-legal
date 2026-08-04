from fastapi import APIRouter, HTTPException, Depends, Header, status
from typing import List, Optional
from datetime import datetime, timedelta
import logging
import os
import secrets
from motor.motor_asyncio import AsyncIOMotorDatabase
from models.user import UserCreate, User, UserLogin, UserResponse
from utils.auth import get_password_hash, verify_password, create_access_token, decode_token
from utils import notifier
from bson import ObjectId
from constants.verticals import get_verticals_for_source, get_profile_type_for_role, RegistrationSource

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/auth", tags=["Authentication"])

# Dependency to get database
async def get_db():
    from server import db
    return db


async def get_current_user(
    authorization: Optional[str] = Header(None),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Resuelve el usuario autenticado desde el JWT Bearer token."""
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="No autenticado")
    token = authorization.replace("Bearer ", "")
    payload = decode_token(token)
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")
    user = await db.users.find_one({"email": payload["sub"]})
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")
    # Tenant estable para el scoping de datos (cases/clients exigen organization_id):
    # organización explícita, o la firma, o el id propio (tenant personal).
    # Mismo criterio que ya inyecta el token; no cambia orgs ya asignadas.
    if not user.get("organization_id"):
        user["organization_id"] = user.get("firm_id") or str(user.get("_id"))
    return user


async def get_current_admin(
    authorization: Optional[str] = Header(None),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Verifica que el usuario autenticado es un administrador."""
    user = await get_current_user(authorization, db)
    admin_roles = ["admin", "admin_general", "socio_comercial"]
    if user.get("role") not in admin_roles:
        raise HTTPException(status_code=403, detail="Acceso denegado: solo administradores")
    return user


@router.get("/me")
async def get_me(current = Depends(get_current_user)):
    """Devuelve el estado actual del usuario autenticado (fuente de verdad).
    Útil para sincronizar is_verified tras la aprobación admin."""
    return {
        "id": str(current["_id"]),
        "email": current["email"],
        "full_name": current.get("full_name"),
        "role": current["role"],
        "status": current.get("status", "PENDING_VERIFICATION"),
        "is_verified": bool(current.get("is_verified", False)),
        "requires_password_change": bool(current.get("requires_password_change", False)),
        "firm_id": current.get("firm_id"),
        "country": current.get("country"),
        "specialty": current.get("specialty"),
        "phone": current.get("phone"),
        "bar_number": current.get("bar_number"),
        "firm_name": current.get("firm_name"),
        "id_document": current.get("id_document"),
        "organizationId": current.get("organizationId"),
        # ========== NUEVO: Campos de identidad universal Punto Cero System ==========
        "active_verticals": current.get("active_verticals", ["one"]),
        "profile_type": current.get("profile_type", "person"),
        "registration_source": current.get("registration_source"),
        # ==========================================================================
    }


@router.get("/_smtp_egress_diag")
async def _smtp_egress_diag():
    """DIAGNÓSTICO TEMPORAL (revertir tras validar).
    Prueba egress TCP crudo (socket.create_connection, lo mismo que usa smtplib)
    desde el entorno de Render hacia puertos SMTP y HTTPS de control.
    Demuestra objetivamente si Render bloquea la salida SMTP (587/465/25)."""
    import socket
    targets = [
        ("smtp.gmail.com", 587), ("smtp.gmail.com", 465), ("smtp.gmail.com", 25),
        ("smtp.gmail.com", 443), ("google.com", 443), ("api.resend.com", 443),
    ]
    results = {}
    for host, port in targets:
        key = f"{host}:{port}"
        try:
            s = socket.create_connection((host, port), timeout=10)
            s.close()
            results[key] = "OPEN"
        except Exception as e:  # noqa: BLE001
            results[key] = f"{type(e).__name__}: {e}"
    return {
        "egress_test": results,
        "smtp_env": {
            "SMTP_HOST": os.environ.get("SMTP_HOST"),
            "SMTP_PORT": os.environ.get("SMTP_PORT"),
            "SMTP_USER_set": bool(os.environ.get("SMTP_USER")),
            "SMTP_PASS_len": len(os.environ.get("SMTP_PASS") or ""),
            "SMTP_FROM": os.environ.get("SMTP_FROM"),
        },
    }


@router.post("/register", response_model=dict, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Registro público de usuario con activación oficial
    
    FLUJO OFICIAL DE ACTIVACIÓN:
    1. Para roles admin: activación inmediata (sin contraseña temporal)
    2. Para abogados/firmas: contraseña temporal + email de bienvenida + estado PENDING_VERIFICATION
    3. Alerta a admin para aprobación manual
    """
    from services.activation_service import ActivationService
    
    # Check if user exists
    existing_user = await db.users.find_one({"email": user_data.email})
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Este correo ya está registrado"
        )
    
    # Auto-verified solo para roles administrativos
    if user_data.role in ["admin", "admin_general", "socio_comercial"]:
        # FLUJO ADMIN: activación inmediata sin contraseña temporal
        user_dict = user_data.model_dump(exclude={"password"})
        user_dict["password_hash"] = get_password_hash(user_data.password)
        user_dict["created_at"] = datetime.utcnow()
        user_dict["updated_at"] = datetime.utcnow()
        user_dict["status"] = "ACTIVE"
        user_dict["is_verified"] = True
        user_dict["requires_password_change"] = False
        user_dict["ready_for_onboarding"] = True
        # ========== NUEVO: Identidad universal ==========
        user_dict["active_verticals"] = get_verticals_for_source(RegistrationSource.LEGAL)
        user_dict["profile_type"] = get_profile_type_for_role(user_data.role)
        user_dict["registration_source"] = RegistrationSource.LEGAL
        # ================================================
        
        result = await db.users.insert_one(user_dict)
        user_dict["_id"] = str(result.inserted_id)
        
        access_token = create_access_token(data={"sub": user_data.email, "role": user_data.role})
        
        return {
            "access_token": access_token,
            "token_type": "bearer",
            "user": {
                "id": user_dict["_id"],
                "email": user_dict["email"],
                "full_name": user_dict["full_name"],
                "role": user_dict["role"],
                "status": user_dict["status"],
                "is_verified": user_dict["is_verified"],
                # ========== NUEVO: Incluir en respuesta ==========
                "active_verticals": user_dict["active_verticals"],
                "profile_type": user_dict["profile_type"],
                "registration_source": user_dict["registration_source"]
                # ================================================
            }
        }
    else:
        # FLUJO ADMISIÓN: crear usuario PENDIENTE sin credenciales
        # Las credenciales se envían solo cuando el admin aprueba la solicitud
        from utils.auth import get_password_hash
        
        user_dict = {
            "email": user_data.email,
            "full_name": user_data.full_name,
            "password_hash": get_password_hash(secrets.token_urlsafe(32)),  # Hash aleatorio, nunca se usa
            "role": user_data.role,
            "phone": user_data.phone,
            "country": user_data.country,
            "specialty": user_data.specialty,
            "bar_number": user_data.bar_number,
            "firm_name": user_data.firm_name,
            "id_document": user_data.id_document,
            "status": "PENDING_VERIFICATION",
            "is_verified": False,
            "requires_password_change": True,  # Forzará cambio de contraseña al primer login
            "activation_expires_at": datetime.utcnow() + timedelta(hours=72),
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            # ========== NUEVO: Identidad universal ==========
            "active_verticals": get_verticals_for_source(RegistrationSource.LEGAL),
            "profile_type": get_profile_type_for_role(user_data.role),
            "registration_source": RegistrationSource.LEGAL
            # ================================================
        }
        
        result = await db.users.insert_one(user_dict)
        user_id = str(result.inserted_id)
        
        # Alerta al administrador: nuevo usuario registrado (evento crítico).
        try:
            await notifier.create_app_notification(
                db, target="admin", type="new_user",
                title="Nuevo usuario registrado",
                message=f"{user_data.full_name} ({user_data.email}) se registró como {user_data.role}. Requiere aprobación manual.",
            )
        except Exception:
            pass
        
        # Integrar con CRM - Marcar cuenta como pendiente
        try:
            from services.crm_integration_service import CRMIntegrationService
            
            # Buscar lead asociado al email
            lead = await CRMIntegrationService.find_lead_by_email(
                db=db,
                email=user_data.email
            )
            
            if lead:
                lead_id = str(lead["_id"])
                
                # Actualizar estado del lead
                await CRMIntegrationService.update_lead_status(
                    db=db,
                    email=user_data.email,
                    status="PENDING_APPROVAL",
                    metadata={
                        "user_id": user_id,
                        "role": user_data.role,
                        "created_at": datetime.utcnow().isoformat()
                    }
                )
                
                # Crear timeline event
                await CRMIntegrationService.create_timeline_event(
                    db=db,
                    event_type="ACCOUNT_CREATED",
                    description=f"Cuenta creada (pendiente de aprobación): {user_data.full_name} ({user_data.email})",
                    lead_id=lead_id,
                    metadata={
                        "user_id": user_id,
                        "email": user_data.email,
                        "role": user_data.role
                    }
                )
        except Exception as e:
            # No fallar si la integración CRM falla
            pass

        # Enviar correo de "Solicitud recibida" (SIN credenciales)
        try:
            email_result = notifier.send_email_admission_received(
                to_email=user_data.email,
                full_name=user_data.full_name,
                firm_name=user_data.firm_name
            )
            email_sent = email_result.get("sent", False)
            email_trace = email_result.get("email_trace_id", "unknown")
            email_reason = email_result.get("reason")
            email_failure_phase = email_result.get("failure_phase")
            email_smtp_code = email_result.get("smtp_code")
        except Exception as e:
            email_sent = False
            email_trace = "error"
            email_reason = repr(e)
            email_failure_phase = "exception_send_admission_received"
            email_smtp_code = None
        
        # NO crear access token - usuario debe esperar aprobación
        return {
            "success": True,
            "message": "Solicitud recibida exitosamente. Revisa tu correo para el siguiente paso.",
            "user": {
                "id": user_id,
                "email": user_data.email,
                "full_name": user_data.full_name,
                "role": user_data.role,
                "status": "PENDING_VERIFICATION",
                "is_verified": False,
                "requires_password_change": True
            },
            "activation": {
                "email_sent": email_sent,
                "email_trace_id": email_trace,
                "note": "Correo de confirmación enviado. Espera la aprobación del administrador.",
                "email_reason": email_reason,
                "email_failure_phase": email_failure_phase,
                "email_smtp_code": email_smtp_code
            }
        }

@router.post("/login", response_model=dict)
async def login(credentials: UserLogin, db: AsyncIOMotorDatabase = Depends(get_db)):
    """Login con soporte para flujo de activación oficial
    
    FLUJO:
    1. Verifica credenciales
    2. Si requires_password_change=True → permite login pero marca para cambio
    3. Si status=PENDING_VERIFICATION → permite login con contraseña temporal
    4. Retorna token JWT + metadata de activación
    """
    user = await db.users.find_one({"email": credentials.email})

    # Guarda: candidatos creados vía landing tienen password_hash=None hasta ser aprobados
    password_hash = user.get("password_hash") if user else None
    # Compatibilidad: usuarios antiguos pueden tener "password" en lugar de "password_hash"
    if not password_hash and user:
        password_hash = user.get("password")

    if not user or not password_hash:
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    if not verify_password(credentials.password, password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Correo o contraseña incorrectos"
        )
    
    # FLUJO DE ACTIVACIÓN: permitir login si:
    # - status es PENDING_VERIFICATION (esperando aprobación)
    # - requires_password_change es True (debe cambiar contraseña temporal)
    # - status es ACTIVE (cuenta activada)
    user_status = user.get("status", "PENDING_VERIFICATION")
    if user_status not in ["PENDING_VERIFICATION", "ACTIVE", "ACTIVACION_EXPIRADA", "REACTIVACION"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tu cuenta no está activa. Contacta al soporte."
        )
    
    # Fuente de verdad de verificación: campo is_verified.
    # Para roles administrativos: siempre True (los maestros son confiables).
    admin_roles = ["admin", "admin_general", "socio_comercial"]
    role = user.get("role", "lawyer")
    if role in admin_roles:
        is_verified = True
    else:
        is_verified = bool(user.get("is_verified", False))

    access_token = create_access_token(data={"sub": user["email"], "role": role})

    # Integrar con CRM - Registrar primer login
    try:
        from services.crm_integration_service import CRMIntegrationService
        
        # Buscar lead asociado al email
        lead = await CRMIntegrationService.find_lead_by_email(
            db=db,
            email=user["email"]
        )
        
        if lead:
            lead_id = str(lead["_id"])
            
            # Crear timeline event de primer login
            await CRMIntegrationService.create_timeline_event(
                db=db,
                event_type="FIRST_LOGIN",
                description=f"Primer acceso realizado por: {user.get('full_name')} ({user.get('email')})",
                lead_id=lead_id,
                metadata={
                    "user_id": str(user["_id"]),
                    "email": user["email"],
                    "role": role
                }
            )
    except Exception as e:
        # No fallar si la integración CRM falla
        pass

    # Metadata de activación para el frontend
    requires_password_change = bool(user.get("requires_password_change", False))
    ready_for_onboarding = bool(user.get("ready_for_onboarding", False))
    
    # Determinar next_step
    next_step = None
    if requires_password_change:
        next_step = "change_password"
    elif ready_for_onboarding and not user.get("onboarding_completed"):
        next_step = "activation_wizard"
    
    return {
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": str(user["_id"]),
            "email": user["email"],
            "full_name": user["full_name"],
            "role": role,
            "status": user_status,
            "is_verified": is_verified,
            "requires_password_change": requires_password_change,
            "ready_for_onboarding": ready_for_onboarding,
            "firm_id": user.get("firm_id"),
            "country": user.get("country"),
            "specialty": user.get("specialty"),
            "phone": user.get("phone"),
            "bar_number": user.get("bar_number"),
            "firm_name": user.get("firm_name"),
            "id_document": user.get("id_document")
        },
        "activation": {
            "requires_password_change": requires_password_change,
            "next_step": next_step,
            "note": "Debes cambiar tu contraseña temporal" if requires_password_change else None
        }
    }

@router.post("/change-password-first-login", response_model=dict, status_code=status.HTTP_200_OK)
async def change_password_first_login(
    payload: dict,
    current_user = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Cambiar contraseña en primer login (flujo oficial de activación)"""
    from utils.auth import verify_password, get_password_hash
    from services.activation_service import ActivationService
    from models.request_schemas import ChangePasswordFirstLoginRequest
    validated = ChangePasswordFirstLoginRequest(**payload)

    new_password = validated.new_password.strip()
    current_password = validated.current_password.strip()

    # Validar que requires_password_change sea true
    if not current_user.get("requires_password_change"):
        raise HTTPException(
            status_code=400,
            detail="Este usuario no requiere cambio de contraseña"
        )

    # Validar que la contraseña actual sea correcta
    if not current_password or not verify_password(current_password, current_user.get("password_hash", "")):
        raise HTTPException(
            status_code=401,
            detail="Contraseña actual incorrecta"
        )

    # Validar nueva contraseña
    if not new_password:
        raise HTTPException(
            status_code=400,
            detail="La nueva contraseña es requerida"
        )

    if len(new_password) < 8:
        raise HTTPException(
            status_code=400,
            detail="La contraseña debe tener al menos 8 caracteres"
        )

    # Validar que sea diferente
    if verify_password(new_password, current_user.get("password_hash")):
        raise HTTPException(
            status_code=400,
            detail="La nueva contraseña debe ser diferente a la anterior"
        )

    # Actualizar contraseña
    password_hash = get_password_hash(new_password)

    await db.users.update_one(
        {"_id": ObjectId(current_user["_id"])},
        {"$set": {
            "password_hash": password_hash,
            "requires_password_change": False,
            "updated_at": datetime.utcnow()
        }}
    )

    # Marcar usuario como listo para onboarding
    await db.users.update_one(
        {"_id": ObjectId(current_user["_id"])},
        {"$set": {
            "ready_for_onboarding": True,
            "updated_at": datetime.utcnow()
        }}
    )

    # Integrar con CRM - Registrar cambio de contraseña
    try:
        from services.crm_integration_service import CRMIntegrationService
        
        # Buscar lead asociado al email
        lead = await CRMIntegrationService.find_lead_by_email(
            db=db,
            email=current_user["email"]
        )
        
        if lead:
            lead_id = str(lead["_id"])
            
            # Actualizar estado del lead
            await CRMIntegrationService.update_lead_status(
                db=db,
                email=current_user["email"],
                status="PASSWORD_CHANGED",
                metadata={
                    "user_id": str(current_user["_id"]),
                    "changed_at": datetime.utcnow().isoformat()
                }
            )
            
            # Crear timeline event
            await CRMIntegrationService.create_timeline_event(
                db=db,
                event_type="PASSWORD_CHANGED",
                description=f"Contraseña temporal cambiada por: {current_user.get('full_name')} ({current_user.get('email')})",
                lead_id=lead_id,
                metadata={
                    "user_id": str(current_user["_id"]),
                    "email": current_user["email"]
                }
            )
    except Exception as e:
        # No fallar si la integración CRM falla
        pass

    # Log de activación
    logger.info(
        f"[ACTIVATION] Contraseña cambiada | user_id={current_user['_id']} | email={current_user['email']} | listo_para_onboarding=True"
    )

    return {
        "success": True,
        "message": "Contraseña actualizada exitosamente. Inicia el Asistente de Activación.",
        "user": {
            "id": str(current_user["_id"]),
            "email": current_user["email"],
            "requires_password_change": False,
            "ready_for_onboarding": True,
            "next_step": "activation_wizard"
        }
    }


# POST /auth/resend-activation - Reenviar correo de activación (admin only)
@router.post("/resend-activation", response_model=dict, status_code=status.HTTP_200_OK)
async def resend_activation(
    payload: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db)
):
    """Reenviar correo de activación con nuevas credenciales (solo admin)
    
    FLUJO OFICIAL:
    1. Verifica que el usuario esté en PENDING_VERIFICATION o ACTIVACION_EXPIRADA
    2. Genera nueva contraseña temporal (72h)
    3. Actualiza usuario con nuevas credenciales
    4. Envía correo de reenvío
    5. Retorna confirmación con trace_id
    
    NO crea una nueva cuenta.
    """
    from services.activation_service import ActivationService
    from models.request_schemas import ResendActivationRequest
    validated = ResendActivationRequest(**payload)

    # Validar que sea admin
    if current_user.get("role") not in ["admin", "admin_general"]:
        raise HTTPException(
            status_code=403,
            detail="Solo administradores pueden reenviar activaciones"
        )

    user_id = validated.user_id
    
    try:
        # Reenviar activación usando el servicio oficial
        result = await ActivationService.resend_activation(db, user_id)
        
        logger.info(
            f"[RESEND_ACTIVATION] user_id={user_id} | email={result.get('email')} | "
            f"new_expires={result.get('expires_at').isoformat() if result.get('expires_at') else 'N/A'} | "
            f"email_sent={result.get('email_sent')} | trace_id={result.get('email_trace_id')}"
        )
        
        return {
            "success": True,
            "message": "Correo de activación reenviado exitosamente",
            "data": result
        }
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        logger.error(f"[RESEND_ACTIVATION] Error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Error al reenviar activación: {str(e)}"
        )


# POST /auth/change-password - Cambiar contraseña del usuario autenticado
from pydantic import BaseModel as _BaseModel

class _PasswordChange(_BaseModel):
    current_password: str
    new_password: str

@router.post("/change-password", status_code=status.HTTP_200_OK)
async def change_password(
    payload: _PasswordChange,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    user = await db.users.find_one({"email": current_user["email"]})
    if not user:
        raise HTTPException(status_code=404, detail="Usuario no encontrado")

    hashed = user.get("password_hash") or user.get("password") or user.get("hashed_password")
    if not hashed or not verify_password(payload.current_password, hashed):
        raise HTTPException(status_code=400, detail="Contraseña actual incorrecta")

    if len(payload.new_password) < 6:
        raise HTTPException(status_code=400, detail="La nueva contraseña debe tener al menos 6 caracteres")

    new_hash = get_password_hash(payload.new_password)
    await db.users.update_one(
        {"email": current_user["email"]},
        {"$set": {"password_hash": new_hash, "updated_at": datetime.utcnow()}}
    )

    return {"success": True, "message": "Contraseña actualizada correctamente"}
