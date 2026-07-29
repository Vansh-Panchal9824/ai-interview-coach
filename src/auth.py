# src/auth.py
import json
import os
from datetime import datetime
from src.utils import hash_password, save_json, load_json

class AuthManager:
    """Handles user authentication and profile management"""
    
    def __init__(self, data_path="data/users/"):
        self.data_path = os.path.normpath(data_path)
        self._ensure_directory_exists()
        self.current_user = None
    
    def _ensure_directory_exists(self):
        """Ensure the directory exists and is a directory, not a file"""
        # Check if path exists and is a file - delete it if so
        if os.path.exists(self.data_path) and os.path.isfile(self.data_path):
            print(f"Removing file that conflicts with directory: {self.data_path}")
            try:
                os.remove(self.data_path)
            except Exception as e:
                print(f"Could not remove file: {e}")
        
        # Create directory if it doesn't exist
        if not os.path.exists(self.data_path):
            try:
                os.makedirs(self.data_path, exist_ok=True)
                print(f"Created directory: {self.data_path}")
            except Exception as e:
                print(f"Error creating directory {self.data_path}: {e}")
    
    def register_user(self, username, password, email, full_name, **kwargs):
        """Register a new user"""
        self._ensure_directory_exists()
        user_file = os.path.join(self.data_path, f"{username}.json")
        
        if os.path.exists(user_file):
            return False, "Username already exists"
        
        user_data = {
            "username": username,
            "password_hash": hash_password(password),
            "email": email,
            "full_name": full_name,
            "created_at": str(datetime.now()),
            "last_login": None,
            "profile": {
                "experience_level": kwargs.get('experience_level', 0),
                "skills": kwargs.get('skills', []),
                "target_roles": kwargs.get('target_roles', [])
            },
            "interviews": []
        }
        
        save_json(user_data, user_file)
        return True, "User registered successfully"
    
    def login_user(self, username, password):
        """Login a user"""
        user_file = os.path.join(self.data_path, f"{username}.json")
        user_data = load_json(user_file)
        
        if not user_data:
            return False, "User not found"
        
        if user_data.get('password_hash') != hash_password(password):
            return False, "Invalid password"
        
        # Update last login
        user_data['last_login'] = str(datetime.now())
        save_json(user_data, user_file)
        
        self.current_user = username
        return True, "Login successful"
    
    def get_user_profile(self, username=None):
        """Get user profile"""
        username = username or self.current_user
        if not username:
            return None
        
        user_file = os.path.join(self.data_path, f"{username}.json")
        user_data = load_json(user_file)
        
        if not user_data:
            return None
        
        # Remove sensitive information
        if 'password_hash' in user_data:
            del user_data['password_hash']
        
        return user_data
    
    def update_user_profile(self, username, updates):
        """Update user profile"""
        user_file = os.path.join(self.data_path, f"{username}.json")
        user_data = load_json(user_file)
        
        if not user_data:
            return False, "User not found"
        
        # Update only allowed fields
        allowed_fields = ['email', 'full_name', 'profile']
        for field in allowed_fields:
            if field in updates:
                if field == 'profile':
                    for key, value in updates['profile'].items():
                        if key in user_data['profile']:
                            user_data['profile'][key] = value
                else:
                    user_data[field] = updates[field]
        
        save_json(user_data, user_file)
        return True, "Profile updated successfully"
    
    def logout(self):
        """Logout current user"""
        self.current_user = None