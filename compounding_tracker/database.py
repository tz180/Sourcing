import sqlite3
import json
from datetime import datetime
from contextlib import contextmanager

DATABASE_NAME = 'compounding_tracker.db'

@contextmanager
def get_db():
    """Context manager for database connections"""
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def init_db():
    """Initialize the database with required tables"""
    with get_db() as conn:
        cursor = conn.cursor()

        # Create predictions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_identifier TEXT NOT NULL,
                is_public BOOLEAN NOT NULL,
                predicted_valuation REAL NOT NULL,
                target_date TEXT NOT NULL,
                prediction_date TEXT NOT NULL,
                user_name TEXT,
                notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        print("Database initialized successfully")

def add_prediction(company_identifier, is_public, predicted_valuation, target_date, user_name=None, notes=None):
    """Add a new prediction to the database"""
    with get_db() as conn:
        cursor = conn.cursor()
        prediction_date = datetime.now().strftime('%Y-%m-%d')

        cursor.execute('''
            INSERT INTO predictions
            (company_identifier, is_public, predicted_valuation, target_date, prediction_date, user_name, notes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (company_identifier, is_public, predicted_valuation, target_date, prediction_date, user_name, notes))

        return cursor.lastrowid

def get_all_predictions():
    """Retrieve all predictions from the database"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM predictions
            ORDER BY created_at DESC
        ''')

        predictions = []
        for row in cursor.fetchall():
            predictions.append({
                'id': row['id'],
                'company_identifier': row['company_identifier'],
                'is_public': bool(row['is_public']),
                'predicted_valuation': row['predicted_valuation'],
                'target_date': row['target_date'],
                'prediction_date': row['prediction_date'],
                'user_name': row['user_name'],
                'notes': row['notes'],
                'created_at': row['created_at']
            })

        return predictions

def get_prediction_by_id(prediction_id):
    """Retrieve a specific prediction by ID"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM predictions WHERE id = ?', (prediction_id,))
        row = cursor.fetchone()

        if row:
            return {
                'id': row['id'],
                'company_identifier': row['company_identifier'],
                'is_public': bool(row['is_public']),
                'predicted_valuation': row['predicted_valuation'],
                'target_date': row['target_date'],
                'prediction_date': row['prediction_date'],
                'user_name': row['user_name'],
                'notes': row['notes'],
                'created_at': row['created_at']
            }
        return None

def delete_prediction(prediction_id):
    """Delete a prediction from the database"""
    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM predictions WHERE id = ?', (prediction_id,))
        return cursor.rowcount > 0

if __name__ == '__main__':
    init_db()
