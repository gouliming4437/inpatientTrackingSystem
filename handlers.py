#!/usr/bin/env python3
"""
HTTP request handler for the Inpatient Management System.
"""

import http.server
import json
import urllib.parse
import datetime
from database import PatientManager
from auth import is_authenticated, check_credentials, create_session, remove_session, active_sessions

class InpatientHandler(http.server.SimpleHTTPRequestHandler):
    """Custom HTTP request handler for the inpatient management system."""
    
    def _send_json_response(self, data, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-type', 'application/json')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode('utf-8'))
    
    def _send_html_response(self, content, status_code=200):
        self.send_response(status_code)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(content.encode('utf-8'))
    
    def send_redirect(self, location):
        self.send_response(302)
        self.send_header('Location', location)
        self.end_headers()
    
    def get_login_page(self):
        login_html = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Login - Inpatient Tracking System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
        }
        
        .login-container {
            background: rgba(255, 255, 255, 0.95);
            padding: 40px;
            border-radius: 15px;
            box-shadow: 0 15px 35px rgba(0, 0, 0, 0.1);
            backdrop-filter: blur(10px);
            width: 100%;
            max-width: 400px;
            text-align: center;
        }
        
        .login-header {
            margin-bottom: 30px;
        }
        
        .login-header h1 {
            color: #333;
            font-size: 28px;
            margin-bottom: 10px;
        }
        
        .login-header p {
            color: #666;
            font-size: 16px;
        }
        
        .form-group {
            margin-bottom: 20px;
            text-align: left;
        }
        
        .form-group label {
            display: block;
            margin-bottom: 8px;
            color: #333;
            font-weight: 500;
        }
        
        .form-group input {
            width: 100%;
            padding: 12px 15px;
            border: 2px solid #e1e5e9;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s ease;
        }
        
        .form-group input:focus {
            outline: none;
            border-color: #667eea;
        }
        
        .login-btn {
            width: 100%;
            padding: 12px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            border-radius: 8px;
            font-size: 16px;
            font-weight: 600;
            cursor: pointer;
            transition: transform 0.2s ease;
        }
        
        .login-btn:hover {
            transform: translateY(-2px);
        }
        
        .error-message {
            color: #e74c3c;
            margin-top: 15px;
            font-size: 14px;
        }
    </style>
</head>
<body>
    <div class="login-container">
        <div class="login-header">
            <h1>🏥 Inpatient Tracking System</h1>
            <p>Please login to continue</p>
        </div>
        
        <form id="loginForm" method="POST" action="/login">
            <div class="form-group">
                <label for="username">Username</label>
                <input type="text" id="username" name="username" required>
            </div>
            
            <div class="form-group">
                <label for="password">Password</label>
                <input type="password" id="password" name="password" required>
            </div>
            
            <button type="submit" class="login-btn">Login</button>
        </form>
        
        <div id="errorMessage" class="error-message" style="display: none;"></div>
    </div>
    
    <script>
        document.getElementById('loginForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = new FormData(this);
            const username = formData.get('username');
            const password = formData.get('password');
            
            try {
                const response = await fetch('/login', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/x-www-form-urlencoded',
                    },
                    body: `username=${encodeURIComponent(username)}&password=${encodeURIComponent(password)}`
                });
                
                if (response.ok) {
                    window.location.href = '/';
                } else {
                    const errorData = await response.json();
                    const errorMessage = document.getElementById('errorMessage');
                    errorMessage.textContent = errorData.error || 'Login failed';
                    errorMessage.style.display = 'block';
                }
            } catch (error) {
                console.error('Login error:', error);
                const errorMessage = document.getElementById('errorMessage');
                errorMessage.textContent = 'Login failed. Please try again.';
                errorMessage.style.display = 'block';
            }
        });
    </script>
</body>
</html>'''
        self._send_html_response(login_html)
    
    def handle_login(self):
        try:
            content_length = int(self.headers.get('Content-Length', 0))
            post_data = self.rfile.read(content_length).decode('utf-8')
            parsed_data = urllib.parse.parse_qs(post_data)
            username = parsed_data.get('username', [''])[0]
            password = parsed_data.get('password', [''])[0]
            if check_credentials(username, password):
                session_id = create_session()
                self.send_response(302)
                self.send_header('Location', '/')
                self.send_header('Set-Cookie', f'session_id={session_id}; Path=/; HttpOnly')
                self.end_headers()
            else:
                self._send_json_response({'error': 'Invalid username or password'}, 401)
        except Exception as e:
            print(f"Login error: {str(e)}")
            self._send_json_response({'error': 'Login failed'}, 500)
    
    def handle_logout(self):
        cookies = self.headers.get('Cookie', '')
        session_id = None
        for cookie in cookies.split(';'):
            if 'session_id=' in cookie:
                session_id = cookie.split('=')[1].strip()
                break
        if session_id:
            remove_session(session_id)
        self.send_response(302)
        self.send_header('Location', '/login')
        self.send_header('Set-Cookie', 'session_id=; Path=/; HttpOnly; Max-Age=0')
        self.end_headers()
    
    def do_GET(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        if path == '/login':
            self.get_login_page()
            return
        if path == '/logout':
            self.handle_logout()
            return
        if path in ['/', '/api/patients', '/api/doctors', '/print'] and not is_authenticated(self):
            self.send_redirect('/login')
            return
        if path == '/':
            self._send_html_response(self.get_main_page())
        elif path == '/print':
            try:
                print_content = self.get_print_page()
                self._send_html_response(print_content)
            except Exception as e:
                print(f"Error generating print page: {str(e)}")
                error_html = f"<html><body><h1>Error generating print page</h1><p>{str(e)}</p></body></html>"
                self._send_html_response(error_html, 500)
        elif path == '/api/patients':
            patients = PatientManager.get_all_patients()
            self._send_json_response(patients)
        elif path == '/api/doctors':
            doctors = PatientManager.get_doctors()
            self._send_json_response(doctors)
        elif path.startswith('/api/patients/') and not path.endswith('/discharge'):
            try:
                patient_id = int(path.split('/')[-1])
                patient = PatientManager.get_patient(patient_id)
                if patient:
                    self._send_json_response(patient)
                else:
                    self.send_response(404)
                    self.end_headers()
            except ValueError:
                self.send_response(400)
                self.end_headers()
        else:
            super().do_GET()
    
    def _get_request_data(self):
        content_length = int(self.headers['Content-Length'])
        post_data = self.rfile.read(content_length)
        return json.loads(post_data.decode('utf-8'))
    
    def do_POST(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        if path == '/login':
            self.handle_login()
            return
        if path == '/api/patients':
            try:
                data = self._get_request_data()
                patient_id = PatientManager.add_patient(
                    data['name'], data['age'], data['diagnosis'], data['bed_number'],
                    data['admission_date'], 
                    data.get('surgery1_date') or None, data.get('surgery2_date') or None, data.get('surgery3_date') or None,
                    data['doctor'], data.get('notes', ''), data.get('allergies', '')
                )
                self._send_json_response({'id': patient_id}, 201)
            except Exception as e:
                self._send_json_response({'error': str(e)}, 400)
        elif path.startswith('/api/patients/') and path.endswith('/discharge'):
            try:
                patient_id = int(path.split('/')[-2])
                if PatientManager.discharge_patient(patient_id):
                    self._send_json_response({'success': True})
                else:
                    self.send_response(404)
                    self.end_headers()
            except ValueError:
                self.send_response(400)
                self.end_headers()
        else:
            self.send_response(404)
            self.end_headers()
    
    def do_PUT(self):
        parsed_path = urllib.parse.urlparse(self.path)
        path = parsed_path.path
        if path.startswith('/api/patients/'):
            try:
                patient_id = int(path.split('/')[-1])
                data = self._get_request_data()
                success = PatientManager.update_patient(
                    patient_id, data['name'], data['age'], data['diagnosis'], data['bed_number'],
                    data['admission_date'], 
                    data.get('surgery1_date') or None, data.get('surgery2_date') or None, data.get('surgery3_date') or None,
                    data['doctor'], data.get('notes', ''), data.get('allergies', '')
                )
                if success:
                    self._send_json_response({'success': True})
                else:
                    self.send_response(404)
                    self.end_headers()
            except ValueError:
                self.send_response(400)
                self.end_headers()
            except Exception as e:
                print(f"Error updating patient: {str(e)}")
                self._send_json_response({'error': str(e)}, 400)
        else:
            self.send_response(404)
            self.end_headers()
    
    # --- HTML page generation methods ---
    def get_main_page(self):
        return '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Inpatient Tracking System</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            color: #333;
        }
        
        .container {
            max-width: 1300px;
            width: 90vw;
            margin: 0 auto;
            padding: 20px;
        }
        
        .header {
            margin-bottom: 30px;
            color: white;
        }
        
        .header-content {
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
        }
        
        .header-left {
            text-align: left;
        }
        
        .header-right {
            text-align: right;
        }
        
        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }
        
        .header p {
            font-size: 1.1rem;
            opacity: 0.9;
        }
        
        .logout-btn {
            background: rgba(255, 255, 255, 0.2);
            color: white;
            border: 2px solid rgba(255, 255, 255, 0.3);
            padding: 10px 20px;
            border-radius: 8px;
            cursor: pointer;
            font-size: 1rem;
            font-weight: 500;
            transition: all 0.3s ease;
            backdrop-filter: blur(10px);
        }
        
        .logout-btn:hover {
            background: rgba(255, 255, 255, 0.3);
            border-color: rgba(255, 255, 255, 0.5);
            transform: translateY(-2px);
        }
        
        .main-content {
            display: block;
            width: 100%;
        }
        
        .progress-panel {
            width: 100%;
            margin: 0;
            padding: 0;
        }
        
        .panel-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        
        .panel-title {
            font-size: 1.5rem;
            font-weight: 600;
            color: #495057;
        }
        
        .add-patient-btn {
            background: #28a745;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.9rem;
            transition: background 0.3s;
        }
        
        .panel-actions {
            display: flex;
            gap: 10px;
        }
        .print-btn {
            background: #6c757d;
            color: white;
            border: none;
            padding: 8px 16px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.9rem;
            transition: background 0.3s;
        }
        .print-btn:hover {
            background: #545b62;
        }
        .add-patient-btn:hover {
            background: #218838;
        }
        
        .patients-list {
            max-height: 600px;
            overflow-y: auto;
        }
        
        .patient-item {
            background: white;
            border: 1px solid #dee2e6;
            border-radius: 8px;
            padding: 15px;
            margin-bottom: 10px;
            cursor: pointer;
            transition: all 0.3s;
            position: relative;
        }
        
        .patient-item:hover {
            border-color: #007bff;
            box-shadow: 0 4px 12px rgba(0,123,255,0.15);
            transform: translateY(-2px);
        }
        
        .patient-item.selected {
            border-color: #007bff;
            background: #f8f9ff;
        }
        
        .patient-name {
            font-weight: 600;
            font-size: 1.1rem;
            color: #495057;
            margin-bottom: 5px;
        }
        
        .patient-info {
            font-size: 0.9rem;
            color: #6c757d;
            line-height: 1.4;
        }
        
        .patient-doctor {
            font-weight: 500;
            color: #007bff;
            margin-top: 5px;
        }
        
        .progress-panel {
            padding: 25px;
        }
        
        .progress-header {
            margin-bottom: 25px;
        }
        
        .progress-title {
            font-size: 1.5rem;
            font-weight: 600;
            color: #495057;
            margin-bottom: 10px;
        }
        
        .progress-subtitle {
            color: #444;
            font-size: 1.04rem;
            font-weight: 500;
            margin-top: 2px;
        }
        
        .progress-container {
            background: #f8f9fa;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
        }
        
        .progress-header-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
        }
        
        .progress-patient-name {
            font-weight: 600;
            font-size: 1.2rem;
            color: #495057;
        }
        
        .progress-days {
            font-weight: 500;
            color: #007bff;
        }
        
        .progress-bar-container {
            background: #e9ecef;
            border-radius: 10px;
            height: 20px;
            overflow: hidden;
            margin-bottom: 10px;
        }
        
        .progress-bar {
            height: 100%;
            background: linear-gradient(90deg, #28a745, #20c997);
            border-radius: 10px;
            transition: width 0.5s ease;
            position: relative;
        }
        
        .progress-details {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
            font-size: 0.9rem;
        }
        
        .detail-item {
            display: flex;
            justify-content: space-between;
            padding: 8px 0;
            border-bottom: 1px solid #e9ecef;
        }
        
        .detail-label {
            color: #6c757d;
            font-weight: 500;
        }
        
        .detail-value {
            color: #495057;
            font-weight: 600;
        }
        
        .action-buttons {
            display: flex;
            gap: 10px;
            margin-top: 15px;
        }
        
        .btn {
            padding: 8px 16px;
            border: none;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.9rem;
            transition: all 0.3s;
        }
        
        .btn-edit {
            background: #007bff;
            color: white;
        }
        
        .btn-edit:hover {
            background: #0056b3;
        }
        
        .btn-discharge {
            background: #dc3545;
            color: white;
        }
        
        .btn-discharge:hover {
            background: #c82333;
        }
        
        .modal {
            display: none;
            position: fixed;
            z-index: 1000;
            left: 0;
            top: 0;
            width: 100%;
            height: 100%;
            background-color: rgba(0,0,0,0.5);
        }
        
        .modal-content {
            background-color: white;
            margin: 5% auto;
            padding: 30px;
            border-radius: 15px;
            width: 90%;
            max-width: 500px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.2);
        }
        
        .modal-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
        }
        
        .modal-title {
            font-size: 1.5rem;
            font-weight: 600;
            color: #495057;
        }
        
        .close {
            color: #aaa;
            font-size: 28px;
            font-weight: bold;
            cursor: pointer;
        }
        
        .close:hover {
            color: #000;
        }
        
        .form-group {
            margin-bottom: 20px;
        }
        
        .form-label {
            display: block;
            margin-bottom: 5px;
            font-weight: 500;
            color: #495057;
        }
        
        .form-input {
            width: 100%;
            padding: 10px;
            border: 1px solid #ced4da;
            border-radius: 6px;
            font-size: 1rem;
            transition: border-color 0.3s;
        }
        
        .form-input:focus {
            outline: none;
            border-color: #007bff;
            box-shadow: 0 0 0 3px rgba(0,123,255,0.1);
        }
        
        .form-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 15px;
        }
        
        .modal-footer {
            display: flex;
            justify-content: flex-end;
            gap: 10px;
            margin-top: 25px;
        }
        
        .btn-secondary {
            background: #6c757d;
            color: white;
        }
        
        .btn-secondary:hover {
            background: #545b62;
        }
        
        .empty-state {
            text-align: center;
            padding: 40px 20px;
            color: white;
        }
        
        .empty-state h3 {
            margin-bottom: 10px;
            color: white;
        }
        
        @media (max-width: 768px) {
            .main-content {
                grid-template-columns: 1fr;
            }
            
            .patients-panel {
                border-right: none;
                border-bottom: 1px solid #e9ecef;
            }
            
            .form-row {
                grid-template-columns: 1fr;
            }
        }
        
        .timeline-container {
            margin-bottom: 20px;
        }
        .timeline {
            display: flex;
            align-items: center;
            margin-bottom: 10px;
        }
        .timeline-event {
            display: flex;
            flex-direction: column;
            align-items: center;
            min-width: 90px;
        }
        .timeline-dot {
            width: 18px;
            height: 18px;
            border-radius: 50%;
            background: #28a745;
            border: 3px solid #fff;
            box-shadow: 0 0 0 2px #28a745;
            margin-bottom: 5px;
        }
        .timeline-dot.surgery {
            background: #ffc107;
            box-shadow: 0 0 0 2px #ffc107;
        }
        .timeline-dot.now {
            background: #007bff;
            box-shadow: 0 0 0 2px #007bff;
        }
        .timeline-label {
            font-size: 0.95rem;
            text-align: center;
            color: #495057;
        }
        .timeline-connector {
            flex: 1;
            height: 4px;
            background: linear-gradient(90deg, #dee2e6 60%, #28a745 100%);
            margin: 0 5px;
            border-radius: 2px;
        }
        .timeline-event.future .timeline-dot {
            background: #dee2e6;
            box-shadow: 0 0 0 2px #dee2e6;
        }
        .timeline-event.now .timeline-dot {
            background: #007bff;
            box-shadow: 0 0 0 2px #007bff;
        }
        .timeline-info {
            display: flex;
            gap: 30px;
            font-size: 1rem;
            margin-bottom: 10px;
        }
        .surgery-actions {
            margin-top: 15px;
        }
        .notes-section {
            margin: 20px 0;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 8px;
            border-left: 4px solid #007bff;
        }
        .notes-section h4 {
            margin: 0 0 10px 0;
            color: #495057;
            font-size: 1rem;
        }
        .notes-content {
            color: #6c757d;
            line-height: 1.5;
            white-space: pre-wrap;
        }
        .marker {
            margin-left: 8px;
            font-size: 1.1rem;
            cursor: help;
        }
        .allergy-marker {
            color: #dc3545;
            font-weight: bold;
            font-size: 0.8rem;
        }
        .surgery-marker {
            color: #fd7e14;
            font-weight: bold;
            font-size: 0.8rem;
        }
        .no-surgery-marker {
            color: #007bff;
            font-weight: bold;
            font-size: 0.8rem;
        }
        .doctor-patient-table {
            width: 100%;
            margin-bottom: 32px;
            background: #f6f8fa;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0,0,0,0.03);
            padding: 12px 0 4px 0;
        }
        .doctor-patient-row {
            display: flex;
            align-items: stretch;
            margin-bottom: 18px;
            width: 99%;
            min-width: 800px;
            background: #f0f2f5;
            border-radius: 12px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.06);
            border: 1.5px solid #e0e4ea;
            position: relative;
        }
        .doctor-patient-actions {
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: flex-end;
            gap: 10px;
            padding: 20px 24px 20px 16px;
            background: #f0f2f5;
            border-radius: 0 12px 12px 0;
            min-width: 120px;
        }
        .doctor-patient-info {
            flex: 1.1;
            background: #f8f9fa;
            border: none;
            border-radius: 12px 0 0 12px;
            padding: 20px 24px 20px 28px;
            font-size: 1.13rem;
            color: #222;
            display: flex;
            flex-direction: column;
            justify-content: center;
            border-right: 2px solid #e0e4ea;
        }
        .doctor-patient-info .patient-secondary {
            font-size: 1.01rem;
            color: #333;
            font-weight: 500;
            margin-top: 6px;
        }
        .doctor-patient-progress {
            flex: 1.4;
            background: #fff;
            border: none;
            border-radius: 0;
            padding: 20px 24px 20px 24px;
            font-size: 1.13rem;
            color: #222;
            display: flex;
            flex-direction: column;
            justify-content: center;
            border-right: 2px solid #e0e4ea;
        }
        .doctor-patient-progress span, .doctor-patient-progress b {
            color: #222 !important;
            font-weight: 600;
        }
        .doctor-patient-notes {
            flex: 1.1;
            background: #f6f8fa;
            border: none;
            border-radius: 0 12px 12px 0;
            padding: 20px 20px 20px 24px;
            font-size: 1.08rem;
            color: #222;
            font-weight: 500;
            display: flex;
            align-items: center;
            min-width: 180px;
            word-break: break-word;
            justify-content: flex-start;
        }
        .doctor-group-header {
            margin: 24px 0 10px 0;
            color: white;
            font-size: 1.18rem;
            font-weight: 700;
            letter-spacing: 0.5px;
            text-shadow: 0 1px 2px rgba(26,35,126,0.08);
        }
        .bed-number {
            color: #dc3545;
            font-weight: bold;
        }
        @media (max-width: 1100px) {
            .container { max-width: 98vw; }
            .doctor-patient-row { min-width: 0; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <div class="header-content">
                <div class="header-left">
                    <h1>Inpatient Tracking System</h1>
                    <p>Track patient progress and manage hospital admissions</p>
                </div>
                <div class="header-right">
                    <button class="logout-btn" onclick="logout()">Logout</button>
                </div>
            </div>
        </div>
        
        <div class="main-content">
            <div class="progress-panel" style="width: 100%;">
                <div class="progress-header" style="display: flex; justify-content: space-between; align-items: center;">
                    <div>
                        <h2 class="progress-title">All Patients Progress</h2>
                        <p class="progress-subtitle">Overview of all patients' progress</p>
                    </div>
                    <div class="panel-actions" style="display: flex; gap: 10px;">
                        <button class="print-btn" onclick="openPrintModal()">Print</button>
                        <button class="add-patient-btn" onclick="openAddPatientModal()">+ Add Patient</button>
                    </div>
                </div>
                <div id="progressContainer">
                    <!-- All patients progress will be loaded here -->
                </div>
            </div>
        </div>
    </div>
    
    <!-- Add/Edit Patient Modal -->
    <div id="patientModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h3 class="modal-title" id="modalTitle">Add New Patient</h3>
                <span class="close" onclick="closeModal()">&times;</span>
            </div>
            <form id="patientForm">
                <div class="form-row">
                    <div class="form-group">
                        <label class="form-label" for="patientName">Name</label>
                        <input type="text" id="patientName" class="form-input" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label" for="patientAge">Age</label>
                        <input type="number" id="patientAge" class="form-input" min="0" max="150" required>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label class="form-label" for="patientDiagnosis">Diagnosis</label>
                        <input type="text" id="patientDiagnosis" class="form-input" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label" for="bedNumber">Bed Number</label>
                        <input type="text" id="bedNumber" class="form-input" required>
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label class="form-label" for="admissionDate">Admission Date</label>
                        <input type="date" id="admissionDate" class="form-input" required>
                    </div>
                    <div class="form-group">
                        <label class="form-label" for="surgery1Date">Surgery 1 Date</label>
                        <input type="date" id="surgery1Date" class="form-input">
                    </div>
                </div>
                <div class="form-row">
                    <div class="form-group">
                        <label class="form-label" for="surgery2Date">Surgery 2 Date</label>
                        <input type="date" id="surgery2Date" class="form-input">
                    </div>
                    <div class="form-group">
                        <label class="form-label" for="surgery3Date">Surgery 3 Date</label>
                        <input type="date" id="surgery3Date" class="form-input">
                    </div>
                </div>
                <div class="form-group">
                    <label class="form-label" for="patientDoctor">Doctor</label>
                    <input type="text" id="patientDoctor" class="form-input" required>
                </div>
                <div class="form-group">
                    <label class="form-label" for="patientNotes">Notes</label>
                    <textarea id="patientNotes" class="form-input" rows="3" placeholder="Enter any notes about the patient..."></textarea>
                </div>
                <div class="form-group">
                    <label class="form-label" for="patientAllergies">Allergies</label>
                    <input type="text" id="patientAllergies" class="form-input" placeholder="Enter allergies (e.g., Penicillin, Latex, etc.)">
                </div>
                <div class="modal-footer">
                    <button type="button" class="btn btn-secondary" onclick="closeModal()">Cancel</button>
                    <button type="submit" class="btn btn-edit">Save Patient</button>
                </div>
            </form>
        </div>
    </div>
    
    <!-- Print Modal -->
    <div id="printModal" class="modal">
        <div class="modal-content">
            <div class="modal-header">
                <h3 class="modal-title">Print Patient Report</h3>
                <span class="close" onclick="closePrintModal()">&times;</span>
            </div>
            <div class="form-group">
                <label class="form-label" for="printDoctor">Select Doctor</label>
                <select id="printDoctor" class="form-input">
                    <option value="">All Doctors</option>
                </select>
            </div>
            <div class="modal-footer">
                <button type="button" class="btn btn-secondary" onclick="closePrintModal()">Cancel</button>
                <button type="button" class="btn btn-edit" onclick="printReport()">Print Report</button>
            </div>
        </div>
    </div>
    
    <script>
        let patients = [];
        let selectedPatient = null;
        let isEditing = false;
        let editingPatientId = null;
        
        // Initialize the application
        document.addEventListener('DOMContentLoaded', function() {
            loadPatients();
            setDefaultDates();
        });
        
        function logout() {
            window.location.href = '/logout';
        }
        
        function setDefaultDates() {
            const today = new Date().toISOString().split('T')[0];
            document.getElementById('admissionDate').value = today;
        }
        
        async function loadPatients() {
            try {
                const response = await fetch('/api/patients');
                patients = await response.json();
                renderAllPatientsProgress();
            } catch (error) {
                console.error('Error loading patients:', error);
            }
        }
        
        function renderPatientsList() {
            const patientsList = document.getElementById('patientsList');
            
            if (patients.length === 0) {
                patientsList.innerHTML = '<div class="empty-state"><h3>No patients</h3><p>Add your first patient to get started</p></div>';
                return;
            }
            
            // Group patients by doctor
            const patientsByDoctor = {};
            patients.forEach(patient => {
                if (!patientsByDoctor[patient.doctor]) {
                    patientsByDoctor[patient.doctor] = [];
                }
                patientsByDoctor[patient.doctor].push(patient);
            });
            
            let html = '';
            Object.keys(patientsByDoctor).forEach(doctor => {
                // Sort patients by bed number within each doctor group
                patientsByDoctor[doctor].sort((a, b) => {
                    // Extract numeric part of bed number for proper sorting
                    const bedA = parseInt(a.bed_number.replace(/\\D/g, '')) || 0;
                    const bedB = parseInt(b.bed_number.replace(/\\D/g, '')) || 0;
                    return bedA - bedB;
                });
                
                // Calculate patient counts
                const totalPatients = patientsByDoctor[doctor].length;
                const noSurgeryPatients = patientsByDoctor[doctor].filter(patient => {
                    const surgeries = [patient.surgery1_date, patient.surgery2_date, patient.surgery3_date].filter(date => date);
                    return surgeries.length === 0;
                }).length;
                
                html += `<h3 style="margin: 20px 0 10px 0; color: #007bff; font-size: 1.1rem;">Dr. ${doctor} <span style="font-size: 0.9rem; color: #6c757d; font-weight: normal;">(${totalPatients} patients, ${noSurgeryPatients} no surgery)</span></h3>`;
                                    patientsByDoctor[doctor].forEach(patient => {
                        // Check for special markers
                        const hasAllergies = patient.allergies && patient.allergies.trim() !== '';
                        const hasMultipleSurgeries = [patient.surgery1_date, patient.surgery2_date, patient.surgery3_date].filter(date => date).length > 1;
                        const hasNoSurgeries = [patient.surgery1_date, patient.surgery2_date, patient.surgery3_date].filter(date => date).length === 0;
                        
                        let markers = '';
                        if (hasAllergies && hasMultipleSurgeries) {
                            markers = '<span class="marker allergy-marker" title="Allergies">[ALLERGY]</span><span class="marker surgery-marker" title="Multiple Surgeries">[MULTI]</span>';
                        } else if (hasAllergies && hasNoSurgeries) {
                            markers = '<span class="marker allergy-marker" title="Allergies">[ALLERGY]</span><span class="marker no-surgery-marker" title="No Surgeries">[NO SURG]</span>';
                        } else if (hasAllergies) {
                            markers = '<span class="marker allergy-marker" title="Allergies">[ALLERGY]</span>';
                        } else if (hasMultipleSurgeries) {
                            markers = '<span class="marker surgery-marker" title="Multiple Surgeries">[MULTI]</span>';
                        } else if (hasNoSurgeries) {
                            markers = '<span class="marker no-surgery-marker" title="No Surgeries">[NO SURG]</span>';
                        }
                        
                        html += `
                            <div class="patient-item ${selectedPatient && selectedPatient.id === patient.id ? 'selected' : ''}" 
                                 onclick="selectPatient(${patient.id})">
                                <div class="patient-name" style="font-weight: 600; font-size: 1rem; color: #495057;">
                                    ${escapeHtml(patient.name)}
                                    ${markers}
                                </div>
                                <div class="patient-info" style="font-size: 0.9rem; color: #6c757d; margin-top: 4px;">
                                    Bed: <span class="bed-number">${escapeHtml(patient.bed_number)}</span> | ${escapeHtml(patient.diagnosis)}
                                </div>
                            </div>
                        `;
                    });
            });
            
            patientsList.innerHTML = html;
        }
        
        function selectPatient(patientId) {
            selectedPatient = patients.find(p => p.id === patientId);
            renderPatientsList();
        }
        
        function renderAllPatientsProgress() {
            if (patients.length === 0) {
                document.getElementById('progressContainer').innerHTML = `
                    <div class="empty-state">
                        <h3>No patients</h3>
                        <p>Add your first patient to get started</p>
                    </div>
                `;
                return;
            }
            // Group patients by doctor
            const patientsByDoctor = {};
            patients.forEach(patient => {
                if (!patientsByDoctor[patient.doctor]) {
                    patientsByDoctor[patient.doctor] = [];
                }
                patientsByDoctor[patient.doctor].push(patient);
            });
            let progressHtml = '';
            Object.keys(patientsByDoctor).forEach(doctor => {
                // Sort patients by bed number within each doctor group
                patientsByDoctor[doctor].sort((a, b) => {
                    const bedA = parseInt(a.bed_number.replace(/\\D/g, '')) || 0;
                    const bedB = parseInt(b.bed_number.replace(/\\D/g, '')) || 0;
                    return bedA - bedB;
                });
                // Calculate patient counts
                const totalPatients = patientsByDoctor[doctor].length;
                const noSurgeryPatients = patientsByDoctor[doctor].filter(patient => {
                    const surgeries = [patient.surgery1_date, patient.surgery2_date, patient.surgery3_date].filter(date => date);
                    return surgeries.length === 0;
                }).length;
                // Doctor header with counts
                progressHtml += `<div class="doctor-group-header">Dr. ${doctor} <span style='font-size: 1rem; color: #eee; font-weight: 400;'>(${totalPatients} patients, ${noSurgeryPatients} no surgery)</span></div>`;
                // Table/grid for patients
                progressHtml += `<div class="doctor-patient-table">`;
                patientsByDoctor[doctor].forEach(patient => {
                    progressHtml += `
                        <div class="doctor-patient-row">\\n        <div class="doctor-patient-info">\\n            <div style="font-weight: 700; font-size:1.18rem; color:#222;">${escapeHtml(patient.name)} ${getPatientMarkers(patient)} <span style='font-weight:400; color:#888; font-size:0.98em;'>(Age: ${patient.age})</span></div>\\n            <div class='patient-secondary'>Bed: <span class="bed-number">${escapeHtml(patient.bed_number)}</span> | ${escapeHtml(patient.diagnosis)}</div>\\n        </div>\\n        <div class="doctor-patient-progress">\\n            <div style="margin-bottom: 8px; font-size:1.08rem;">\\n                <span style="display:inline-block; min-width:110px; font-weight:600;">Admission:</span> <span style="color:#007bff; font-weight:600;">${getDaysSince(patient.admission_date)}d</span>\\n            </div>\\n            <div style="margin-bottom: 8px; font-size:1.08rem;">\\n                <span style="display:inline-block; min-width:110px; font-weight:600;">Last Surgery:</span> <span style="color:#fd7e14; font-weight:600;">${getDaysSinceLastSurgery(patient)}</span>\\n            </div>\\n            <div style="font-size:1.04rem; margin-top: 8px;">${getSurgeryCountText(patient)}</div>\\n        </div>\\n        <div class="doctor-patient-notes">\\n            ${patient.notes && patient.notes.trim() ? escapeHtml(patient.notes) : '—'}\\n        </div>\\n        <div class="doctor-patient-actions">\\n            <button class="btn btn-edit" style="padding: 5px 16px; font-size: 0.97rem;" onclick="editPatientById(${patient.id})\">Edit</button>\\n            <button class="btn btn-discharge" style="padding: 5px 16px; font-size: 0.97rem;" onclick="dischargePatientById(${patient.id})\">Discharge</button>\\n        </div>\\n    </div>\\n`;
                });
                progressHtml += `</div>`;
            });
            document.getElementById('progressContainer').innerHTML = progressHtml;
        }
        // Helper functions for progress rendering
        function getPatientMarkers(patient) {
            const hasAllergies = patient.allergies && patient.allergies.trim() !== '';
            const surgeries = [patient.surgery1_date, patient.surgery2_date, patient.surgery3_date].filter(date => date);
            const hasMultipleSurgeries = surgeries.length > 1;
            const hasNoSurgeries = surgeries.length === 0;
            let markers = '';
            if (hasAllergies && hasMultipleSurgeries) {
                markers = '<span class="marker allergy-marker" title="Allergies">[ALLERGY]</span><span class="marker surgery-marker" title="Multiple Surgeries">[MULTI]</span>';
            } else if (hasAllergies && hasNoSurgeries) {
                markers = '<span class="marker allergy-marker" title="Allergies">[ALLERGY]</span><span class="marker no-surgery-marker" title="No Surgeries">[NO SURG]</span>';
            } else if (hasAllergies) {
                markers = '<span class="marker allergy-marker" title="Allergies">[ALLERGY]</span>';
            } else if (hasMultipleSurgeries) {
                markers = '<span class="marker surgery-marker" title="Multiple Surgeries">[MULTI]</span>';
            } else if (hasNoSurgeries) {
                markers = '<span class="marker no-surgery-marker" title="No Surgeries">[NO SURG]</span>';
            }
            return markers;
        }
        function getDaysSince(dateStr) {
            if (!dateStr) return 'N/A';
            const date = new Date(dateStr);
            date.setHours(0, 0, 0, 0);
            const today = new Date();
            today.setHours(0, 0, 0, 0);
            return Math.floor((today - date) / (1000 * 60 * 60 * 24));
        }
        function getDaysSinceLastSurgery(patient) {
            const surgeries = [patient.surgery1_date, patient.surgery2_date, patient.surgery3_date].filter(date => date);
            if (surgeries.length === 0) return 'N/A';
            const lastSurgeryDate = new Date(surgeries[surgeries.length - 1]);
            lastSurgeryDate.setHours(0, 0, 0, 0);
            const today = new Date();
            today.setHours(0, 0, 0, 0);
            return Math.floor((today - lastSurgeryDate) / (1000 * 60 * 60 * 24)) + 'd';
        }
        function getSurgeryCountText(patient) {
            const surgeries = [patient.surgery1_date, patient.surgery2_date, patient.surgery3_date].filter(date => date);
            return surgeries.length > 0 ? surgeries.length + ' surgeries' : 'No surgery';
        }
        function openAddPatientModal() {
            isEditing = false;
            editingPatientId = null;
            document.getElementById('modalTitle').textContent = 'Add New Patient';
            document.getElementById('patientForm').reset();
            setDefaultDates();
            document.getElementById('patientModal').style.display = 'block';
        }
        
        function editPatientById(patientId) {
            const patient = patients.find(p => p.id === patientId);
            if (!patient) return;
            
            isEditing = true;
            editingPatientId = patientId;
            document.getElementById('modalTitle').textContent = 'Edit Patient';
            
            // Fill form with current patient data
            document.getElementById('patientName').value = patient.name;
            document.getElementById('patientAge').value = patient.age;
            document.getElementById('patientDiagnosis').value = patient.diagnosis;
            document.getElementById('bedNumber').value = patient.bed_number;
            document.getElementById('admissionDate').value = patient.admission_date;
            document.getElementById('surgery1Date').value = patient.surgery1_date || '';
            document.getElementById('surgery2Date').value = patient.surgery2_date || '';
            document.getElementById('surgery3Date').value = patient.surgery3_date || '';
            document.getElementById('patientDoctor').value = patient.doctor;
            document.getElementById('patientNotes').value = patient.notes || '';
            document.getElementById('patientAllergies').value = patient.allergies || '';
            
            document.getElementById('patientModal').style.display = 'block';
        }
        
        function editPatient() {
            if (!selectedPatient) return;
            editPatientById(selectedPatient.id);
        }
        
        function closeModal() {
            document.getElementById('patientModal').style.display = 'none';
        }
        
        function openPrintModal() {
            // Load doctors into the select dropdown
            loadDoctorsForPrint();
            document.getElementById('printModal').style.display = 'block';
        }
        
        function closePrintModal() {
            document.getElementById('printModal').style.display = 'none';
        }
        
        async function loadDoctorsForPrint() {
            try {
                const response = await fetch('/api/doctors');
                const doctors = await response.json();
                const select = document.getElementById('printDoctor');
                
                // Clear existing options except "All Doctors"
                select.innerHTML = '<option value="">All Doctors</option>';
                
                doctors.forEach(doctor => {
                    const option = document.createElement('option');
                    option.value = doctor;
                    option.textContent = `Dr. ${doctor}`;
                    select.appendChild(option);
                });
            } catch (error) {
                console.error('Error loading doctors:', error);
            }
        }
        
        function printReport() {
            const selectedDoctor = document.getElementById('printDoctor').value;
            const url = selectedDoctor ? `/print?doctor=${encodeURIComponent(selectedDoctor)}` : '/print';
            window.open(url, '_blank');
            closePrintModal();
        }
        
        async function dischargePatientById(patientId) {
            if (!confirm('Are you sure you want to discharge this patient?')) {
                return;
            }
            
            try {
                const response = await fetch(`/api/patients/${patientId}/discharge`, {
                    method: 'POST'
                });
                
                if (response.ok) {
                    await loadPatients();
                    selectedPatient = null;
                } else {
                    alert('Error discharging patient');
                }
            } catch (error) {
                console.error('Error discharging patient:', error);
                alert('Error discharging patient');
            }
        }
        
        async function dischargePatient() {
            if (!selectedPatient) return;
            await dischargePatientById(selectedPatient.id);
        }
        
        document.getElementById('patientForm').addEventListener('submit', async function(e) {
            e.preventDefault();
            
            const formData = {
                name: document.getElementById('patientName').value,
                age: parseInt(document.getElementById('patientAge').value),
                diagnosis: document.getElementById('patientDiagnosis').value,
                bed_number: document.getElementById('bedNumber').value,
                admission_date: document.getElementById('admissionDate').value,
                surgery1_date: document.getElementById('surgery1Date').value || null,
                surgery2_date: document.getElementById('surgery2Date').value || null,
                surgery3_date: document.getElementById('surgery3Date').value || null,
                doctor: document.getElementById('patientDoctor').value,
                notes: document.getElementById('patientNotes').value,
                allergies: document.getElementById('patientAllergies').value
            };
            
            console.log('Form data being sent:', formData);
            
            try {
                let response;
                if (isEditing) {
                    response = await fetch(`/api/patients/${editingPatientId}`, {
                        method: 'PUT',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });
                } else {
                    response = await fetch('/api/patients', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json'
                        },
                        body: JSON.stringify(formData)
                    });
                }
                
                if (response.ok) {
                    closeModal();
                    await loadPatients();
                    if (isEditing && selectedPatient && selectedPatient.id === editingPatientId) {
                        selectedPatient = patients.find(p => p.id === editingPatientId);
                    }
                } else {
                    const errorData = await response.json();
                    alert('Error saving patient: ' + (errorData.error || 'Unknown error'));
                }
            } catch (error) {
                console.error('Error saving patient:', error);
                alert('Error saving patient');
            }
        });
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        

        
        // Close modal when clicking outside
        window.onclick = function(event) {
            const modal = document.getElementById('patientModal');
            if (event.target === modal) {
                closeModal();
            }
        }
    </script>
    
    <footer style="margin-top: 50px; text-align: center; color: white; font-size: 14px; background: rgba(0,0,0,0.1); padding: 20px; border-radius: 10px; backdrop-filter: blur(10px);">
        <p>Created by GLM | Contact: 413982598@qq.com</p>
    </footer>
</body>
</html>'''
    
    def _calculate_days_since(self, date_str):
        if not date_str:
            return "N/A"
        try:
            date = datetime.datetime.strptime(date_str, '%Y-%m-%d')
            today = datetime.datetime.now()
            return (today - date).days
        except ValueError:
            return "Error"
    
    def _get_surgeries_text(self, patient):
        surgeries = [p for p in [patient['surgery1_date'], patient['surgery2_date'], patient['surgery3_date']] if p]
        return ", ".join(surgeries) if surgeries else "None"
    
    def _generate_patient_row(self, patient):
        try:
            days_since_admission = self._calculate_days_since(patient['admission_date'])
            surgeries = [p for p in [patient['surgery1_date'], patient['surgery2_date'], patient['surgery3_date']] if p]
            days_since_last_surgery = self._calculate_days_since(surgeries[-1] if surgeries else None)
            surgery_text = self._get_surgeries_text(patient)
            allergies = patient.get('allergies', '') or 'None'
            notes = patient.get('notes', '') or 'None'
            return f"""
            <tr>
                <td>{patient['name']}</td>
                <td>{patient['age']}</td>
                <td>{patient['bed_number']}</td>
                <td>{patient['diagnosis']}</td>
                <td>{patient['admission_date']}</td>
                <td>{days_since_admission}</td>
                <td>{surgery_text}</td>
                <td>{days_since_last_surgery}</td>
                <td>{allergies}</td>
                <td>{notes}</td>
            </tr>
            """
        except Exception as e:
            print(f"Error processing patient {patient.get('name', 'Unknown')}: {str(e)}")
            return f"""
            <tr>
                <td>{patient.get('name', 'Error')}</td>
                <td>{patient.get('age', 'N/A')}</td>
                <td>{patient.get('bed_number', 'N/A')}</td>
                <td>{patient.get('diagnosis', 'N/A')}</td>
                <td>{patient.get('admission_date', 'N/A')}</td>
                <td>Error</td>
                <td>Error</td>
                <td>Error</td>
                <td>{patient.get('allergies', 'N/A')}</td>
                <td>{patient.get('notes', 'N/A')}</td>
            </tr>
            """
    
    def get_print_page(self):
        try:
            parsed_path = urllib.parse.urlparse(self.path)
            query_params = urllib.parse.parse_qs(parsed_path.query)
            selected_doctor = query_params.get('doctor', [''])[0]
            if selected_doctor:
                patients = [p for p in PatientManager.get_all_patients() if p['doctor'] == selected_doctor]
                title = f"Active Patients - Dr. {selected_doctor}"
            else:
                patients = PatientManager.get_all_patients()
                title = "All Active Patients"
            patients_by_doctor = {}
            for patient in patients:
                doctor = patient['doctor']
                if doctor not in patients_by_doctor:
                    patients_by_doctor[doctor] = []
                patients_by_doctor[doctor].append(patient)
            patients_html = ""
            for doctor, doctor_patients in patients_by_doctor.items():
                def extract_bed_number(bed_str):
                    import re
                    numbers = re.findall(r'\d+', str(bed_str))
                    return int(numbers[0]) if numbers else float('inf')
                doctor_patients.sort(key=lambda p: extract_bed_number(p['bed_number']))
                total_patients = len(doctor_patients)
                no_surgery_patients = len([p for p in doctor_patients if not any([p['surgery1_date'], p['surgery2_date'], p['surgery3_date']])])
                patients_html += f"<h2>Dr. {doctor} <span style='font-size: 14px; color: #666; font-weight: normal;'>({total_patients} patients, {no_surgery_patients} no surgery)</span></h2>"
                patients_html += "<table class='patient-table'>"
                patients_html += "<thead><tr><th>Name</th><th>Age</th><th>Bed</th><th>Diagnosis</th><th>Admission</th><th>Days Since Admission</th><th>Surgeries</th><th>Days Since Last Surgery</th><th>Allergies</th><th>Notes</th></tr></thead><tbody>"
                for patient in doctor_patients:
                    patients_html += self._generate_patient_row(patient)
                patients_html += "</tbody></table>"
        except Exception as e:
            print(f"Error in get_print_page: {str(e)}")
            return f'''<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"UTF-8\"><title>Error</title></head><body><h1>Error generating print page</h1><p>{str(e)}</p></body></html>'''
        return f'''<!DOCTYPE html><html lang=\"en\"><head><meta charset=\"UTF-8\"><meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\"><title>Patient Report</title><style>@media print {{ body {{ margin: 0; padding: 20px; }} .no-print {{ display: none; }} }}body {{ font-family: Arial, sans-serif; margin: 0; padding: 20px; background: white; }}.header {{ text-align: center; margin-bottom: 30px; border-bottom: 2px solid #333; padding-bottom: 20px; }}.header h1 {{ margin: 0; color: #333; font-size: 24px; }}.header p {{ margin: 10px 0 0 0; color: #666; font-size: 14px; }}.patient-table {{ width: 100%; border-collapse: collapse; margin-bottom: 30px; font-size: 12px; }}.patient-table th, .patient-table td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}.patient-table th {{ background-color: #f5f5f5; font-weight: bold; }}.patient-table tr:nth-child(even) {{ background-color: #f9f9f9; }}.print-btn {{ position: fixed; top: 20px; right: 20px; background: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; font-size: 14px; }}.print-btn:hover {{ background: #0056b3; }}@media print {{ .print-btn {{ display: none; }} }}</style></head><body><button class=\"print-btn no-print\" onclick=\"window.print()\">Print Report</button><div class=\"header\"><h1>{title}</h1><p>Generated on {datetime.datetime.now().strftime('%Y-%m-%d %H:%M')}</p></div>{patients_html}<div style=\"margin-top: 30px; text-align: center; color: #666; font-size: 12px;\"><p>Total Patients: {len(patients)}</p></div><script>window.onload = function() {{setTimeout(function() {{window.print();}}, 1000);}};</script></body></html>''' 