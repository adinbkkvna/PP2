from contextlib import closing
import psycopg2
from config import DB_CONFIG

def connect():
    return psycopg2.connect(**DB_CONFIG)

def create_tables():
    with closing(connect()) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS players (
                        id SERIAL PRIMARY KEY,
                        username VARCHAR(50) UNIQUE NOT NULL
                    )
                """)
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS game_sessions (
                        id SERIAL PRIMARY KEY,
                        run_id UUID UNIQUE NOT NULL,
                        player_id INTEGER NOT NULL REFERENCES players(id),
                        score INTEGER NOT NULL,
                        level_reached INTEGER NOT NULL,
                        played_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
                    )
                """)

def personal_best(username):
    with closing(connect()) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT COALESCE(MAX(s.score), 0)
                FROM game_sessions AS s
                JOIN players AS p ON p.id = s.player_id
                WHERE p.username = %s
            """, (username,))
            return cur.fetchone()[0]


def save_result(run_id, username, score, level):
    with closing(connect()) as conn:
        with conn:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO players (username)
                    VALUES (%s)
                    ON CONFLICT (username) DO NOTHING
                """, (username,))

                cur.execute("""
                    INSERT INTO game_sessions (
                        run_id, player_id, score, level_reached
                    )
                    SELECT %s, id, %s, %s
                    FROM players
                    WHERE username = %s
                    ON CONFLICT (run_id) DO NOTHING
                """, (run_id, score, level, username))


def top_ten():
    with closing(connect()) as conn:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT p.username, s.score, s.level_reached, s.played_at
                FROM game_sessions AS s
                JOIN players AS p ON p.id = s.player_id
                ORDER BY s.score DESC, s.level_reached DESC,
                         s.played_at ASC, s.id ASC
                LIMIT 10
            """)

            return cur.fetchall()