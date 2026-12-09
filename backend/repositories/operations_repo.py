"""SQLAlchemy repository functions for normalized operational entities."""

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from models.entities import (
    AgentExecutionLog,
    AgentStatus,
    CoordinatorDecision,
    EmergencyAlert,
    EmergencyIncident,
    HumanApprovalRequest,
    IncidentUpdate,
    InventoryItem,
    ReliefRequest,
    RescueTeam,
    ResourceAllocation,
    Role,
    Route,
    RouteAssignment,
    Scenario,
    Shelter,
    SystemAuditLog,
    User,
    Vehicle,
    Warehouse,
    WeatherObservation,
)


def paginate_query(db: Session, stmt, count_stmt, limit: int = 50, offset: int = 0):
    total = int(db.scalar(count_stmt) or 0)
    items = list(db.scalars(stmt.limit(limit).offset(offset)).all())
    return items, total


def get_user_by_email(db: Session, email: str) -> User | None:
    return db.scalar(select(User).where(User.email == email))


def get_role_by_name(db: Session, name: str) -> Role | None:
    return db.scalar(select(Role).where(Role.name == name))


def list_scenarios(db: Session) -> list[Scenario]:
    return list(db.scalars(select(Scenario)).all())


def get_active_scenario(db: Session) -> Scenario | None:
    return db.scalar(select(Scenario).where(Scenario.is_active_scenario.is_(True)))


def list_incidents(db: Session, status: str | None = None, limit: int = 50, offset: int = 0):
    stmt = select(EmergencyIncident).order_by(EmergencyIncident.created_at.desc())
    count_stmt = select(func.count()).select_from(EmergencyIncident)
    if status:
        stmt = stmt.where(EmergencyIncident.status == status)
        count_stmt = count_stmt.where(EmergencyIncident.status == status)
    return paginate_query(db, stmt, count_stmt, limit, offset)


def list_incident_updates(db: Session, incident_id: str) -> list[IncidentUpdate]:
    return list(
        db.scalars(
            select(IncidentUpdate)
            .where(IncidentUpdate.incident_id == incident_id)
            .order_by(IncidentUpdate.created_at.desc())
        ).all()
    )


def list_warehouses(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(Warehouse).order_by(Warehouse.id),
        select(func.count()).select_from(Warehouse),
        limit,
        offset,
    )


def list_inventory(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(InventoryItem).order_by(InventoryItem.id),
        select(func.count()).select_from(InventoryItem),
        limit,
        offset,
    )


def list_vehicles(db: Session, status: str | None = None, limit: int = 50, offset: int = 0):
    stmt = select(Vehicle).order_by(Vehicle.id)
    count_stmt = select(func.count()).select_from(Vehicle)
    if status:
        stmt = stmt.where(Vehicle.status == status)
        count_stmt = count_stmt.where(Vehicle.status == status)
    return paginate_query(db, stmt, count_stmt, limit, offset)


def list_shelters(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(Shelter).order_by(Shelter.id),
        select(func.count()).select_from(Shelter),
        limit,
        offset,
    )


def list_rescue_teams(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(RescueTeam).order_by(RescueTeam.id),
        select(func.count()).select_from(RescueTeam),
        limit,
        offset,
    )


def list_allocations(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(ResourceAllocation).order_by(ResourceAllocation.created_at.desc()),
        select(func.count()).select_from(ResourceAllocation),
        limit,
        offset,
    )


def list_routes(db: Session, is_closure: bool | None = None, limit: int = 50, offset: int = 0):
    stmt = select(Route).order_by(Route.id)
    count_stmt = select(func.count()).select_from(Route)
    if is_closure is not None:
        stmt = stmt.where(Route.is_closure.is_(is_closure))
        count_stmt = count_stmt.where(Route.is_closure.is_(is_closure))
    return paginate_query(db, stmt, count_stmt, limit, offset)


def list_route_assignments(db: Session) -> list[RouteAssignment]:
    return list(db.scalars(select(RouteAssignment).order_by(RouteAssignment.id.desc())).all())


def list_requests(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(ReliefRequest).order_by(ReliefRequest.id),
        select(func.count()).select_from(ReliefRequest),
        limit,
        offset,
    )


def list_alerts(db: Session) -> list[EmergencyAlert]:
    return list(db.scalars(select(EmergencyAlert).order_by(EmergencyAlert.id)).all())


def list_agent_statuses(db: Session) -> list[AgentStatus]:
    return list(db.scalars(select(AgentStatus)).all())


def list_agent_logs(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(AgentExecutionLog).order_by(AgentExecutionLog.id.desc()),
        select(func.count()).select_from(AgentExecutionLog),
        limit,
        offset,
    )


def list_decisions(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(CoordinatorDecision).order_by(CoordinatorDecision.created_at.desc()),
        select(func.count()).select_from(CoordinatorDecision),
        limit,
        offset,
    )


def list_approvals(db: Session, status: str | None = None, limit: int = 50, offset: int = 0):
    stmt = select(HumanApprovalRequest).order_by(HumanApprovalRequest.created_at.desc())
    count_stmt = select(func.count()).select_from(HumanApprovalRequest)
    if status:
        stmt = stmt.where(HumanApprovalRequest.status == status)
        count_stmt = count_stmt.where(HumanApprovalRequest.status == status)
    return paginate_query(db, stmt, count_stmt, limit, offset)


def list_weather_observations(db: Session, limit: int = 25, offset: int = 0):
    return paginate_query(
        db,
        select(WeatherObservation).order_by(WeatherObservation.observed_at.desc()),
        select(func.count()).select_from(WeatherObservation),
        limit,
        offset,
    )


def list_audit_logs(db: Session, limit: int = 50, offset: int = 0):
    return paginate_query(
        db,
        select(SystemAuditLog).order_by(SystemAuditLog.created_at.desc()),
        select(func.count()).select_from(SystemAuditLog),
        limit,
        offset,
    )


def add_audit_log(
    db: Session,
    action: str,
    resource_type: str,
    resource_id: str = "",
    details: str = "",
    actor: str = "system",
    user_id: int | None = None,
) -> SystemAuditLog:
    entry = SystemAuditLog(
        user_id=user_id,
        actor=actor,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        details=details,
    )
    db.add(entry)
    return entry
