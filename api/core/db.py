import sqlite3
import json
import os
from typing import Optional

from models.Response import Response, ResponseDict


def init_database(db_path: str) -> None:
    """
    Initialize the SQLite database and create the phishing table if it doesn't exist.
    
    Parameters
    ----------
    db_path : str
        Path to the SQLite database file.
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        # Create the phishing table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS phishing (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT UNIQUE NOT NULL,
                is_phishing BOOLEAN NOT NULL,
                reasons TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
        print(f"Database initialized at {db_path}")
    except sqlite3.Error as e:
        print(f"Database initialization failed: {e}")


def search_data(url: str, db_path: str) -> Response | None:
    """
    search_data searches the database for the given URL.

    Parameters
    ----------
    url : str
        The URL to search for.
    db_path : str
        Path to the SQLite database file.

    Returns
    -------
    Response | None
        The Response object if the URL is found, None otherwise.
    """
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT url, is_phishing, reasons FROM phishing WHERE url = ?', (url,))
        row = cursor.fetchone()
        conn.close()
        
        if row is None:
            return None
            
        url_str, is_phishing, reasons_json = row
        reasons = json.loads(reasons_json) if reasons_json else []
        
        return Response(url=url_str, isPhishing=is_phishing, reasons=reasons)
    except (sqlite3.Error, json.JSONDecodeError) as e:
        print(f"Database search failed: {e}")
        return None


def add_data(data: Response, db_path: str) -> None:
    """
    add_data adds the given data to the database.

    Parameters
    ----------
    data : Response
        The data to add.
    db_path : str
        Path to the SQLite database file.
    """
    try:
        # Ensure database exists
        init_database(db_path)
        
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        
        url_str = str(data.url)
        reasons_json = json.dumps(data.reasons)
        
        # Try to insert, if URL exists, update it
        cursor.execute('''
            INSERT OR REPLACE INTO phishing (url, is_phishing, reasons, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (url_str, data.isPhishing, reasons_json))
        
        conn.commit()
        conn.close()
        print(f"Data saved for URL: {url_str}")
    except (sqlite3.Error, json.JSONEncodeError) as e:
        print(f"Database operation failed: {e}. Skipping database operation.")
