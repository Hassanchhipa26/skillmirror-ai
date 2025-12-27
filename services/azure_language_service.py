"""
Azure AI Language Service Integration.
Extracts key phrases, sentiment, and concepts from student reflection.
"""

import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Check if Azure Language is available
AZURE_LANGUAGE_KEY = os.getenv('AZURE_LANGUAGE_KEY')
AZURE_LANGUAGE_ENDPOINT = os.getenv('AZURE_LANGUAGE_ENDPOINT')

# Try importing Azure SDK
try:
    from azure.ai.textanalytics import TextAnalyticsClient
    from azure.core.credentials import AzureKeyCredential
    AZURE_AVAILABLE = True
except ImportError:
    AZURE_AVAILABLE = False
    print("⚠️ Azure AI Text Analytics SDK not installed")


def is_azure_language_configured():
    """
    Check if Azure Language service is properly configured.
    """
    if not AZURE_AVAILABLE:
        return False
    
    if not AZURE_LANGUAGE_KEY or AZURE_LANGUAGE_KEY == 'your_azure_language_key_here':
        return False
    
    if not AZURE_LANGUAGE_ENDPOINT or 'your-resource-name' in AZURE_LANGUAGE_ENDPOINT:
        return False
    
    return True


def get_language_client():
    """
    Create and return Azure Text Analytics client.
    """
    if not is_azure_language_configured():
        return None
    
    try:
        credential = AzureKeyCredential(AZURE_LANGUAGE_KEY)
        client = TextAnalyticsClient(
            endpoint=AZURE_LANGUAGE_ENDPOINT,
            credential=credential
        )
        return client
    except Exception as e:
        print(f"❌ Error creating Azure Language client: {e}")
        return None


def analyze_student_reflection(reflection_text, student_code=""):
    """
    Analyze student reflection using Azure AI Language.
    
    Returns:
        dict: Analysis results including key phrases, sentiment, and concepts
    """
    client = get_language_client()
    
    # If Azure not available, return fallback
    if not client:
        print("⚠️ Azure Language not configured. Using fallback responses.")
        from utils.fallback_responses import get_fallback_language_analysis
        return get_fallback_language_analysis(reflection_text)
    
    try:
        # Combine reflection and code context for analysis
        combined_text = f"Student Reflection: {reflection_text}\n\nCode Context: {student_code[:500]}"
        documents = [combined_text]
        
        # Extract key phrases
        key_phrase_response = client.extract_key_phrases(documents=documents)[0]
        key_phrases = key_phrase_response.key_phrases if not key_phrase_response.is_error else []
        
        # Analyze sentiment
        sentiment_response = client.analyze_sentiment(documents=documents)[0]
        sentiment_result = {
            "overall": sentiment_response.sentiment if not sentiment_response.is_error else "neutral",
            "confidence": {
                "positive": sentiment_response.confidence_scores.positive if not sentiment_response.is_error else 0.5,
                "neutral": sentiment_response.confidence_scores.neutral if not sentiment_response.is_error else 0.5,
                "negative": sentiment_response.confidence_scores.negative if not sentiment_response.is_error else 0.0
            }
        }
        
        # Extract programming concepts mentioned
        programming_keywords = ['loop', 'if', 'else', 'function', 'variable', 'array', 
                               'condition', 'iteration', 'logic', 'algorithm', 'debug',
                               'syntax', 'code', 'program', 'solution']
        
        extracted_concepts = [phrase for phrase in key_phrases 
                             if any(keyword in phrase.lower() for keyword in programming_keywords)]
        
        # Detect effort signals
        effort_keywords = ['struggled', 'difficult', 'learned', 'understood', 'practiced',
                          'tried', 'attempted', 'figured out', 'realized', 'improved']
        
        effort_signals = [phrase for phrase in key_phrases
                         if any(keyword in phrase.lower() for keyword in effort_keywords)]
        
        # Compile analysis
        analysis = {
            "key_phrases": key_phrases[:10],  # Top 10 phrases
            "sentiment": sentiment_result,
            "effort_signals": effort_signals if effort_signals else ["Shows engagement with the task"],
            "extracted_concepts": extracted_concepts if extracted_concepts else ["basic programming concepts"],
            "azure_used": True
        }
        
        print("✅ Azure AI Language analysis completed")
        return analysis
        
    except Exception as e:
        print(f"❌ Azure Language API error: {e}")
        print("⚠️ Falling back to mock responses")
        from utils.fallback_responses import get_fallback_language_analysis
        return get_fallback_language_analysis(reflection_text)


def extract_skills_from_text(text):
    """
    Extract skill-related keywords from text.
    """
    client = get_language_client()
    
    if not client:
        # Fallback: Simple keyword extraction
        common_skills = ['python', 'loops', 'conditionals', 'functions', 'logic', 
                        'problem solving', 'debugging', 'algorithms']
        return [skill for skill in common_skills if skill in text.lower()]
    
    try:
        response = client.extract_key_phrases(documents=[text])[0]
        if not response.is_error:
            return response.key_phrases
        return []
    except Exception as e:
        print(f"❌ Skill extraction error: {e}")
        return []


# Test function
if __name__ == '__main__':
    print("Testing Azure AI Language Service...")
    print(f"Azure Available: {AZURE_AVAILABLE}")
    print(f"Azure Configured: {is_azure_language_configured()}")
    
    test_reflection = """
    I struggled with the nested loops at first. 
    I had to debug my code multiple times to understand the logic.
    Finally, I realized how the outer loop controls the rows and inner loop controls the columns.
    This helped me learn about iteration and control flow.
    """
    
    result = analyze_student_reflection(test_reflection)
    print("\n📊 Analysis Result:")
    print(f"Key Phrases: {result['key_phrases']}")
    print(f"Sentiment: {result['sentiment']['overall']}")
    print(f"Effort Signals: {result['effort_signals']}")