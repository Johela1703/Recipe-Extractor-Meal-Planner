import requests
import json

url = 'https://www.allrecipes.com/recipe/23891/grilled-cheese-sandwich/'

# Try without force flag to get cached result
print('Requesting cached recipe...')
response = requests.post(
    'http://localhost:8000/extract-recipe/',
    json={'url': url},
    timeout=60
)

print(f'Status: {response.status_code}')
data = response.json()

title = data.get('recipe_details', {}).get('title')
print(f'Title: {title}')
print(f'Ingredients: {len(data.get("ingredients", []))}')
print(f'Instructions: {len(data.get("instructions", []))}')

print('\nFull response:')
print(json.dumps(data, indent=2)[:1000])
