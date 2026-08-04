"""
Pydantic request models for all endpoints that previously used payload: dict.
Replaces raw dict payloads with validated models.
"""
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


# ═══ AUTH ═══

class ChangePasswordFirstLoginRequest(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=8)


class ResendActivationRequest(BaseModel):
    user_id: str = Field(..., min_length=1)


# ═══ CASES ═══

class CreateCaseRequest(BaseModel):
    lawyer_id: Optional[str] = None
    client_name: Optional[str] = None
    client_document: Optional[str] = None
    client_id_document: Optional[str] = None
    client_phone: Optional[str] = None
    client_email: Optional[str] = None
    title: Optional[str] = None
    legal_area: Optional[str] = None
    materia: Optional[str] = None
    description: Optional[str] = None
    estado: Optional[str] = None
    deadline: Optional[str] = None
    counterparty_name: Optional[str] = None
    urgency: Optional[str] = None
    intake_source: Optional[str] = None
    extra: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"


class TimelineEntryRequest(BaseModel):
    type: str = Field(default="note")
    stage: str = Field(default="Actualización")
    description: str = Field(default="")
    billable: bool = False
    duration_minutes: int = Field(default=0, ge=0)


class SendTimelineRequest(BaseModel):
    channel: str = Field(default="email", pattern="^(email|whatsapp)$")


class RequestClientFormRequest(BaseModel):
    base_url: Optional[str] = None
    channel: str = Field(default="email", pattern="^(email|whatsapp)$")


class SubmitClientFormRequest(BaseModel):
    client_phone: Optional[str] = None
    client_email: Optional[str] = None
    client_document: Optional[str] = None
    facts: Optional[str] = None
    evidence_description: Optional[str] = None

    class Config:
        extra = "allow"


class DeclineCaseRequest(BaseModel):
    reason: Optional[str] = None


# ═══ ADMIN OPS ═══

class UpdateCandidateNotesRequest(BaseModel):
    private_notes: str = Field(default="")


class SendCandidateChatRequest(BaseModel):
    content: str = Field(..., min_length=1)


class ManualAssignCaseRequest(BaseModel):
    lawyer_id: str = Field(..., min_length=1)
    reason: Optional[str] = None


class CasePrivateNotesRequest(BaseModel):
    private_notes: str = Field(default="")


class UpdateCasePriorityRequest(BaseModel):
    priority_label: str = Field(default="media")


class UpdateTalentRequest(BaseModel):
    talent_score: Optional[int] = None
    status: Optional[str] = None
    tags: Optional[List[str]] = None

    class Config:
        extra = "allow"


# ═══ ADMIN MASTER ═══

class SubscriptionActionRequest(BaseModel):
    action: str = Field(..., min_length=1)
    plan: Optional[str] = None
    reason: Optional[str] = None

    class Config:
        extra = "allow"


class LawyerActionRequest(BaseModel):
    action: str = Field(..., min_length=1)
    reason: Optional[str] = None

    class Config:
        extra = "allow"


class CaseActionRequest(BaseModel):
    action: str = Field(..., min_length=1)
    lawyer_id: Optional[str] = None
    reason: Optional[str] = None

    class Config:
        extra = "allow"


class RequestActionRequest(BaseModel):
    action: str = Field(..., min_length=1)
    reason: Optional[str] = None

    class Config:
        extra = "allow"


# ═══ CHATBOT ═══

class ChatbotSimulateRequest(BaseModel):
    message: str = Field(..., min_length=1)
    phone: Optional[str] = None
    session_id: Optional[str] = None

    class Config:
        extra = "allow"


class AdvanceCaseTimelineRequest(BaseModel):
    stage: Optional[str] = None
    description: Optional[str] = None


# ═══ FIRMS ═══

class RegisterFirmLeadRequest(BaseModel):
    firm_name: str = Field(..., min_length=1)
    contact_name: str = Field(..., min_length=1)
    contact_email: str = Field(..., min_length=1)
    phone: Optional[str] = None
    practice_areas: Optional[List[str]] = None
    team_size: Optional[str] = None
    source: Optional[str] = None

    class Config:
        extra = "allow"


# ═══ FIRM OS ═══

class UpdateFirmSettingsRequest(BaseModel):
    class Config:
        extra = "allow"


class RecordConsentRequest(BaseModel):
    documents: Optional[Any] = None
    accepted: bool = True

    class Config:
        extra = "allow"


class UpdateFirmCapacityRequest(BaseModel):
    max_cases: Optional[int] = None
    max_lawyers: Optional[int] = None

    class Config:
        extra = "allow"


class FirmOnboardingRequest(BaseModel):
    step: Optional[str] = None
    data: Optional[Dict[str, Any]] = None

    class Config:
        extra = "allow"


class UpdateDirectorySettingsRequest(BaseModel):
    visible: Optional[bool] = None
    description: Optional[str] = None
    specialties: Optional[List[str]] = None

    class Config:
        extra = "allow"
