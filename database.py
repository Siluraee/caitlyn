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
                    intensity INTEGER NOT NULL DEFAULT 3,
                    PRIMARY KEY (guild_id, user_id)
                )
            """)

            columns = {
                row[1]
                for row in conn.execute(
                    "PRAGMA table_info(locks)"
                )
            }

            if "intensity" not in columns:

                conn.execute("""
                    ALTER TABLE locks
                    ADD COLUMN intensity INTEGER NOT NULL DEFAULT 3
                """)

            self.active = {
                (guild_id, user_id): (lock_type, intensity)

                for guild_id, user_id, lock_type, intensity

                in conn.execute("""
                    SELECT
                        guild_id,
                        user_id,
                        lock_type,
                        intensity
                    FROM locks
                """)
            }

    def get(self, guild_id, user_id):

        return self.active.get(
            (guild_id, user_id)
        )

    def set(
        self,
        guild_id,
        user_id,
        lock_type,
        intensity=3
    ):

        if not 1 <= intensity <= 5:

            raise ValueError(
                "Intensity must be between 1 and 5."
            )

        with closing(sqlite3.connect(self.path)) as conn, conn:

            conn.execute("""
                INSERT INTO locks (
                    guild_id,
                    user_id,
                    lock_type,
                    intensity
                )
                VALUES (?, ?, ?, ?)
                ON CONFLICT(guild_id, user_id)
                DO UPDATE SET
                    lock_type = excluded.lock_type,
                    intensity = excluded.intensity
            """, (
                guild_id,
                user_id,
                lock_type,
                intensity
            ))

        self.active[(guild_id, user_id)] = (
            lock_type,
            intensity
        )

    def remove(self, guild_id, user_id):

        with closing(sqlite3.connect(self.path)) as conn, conn:

            conn.execute("""
                DELETE FROM locks
                WHERE guild_id = ?
                AND user_id = ?
            """, (
                guild_id,
                user_id
            ))

        return self.active.pop(
            (guild_id, user_id),
            None
        ) is not None
