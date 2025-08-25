#!/usr/bin/env python3
"""
Authentication and session management for the Inpatient Management System.
"""

import hashlib
import secrets


# Authentication configuration
LOGIN_USERNAME = "2466"
LOGIN_PASSWORD = "886"
active_sessions = {}


def hash_password(password):
    """Hash password using SHA-256."""
    return hashlib.sha256(password.encode()).hexdigest()


def generate_session_id():
    """Generate a random session ID."""
    return secrets.token_hex(16)


def is_authenticated(self):
    """Check if the request is authenticated."""
    cookies = self.headers.get('Cookie', '')
    session_id = None
    
    for cookie in cookies.split(';'):
        if 'session_id=' in cookie:
            session_id = cookie.split('=')[1].strip()
            break
    
    return session_id in active_sessions


def check_credentials(username, password):
    """Check if the provided credentials are valid."""
    return username == LOGIN_USERNAME and password == LOGIN_PASSWORD


def create_session():
    """Create a new session and return the session ID."""
    session_id = generate_session_id()
    active_sessions[session_id] = True
    return session_id


def remove_session(session_id):
    """Remove a session from active sessions."""
    if session_id in active_sessions:
        del active_sessions[session_id] 