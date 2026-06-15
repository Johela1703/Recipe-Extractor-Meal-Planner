import requests
import json

# Test with force=true to skip cache
url = 'https://www.allrecipes.com/recipe/23891/grilled-cheese-sandwich/'

print('Testing with force=true parameter (skipping cache)...')
print('Waiting for LLM response (30-60 seconds)...\n')

try:
    response = requests.post(
        'http://localhost:8000/extract-recipe/?force=true',
        json={'url': url},
        timeout=180
    )

    print(f'Status: {response.status_code}\n')
    data = response.json()
    
    title = data.get('recipe_details', {}).get('title')
    ingredients = data.get('ingredients', [])
    instructions = data.get('instructions', [])
    nutrition = data.get('nutrition', {})
    
    print(f'Title: {title}')
    print(f'Ingredients: {len(ingredients)}')
    print(f'Instructions: {len(instructions)}')
    print(f'Has Nutrition: {bool(nutrition.get("calories") and nutrition.get("calories") != "Unknown")}')
    
    if title != 'Extraction Failed':
        print('\n✓ SUCCESS: Real recipe data extracted!')
        print(f'\nRecipe Details:')
        print(json.dumps(data.get('recipe_details'), indent=2))
    else:
        print('\n✗ Extraction failed - check logs')
        print('Full response:')
        print(json.dumps(data, indent=2)[:500])
        
except Exception as e:
    print(f'Error: {e}')
