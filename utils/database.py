import sqlite3
import asyncio
import aiosqlite
from datetime import datetime, timedelta
from typing import Dict, Optional, List
import json
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str = "file_bot.db"):
        self.db_path = db_path
        # Don't create async task in __init__ - we'll call init_db separately
        self._initialized = False
    
    async def init_db(self):
        """Initialize database tables"""
        async with aiosqlite.connect(self.db_path) as db:
            # Users table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    is_premium BOOLEAN DEFAULT FALSE,
                    premium_expiry DATETIME,
                    daily_usage INTEGER DEFAULT 0,
                    last_reset DATE DEFAULT CURRENT_DATE,
                    total_tasks INTEGER DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Tasks table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    task_type TEXT,
                    file_name TEXT,
                    file_size INTEGER,
                    status TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)
            
            # Reports table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS reports (
                    report_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    issue TEXT,
                    file_info TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Payments table
            await db.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    payment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    amount REAL,
                    currency TEXT,
                    status TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            await db.commit()
        self._initialized = True
        logger.info("Database initialized successfully")
    
    async def get_user(self, user_id: int) -> Optional[Dict]:
        """Get user data with daily usage reset"""
        if not self._initialized:
            await self.init_db()
            
        async with aiosqlite.connect(self.db_path) as db:
            # Reset daily usage if it's a new day
            await db.execute("""
                UPDATE users 
                SET daily_usage = 0, last_reset = DATE('now') 
                WHERE user_id = ? AND last_reset < DATE('now')
            """, (user_id,))
            await db.commit()
            
            # Get user data
            cursor = await db.execute("""
                SELECT user_id, username, is_premium, premium_expiry, 
                       daily_usage, last_reset, total_tasks, created_at 
                FROM users WHERE user_id = ?
            """, (user_id,))
            row = await cursor.fetchone()
            
            if row:
                return {
                    'user_id': row[0],
                    'username': row[1],
                    'is_premium': bool(row[2]),
                    'premium_expiry': row[3],
                    'daily_usage': row[4],
                    'last_reset': row[5],
                    'total_tasks': row[6],
                    'created_at': row[7]
                }
            return None
    
    async def create_user(self, user_id: int, username: str = None):
        """Create new user"""
        if not self._initialized:
            await self.init_db()
            
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR IGNORE INTO users (user_id, username) 
                VALUES (?, ?)
            """, (user_id, username))
            await db.commit()
    
    async def update_usage(self, user_id: int, task_type: str = "general", file_name: str = None, file_size: int = 0):
        """Update user usage statistics"""
        if not self._initialized:
            await self.init_db()
            
        async with aiosqlite.connect(self.db_path) as db:
            # Update user stats
            await db.execute("""
                UPDATE users 
                SET daily_usage = daily_usage + 1, total_tasks = total_tasks + 1 
                WHERE user_id = ?
            """, (user_id,))
            
            # Log task
            await db.execute("""
                INSERT INTO tasks (user_id, task_type, file_name, file_size, status)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, task_type, file_name, file_size, "completed"))
            
            await db.commit()
    
    async def check_daily_limit(self, user_id: int) -> bool:
        """Check if user hasn't exceeded daily limit"""
        user = await self.get_user(user_id)
        if not user:
            return False
        
        if user['is_premium']:
            return True
        
        from config import Config
        return user['daily_usage'] < Config.FREE_DAILY_LIMIT
    
    async def add_premium(self, user_id: int, days: int = 30):
        """Add premium subscription to user"""
        if not self._initialized:
            await self.init_db()
            
        expiry = datetime.now() + timedelta(days=days)
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE users 
                SET is_premium = TRUE, premium_expiry = ? 
                WHERE user_id = ?
            """, (expiry, user_id))
            await db.commit()
    
    async def remove_premium(self, user_id: int):
        """Remove premium subscription"""
        if not self._initialized:
            await self.init_db()
            
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE users 
                SET is_premium = FALSE, premium_expiry = NULL 
                WHERE user_id = ?
            """, (user_id,))
            await db.commit()
    
    async def get_stats(self) -> Dict:
        """Get bot statistics"""
        if not self._initialized:
            await self.init_db()
            
        async with aiosqlite.connect(self.db_path) as db:
            # Total users
            cursor = await db.execute("SELECT COUNT(*) FROM users")
            total_users = (await cursor.fetchone())[0]
            
            # Premium users
            cursor = await db.execute("SELECT COUNT(*) FROM users WHERE is_premium = TRUE")
            premium_users = (await cursor.fetchone())[0]
            
            # Total tasks
            cursor = await db.execute("SELECT COUNT(*) FROM tasks")
            total_tasks = (await cursor.fetchone())[0]
            
            # Today's tasks
            cursor = await db.execute("SELECT COUNT(*) FROM tasks WHERE DATE(created_at) = DATE('now')")
            today_tasks = (await cursor.fetchone())[0]
            
            return {
                'total_users': total_users,
                'premium_users': premium_users,
                'total_tasks': total_tasks,
                'today_tasks': today_tasks
            }
    
    async def add_report(self, user_id: int, issue: str, file_info: str = None):
        """Add user report"""
        if not self._initialized:
            await self.init_db()
            
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO reports (user_id, issue, file_info)
                VALUES (?, ?, ?)
            """, (user_id, issue, file_info))
            await db.commit()
    
    async def get_pending_reports(self):
        """Get pending reports"""
        if not self._initialized:
            await self.init_db()
            
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                SELECT r.*, u.username 
                FROM reports r 
                LEFT JOIN users u ON r.user_id = u.user_id 
                WHERE r.status = 'pending'
                ORDER BY r.created_at DESC
            """)
            rows = await cursor.fetchall()
            return rows
    
    async def update_report_status(self, report_id: int, status: str):
        """Update report status"""
        if not self._initialized:
            await self.init_db()
            
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE reports SET status = ? WHERE report_id = ?
            """, (status, report_id))
            await db.commit()