"""
Cricketer service - business logic for cricketer CRUD operations.
"""
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional
import random

from app.models.cricketer import Cricketer
from app.schemas.cricketer import CricketerCreate, CricketerUpdate


class CricketerService:
    """Service class for Cricketer operations."""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get_all(self, skip: int = 0, limit: int = 100) -> list[Cricketer]:
        """Get all cricketers with pagination."""
        return self.db.query(Cricketer).offset(skip).limit(limit).all()
    
    def get_by_id(self, cricketer_id: int) -> Optional[Cricketer]:
        """Get a cricketer by ID."""
        return self.db.query(Cricketer).filter(Cricketer.id == cricketer_id).first()
    
    def get_random(self, exclude_ids: list[int] = None) -> Optional[Cricketer]:
        """Get a random cricketer, optionally excluding certain IDs."""
        query = self.db.query(Cricketer)
        if exclude_ids:
            query = query.filter(Cricketer.id.notin_(exclude_ids))
        
        # Get count and random offset
        count = query.count()
        if count == 0:
            return None
        
        random_offset = random.randint(0, count - 1)
        return query.offset(random_offset).first()
    
    def get_two_random(self, exclude_ids: list[int] = None) -> tuple[Optional[Cricketer], Optional[Cricketer]]:
        """Get two different random cricketers for player and CPU."""
        query = self.db.query(Cricketer)
        if exclude_ids:
            query = query.filter(Cricketer.id.notin_(exclude_ids))
        
        cricketers = query.all()
        if len(cricketers) < 2:
            return None, None
        
        selected = random.sample(cricketers, 2)
        return selected[0], selected[1]
    
    def create(self, cricketer_data: CricketerCreate) -> Cricketer:
        """Create a new cricketer."""
        db_cricketer = Cricketer(**cricketer_data.model_dump())
        self.db.add(db_cricketer)
        self.db.commit()
        self.db.refresh(db_cricketer)
        return db_cricketer
    
    def update(self, cricketer_id: int, cricketer_data: CricketerUpdate) -> Optional[Cricketer]:
        """Update an existing cricketer."""
        db_cricketer = self.get_by_id(cricketer_id)
        if not db_cricketer:
            return None
        
        update_data = cricketer_data.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_cricketer, field, value)
        
        self.db.commit()
        self.db.refresh(db_cricketer)
        return db_cricketer
    
    def delete(self, cricketer_id: int) -> bool:
        """Delete a cricketer."""
        db_cricketer = self.get_by_id(cricketer_id)
        if not db_cricketer:
            return False
        
        self.db.delete(db_cricketer)
        self.db.commit()
        return True
    
    def get_count(self) -> int:
        """Get total count of cricketers."""
        return self.db.query(func.count(Cricketer.id)).scalar()
