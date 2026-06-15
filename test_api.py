import requests
import json

# Test 1: Root endpoint
print("Testing Root endpoint...")
try:
    response = requests.get("http://localhost:8000/")
    print(f"✓ Root: {response.status_code} - {response.json()}")
except Exception as e:
    print(f"✗ Root Error: {e}")

# Test 2: Get recipes
print("\nTesting Get Recipes endpoint...")
try:
    response = requests.get("http://localhost:8000/recipes/")
    print(f"✓ Recipes: {response.status_code}")
    data = response.json()
    print(f"  Found {len(data)} recipes")
except Exception as e:
    print(f"✗ Recipes Error: {e}")

# Test 3: Extract recipe
print("\nTesting Extract Recipe endpoint...")
try:
    payload = {"url": "https://www.allrecipes.com/recipe/239047/one-pan-orecchiette-pasta/"}
    response = requests.post(
        "http://localhost:8000/extract-recipe/",
        json=payload,
        timeout=20
    )
    print(f"✓ Extract Recipe: {response.status_code}")
    if response.status_code == 200:
        data = response.json()
        print(f"  Recipe Title: {data.get('recipe_details', {}).get('title', 'N/A')}")
except Exception as e:
    print(f"✗ Extract Recipe Error: {e}")

print("\nAll tests completed!")
