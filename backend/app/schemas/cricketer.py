"""
Pydantic schemas for Cricketer - request/response validation.
Updated for IPL stats with rarity system.
"""
from pydantic import BaseModel, Field
from typing import Optional, Literal


RarityType = Literal["common", "rare", "legendary"]


class CricketerBase(BaseModel):
    """Base schema with common attributes."""
    name: str = Field(..., min_length=1, max_length=100)
    country: str = Field(..., min_length=1, max_length=50)
    role: str = Field(..., min_length=1, max_length=50)
    ipl_team: str = Field(..., min_length=1, max_length=50)
    image_url: Optional[str] = None
    rarity: RarityType = "common"
    
    # IPL Stats
    matches: int = Field(default=0, ge=0)
    runs: int = Field(default=0, ge=0)
    batting_avg: float = Field(default=0.0, ge=0)
    strike_rate: float = Field(default=0.0, ge=0)
    wickets: int = Field(default=0, ge=0)
    economy: Optional[float] = Field(default=None, ge=0)  # None = never bowled


class CricketerCreate(CricketerBase):
    """Schema for creating a new cricketer."""
    pass


class CricketerUpdate(BaseModel):
    """Schema for updating a cricketer - all fields optional."""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    country: Optional[str] = Field(None, min_length=1, max_length=50)
    role: Optional[str] = Field(None, min_length=1, max_length=50)
    ipl_team: Optional[str] = Field(None, min_length=1, max_length=50)
    image_url: Optional[str] = None
    rarity: Optional[RarityType] = None
    matches: Optional[int] = Field(None, ge=0)
    runs: Optional[int] = Field(None, ge=0)
    batting_avg: Optional[float] = Field(None, ge=0)
    strike_rate: Optional[float] = Field(None, ge=0)
    wickets: Optional[int] = Field(None, ge=0)
    economy: Optional[float] = Field(None, ge=0)


class CricketerResponse(CricketerBase):
    """Schema for cricketer response - includes ID."""
    id: int
    
    class Config:
        from_attributes = True


class CricketerCard(BaseModel):
    """Schema for a cricketer card in game - limited info shown to player."""
    id: int
    name: str
    country: str
    role: str
    ipl_team: str
    image_url: Optional[str] = None
    rarity: str
    
    class Config:
        from_attributes = True


class BulkCreateResponse(BaseModel):
    """Response for bulk create operation."""
    created: int
    message: str
