"""
Cricketer model - represents a cricket card in the database.
Updated for IPL stats with rarity system.
"""
from sqlalchemy import Column, Integer, String, Float, Enum
from sqlalchemy.orm import validates
import enum
from app.core.database import Base


class Rarity(str, enum.Enum):
    """Card rarity levels."""
    COMMON = "common"
    RARE = "rare"
    LEGENDARY = "legendary"


class Cricketer(Base):
    """
    Cricket player card with IPL stats.
    6 stats for the game: matches, runs, batting_avg, strike_rate, economy, wickets
    """
    __tablename__ = "cricketers"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    country = Column(String(50), nullable=False)
    role = Column(String(50), nullable=False)  # Batsman, Bowler, All-rounder, Wicketkeeper
    ipl_team = Column(String(50), nullable=False)  # Team they're most associated with
    image_url = Column(String(500), nullable=True)
    rarity = Column(String(20), default=Rarity.COMMON.value)  # common, rare, legendary
    
    # IPL Game stats - 6 stats for comparison
    matches = Column(Integer, default=0)           # IPL matches played
    runs = Column(Integer, default=0)              # Total IPL runs
    batting_avg = Column(Float, default=0.0)       # IPL batting average
    strike_rate = Column(Float, default=0.0)       # IPL strike rate
    wickets = Column(Integer, default=0)           # Total IPL wickets
    economy = Column(Float, nullable=True)         # IPL economy (None = never bowled = infinity)
    
    def __repr__(self):
        return f"<Cricketer(name='{self.name}', team='{self.ipl_team}', rarity='{self.rarity}')>"
