"""
Azure OpenAI Service Integration.
Generates mentor feedback, real-world mapping, and career direction hints.
IMPORTANT: Does NOT generate code solutions - only analyzes and guides.
"""

import os
import json
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Azure OpenAI configuration
AZURE_OPENAI_KEY = os.getenv('AZURE_OPENAI_KEY')
AZURE_OPENAI_ENDPOINT = os.getenv('AZURE_OPENAI_ENDPOINT')
AZURE_OPENAI_DEPLOYMENT = os.getenv('AZURE_OPENAI_DEPLOYMENT_NAME', 'gpt-4')

# Try importing OpenAI SDK
try:
    from openai import AzureOpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    print("⚠️ OpenAI SDK not installed")


def is_azure_openai_configured():
    """
    Check if Azure OpenAI is properly configured.
    """
    if not OPENAI_AVAILABLE:
        return False
    
    if not AZURE_OPENAI_KEY or AZURE_OPENAI_KEY == 'your_azure_openai_key_here':
        return False
    
    if not AZURE_OPENAI_ENDPOINT or 'your-resource-name' in AZURE_OPENAI_ENDPOINT:
        return False
    
    return True


def get_openai_client():
    """
    Create and return Azure OpenAI client.
    """
    if not is_azure_openai_configured():
        return None
    
    try:
        client = AzureOpenAI(
            api_key=AZURE_OPENAI_KEY,
            api_version="2024-02-15-preview",
            azure_endpoint=AZURE_OPENAI_ENDPOINT
        )
        return client
    except Exception as e:
        print(f"❌ Error creating Azure OpenAI client: {e}")
        return None


def generate_mentor_feedback(student_code, reflection, language_analysis):
    """
    Generate AI mentor feedback based on code and reflection.
    Does NOT generate code solutions.
    """
    client = get_openai_client()
    
    # If Azure not available, use fallback
    if not client:
        print("⚠️ Azure OpenAI not configured. Using fallback responses.")
        from utils.fallback_responses import get_fallback_mentor_feedback
        return get_fallback_mentor_feedback(student_code, reflection)
    
    try:
        # Create mentor prompt
        prompt = f"""You are an AI programming mentor for students. Your role is to:
1. Analyze their thinking process and effort
2. Identify strengths and areas for improvement
3. Guide learning behavior (NOT generate code solutions)

Student's Code:
```
{student_code}
```

Student's Reflection:
{reflection}

Text Analysis Insights:
- Key Phrases: {language_analysis.get('key_phrases', [])}
- Sentiment: {language_analysis.get('sentiment', {}).get('overall', 'neutral')}
- Effort Signals: {language_analysis.get('effort_signals', [])}

Generate feedback in JSON format with these keys:
- strengths: [list of 3 strengths in their approach]
- weaknesses: [list of 3 areas to improve - NO code solutions]
- learning_behavior: [list of 2-3 observations about their learning process]
- overall_comment: a brief encouraging comment (2-3 sentences)

IMPORTANT: Do NOT provide code solutions or fixes. Only guide thinking and approach.
"""

        response = client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": "You are a helpful programming mentor who guides students without giving them direct code solutions."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=800
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # Try to parse JSON
        try:
            # Remove markdown code blocks if present
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            feedback = json.loads(result_text)
            feedback['azure_used'] = True
            print("✅ Azure OpenAI mentor feedback generated")
            return feedback
            
        except json.JSONDecodeError:
            print("⚠️ JSON parsing failed, using structured fallback")
            return {
                "strengths": ["Shows effort in problem-solving", "Code structure is logical", "Demonstrates learning mindset"],
                "weaknesses": ["Consider edge cases", "Add more comments", "Test with different inputs"],
                "learning_behavior": ["Reflects on the process", "Identifies areas of difficulty"],
                "overall_comment": result_text[:200],
                "azure_used": True
            }
        
    except Exception as e:
        print(f"❌ Azure OpenAI API error: {e}")
        print("⚠️ Falling back to mock responses")
        from utils.fallback_responses import get_fallback_mentor_feedback
        return get_fallback_mentor_feedback(student_code, reflection)


def generate_real_world_mapping(student_code, reflection, language_analysis):
    """
    Generate real-world concept mapping (where concepts are used professionally).
    """
    client = get_openai_client()
    
    if not client:
        print("⚠️ Azure OpenAI not configured. Using fallback responses.")
        from utils.fallback_responses import get_fallback_real_world_mapping
        return get_fallback_real_world_mapping(student_code, reflection)
    
    try:
        concepts = language_analysis.get('extracted_concepts', ['loops', 'conditionals'])
        
        prompt = f"""Based on the student's code and reflection, identify programming concepts used and map them to real-world professional usage.

Student's Code:
```
{student_code}
```

Detected Concepts: {concepts}

Generate a JSON response with:
- concepts_detected: [list of programming concepts used]
- real_world_applications: [
    {{
        "concept": "concept name",
        "usage": "professional usage area",
        "example": "specific real-world example"
    }}
  ] (provide 3-4 mappings)

Focus on: backend systems, APIs, data processing, production software.
"""

        response = client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": "You are an expert at connecting programming concepts to real-world professional usage."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.6,
            max_tokens=600
        )
        
        result_text = response.choices[0].message.content.strip()
        
        try:
            # Clean JSON
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            mapping = json.loads(result_text)
            mapping['azure_used'] = True
            print("✅ Azure OpenAI real-world mapping generated")
            return mapping
            
        except json.JSONDecodeError:
            print("⚠️ JSON parsing failed for mapping")
            from utils.fallback_responses import get_fallback_real_world_mapping
            return get_fallback_real_world_mapping(student_code, reflection)
        
    except Exception as e:
        print(f"❌ Azure OpenAI API error: {e}")
        from utils.fallback_responses import get_fallback_real_world_mapping
        return get_fallback_real_world_mapping(student_code, reflection)


def generate_career_direction(student_code, reflection, feedback, language_analysis):
    """
    Generate soft career direction hints (NOT predictions).
    """
    client = get_openai_client()
    
    if not client:
        print("⚠️ Azure OpenAI not configured. Using fallback responses.")
        from utils.fallback_responses import get_fallback_career_direction
        return get_fallback_career_direction(student_code, reflection)
    
    try:
        prompt = f"""Based on student's code, reflection, and learning behavior, suggest soft career direction hints.

Student's Code:
```
{student_code}
```

Student's Reflection:
{reflection}

Strengths: {feedback.get('strengths', [])}
Sentiment: {language_analysis.get('sentiment', {}).get('overall', 'neutral')}

Generate JSON response with:
- primary_direction: "suggested area (e.g., Backend Development, Logic-Heavy Roles)"
- confidence_level: "Low/Moderate/High"
- reasoning: [list of 2-3 reasons for this suggestion]
- potential_roles: [list of 3-4 specific job roles]
- next_steps: [list of 3-4 actionable learning steps]
- disclaimer: "This is soft guidance based on current demonstration, not a final prediction."

Be encouraging but realistic. Focus on: backend, algorithms, data engineering, API development.
"""

        response = client.chat.completions.create(
            model=AZURE_OPENAI_DEPLOYMENT,
            messages=[
                {"role": "system", "content": "You are a career guidance counselor for programming students. Provide soft hints, not predictions."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=700
        )
        
        result_text = response.choices[0].message.content.strip()
        
        try:
            # Clean JSON
            if "```json" in result_text:
                result_text = result_text.split("```json")[1].split("```")[0].strip()
            elif "```" in result_text:
                result_text = result_text.split("```")[1].split("```")[0].strip()
            
            career = json.loads(result_text)
            career['azure_used'] = True
            print("✅ Azure OpenAI career direction generated")
            return career
            
        except json.JSONDecodeError:
            print("⚠️ JSON parsing failed for career hints")
            from utils.fallback_responses import get_fallback_career_direction
            return get_fallback_career_direction(student_code, reflection)
        
    except Exception as e:
        print(f"❌ Azure OpenAI API error: {e}")
        from utils.fallback_responses import get_fallback_career_direction
        return get_fallback_career_direction(student_code, reflection)


# Test function
if __name__ == '__main__':
    print("Testing Azure OpenAI Service...")
    print(f"OpenAI Available: {OPENAI_AVAILABLE}")
    print(f"Azure OpenAI Configured: {is_azure_openai_configured()}")
    
    test_code = """
for i in range(1, 6):
    for j in range(1, i+1):
        print(j, end=' ')
    print()
"""
    
    test_reflection = "I struggled with nested loops but finally understood the pattern."
    test_analysis = {"key_phrases": ["nested loops", "pattern"], "sentiment": {"overall": "positive"}}
    
    feedback = generate_mentor_feedback(test_code, test_reflection, test_analysis)
    print(f"\n✅ Feedback: {feedback.get('overall_comment', 'N/A')}")