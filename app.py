"""
SkillMirror AI - Main Flask Application
Programming & Logic Skill Discovery Platform for Microsoft Imagine Cup
"""

from flask import Flask, render_template, request, redirect, url_for, session, jsonify
import os
import json
from dotenv import load_dotenv

# Import database functions
from database.init_db import init_database, save_submission, get_task_by_id

# Import Azure AI services
from services.azure_openai_service import (
    generate_mentor_feedback,
    generate_real_world_mapping,
    generate_career_direction,
    is_azure_openai_configured
)
from services.azure_language_service import (
    analyze_student_reflection,
    is_azure_language_configured
)

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY', 'dev-secret-key-12345')

# Initialize database on startup
init_database()

# Check Azure services status
AZURE_STATUS = {
    'openai': is_azure_openai_configured(),
    'language': is_azure_language_configured()
}

print("\n" + "="*60)
print("🚀 SKILLMIRROR AI - STARTUP STATUS")
print("="*60)
print(f"✅ Azure OpenAI Configured: {AZURE_STATUS['openai']}")
print(f"✅ Azure AI Language Configured: {AZURE_STATUS['language']}")
if not AZURE_STATUS['openai'] or not AZURE_STATUS['language']:
    print("⚠️  Running in FALLBACK MODE (Mock Responses)")
    print("   To enable Azure AI: Add keys to .env file")
else:
    print("🎯 Running with REAL AZURE AI SERVICES")
print("="*60 + "\n")


# ============================================
# ROUTE 1: Landing Page
# ============================================
@app.route('/')
def index():
    """Landing page with project introduction."""
    return render_template('index.html', azure_status=AZURE_STATUS)


# ============================================
# ROUTE 2: Programming Task Page
# ============================================
@app.route('/task')
def task():
    """Display programming task for student."""
    # Get task from database
    task_data = get_task_by_id(task_id=1)
    
    if not task_data:
        task_data = {
            'title': 'Print Pattern Challenge',
            'description': 'Write a program to print a number pattern using loops.',
            'difficulty': 'beginner'
        }
    
    return render_template('task.html', task=task_data)


# ============================================
# ROUTE 3: Submission Page
# ============================================
@app.route('/submit', methods=['GET', 'POST'])
def submit():
    """Handle code and reflection submission."""
    
    if request.method == 'GET':
        return render_template('submit.html')
    
    # POST request - process submission
    student_code = request.form.get('student_code', '').strip()
    reflection = request.form.get('reflection', '').strip()
    
    # Validation
    if not student_code or not reflection:
        return render_template('submit.html', 
                             error="Please provide both code and reflection.")
    
    if len(student_code) < 20:
        return render_template('submit.html',
                             error="Code seems too short. Please write a complete solution.")
    
    if len(reflection) < 30:
        return render_template('submit.html',
                             error="Reflection is too brief. Share more about your thinking process.")
    
    # Store in session for feedback page
    session['student_code'] = student_code
    session['reflection'] = reflection
    
    # Redirect to feedback page (processing happens there)
    return redirect(url_for('feedback'))


# ============================================
# ROUTE 4: AI Feedback Page (Main Processing)
# ============================================
@app.route('/feedback')
def feedback():
    """Generate and display AI mentor feedback, real-world mapping, and career hints."""
    
    # Get submission from session
    student_code = session.get('student_code')
    reflection = session.get('reflection')
    
    if not student_code or not reflection:
        return redirect(url_for('submit'))
    
    print("\n" + "="*60)
    print("🔄 PROCESSING STUDENT SUBMISSION")
    print("="*60)
    
    # Step 1: Analyze reflection using Azure AI Language
    print("📊 Step 1: Analyzing reflection with Azure AI Language...")
    language_analysis = analyze_student_reflection(reflection, student_code)
    print(f"   ✅ Key phrases: {language_analysis.get('key_phrases', [])[:3]}")
    print(f"   ✅ Sentiment: {language_analysis.get('sentiment', {}).get('overall', 'N/A')}")
    
    # Step 2: Generate mentor feedback using Azure OpenAI
    print("🤖 Step 2: Generating mentor feedback with Azure OpenAI...")
    mentor_feedback = generate_mentor_feedback(student_code, reflection, language_analysis)
    print(f"   ✅ Strengths identified: {len(mentor_feedback.get('strengths', []))}")
    
    # Step 3: Generate real-world mapping
    print("🌍 Step 3: Mapping concepts to real-world usage...")
    real_world_mapping = generate_real_world_mapping(student_code, reflection, language_analysis)
    print(f"   ✅ Concepts mapped: {len(real_world_mapping.get('real_world_applications', []))}")
    
    # Step 4: Generate career direction hints
    print("🎯 Step 4: Generating career direction hints...")
    career_direction = generate_career_direction(student_code, reflection, mentor_feedback, language_analysis)
    print(f"   ✅ Primary direction: {career_direction.get('primary_direction', 'N/A')}")
    
    # Step 5: Save to database
    print("💾 Step 5: Saving submission to database...")
    try:
        submission_id = save_submission(
            student_code=student_code,
            reflection=reflection,
            feedback=mentor_feedback,
            real_world=real_world_mapping,
            career=career_direction,
            language_analysis=language_analysis
        )
        print(f"   ✅ Saved with ID: {submission_id}")
    except Exception as e:
        print(f"   ⚠️  Database save error: {e}")
    
    print("="*60)
    print("✅ PROCESSING COMPLETE")
    print("="*60 + "\n")
    
    # Render feedback page with all results
    return render_template('feedback.html',
                         student_code=student_code,
                         reflection=reflection,
                         mentor_feedback=mentor_feedback,
                         real_world_mapping=real_world_mapping,
                         career_direction=career_direction,
                         language_analysis=language_analysis,
                         azure_status=AZURE_STATUS)


# ============================================
# ROUTE 5: API Endpoint (Optional - for AJAX)
# ============================================
@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """API endpoint for real-time analysis (optional feature)."""
    data = request.get_json()
    
    student_code = data.get('code', '')
    reflection = data.get('reflection', '')
    
    if not student_code or not reflection:
        return jsonify({'error': 'Missing code or reflection'}), 400
    
    # Quick analysis
    language_analysis = analyze_student_reflection(reflection, student_code)
    
    return jsonify({
        'status': 'success',
        'key_phrases': language_analysis.get('key_phrases', []),
        'sentiment': language_analysis.get('sentiment', {}),
        'azure_used': language_analysis.get('azure_used', False)
    })


# ============================================
# ROUTE 6: About/Info Page (Optional)
# ============================================
@app.route('/about')
def about():
    """Information about the project and Azure AI usage."""
    return render_template('about.html', azure_status=AZURE_STATUS)


# ============================================
# ERROR HANDLERS
# ============================================
@app.errorhandler(404)
def page_not_found(e):
    """Handle 404 errors."""
    return render_template('index.html', error="Page not found", azure_status=AZURE_STATUS), 404


@app.errorhandler(500)
def internal_error(e):
    """Handle 500 errors."""
    return render_template('index.html', error="Internal server error", azure_status=AZURE_STATUS), 500


# ============================================
# RUN APPLICATION
# ============================================
if __name__ == '__main__':
    # Run Flask app
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
