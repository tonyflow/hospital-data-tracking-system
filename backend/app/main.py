import csv
from io import StringIO

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session

from .database import Base, SessionLocal, engine
from .models import Patient
from .schemas import (
    PatientRead,
    ImportPatientsResponse,
    SaveCategorizationRequest,
    SaveCategorizationResponse,
)


app = FastAPI(title="Hospital Categorization API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def seed_data(db: Session) -> None:
    existing = db.query(Patient).count()
    if existing > 0:
        return

    db.add_all(
        [
            Patient(name="Niki Haffner", surgical_operation="Skin replacement"),
            Patient(name="Alice Jones", surgical_operation="Hip replacement"),
            Patient(name="Miguel Patel", surgical_operation="Appendectomy"),
            Patient(name="Sofia Kim", surgical_operation="Gallbladder removal"),
            Patient(name="David Brown", surgical_operation="Knee arthroscopy"),
            Patient(name="Fatima Ali", surgical_operation="Cardiac bypass"),
        ]
    )
    db.commit()


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)
    with SessionLocal() as db:
        seed_data(db)


@app.get("/patients", response_model=list[PatientRead])
def list_patients(db: Session = Depends(get_db)):
    return db.query(Patient).order_by(Patient.id).all()


@app.post("/patients/import-csv", response_model=ImportPatientsResponse)
async def import_patients_csv(
    file: UploadFile = File(...), db: Session = Depends(get_db)
):
    if not file.filename.lower().endswith(".csv"):
        raise HTTPException(status_code=400, detail="Please upload a CSV file")

    raw = await file.read()
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise HTTPException(status_code=400, detail="CSV must be UTF-8 encoded") from exc

    reader = csv.DictReader(StringIO(text))
    headers = set(reader.fieldnames or [])
    required = {"name", "surname"}
    if not required.issubset(headers):
        raise HTTPException(
            status_code=400,
            detail="CSV must include name and surname columns",
        )

    operation_column = None
    if "surigical operation" in headers:
        operation_column = "surigical operation"
    elif "surgical operation" in headers:
        operation_column = "surgical operation"

    if operation_column is None:
        raise HTTPException(
            status_code=400,
            detail="CSV must include surigical operation or surgical operation column",
        )

    imported = 0
    for row in reader:
        first_name = (row.get("name") or "").strip()
        surname = (row.get("surname") or "").strip()
        operation = (row.get(operation_column) or "").strip()
        if not first_name or not surname or not operation:
            continue

        db.add(
            Patient(
                name=f"{first_name} {surname}",
                surgical_operation=operation,
                classification=None,
            )
        )
        imported += 1

    db.commit()
    return ImportPatientsResponse(imported=imported)


@app.post("/categorizations", response_model=SaveCategorizationResponse)
def save_categorizations(
    payload: SaveCategorizationRequest, db: Session = Depends(get_db)
):
    if not payload.assignments:
        raise HTTPException(status_code=400, detail="No assignments provided")

    ids = [item.patient_id for item in payload.assignments]
    patients = db.query(Patient).filter(Patient.id.in_(ids)).all()
    by_id = {patient.id: patient for patient in patients}

    missing = [patient_id for patient_id in ids if patient_id not in by_id]
    if missing:
        raise HTTPException(
            status_code=404,
            detail=f"Patients not found: {', '.join(str(v) for v in missing)}",
        )

    for item in payload.assignments:
        by_id[item.patient_id].classification = item.category

    db.commit()
    return SaveCategorizationResponse(updated=len(payload.assignments))
