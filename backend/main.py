from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import uvicorn
import requests
from bs4 import BeautifulSoup

import crud
import models
import schemas
import llm
from database import SessionLocal, engine

# Create database tables
models.Base.metadata.create_all(bind=engine)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Full browser-like headers to avoid anti-bot 403/404 blocks
BROWSER_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/125.0.0.0 Safari/537.36"
    ),
    "Accept": (
        "text/html,application/xhtml+xml,application/xml;"
        "q=0.9,image/avif,image/webp,image/apng,*/*;"
        "q=0.8,application/signed-exchange;v=b3;q=0.7"
    ),
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
    "Sec-Fetch-Dest": "document",
    "Sec-Fetch-Mode": "navigate",
    "Sec-Fetch-Site": "none",
    "Sec-Fetch-User": "?1",
    "Cache-Control": "max-age=0",
}


@app.post("/extract-recipe/", response_model=schemas.RecipeData)
async def extract_recipe(
    recipe_url: schemas.RecipeURL,
    force: bool = False,
    db: Session = Depends(get_db)
):
    # Check if recipe already exists in DB (avoids re-calling Gemini)
    # Skip cache if force=True
    if not force:
        db_recipe = crud.get_recipe_by_url(db, url=recipe_url.url)
        if db_recipe:
            print(f"[CACHE] Returning cached recipe for: {recipe_url.url}")
            return db_recipe.recipe_data
    else:
        print(f"[FORCE] Force flag set - skipping cache for: {recipe_url.url}")

    # Fetch recipe webpage with full browser headers
    try:
        session = requests.Session()
        session.headers.update(BROWSER_HEADERS)

        response = session.get(
            recipe_url.url,
            timeout=20,
            allow_redirects=True,
        )

        # Some sites return 200 with an error page instead of a 4xx,
        # so raise_for_status only blocks genuine HTTP errors
        response.raise_for_status()

    except requests.RequestException as e:
        raise HTTPException(
            status_code=400,
            detail=f"Could not fetch URL: {e}"
        )

    # Parse HTML
    soup = BeautifulSoup(response.content, "html.parser")
    html_content = str(soup)

    # Extract recipe using LLM
    try:
        extracted_data = llm.extract_recipe_data(html_content)

    except Exception as e:
        print(f"Error extracting recipe data: {e}")

        raise HTTPException(
            status_code=500,
            detail=f"Error extracting recipe data: {str(e)}"
        )

    # Generate enhancements (skip if LLM is unavailable or quota exceeded)
    # Since Google Gemini free tier quota is usually low, skip enhancements to avoid timeouts
    enhancements = {
        "nutrition": {
            "calories": "Unknown",
            "protein": "Unknown",
            "carbs": "Unknown",
            "fat": "Unknown"
        },
        "substitutions": [],
        "shopping_list": {
            "Produce": [],
            "Dairy": [],
            "Pantry": [],
            "Proteins": [],
            "Condiments": []
        },
        "related_recipes": []
    }

    # Merge extracted data and enhancements
    full_recipe_data = {
        **extracted_data,
        **enhancements
    }

    # Save to database
    try:
        recipe_to_create = schemas.RecipeCreate(
            url=recipe_url.url,
            recipe_data=full_recipe_data
        )

        crud.create_recipe(
            db=db,
            recipe=recipe_to_create
        )

    except Exception as e:
        print(f"Error saving recipe: {e}")

        raise HTTPException(
            status_code=500,
            detail=f"Error saving recipe: {str(e)}"
        )

    return full_recipe_data


@app.get("/recipes/", response_model=list[schemas.Recipe])
def read_recipes(
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db)
):
    recipes = crud.get_recipes(
        db,
        skip=skip,
        limit=limit
    )

    return recipes


@app.get("/")
def root():
    return {"message": "Recipe Extractor API Running"}


if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=8000
    )