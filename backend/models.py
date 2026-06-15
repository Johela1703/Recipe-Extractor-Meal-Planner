from sqlalchemy import Column, Integer, String, JSON, DateTime
from database import Base
import datetime

class Recipe(Base):
    __tablename__ = "recipes"

    id = Column(Integer, primary_key=True, index=True)
    url = Column(String, unique=True, index=True)
    recipe_data = Column(JSON)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)