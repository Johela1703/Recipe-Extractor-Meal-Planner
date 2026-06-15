import requests
import json

print("Testing Recipe Extraction...")
print("="*60)

# Test the extract-recipe endpoint
url = "https://www.allrecipes.com/recipe/23891/grilled-cheese-sandwich/"

print(f"Extracting from: {url}")
print("Waiting for response (this may take 30-60 seconds)...")

try:
    response = requests.post(
        "http://localhost:8000/extract-recipe/",
        json={"url": url},
        timeout=120
    )

    print(f"\nStatus Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        
        print("\n" + "="*60)
        print("EXTRACTION RESULTS:")
        print("="*60)
        
        # Check if it's sample data
        is_sample = data.get("recipe_details", {}).get("title") == "Sample Recipe"
        
        print(f"\n✓ Recipe Title: {data.get('recipe_details', {}).get('title')}")
        print(f"✓ Cuisine: {data.get('recipe_details', {}).get('cuisine_type')}")
        print(f"✓ Prep Time: {data.get('recipe_details', {}).get('prep_time')}")
        print(f"✓ Cook Time: {data.get('recipe_details', {}).get('cook_time')}")
        print(f"✓ Servings: {data.get('recipe_details', {}).get('servings')}")
        print(f"✓ Difficulty: {data.get('recipe_details', {}).get('difficulty_level')}")
        
        ingredients = data.get("ingredients", [])
        print(f"\n✓ Ingredients ({len(ingredients)} items):")
        for ing in ingredients[:3]:
            print(f"  - {ing.get('quantity')} {ing.get('unit')} {ing.get('item')}")
        if len(ingredients) > 3:
            print(f"  ... and {len(ingredients) - 3} more")
        
        instructions = data.get("instructions", [])
        print(f"\n✓ Instructions ({len(instructions)} steps):")
        for i, step in enumerate(instructions[:2], 1):
            print(f"  {i}. {step[:60]}...")
        if len(instructions) > 2:
            print(f"  ... and {len(instructions) - 2} more steps")
        
        nutrition = data.get("nutrition", {})
        print(f"\n✓ Nutrition:")
        print(f"  - Calories: {nutrition.get('calories', 'N/A')}")
        print(f"  - Protein: {nutrition.get('protein', 'N/A')}")
        print(f"  - Carbs: {nutrition.get('carbs', 'N/A')}")
        print(f"  - Fat: {nutrition.get('fat', 'N/A')}")
        
        subs = data.get("substitutions", [])
        print(f"\n✓ Substitutions ({len(subs)} items):")
        for sub in subs[:2]:
            print(f"  - {sub[:60]}...")
        
        print("\n" + "="*60)
        
        if is_sample:
            print("⚠️  WARNING: Received SAMPLE DATA (fallback mode)")
            print("This means the LLM extraction is not working properly!")
        else:
            print("✅ SUCCESS: Received REAL recipe data from LLM!")
        
        print("\nFull Response:")
        print(json.dumps(data, indent=2)[:1000] + "\n...")
        
    else:
        print(f"Error: {response.text}")

except Exception as e:
    print(f"❌ Error: {e}")
