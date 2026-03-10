from pydantic import BaseModel

from .models import Category


class PatientBase(BaseModel):
    name: str
    surgical_operation: str


class PatientRead(PatientBase):
    id: int
    classification: Category | None

    model_config = {"from_attributes": True}


class SaveCategorizationItem(BaseModel):
    patient_id: int
    category: Category


class SaveCategorizationRequest(BaseModel):
    assignments: list[SaveCategorizationItem]


class SaveCategorizationResponse(BaseModel):
    updated: int


class ImportPatientsResponse(BaseModel):
    imported: int
