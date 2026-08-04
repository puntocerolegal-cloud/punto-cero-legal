"""
UserIdentityService — Nucleo de identidad de Punto Cero System.

Centraliza la creacion de usuarios para garantizar que TODOS los registros
(sin importar su origen) contengan los campos de identidad universal:
- active_verticals
- profile_type
- registration_source

Reutilizable por Punto Cero Legal, Punto Cero One y futuras verticales.
"""

from datetime import datetime
from typing import Optional, List, Dict, Any
from motor.motor_asyncio import AsyncIOMotorDatabase
from constants.verticals import (
    get_verticals_for_source,
    get_profile_type_for_role,
    RegistrationSource,
)
import logging

logger = logging.getLogger(__name__)


class UserIdentityService:
    """Servicio central de creacion de usuarios con identidad universal."""

    @staticmethod
    async def create_user(
        db: AsyncIOMotorDatabase,
        *,
        email: str,
        full_name: str,
        password_hash: str,
        role: str,
        registration_source: str = "legal",
        # Campos opcionales comunes
        phone: Optional[str] = None,
        country: Optional[str] = None,
        specialty: Optional[str] = None,
        bar_number: Optional[str] = None,
        firm_name: Optional[str] = None,
        id_document: Optional[str] = None,
        firm_id: Optional[str] = None,
        organization_id: Optional[str] = None,
        # Estado inicial
        status: str = "PENDING_VERIFICATION",
        is_verified: bool = False,
        requires_password_change: bool = False,
        # Overrides (para flujos que necesitan valores especificos)
        active_verticals: Optional[List[str]] = None,
        profile_type: Optional[str] = None,
        # Campos adicionales arbitrarios (firm-specific, etc.)
        extra_fields: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """
        Crea un usuario con identidad universal garantizada.

        Returns:
            Dict con user_id y el documento insertado.
        """
        now = datetime.utcnow()

        resolved_verticals = active_verticals or get_verticals_for_source(registration_source)
        resolved_profile_type = profile_type or get_profile_type_for_role(role)

        user_doc = {
            "email": email,
            "full_name": full_name,
            "password_hash": password_hash,
            "role": role,
            "phone": phone,
            "country": country,
            "specialty": specialty,
            "bar_number": bar_number,
            "firm_name": firm_name,
            "id_document": id_document,
            "status": status,
            "is_verified": is_verified,
            "requires_password_change": requires_password_change,
            # Identidad universal (siempre presente)
            "active_verticals": resolved_verticals,
            "profile_type": resolved_profile_type,
            "registration_source": registration_source,
            # Timestamps
            "created_at": now,
            "updated_at": now,
        }

        if firm_id:
            user_doc["firm_id"] = firm_id
        if organization_id:
            user_doc["organizationId"] = organization_id

        if extra_fields:
            user_doc.update(extra_fields)

        result = await db.users.insert_one(user_doc)
        user_id = str(result.inserted_id)

        logger.info(
            "[USER_IDENTITY] Usuario creado | id=%s | email=%s | role=%s | source=%s | verticals=%s | profile=%s",
            user_id, email, role, registration_source,
            resolved_verticals, resolved_profile_type,
        )

        return {"user_id": user_id, "user_doc": user_doc}
