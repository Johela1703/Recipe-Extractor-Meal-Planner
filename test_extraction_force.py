import requests
import json

def test_extraction():
    """Test recipe extraction with force=true to skip cache"""
    
    url = 'https://www.allrecipes.com/recipe/23891/grilled-cheese-sandwich/'
    
    print('\n' + '='*60)
    print('RECIPE EXTRACTION TEST - Force Mode (Skip Cache)')
    print('='*60)
    print(f'URL: {url}\n')
    
    try:
        print('Sending request to backend (timeout: 60 seconds)...\n')
        
        # Use force=true to skip cache
        response = requests.post(
            'http://localhost:8000/extract-recipe/?force=true',
            json={'url': url},
            timeout=120
        )
        
        print(f'Status Code: {response.status_code}\n')
        
        if response.status_code != 200:
            print(f'Error: {response.text}')
            return False
        
        data = response.json()
        
        recipe_details = data.get('recipe_details', {})
        ingredients = data.get('ingredients', [])
        instructions = data.get('instructions', [])
        nutrition = data.get('nutrition', {})
        
        print('='*60)
        print('RECIPE DETAILS')
        print('='*60)
        print(f"Title: {recipe_details.get('title')}")
        print(f"Cuisine: {recipe_details.get('cuisine_type')}")
        print(f"Prep Time: {recipe_details.get('prep_time')}")
        print(f"Cook Time: {recipe_details.get('cook_time')}")
        print(f"Servings: {recipe_details.get('servings')}")
        print(f"Difficulty: {recipe_details.get('difficulty_level')}")
        
        print('\n' + '='*60)
        print(f'INGREDIENTS ({len(ingredients)} items)')
        print('='*60)
        for i, ing in enumerate(ingredients[:5], 1):
            q = ing.get('quantity', '')
            u = ing.get('unit', '')
            item = ing.get('item', '')
            print(f"{i}. {q} {u} {item}".strip())
        if len(ingredients) > 5:
            print(f"... and {len(ingredients) - 5} more")
        
        print('\n' + '='*60)
        print(f'INSTRUCTIONS ({len(instructions)} steps)')
        print('='*60)
        for i, inst in enumerate(instructions[:3], 1):
            print(f"{i}. {inst}")
        if len(instructions) > 3:
            print(f"... and {len(instructions) - 3} more")
        
        print('\n' + '='*60)
        print('NUTRITION')
        print('='*60)
        print(f"Calories: {nutrition.get('calories')}")
        print(f"Protein: {nutrition.get('protein')}")
        print(f"Carbs: {nutrition.get('carbs')}")
        print(f"Fat: {nutrition.get('fat')}")
        
        # Check if extraction was successful
        title = recipe_details.get('title', '').lower()
        is_success = title and 'extraction failed' not in title and 'sample' not in title
        
        print('\n' + '='*60)
        if is_success:
            print('✓ SUCCESS: Real recipe data extracted!')
        else:
            print('✗ FAILURE: No real recipe data extracted')
        print('='*60 + '\n')
        
        return is_success
        
    except requests.exceptions.Timeout:
        print('ERROR: Request timeout (backend may be too slow)')
        return False
    except requests.exceptions.ConnectionError:
        print('ERROR: Cannot connect to backend (is it running on port 8000?)')
        return False
    except Exception as e:
        print(f'ERROR: {e}')
        return False

if __name__ == '__main__':
    test_extraction()
