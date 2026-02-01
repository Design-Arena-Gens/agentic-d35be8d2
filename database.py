import aiosqlite
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import logging

logger = logging.getLogger(__name__)

class Database:
    def __init__(self, db_path: str = "quazar_vpn.db"):
        self.db_path = db_path

    async def init_db(self):
        """Initialize database tables"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS subscriptions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    outline_key_id TEXT,
                    access_url TEXT,
                    plan_months INTEGER,
                    amount_stars INTEGER,
                    started_at TIMESTAMP,
                    expires_at TIMESTAMP,
                    is_active BOOLEAN DEFAULT 1,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)

            await db.execute("""
                CREATE TABLE IF NOT EXISTS payments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    amount_stars INTEGER,
                    plan_months INTEGER,
                    telegram_payment_charge_id TEXT,
                    provider_payment_charge_id TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)

            await db.commit()
            logger.info("Database initialized successfully")

    async def add_user(self, user_id: int, username: str = None, first_name: str = None, last_name: str = None):
        """Add or update user"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT OR REPLACE INTO users (user_id, username, first_name, last_name)
                VALUES (?, ?, ?, ?)
            """, (user_id, username, first_name, last_name))
            await db.commit()

    async def add_subscription(self, user_id: int, outline_key_id: str, access_url: str,
                               plan_months: int, amount_stars: int) -> int:
        """Add new subscription"""
        started_at = datetime.now()
        expires_at = started_at + timedelta(days=plan_months * 30)

        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("""
                INSERT INTO subscriptions
                (user_id, outline_key_id, access_url, plan_months, amount_stars, started_at, expires_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (user_id, outline_key_id, access_url, plan_months, amount_stars, started_at, expires_at))
            await db.commit()
            return cursor.lastrowid

    async def add_payment(self, user_id: int, amount_stars: int, plan_months: int,
                         telegram_charge_id: str, provider_charge_id: str):
        """Record payment"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                INSERT INTO payments
                (user_id, amount_stars, plan_months, telegram_payment_charge_id, provider_payment_charge_id)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, amount_stars, plan_months, telegram_charge_id, provider_charge_id))
            await db.commit()

    async def get_active_subscription(self, user_id: int) -> Optional[Dict]:
        """Get user's active subscription"""
        async with aiosqlite.connect(self.db_path) as db:
            db.row_factory = aiosqlite.Row
            cursor = await db.execute("""
                SELECT * FROM subscriptions
                WHERE user_id = ? AND is_active = 1 AND expires_at > datetime('now')
                ORDER BY expires_at DESC LIMIT 1
            """, (user_id,))
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def deactivate_subscription(self, subscription_id: int):
        """Deactivate subscription"""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("""
                UPDATE subscriptions SET is_active = 0 WHERE id = ?
            """, (subscription_id,))
            await db.commit()

    async def get_all_users(self) -> List[int]:
        """Get all user IDs for broadcast"""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute("SELECT user_id FROM users")
            rows = await cursor.fetchall()
            return [row[0] for row in rows]

    async def get_stats(self) -> Dict:
        """Get statistics for admin"""
        async with aiosqlite.connect(self.db_path) as db:
            # Total users
            cursor = await db.execute("SELECT COUNT(*) FROM users")
            total_users = (await cursor.fetchone())[0]

            # Active subscriptions
            cursor = await db.execute("""
                SELECT COUNT(*) FROM subscriptions
                WHERE is_active = 1 AND expires_at > datetime('now')
            """)
            active_subs = (await cursor.fetchone())[0]

            # Total revenue (in Stars)
            cursor = await db.execute("SELECT SUM(amount_stars) FROM payments")
            total_revenue = (await cursor.fetchone())[0] or 0

            return {
                "total_users": total_users,
                "active_subscriptions": active_subs,
                "total_revenue_stars": total_revenue
            }
