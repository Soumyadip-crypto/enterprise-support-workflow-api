from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db


router = APIRouter(prefix="/analytics", tags=["Analytics"])


@router.get("/tickets", response_model=schemas.AnalyticsResponse)
def ticket_analytics(db: Session = Depends(get_db)):
    return crud.get_analytics(db)