import os
import json
import re
from dotenv import load_dotenv

load_dotenv()

try:
    from langchain_google_genai import ChatGoogleGenerativeAI
    from langchain_core.prompts import PromptTemplate
    from langchain_core.output_parsers import StrOutputParser

    LANGCHAIN_AVAILABLE = True
    print("✅ LangChain Google GenAI loaded successfully")

except ImportError as e:
    print(f"❌ LangChain Import Error: {e}")
    LANGCHAIN_AVAILABLE = False


def parse_llm_json(response: str) -> dict:
    """
    Safely parse JSON from LLM response.
    Strips markdown code fences (```json ... ```) that Gemini often adds.
    """
    # Remove markdown code fences if present
    cleaned = re.sub(r"^```(?:json)?\s*", "", response.strip())
    cleaned = re.sub(r"\s*```$", "", cleaned.strip())
    return json.loads(cleaned)


def get_llm():
    if not LANGCHAIN_AVAILABLE:
        return None

    api_key = os.getenv("GOOGLE_API_KEY")

    if not api_key:
        raise ValueError(
            "GOOGLE_API_KEY not found in .env file"
        )

    return ChatGoogleGenerativeAI(
        model="gemini-2.0-flash",
        google_api_key=api_key
    )


def get_recipe_extraction_chain():
    llm = get_llm()

    with open("prompts/recipe_extraction.txt", "r", encoding="utf-8") as f:
        template = f.read()

    prompt = PromptTemplate.from_template(template)

    return prompt | llm | StrOutputParser()


def get_nutrition_estimation_chain():
    llm = get_llm()

    with open("prompts/nutrition_estimation.txt", "r", encoding="utf-8") as f:
        template = f.read()

    prompt = PromptTemplate.from_template(template)

    return prompt | llm | StrOutputParser()


def get_substitution_generation_chain():
    llm = get_llm()

    with open("prompts/substitution_generation.txt", "r", encoding="utf-8") as f:
        template = f.read()

    prompt = PromptTemplate.from_template(template)

    return prompt | llm | StrOutputParser()


def get_meal_planning_chain():
    llm = get_llm()

    with open("prompts/meal_planning.txt", "r", encoding="utf-8") as f:
        template = f.read()

    prompt = PromptTemplate.from_template(template)

    return prompt | llm | StrOutputParser()


def extract_recipe_data(html_content: str):

    log_msg = f"\n{'='*60}\nSTARTING RECIPE EXTRACTION\nLANGCHAIN_AVAILABLE = {LANGCHAIN_AVAILABLE}\nHTML Content Length = {len(html_content)}\n{'='*60}\n"
    print(log_msg, flush=True)
    
    if not LANGCHAIN_AVAILABLE:
        msg = "LangChain not available - returning sample data\n"
        print(msg, flush=True)
        return {
            "recipe_details": {
                "title": "Sample Recipe",
                "cuisine_type": "International",
                "prep_time": "15 minutes",
                "cook_time": "20 minutes",
                "total_time": "35 minutes",
                "servings": "4",
                "difficulty_level": "Medium"
            },
            "ingredients": [
                {
                    "quantity": "2",
                    "unit": "cups",
                    "item": "flour"
                }
            ],
            "instructions": [
                "Mix ingredients",
                "Cook until done"
            ]
        }

    try:
        msg = "Creating recipe extraction chain...\n"
        print(msg, flush=True)
        
        chain = get_recipe_extraction_chain()
        
        msg = "Chain created successfully\n"
        print(msg, flush=True)

        msg = "Invoking LLM with HTML content...\n"
        print(msg, flush=True)
        
        response = chain.invoke({
            "html_content": html_content[:30000]
        })

        msg = f"\nGemini Response received:\nResponse type: {type(response)}\nResponse length: {len(response) if isinstance(response, str) else 'N/A'}\nFirst 200 chars: {response[:200]}\n"
        print(msg, flush=True)

        msg = "Parsing JSON response...\n"
        print(msg, flush=True)
        
        parsed = parse_llm_json(response)
        
        msg = f"Parsed successfully!\nRecipe title: {parsed.get('recipe_details', {}).get('title')}\nIngredients: {len(parsed.get('ingredients', []))}\nInstructions: {len(parsed.get('instructions', []))}\n"
        print(msg, flush=True)
        
        return parsed

    except Exception as e:
        import traceback
        msg = f"\nRecipe Extraction Error:\nError Type: {type(e).__name__}\nError Message: {str(e)}\n"
        print(msg, flush=True)
        print(f"Full traceback: {traceback.format_exc()}")
        
        msg = "\nLLM extraction failed - attempting HTML fallback parsing...\n"
        print(msg, flush=True)
        
        # Fallback: Try to extract recipe from HTML using BeautifulSoup
        try:
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(html_content, 'html.parser')
            
            # Try common recipe meta tags and structured data
            title = "Unknown Recipe"
            
            # Try JSON-LD schema
            for script in soup.find_all('script', {'type': 'application/ld+json'}):
                try:
                    data = json.loads(script.string)
                    if isinstance(data, dict):
                        if data.get('@type') == 'Recipe':
                            title = data.get('name', 'Unknown Recipe')
                            break
                        elif 'recipe' in str(data).lower():
                            title = data.get('name', 'Unknown Recipe')
                            break
                    elif isinstance(data, list):
                        for item in data:
                            if isinstance(item, dict) and item.get('@type') == 'Recipe':
                                title = item.get('name', 'Unknown Recipe')
                                break
                except:
                    pass
            
            # Try og:title meta tag
            if title == "Unknown Recipe":
                og_title = soup.find('meta', {'property': 'og:title'})
                if og_title:
                    title = og_title.get('content', 'Unknown Recipe')
            
            # Try title tag
            if title == "Unknown Recipe":
                title_tag = soup.find('title')
                if title_tag:
                    title = title_tag.text.split('|')[0].strip()
            
            msg = f"HTML Fallback: Extracted title: {title}\n"
            print(msg, flush=True)
            
            return {
                "recipe_details": {
                    "title": title,
                    "cuisine_type": "International",
                    "prep_time": "Not specified",
                    "cook_time": "Not specified",
                    "total_time": "Not specified",
                    "servings": "Not specified",
                    "difficulty_level": "Medium"
                },
                "ingredients": [
                    {
                        "quantity": "See",
                        "unit": "webpage",
                        "item": "for full recipe details"
                    }
                ],
                "instructions": [
                    "Please visit the full recipe page for complete instructions"
                ]
            }
        except Exception as fallback_error:
            msg = f"HTML fallback also failed: {fallback_error}\n"
            print(msg, flush=True)

        return {
            "recipe_details": {
                "title": "Extraction Failed",
                "cuisine_type": "Unknown",
                "prep_time": "",
                "cook_time": "",
                "total_time": "",
                "servings": "",
                "difficulty_level": ""
            },
            "ingredients": [],
            "instructions": []
        }


def generate_enhancements(ingredients: list):

    default_enhancements = {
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

    if not LANGCHAIN_AVAILABLE:
        return default_enhancements

    if not ingredients:
        return default_enhancements

    try:
        ingredients_str = ", ".join(
            [
                f"{i.get('quantity', '')} "
                f"{i.get('unit', '')} "
                f"{i.get('item', '')}"
                for i in ingredients
            ]
        )

        nutrition_chain = get_nutrition_estimation_chain()
        substitution_chain = get_substitution_generation_chain()

        try:
            nutrition_response = nutrition_chain.invoke(
                {"ingredients": ingredients_str}
            )

            # FIX: strip code fences before parsing
            default_enhancements["nutrition"] = parse_llm_json(
                nutrition_response
            )

        except Exception as e:
            print(f"Nutrition Error: {e}")

        try:
            substitution_response = substitution_chain.invoke(
                {"ingredients": ingredients_str}
            )

            if isinstance(substitution_response, str):
                # FIX: strip code fences before parsing
                default_enhancements["substitutions"] = parse_llm_json(
                    substitution_response
                )
            else:
                default_enhancements["substitutions"] = substitution_response

        except Exception as e:
            print(f"Substitution Error: {e}")

    except Exception as e:
        print(f"Enhancement Error: {e}")

    return default_enhancements