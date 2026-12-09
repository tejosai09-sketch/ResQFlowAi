"""Pydantic request and response schemas for ResQFlow AI."""

from datetime import datetime
from typing import Generic, TypeVar
from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    limit: int
    offset: int


class LoginRequest(BaseModel):
    email: str = Field(..., min_length=3, max_length=120)
    password: str = Field(..., min_length=6, max_length=128)


class UserCreate(BaseModel):
    email: str = Field(..., min_length=3, max_length=120)
    full_name: str = Field(..., min_length=2, max_length=120)
    password: str = Field(..., min_length=6, max_length=128)
    role_name: str = Field(default="OPERATOR")


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    email: str
    full_name: str
    role: str
    is_active: bool
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class IncidentCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    name: str = Field(..., min_length=3, max_length=160)
    incident_type: str = Field(..., min_length=2, max_length=64)
    severity: str = Field(default="HIGH")
    status: str = Field(default="ACTIVE")
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    radius_meters: int = Field(default=1000, ge=50, le=50000)
    affected_population: int = Field(default=0, ge=0)
    water_level_m: float = Field(default=0.0, ge=0.0)
    description: str = Field(default="")


class IncidentStatusUpdate(BaseModel):
    status: str = Field(..., min_length=2, max_length=32)
    severity: str | None = Field(default=None, max_length=32)
    note: str = Field(..., min_length=2)
    reported_by: str = Field(default="Duty Officer")


class WarehouseCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    name: str = Field(..., min_length=2, max_length=160)
    category: str = Field(..., min_length=2, max_length=80)
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    status: str = Field(default="ACTIVE")
    reliability_score: int = Field(default=95, ge=0, le=100)
    contact: str = Field(default="")


class InventoryCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    warehouse_id: str = Field(..., min_length=2, max_length=32)
    item_name: str = Field(..., min_length=2, max_length=120)
    category: str = Field(..., min_length=2, max_length=64)
    unit: str = Field(..., min_length=1, max_length=32)
    available_qty: int = Field(..., ge=0)
    allocated_qty: int = Field(default=0, ge=0)
    target_qty: int = Field(..., ge=1)


class InventoryUpdate(BaseModel):
    available_qty: int | None = Field(default=None, ge=0)
    allocated_qty: int | None = Field(default=None, ge=0)
    target_qty: int | None = Field(default=None, ge=1)
    status: str | None = Field(default=None, max_length=32)


class VehicleCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    name: str = Field(..., min_length=2, max_length=160)
    vehicle_type: str = Field(..., min_length=2, max_length=80)
    warehouse_id: str | None = Field(default=None, max_length=32)
    capacity_kg: int = Field(..., ge=100)
    load_kg: int = Field(default=0, ge=0)
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    speed_kmh: float = Field(default=0.0, ge=0.0)
    status: str = Field(default="AVAILABLE")
    driver_name: str = Field(default="")


class VehicleUpdate(BaseModel):
    status: str | None = Field(default=None, max_length=32)
    load_kg: int | None = Field(default=None, ge=0)
    lat: float | None = Field(default=None, ge=-90, le=90)
    lng: float | None = Field(default=None, ge=-180, le=180)
    speed_kmh: float | None = Field(default=None, ge=0.0)
    assigned_delivery: str | None = Field(default=None, max_length=32)


class ShelterCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    name: str = Field(..., min_length=2, max_length=160)
    lat: float = Field(..., ge=-90, le=90)
    lng: float = Field(..., ge=-180, le=180)
    capacity: int = Field(..., ge=1)
    occupancy: int = Field(default=0, ge=0)
    status: str = Field(default="OPERATIONAL")


class ShelterUpdate(BaseModel):
    occupancy: int | None = Field(default=None, ge=0)
    capacity: int | None = Field(default=None, ge=1)
    status: str | None = Field(default=None, max_length=32)


class RescueTeamCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    name: str = Field(..., min_length=2, max_length=120)
    specialization: str = Field(..., min_length=2, max_length=80)
    member_count: int = Field(default=6, ge=1)
    status: str = Field(default="STANDBY")
    assigned_incident_id: str | None = None
    assigned_vehicle_id: str | None = None


class AllocationCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    incident_id: str | None = None
    shelter_id: str | None = None
    inventory_item_id: str | None = None
    vehicle_id: str | None = None
    destination_name: str = Field(..., min_length=2, max_length=160)
    supplies_summary: str = Field(..., min_length=2)
    quantity_allocated: int = Field(default=0, ge=0)
    eta: str = Field(default="30 mins")


class RouteCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    name: str = Field(..., min_length=2, max_length=160)
    status: str = Field(default="ACTIVE")
    distance_km: float = Field(default=0.0, ge=0.0)
    eta_minutes: int = Field(default=0, ge=0)
    coordinates: list[list[float]] = Field(default_factory=list)
    is_closure: bool = Field(default=False)
    closure_reason: str = Field(default="")
    severity: str = Field(default="INFO")


class RouteAssignmentCreate(BaseModel):
    route_id: str
    vehicle_id: str
    allocation_id: str | None = None


class ReliefRequestCreate(BaseModel):
    id: str | None = Field(default=None, max_length=32)
    location: str = Field(..., min_length=2, max_length=160)
    destination_id: str = Field(..., min_length=2, max_length=32)
    priority: str = Field(default="HIGH")
    items_summary: str = Field(..., min_length=2)
    people_affected: int = Field(default=0, ge=0)


class ApprovalDecisionRequest(BaseModel):
    note: str = Field(default="")
