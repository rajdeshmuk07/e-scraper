"""
eCourts Cause List Scraper - Database Module
Handles all SQLite database operations
"""

import sqlite3
from datetime import datetime
import os

class Database:
    """
    SQLite database manager for cause list records
    """
    
    def __init__(self, db_name='ecourts.db'):
        """
        Initialize database connection and create tables
        
        Args:
            db_name (str): Database filename
        """
        self.db_name = db_name
        self.create_tables()
    
    def get_connection(self):
        """
        Get database connection
        
        Returns:
            sqlite3.Connection: Database connection
        """
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row  # Return rows as dictionaries
        return conn
    
    def create_tables(self):
        """
        Create necessary database tables if they don't exist
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cause_lists (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                district TEXT NOT NULL,
                date TEXT NOT NULL,
                file_path TEXT NOT NULL,
                url TEXT,
                file_size INTEGER,
                downloaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create index for faster queries
        cursor.execute('''
            CREATE INDEX IF NOT EXISTS idx_district_date 
            ON cause_lists(district, date)
        ''')
        
        conn.commit()
        conn.close()
    
    def insert_record(self, district, date, file_path, url, file_size=0):
        """
        Insert a new cause list record
        
        Args:
            district (str): District name
            date (str): Date in YYYY-MM-DD format
            file_path (str): Local file path
            url (str): Source URL
            file_size (int): File size in bytes
            
        Returns:
            int: ID of inserted record
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO cause_lists (district, date, file_path, url, file_size)
            VALUES (?, ?, ?, ?, ?)
        ''', (district.lower(), date, file_path, url, file_size))
        
        record_id = cursor.lastrowid
        conn.commit()
        conn.close()
        
        return record_id
    
    def get_all_records(self, limit=100):
        """
        Get all cause list records
        
        Args:
            limit (int): Maximum number of records to return
            
        Returns:
            list: List of record dictionaries
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, district, date, file_path, url, file_size, downloaded_at
            FROM cause_lists
            ORDER BY downloaded_at DESC
            LIMIT ?
        ''', (limit,))
        
        records = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return records
    
    def search_by_district(self, district, limit=100):
        """
        Search records by district name
        
        Args:
            district (str): District name
            limit (int): Maximum number of records
            
        Returns:
            list: List of matching records
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, district, date, file_path, url, file_size, downloaded_at
            FROM cause_lists
            WHERE district = ?
            ORDER BY downloaded_at DESC
            LIMIT ?
        ''', (district.lower(), limit))
        
        records = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return records
    
    def search_by_date(self, date, limit=100):
        """
        Search records by date
        
        Args:
            date (str): Date in YYYY-MM-DD format
            limit (int): Maximum number of records
            
        Returns:
            list: List of matching records
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, district, date, file_path, url, file_size, downloaded_at
            FROM cause_lists
            WHERE date = ?
            ORDER BY downloaded_at DESC
            LIMIT ?
        ''', (date, limit))
        
        records = [dict(row) for row in cursor.fetchall()]
        conn.close()
        
        return records
    
    def get_record_by_id(self, record_id):
        """
        Get a specific record by ID
        
        Args:
            record_id (int): Record ID
            
        Returns:
            dict: Record dictionary or None
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, district, date, file_path, url, file_size, downloaded_at
            FROM cause_lists
            WHERE id = ?
        ''', (record_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def delete_record(self, record_id):
        """
        Delete a record by ID
        
        Args:
            record_id (int): Record ID
            
        Returns:
            bool: True if deleted, False otherwise
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('DELETE FROM cause_lists WHERE id = ?', (record_id,))
        deleted = cursor.rowcount > 0
        
        conn.commit()
        conn.close()
        
        return deleted
    
    def get_statistics(self):
        """
        Get database statistics
        
        Returns:
            dict: Statistics dictionary
        """
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total records
        cursor.execute('SELECT COUNT(*) as total FROM cause_lists')
        total = cursor.fetchone()['total']
        
        # Unique districts
        cursor.execute('SELECT COUNT(DISTINCT district) as districts FROM cause_lists')
        districts = cursor.fetchone()['districts']
        
        # Total file size
        cursor.execute('SELECT SUM(file_size) as total_size FROM cause_lists')
        total_size = cursor.fetchone()['total_size'] or 0
        
        conn.close()
        
        return {
            'total_records': total,
            'unique_districts': districts,
            'total_file_size': total_size,
            'total_file_size_mb': round(total_size / (1024 * 1024), 2)
        }


def main():
    """Test database operations"""
    db = Database()
    
    print("=" * 60)
    print("📊 eCourts Database Statistics")
    print("=" * 60)
    
    stats = db.get_statistics()
    print(f"Total Records: {stats['total_records']}")
    print(f"Unique Districts: {stats['unique_districts']}")
    print(f"Total Storage: {stats['total_file_size_mb']} MB")
    print("=" * 60)
    
    # Display recent records
    records = db.get_all_records(limit=10)
    if records:
        print("\n📋 Recent Downloads:")
        for record in records:
            print(f"  • {record['district'].upper()} - {record['date']} - {record['file_path']}")
    else:
        print("\n📋 No records found.")


if __name__ == '__main__':
    main()