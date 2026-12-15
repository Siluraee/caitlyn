import sqlite3
from contextlib import closing


class LockDatabase:

    def __init__(self, path="speech_locks.db"):

        self.path = path

        with closing(sqlite3.connect(self.path)) as conn, conn:

            conn.execute("""
                CREATE TABLE IF NOT EXISTS locks (
                    guild_id INTEGER NOT NULL,
                    user_id INTEGER NOT NULL,
                    lock_type TEXT NOT NULL,
                    PRIMARY KEY (guild_id, user_id)
                )
            """)

            self.active = {
                (guild_id, user_id): lock_type
                for guild_id, user_id, lock_type
                in conn.execute(
                    "SELECT guild_id, user_id, lock_type FROM locks"
                )
            }

    def get(self, guild_id, user_id):

        return self.active.get((guild_id, user_id))

    def set(self, guild_id, user_id, lock_type):

        with closing(sqlite3.connect(self.path)) as conn, conn:

            conn.execute("""
                INSERT INTO locks VALUES (?, ?, ?)
                ON CONFLICT(guild_id, user_id)
                DO UPDATE SET lock_type = excluded.lock_type
            """, (guild_id, user_id, lock_type))

        self.active[(guild_id, user_id)] = lock_type

    def remove(self, guild_id, user_id):

        with closing(sqlite3.connect(self.path)) as conn, conn:

            conn.execute("""
                DELETE FROM locks
                WHERE guild_id = ? AND user_id = ?
            """, (guild_id, user_id))

        return self.active.pop(
            (guild_id, user_id),
            None
        ) is not None
