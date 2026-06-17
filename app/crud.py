from typing import Optional

from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app import models, schemas


def create_audit_log(
    db: Session,
    action: str,
    message: str,
    ticket_id: Optional[int] = None
) -> models.AuditLog:
    log = models.AuditLog(
        ticket_id=ticket_id,
        action=action,
        message=message
    )

    db.add(log)
    db.commit()
    db.refresh(log)

    return log


def create_ticket(db: Session, ticket: schemas.TicketCreate) -> models.Ticket:
    db_ticket = models.Ticket(**ticket.model_dump())

    db.add(db_ticket)
    db.commit()
    db.refresh(db_ticket)

    create_audit_log(
        db=db,
        ticket_id=db_ticket.id,
        action="ticket_created",
        message=f"Ticket #{db_ticket.id} created successfully."
    )

    return db_ticket


def get_ticket(db: Session, ticket_id: int) -> Optional[models.Ticket]:
    return db.query(models.Ticket).filter(models.Ticket.id == ticket_id).first()


def get_tickets(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    category: Optional[str] = None,
    assigned_team: Optional[str] = None,
    sla_risk: Optional[bool] = None,
    q: Optional[str] = None
) -> list[models.Ticket]:
    query = db.query(models.Ticket)

    if status:
        query = query.filter(models.Ticket.status == status)

    if priority:
        query = query.filter(models.Ticket.priority == priority)

    if category:
        query = query.filter(models.Ticket.category == category)

    if assigned_team:
        query = query.filter(models.Ticket.assigned_team == assigned_team)

    if sla_risk is not None:
        query = query.filter(models.Ticket.sla_risk == sla_risk)

    if q:
        search = f"%{q}%"
        query = query.filter(
            or_(
                models.Ticket.title.ilike(search),
                models.Ticket.description.ilike(search),
                models.Ticket.customer_email.ilike(search),
                models.Ticket.category.ilike(search),
                models.Ticket.assigned_team.ilike(search),
            )
        )

    return (
        query
        .order_by(models.Ticket.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )


def update_ticket(
    db: Session,
    ticket_id: int,
    ticket_update: schemas.TicketUpdate
) -> Optional[models.Ticket]:
    db_ticket = get_ticket(db, ticket_id)

    if not db_ticket:
        return None

    update_data = ticket_update.model_dump(exclude_unset=True)

    for field, value in update_data.items():
        setattr(db_ticket, field, value)

    db.commit()
    db.refresh(db_ticket)

    create_audit_log(
        db=db,
        ticket_id=db_ticket.id,
        action="ticket_updated",
        message=f"Ticket #{db_ticket.id} updated. Changed fields: {', '.join(update_data.keys())}."
    )

    return db_ticket


def delete_ticket(db: Session, ticket_id: int) -> bool:
    db_ticket = get_ticket(db, ticket_id)

    if not db_ticket:
        return False

    # Old audit logs keep korbo, but ticket reference remove korbo
    db.query(models.AuditLog).filter(
        models.AuditLog.ticket_id == ticket_id
    ).update(
        {models.AuditLog.ticket_id: None},
        synchronize_session=False
    )

    # Ticket delete korbo
    db.delete(db_ticket)

    # Delete history system-level log hisebe save korbo
    # ticket_id=None, because original ticket is deleted
    delete_log = models.AuditLog(
        ticket_id=None,
        action="ticket_deleted",
        message=f"Ticket #{ticket_id} deleted successfully."
    )

    db.add(delete_log)
    db.commit()

    return True


def save_ai_analysis(
    db: Session,
    ticket_id: int,
    summary: str,
    category: str,
    priority: str,
    sla_risk: bool,
    sla_message: str
) -> Optional[models.Ticket]:
    db_ticket = get_ticket(db, ticket_id)

    if not db_ticket:
        return None

    db_ticket.ai_summary = summary
    db_ticket.category = category
    db_ticket.priority = priority
    db_ticket.sla_risk = sla_risk
    db_ticket.sla_message = sla_message

    db.commit()
    db.refresh(db_ticket)

    create_audit_log(
        db=db,
        ticket_id=db_ticket.id,
        action="ai_analysis_completed",
        message=f"AI analysis completed for ticket #{db_ticket.id}."
    )

    return db_ticket


def get_analytics(db: Session) -> dict:
    total = db.query(models.Ticket).count()

    open_count = db.query(models.Ticket).filter(
        models.Ticket.status == "open"
    ).count()

    in_progress_count = db.query(models.Ticket).filter(
        models.Ticket.status == "in_progress"
    ).count()

    resolved_count = db.query(models.Ticket).filter(
        models.Ticket.status == "resolved"
    ).count()

    closed_count = db.query(models.Ticket).filter(
        models.Ticket.status == "closed"
    ).count()

    high_count = db.query(models.Ticket).filter(
        models.Ticket.priority == "high"
    ).count()

    medium_count = db.query(models.Ticket).filter(
        models.Ticket.priority == "medium"
    ).count()

    low_count = db.query(models.Ticket).filter(
        models.Ticket.priority == "low"
    ).count()

    sla_risk_count = db.query(models.Ticket).filter(
        models.Ticket.sla_risk == True
    ).count()

    category_rows = (
        db.query(models.Ticket.category, func.count(models.Ticket.id))
        .group_by(models.Ticket.category)
        .all()
    )

    team_rows = (
        db.query(models.Ticket.assigned_team, func.count(models.Ticket.id))
        .group_by(models.Ticket.assigned_team)
        .all()
    )

    return {
        "total_tickets": total,
        "open_tickets": open_count,
        "in_progress_tickets": in_progress_count,
        "resolved_tickets": resolved_count,
        "closed_tickets": closed_count,
        "high_priority_tickets": high_count,
        "medium_priority_tickets": medium_count,
        "low_priority_tickets": low_count,
        "sla_risk_tickets": sla_risk_count,
        "category_breakdown": {
            category or "unassigned": count
            for category, count in category_rows
        },
        "team_breakdown": {
            team or "unassigned": count
            for team, count in team_rows
        }
    }


def get_audit_logs(
    db: Session,
    skip: int = 0,
    limit: int = 50,
    ticket_id: Optional[int] = None,
    action: Optional[str] = None
) -> list[models.AuditLog]:
    query = db.query(models.AuditLog)

    if ticket_id:
        query = query.filter(models.AuditLog.ticket_id == ticket_id)

    if action:
        query = query.filter(models.AuditLog.action == action)

    return (
        query
        .order_by(models.AuditLog.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )