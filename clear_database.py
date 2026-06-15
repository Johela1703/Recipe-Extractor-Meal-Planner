"""
Clear all recipes from database for fresh testing
"""
import sys
import os

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from database import SessionLocal, engine
from models import Recipe, Base

# Ensure tables exist
Base.metadata.create_all(bind=engine)

# Create connection to database
db = SessionLocal()

try:
    # Delete all recipes
    all_recipes = db.query(Recipe).all()
    print(f"Found {len(all_recipes)} recipes in database")
    
    for recipe in all_recipes:
        print(f"  Deleting: {recipe.url[:60]}...")
        db.delete(recipe)
    
    db.commit()
    print(f"\n✅ All recipes deleted from database!")
    
    # Verify
    remaining = db.query(Recipe).count()
    print(f"Remaining recipes: {remaining}")
    
except Exception as e:
    print(f"❌ Error: {e}")
    import traceback
    traceback.print_exc()
    db.rollback()
finally:
    db.close()
