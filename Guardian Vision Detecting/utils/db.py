import sqlite3
import os
from datetime import datetime

class DetectionDB:
    def __init__(self, path='database/detections.db'):
        os.makedirs(os.path.dirname(path), exist_ok=True)
        self.conn = sqlite3.connect(path, check_same_thread=False)
        self.cur = self.conn.cursor()

    def create_table(self):
        self.cur.execute('''
            CREATE TABLE IF NOT EXISTS detections (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                label TEXT,
                confidence REAL,
                x1 INTEGER,
                y1 INTEGER,
                x2 INTEGER,
                y2 INTEGER,
                timestamp TEXT
            );
        ''')
        self.conn.commit()

    def insert_detection(self, label, confidence, x1, y1, x2, y2):
        ts = datetime.utcnow().isoformat()
        self.cur.execute('''
            INSERT INTO detections (label, confidence, x1, y1, x2, y2, timestamp)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (label, confidence, x1, y1, x2, y2, ts))
        self.conn.commit()

    def fetch_recent(self, limit=100):
        self.cur.execute('SELECT * FROM detections ORDER BY id DESC LIMIT ?', (limit,))
        return self.cur.fetchall()

    def close(self):
        self.conn.close()
