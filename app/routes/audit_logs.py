from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app import crud, schemas
from app.database import get_db


router = APIRouter(prefix="/audit-logs", tags=["Audit Logs"])


@router.get("", response_model=list[schemas.AuditLogResponse])
def list_audit_logs(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    ticket_id: Optional[int] = None,
    action: Optional[str] = None,
    db: Session = Depends(get_db)
):
    return crud.get_audit_logs(
        db=db,
        skip=skip,
        limit=limit,
        ticket_id=ticket_id,
        action=action
    )