from sqlalchemy.orm import Session
import models, schemas

def get_recipe_by_url(db: Session, url: str):
    return db.query(models.Recipe).filter(models.Recipe.url == url).first()

def get_recipes(db: Session, skip: int = 0, limit: int = 100):
    return db.query(models.Recipe).offset(skip).limit(limit).all()

def create_recipe(db: Session, recipe: schemas.RecipeCreate):
    # Support both Pydantic v1 (.dict) and v2 (.model_dump)
    recipe_data_dict = (
        recipe.recipe_data.model_dump()
        if hasattr(recipe.recipe_data, "model_dump")
        else recipe.recipe_data.dict()
    )
    db_recipe = models.Recipe(url=recipe.url, recipe_data=recipe_data_dict)
    db.add(db_recipe)
    db.commit()
    db.refresh(db_recipe)
    return db_recipe