"""
Database initialization script.
Creates SQLite database and required tables.
"""

import sqlite3
import os


def init_database():
    """
    Initialize the database with required tables.
    """
    # Database file path
    db_path = os.getenv('DATABASE_PATH', 'skillmirror.db')
    
    # Connect to database (creates file if doesn't exist)
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Create submissions table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS submissions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_code TEXT NOT NULL,
            reflection TEXT NOT NULL,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            feedback_json TEXT,
            real_world_mapping_json TEXT,
            career_direction_json TEXT,
            language_analysis_json TEXT
        )
    ''')
    
    # Create tasks table (for future expansion)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            difficulty TEXT DEFAULT 'beginner',
            created_at DATETIME DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert default task
    cursor.execute('''
        INSERT OR IGNORE INTO tasks (id, title, description, difficulty)
        VALUES (1, 
                'Print Pattern Challenge', 
                'Write a program to print the following pattern:\n1\n1 2\n1 2 3\n1 2 3 4\n1 2 3 4 5\n\nRules:\n- Use loops (for/while)\n- Use conditionals if needed\n- Do NOT use AI to write code\n- Think about the logic yourself',
                'beginner')
    ''')
    
    # Commit and close
    conn.commit()
    conn.close()
    
    print(f"✅ Database initialized successfully: {db_path}")


def get_db_connection():
    """
    Get a connection to the database.
    """
    db_path = os.getenv('DATABASE_PATH', 'skillmirror.db')
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row  # Access columns by name
    return conn


def save_submission(student_code, reflection, feedback, real_world, career, language_analysis):
    """
    Save a complete submission to the database.
    """
    import json
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO submissions 
        (student_code, reflection, feedback_json, real_world_mapping_json, 
         career_direction_json, language_analysis_json)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (
        student_code,
        reflection,
        json.dumps(feedback),
        json.dumps(real_world),
        json.dumps(career),
        json.dumps(language_analysis)
    ))
    
    submission_id = cursor.lastrowid
    conn.commit()
    conn.close()
    
    return submission_id


def get_task_by_id(task_id=1):
    """
    Get task details by ID.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute('SELECT * FROM tasks WHERE id = ?', (task_id,))
    task = cursor.fetchone()
    
    conn.close()
    return dict(task) if task else None


if __name__ == '__main__':
    # Run this script directly to initialize database
    init_database()