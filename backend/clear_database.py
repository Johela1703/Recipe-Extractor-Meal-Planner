"""Clear all recipes from the database"""
import sys
from database import SessionLocal, engine
from models import Base
import models  # Import models to register them

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

# Get session
db = SessionLocal()

try:
    # Delete all recipes
    db.query(models.Recipe).delete()
    db.commit()
    
    # Verify deletion
    remaining = db.query(models.Recipe).count()
    print(f"[OK] All recipes deleted from database! Remaining recipes: {remaining}")
    
except Exception as e:
    db.rollback()
    print(f"[ERROR] Failed to clear database: {e}")
    sys.exit(1)
    
finally:
    db.close()
