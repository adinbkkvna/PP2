import os
DB_CONFIG = {
    "host": os.getenv("PGHOST", "localhost"),
    "port": os.getenv("PGPORT", "5432"),
    "dbname": os.getenv("PGDATABASE", "snake_db"),
    "user": os.getenv("PGUSER", "postgres"),
    "connect_timeout": 3
}