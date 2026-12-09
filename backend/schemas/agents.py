"""Validated interchange contracts for the coordinated agent cycle."""

from pydantic import BaseModel, Field


class AllocationLine(BaseModel):
    inventory_item_id: str = Field(min_length=1, max_length=32)
    quantity: int = Field(gt=0)
    label: str = Field(min_length=1, max_length=160)


class AllocationRecommendation(BaseModel):
    request_id: str = Field(min_length=1, max_length=32)
    destination: str = Field(min_length=1, max_length=160)
    incident_id: str | None = None
    vehicle_id: str = Field(min_length=1, max_length=32)
    route_id: str | None = None
    items: list[AllocationLine] = Field(min_length=1)
    supplies: str = Field(min_length=1)
    estimated_load_kg: int = Field(ge=0)


class AgentOutput(BaseModel):
    agent_id: str = Field(min_length=1, max_length=64)
    status: str = Field(min_length=1, max_length=32)
    health: str = Field(min_length=1, max_length=32)
    current_activity: str
    latest_output: str
    level: str = Field(min_length=1, max_length=16)
    log_message: str
    observation: dict[str, str | float] | None = None
    recommendations: list[AllocationRecommendation] = Field(default_factory=list)
