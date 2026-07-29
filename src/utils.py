# src/utils.py
import json
import os
from datetime import datetime
import hashlib
import re

def save_json(data, filepath):
    """Save data to JSON file"""
    # Ensure directory exists
    directory = os.path.dirname(filepath)
    if directory:
        # Check if directory path is actually a file and remove it
        if os.path.exists(directory) and os.path.isfile(directory):
            try:
                os.remove(directory)
                print(f"Removed file that was blocking directory: {directory}")
            except Exception as e:
                print(f"Could not remove file {directory}: {e}")
        
        # Create directory if it doesn't exist
        if not os.path.exists(directory):
            try:
                os.makedirs(directory, exist_ok=True)
            except Exception as e:
                print(f"Error creating directory {directory}: {e}")
    
    with open(filepath, 'w') as f:
        json.dump(data, f, indent=2)

def load_json(filepath):
    """Load data from JSON file"""
    if os.path.exists(filepath) and os.path.isfile(filepath):
        with open(filepath, 'r') as f:
            return json.load(f)
    return None

def ensure_directory(path):
    """Create directory if it doesn't exist"""
    path = os.path.normpath(path)
    
    # If path exists as a file, remove it
    if os.path.exists(path) and os.path.isfile(path):
        try:
            os.remove(path)
            print(f"Removed file that was blocking directory: {path}")
        except Exception as e:
            print(f"Could not remove file {path}: {e}")
    
    # Create directory if it doesn't exist
    if not os.path.exists(path):
        try:
            os.makedirs(path, exist_ok=True)
            print(f"Created directory: {path}")
        except Exception as e:
            print(f"Error creating directory {path}: {e}")

def hash_password(password):
    """Hash a password for storage"""
    return hashlib.sha256(password.encode()).hexdigest()

def extract_skills_from_text(text):
    """Extract skills from text using regex patterns"""
    skill_patterns = [
        r'\b(Python|Java|JavaScript|C\+\+|C#|Ruby|Go|Rust|Swift|Kotlin)\b',
        r'\b(React|Angular|Vue|Node\.js|Django|Flask|Spring|Laravel)\b',
        r'\b(ML|AI|NLP|Computer Vision|Deep Learning|Data Science)\b',
        r'\b(AWS|Azure|GCP|Docker|Kubernetes|Jenkins|Git)\b',
        r'\b(SQL|MongoDB|PostgreSQL|MySQL|Redis|Elasticsearch)\b'
    ]
    
    skills = []
    for pattern in skill_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        skills.extend([m.lower() for m in matches])
    
    return list(set(skills))

def calculate_interview_score(answers):
    """Calculate overall interview score from individual answers"""
    if not answers:
        return 0
    
    total_score = sum(answer.get('score', 0) for answer in answers)
    avg_score = total_score / len(answers)
    return round(avg_score, 2)