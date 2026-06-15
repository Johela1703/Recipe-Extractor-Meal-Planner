from pydantic import BaseModel, ConfigDict
from typing import List, Dict, Optional
from datetime import datetime

class RecipeURL(BaseModel):
    url: str

class Ingredient(BaseModel):
    quantity: str
    unit: str
    item: str

class RecipeDetails(BaseModel):
    title: str
    cuisine_type: str
    prep_time: str
    cook_time: str
    total_time: str
    servings: str
    difficulty_level: str

class Nutrition(BaseModel):
    calories: str
    protein: str
    carbs: str
    fat: str

class RecipeData(BaseModel):
    recipe_details: RecipeDetails
    ingredients: List[Ingredient] = []
    instructions: List[str] = []
    nutrition: Optional[Nutrition] = None
    substitutions: List[str] = []
    shopping_list: Dict[str, List[str]] = {}
    related_recipes: List[str] = []

class RecipeCreate(BaseModel):
    url: str
    recipe_data: RecipeData

class Recipe(RecipeCreate):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)