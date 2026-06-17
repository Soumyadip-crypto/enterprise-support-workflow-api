from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app import crud, schemas, models
from app.ai_service import analyze_ticket_with_ai
from app.database import get_db


router = APIRouter(prefix="/tickets", tags=["Tickets"])


@router.post(
    "",
    response_model=schemas.TicketResponse,
    status_code=status.HTTP_201_CREATED
)
def create_ticket(
    ticket: schemas.TicketCreate,
    auto_analyze: bool = Query(
        default=False,
        description="If true, system will analyze ticket automatically"
    ),
    db: Session = Depends(get_db)
):
    db_ticket = crud.create_ticket(db, ticket)

    if auto_analyze:
        analysis = analyze_ticket_with_ai(
            title=db_ticket.title,
            description=db_ticket.description
        )

        db_ticket = crud.save_ai_analysis(
            db=db,
            ticket_id=db_ticket.id,
            summary=analysis["summary"],
            category=analysis["category"],
            priority=analysis["priority"],
            sla_risk=analysis["sla_risk"],
            sla_message=analysis["sla_message"]
        )

    return db_ticket


@router.get("", response_model=list[schemas.TicketResponse])
def list_tickets(
    skip: int = Query(default=0, ge=0),
    limit: int = Query(default=50, ge=1, le=100),
    status_filter: Optional[str] = Query(default=None, alias="status"),
    priority: Optional[str] = None,
    category: Optional[str] = None,
    assigned_team: Optional[str] = None,
    sla_risk: Optional[bool] = None,
    q: Optional[str] = Query(
        default=None,
        description="Search by title, description, email, category, or team"
    ),
    db: Session = Depends(get_db)
):
    return crud.get_tickets(
        db=db,
        skip=skip,
        limit=limit,
        status=status_filter,
        priority=priority,
        category=category,
        assigned_team=assigned_team,
        sla_risk=sla_risk,
        q=q
    )
@router.post("/bulk-analyze")
def bulk_analyze_tickets(
    limit: int = Query(default=10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    tickets = (
        db.query(models.Ticket)
        .filter(models.Ticket.ai_summary.is_(None))
        .order_by(models.Ticket.id.asc())
        .limit(limit)
        .all()
    )

    analyzed_ticket_ids = []
    source_counts = {
        "openai": 0,
        "fallback": 0,
        "unknown": 0
    }

    for ticket in tickets:
        analysis = analyze_ticket_with_ai(
            title=ticket.title,
            description=ticket.description
        )

        crud.save_ai_analysis(
            db=db,
            ticket_id=ticket.id,
            summary=analysis["summary"],
            category=analysis["category"],
            priority=analysis["priority"],
            sla_risk=analysis["sla_risk"],
            sla_message=analysis["sla_message"]
        )

        source = analysis.get("analysis_source", "unknown")
        source_counts[source] = source_counts.get(source, 0) + 1

        analyzed_ticket_ids.append(ticket.id)

    return {
        "message": "Bulk AI analysis completed",
        "requested_limit": limit,
        "processed_count": len(analyzed_ticket_ids),
        "analyzed_ticket_ids": analyzed_ticket_ids,
        "analysis_source_counts": source_counts
    }

@router.get("/{ticket_id}", response_model=schemas.TicketResponse)
def get_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    ticket = crud.get_ticket(db, ticket_id)

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket


@router.patch("/{ticket_id}", response_model=schemas.TicketResponse)
def update_ticket(
    ticket_id: int,
    ticket_update: schemas.TicketUpdate,
    db: Session = Depends(get_db)
):
    ticket = crud.update_ticket(
        db=db,
        ticket_id=ticket_id,
        ticket_update=ticket_update
    )

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return ticket


@router.delete("/{ticket_id}")
def delete_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    deleted = crud.delete_ticket(db, ticket_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    return {
        "message": "Ticket deleted successfully"
    }


@router.post("/{ticket_id}/analyze", response_model=schemas.TicketResponse)
def analyze_ticket(
    ticket_id: int,
    db: Session = Depends(get_db)
):
    ticket = crud.get_ticket(db, ticket_id)

    if not ticket:
        raise HTTPException(
            status_code=404,
            detail="Ticket not found"
        )

    analysis = analyze_ticket_with_ai(
        title=ticket.title,
        description=ticket.description
    )

    updated_ticket = crud.save_ai_analysis(
        db=db,
        ticket_id=ticket.id,
        summary=analysis["summary"],
        category=analysis["category"],
        priority=analysis["priority"],
        sla_risk=analysis["sla_risk"],
        sla_message=analysis["sla_message"]
    )

    return updated_ticket