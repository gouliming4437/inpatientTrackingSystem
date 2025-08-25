#!/usr/bin/env python3
"""
Database operations for the Inpatient Management System.
"""

import datetime
import sqlite3


def init_database():
    """Initialize the SQLite database with patients table."""
    conn = sqlite3.connect('patients.db')
    cursor = conn.cursor()
    
    # Create table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER NOT NULL,
            diagnosis TEXT NOT NULL,
            bed_number TEXT NOT NULL,
            admission_date TEXT NOT NULL,
            surgery1_date TEXT,
            surgery2_date TEXT,
            surgery3_date TEXT,
            discharge_date TEXT,
            doctor TEXT NOT NULL,
            notes TEXT,
            allergies TEXT
        )
    ''')
    
    # Add missing columns if they don't exist
    cursor.execute("PRAGMA table_info(patients)")
    columns = [column[1] for column in cursor.fetchall()]
    
    missing_columns = [
        ('surgery1_date', 'TEXT'),
        ('surgery2_date', 'TEXT'),
        ('surgery3_date', 'TEXT'),
        ('bed_number', 'TEXT'),
        ('notes', 'TEXT'),
        ('allergies', 'TEXT')
    ]
    
    for column_name, column_type in missing_columns:
        if column_name not in columns:
            cursor.execute(f'ALTER TABLE patients ADD COLUMN {column_name} {column_type}')
    
    conn.commit()
    conn.close()


class PatientManager:
    """Handles patient data operations."""
    
    @staticmethod
    def _get_db_connection():
        """Get database connection."""
        return sqlite3.connect('patients.db')
    
    @staticmethod
    def _row_to_patient_dict(row):
        """Convert database row to patient dictionary."""
        return {
            'id': row[0],
            'name': row[1],
            'age': row[2],
            'diagnosis': row[3],
            'bed_number': row[4],
            'admission_date': row[5],
            'surgery1_date': row[6],
            'surgery2_date': row[7],
            'surgery3_date': row[8],
            'doctor': row[9],
            'notes': row[10],
            'allergies': row[11]
        }
    
    @staticmethod
    def get_all_patients():
        """Get all active patients (not discharged)."""
        conn = PatientManager._get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, name, age, diagnosis, bed_number, admission_date, 
                   surgery1_date, surgery2_date, surgery3_date, doctor, notes, allergies
            FROM patients 
            WHERE discharge_date IS NULL
            ORDER BY doctor, name
        ''')
        patients = [PatientManager._row_to_patient_dict(row) for row in cursor.fetchall()]
        conn.close()
        return patients
    
    @staticmethod
    def get_patient(patient_id):
        """Get a specific patient by ID."""
        conn = PatientManager._get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, name, age, diagnosis, bed_number, admission_date, 
                   surgery1_date, surgery2_date, surgery3_date, doctor, notes, allergies
            FROM patients 
            WHERE id = ? AND discharge_date IS NULL
        ''', (patient_id,))
        row = cursor.fetchone()
        conn.close()
        
        return PatientManager._row_to_patient_dict(row) if row else None
    
    @staticmethod
    def add_patient(name, age, diagnosis, bed_number, admission_date, surgery1_date, surgery2_date, surgery3_date, doctor, notes, allergies):
        """Add a new patient."""
        conn = PatientManager._get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO patients (name, age, diagnosis, bed_number, admission_date, 
                                surgery1_date, surgery2_date, surgery3_date, doctor, notes, allergies)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (name, age, diagnosis, bed_number, admission_date, surgery1_date, surgery2_date, surgery3_date, doctor, notes, allergies))
        patient_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return patient_id
    
    @staticmethod
    def update_patient(patient_id, name, age, diagnosis, bed_number, admission_date, surgery1_date, surgery2_date, surgery3_date, doctor, notes, allergies):
        """Update patient information."""
        conn = PatientManager._get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE patients 
            SET name = ?, age = ?, diagnosis = ?, bed_number = ?, admission_date = ?, 
                surgery1_date = ?, surgery2_date = ?, surgery3_date = ?, doctor = ?, notes = ?, allergies = ?
            WHERE id = ?
        ''', (name, age, diagnosis, bed_number, admission_date, surgery1_date, surgery2_date, surgery3_date, doctor, notes, allergies, patient_id))
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    
    @staticmethod
    def discharge_patient(patient_id):
        """Discharge a patient by setting discharge date."""
        conn = PatientManager._get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE patients 
            SET discharge_date = ?
            WHERE id = ?
        ''', (datetime.datetime.now().strftime('%Y-%m-%d'), patient_id))
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    
    @staticmethod
    def get_doctors():
        """Get list of all doctors."""
        conn = PatientManager._get_db_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT DISTINCT doctor 
            FROM patients 
            WHERE discharge_date IS NULL
            ORDER BY doctor
        ''')
        doctors = [row[0] for row in cursor.fetchall()]
        conn.close()
        return doctors 