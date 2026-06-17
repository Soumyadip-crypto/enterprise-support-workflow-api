from datetime import datetime
from typing import Literal,Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field;
TicketStatus=Literal["open","in_progress","resolved","closed"]
TicketPriority=Literal["low", "medium", "high"]
class TicketCreate(BaseModel):
    title: str = Field(..., min_length=3, max_length=150)
    description: str = Field(..., min_length=10)
    customer_email: Optional[EmailStr] = None
    priority: TicketPriority = "medium"
    category: str = Field(default="general", max_length=50)
    assigned_team: Optional[str] = Field(default=None, max_length=80)
class TicketUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=3, max_length=150)
    description: Optional[str] = Field(default=None, min_length=10)
    customer_email: Optional[EmailStr] = None
    status: Optional[TicketStatus] = None
    priority: Optional[TicketPriority] = None
    category: Optional[str] = Field(default=None, max_length=50)
    assigned_team: Optional[str] = Field(default=None, max_length=80)
class TicketResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    description: str
    customer_email: Optional[EmailStr]

    status: str
    priority: str
    category: str

    ai_summary: Optional[str]

    sla_risk: bool
    sla_message: Optional[str]

    assigned_team: Optional[str]

    created_at: datetime
    updated_at: datetime
class AnalyticsResponse(BaseModel):
    total_tickets: int
    open_tickets: int
    in_progress_tickets: int
    resolved_tickets: int
    closed_tickets: int

    high_priority_tickets: int
    medium_priority_tickets: int
    low_priority_tickets: int

    sla_risk_tickets: int

    category_breakdown: dict[str, int]
    team_breakdown: dict[str, int]
class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    ticket_id: Optional[int]
    action: str
    message: str
    created_at: datetime