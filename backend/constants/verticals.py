"""
Constantes de verticales para Punto Cero System.

Este módulo centraliza todas las verticales del ecosistema
para evitar errores tipográficos y facilitar la escalabilidad.
"""

from enum import Enum


class Vertical(str, Enum):
    """Verticales del ecosistema Punto Cero System"""
    ONE = "one"
    LEGAL = "legal"
    MEDICAL = "medical"
    MARKETPLACE = "marketplace"
    ACADEMY = "academy"
    JOBS = "jobs"
    CAPITAL = "capital"
    IA = "ia"


class RegistrationSource(str, Enum):
    """Fuentes de registro de usuarios"""
    ONE = "one"
    LEGAL = "legal"
    REFERRAL = "referral"
    IMPORT = "import"
    API = "api"


# Mapeo de verticales por fuente de registro
VERTICALS_BY_SOURCE = {
    RegistrationSource.ONE: [Vertical.ONE],
    RegistrationSource.LEGAL: [Vertical.ONE, Vertical.LEGAL],
    RegistrationSource.REFERRAL: [Vertical.ONE],
    RegistrationSource.IMPORT: [Vertical.ONE],
    RegistrationSource.API: [Vertical.ONE],
}

# Mapeo de profile_type por rol
PROFILE_TYPE_BY_ROLE = {
    "admin": "admin",
    "admin_general": "admin",
    "socio_comercial": "professional",
    "lawyer": "professional",
    "firm_owner": "professional",
    "firm_admin": "professional",
    "firm_lawyer": "professional",
    "partner": "professional",
    "senior_lawyer": "professional",
    "paralegal": "professional",
    "assistant": "professional",
    "finance": "professional",
    "hr": "professional",
    "client": "person",
}


def get_verticals_for_source(source: str) -> list[str]:
    """
    Obtiene las verticales que debe tener un usuario
    según su fuente de registro.
    
    Args:
        source: Fuente de registro (ej: "one", "legal")
    
    Returns:
        Lista de verticales activas
    """
    try:
        source_enum = RegistrationSource(source)
        return VERTICALS_BY_SOURCE.get(source_enum, [Vertical.ONE])
    except ValueError:
        # Si la fuente no existe, retornar One por defecto
        return [Vertical.ONE]


def get_profile_type_for_role(role: str) -> str:
    """
    Obtiene el profile_type según el rol del usuario.
    
    Args:
        role: Rol del usuario (ej: "lawyer", "client")
    
    Returns:
        Tipo de perfil (ej: "professional", "person", "admin")
    """
    return PROFILE_TYPE_BY_ROLE.get(role, "person")