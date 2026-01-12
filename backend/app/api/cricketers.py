"""
Cricketer API routes - CRUD endpoints for managing cricket cards.
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from app.core.database import get_db
from app.services.cricketer_service import CricketerService
from app.schemas.cricketer import (
    CricketerCreate, CricketerUpdate, CricketerResponse
)

router = APIRouter(prefix="/cricketers", tags=["cricketers"])


@router.get("/", response_model=List[CricketerResponse])
def get_cricketers(
    skip: int = 0, 
    limit: int = 100, 
    db: Session = Depends(get_db)
):
    """Get all cricketers with pagination."""
    service = CricketerService(db)
    return service.get_all(skip=skip, limit=limit)


@router.get("/{cricketer_id}", response_model=CricketerResponse)
def get_cricketer(cricketer_id: int, db: Session = Depends(get_db)):
    """Get a single cricketer by ID."""
    service = CricketerService(db)
    cricketer = service.get_by_id(cricketer_id)
    if not cricketer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cricketer with id {cricketer_id} not found"
        )
    return cricketer


@router.post("/", response_model=CricketerResponse, status_code=status.HTTP_201_CREATED)
def create_cricketer(
    cricketer: CricketerCreate, 
    db: Session = Depends(get_db)
):
    """Create a new cricketer."""
    service = CricketerService(db)
    return service.create(cricketer)


@router.put("/{cricketer_id}", response_model=CricketerResponse)
def update_cricketer(
    cricketer_id: int, 
    cricketer: CricketerUpdate, 
    db: Session = Depends(get_db)
):
    """Update an existing cricketer."""
    service = CricketerService(db)
    updated = service.update(cricketer_id, cricketer)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cricketer with id {cricketer_id} not found"
        )
    return updated


@router.delete("/{cricketer_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_cricketer(cricketer_id: int, db: Session = Depends(get_db)):
    """Delete a cricketer."""
    service = CricketerService(db)
    if not service.delete(cricketer_id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Cricketer with id {cricketer_id} not found"
        )
    return None
