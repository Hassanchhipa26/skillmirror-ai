"""
Fallback responses when Azure API keys are not available.
Used for testing and demo purposes.
"""

def get_fallback_mentor_feedback(student_code, reflection):
    """
    Generates fallback mentor feedback when Azure OpenAI is unavailable.
    """
    feedback = {
        "strengths": [
            "You demonstrated logical thinking in your approach",
            "Code structure shows understanding of basic programming concepts",
            "You attempted to break down the problem into steps"
        ],
        "weaknesses": [
            "Consider edge cases in your logic",
            "Variable naming could be more descriptive",
            "Add comments to explain complex logic"
        ],
        "learning_behavior": [
            "Shows willingness to reflect on the learning process",
            "Identifies areas of struggle, which is crucial for growth",
            "Demonstrates self-awareness in problem-solving approach"
        ],
        "overall_comment": "You're on the right track! Keep practicing and pay attention to code readability. Your reflection shows good self-awareness, which is key to improving as a programmer."
    }
    return feedback


def get_fallback_real_world_mapping(student_code, reflection):
    """
    Generates fallback real-world mapping when Azure OpenAI is unavailable.
    """
    mapping = {
        "concepts_detected": ["Loops", "Conditionals", "Variables", "Logic Building"],
        "real_world_applications": [
            {
                "concept": "Loops",
                "usage": "Data Processing Pipelines",
                "example": "Processing thousands of user records in e-commerce databases"
            },
            {
                "concept": "Conditionals",
                "usage": "Payment Validation Systems",
                "example": "Checking if user has sufficient balance before processing transaction"
            },
            {
                "concept": "Functions",
                "usage": "Backend API Services",
                "example": "Creating reusable endpoints for mobile apps and websites"
            },
            {
                "concept": "Logic Building",
                "usage": "Algorithm Development",
                "example": "Building recommendation systems, search algorithms, or automation tools"
            }
        ]
    }
    return mapping


def get_fallback_career_direction(student_code, reflection):
    """
    Generates fallback career hints when Azure OpenAI is unavailable.
    """
    career = {
        "primary_direction": "Backend Development / Logic-Heavy Roles",
        "confidence_level": "Moderate",
        "reasoning": [
            "Your code shows logical thinking, which is essential for backend systems",
            "You're comfortable with problem-solving and breaking down tasks",
            "Your reflection indicates interest in understanding 'how things work'"
        ],
        "potential_roles": [
            "Backend Developer (Python/Java/Node.js)",
            "Software Engineer (Logic & Algorithms)",
            "Data Engineer (Pipeline Development)",
            "API Developer"
        ],
        "next_steps": [
            "Practice more DSA problems to strengthen logic",
            "Build small backend projects (REST APIs, CRUD apps)",
            "Learn about databases and server-side architecture",
            "Explore frameworks like Flask, Django, or Express.js"
        ],
        "disclaimer": "This is a soft guidance based on your current skill demonstration, not a final prediction. Your career path will evolve with learning and experience."
    }
    return career


def get_fallback_language_analysis(text):
    """
    Generates fallback text analytics when Azure AI Language is unavailable.
    """
    analysis = {
        "key_phrases": [
            "problem solving",
            "logical thinking",
            "code structure",
            "learning process"
        ],
        "sentiment": {
            "overall": "positive",
            "confidence": 0.75
        },
        "effort_signals": [
            "Shows self-awareness",
            "Willing to learn",
            "Identifies challenges"
        ],
        "extracted_concepts": [
            "loops",
            "conditionals",
            "functions",
            "variables"
        ]
    }
    return analysis