import psycopg2
from psycopg2.extras import RealDictCursor
SCHEMA="""
CREATE TABLE IF NOT EXISTS players(id SERIAL PRIMARY KEY, username VARCHAR(50) UNIQUE NOT NULL);
CREATE TABLE IF NOT EXISTS game_sessions(id SERIAL PRIMARY KEY, player_id INTEGER NOT NULL REFERENCES players(id) ON DELETE CASCADE, score INTEGER NOT NULL, level_reached INTEGER NOT NULL, played_at TIMESTAMP NOT NULL DEFAULT NOW());
CREATE INDEX IF NOT EXISTS idx_game_sessions_score ON game_sessions(score DESC);
"""
class Database:
    def __init__(self,config): self.config=config; self.conn=None
    def connect(self):
        if self.conn is None or self.conn.closed: self.conn=psycopg2.connect(**self.config)
        return self.conn
    def initialize(self):
        with self.connect().cursor() as c: c.execute(SCHEMA)
        self.conn.commit()
    def save_result(self,name,score,level):
        conn=self.connect()
        try:
            with conn.cursor() as c:
                c.execute("INSERT INTO players(username) VALUES(%s) ON CONFLICT(username) DO UPDATE SET username=EXCLUDED.username RETURNING id",(name,))
                pid=c.fetchone()[0]
                c.execute("INSERT INTO game_sessions(player_id,score,level_reached) VALUES(%s,%s,%s)",(pid,int(score),int(level)))
            conn.commit()
        except Exception: conn.rollback(); raise
    def personal_best(self,name):
        with self.connect().cursor() as c:
            c.execute("SELECT COALESCE(MAX(s.score),0) FROM game_sessions s JOIN players p ON p.id=s.player_id WHERE p.username=%s",(name,))
            return int(c.fetchone()[0])
    def top_scores(self):
        with self.connect().cursor(cursor_factory=RealDictCursor) as c:
            c.execute("SELECT p.username,s.score,s.level_reached,s.played_at FROM game_sessions s JOIN players p ON p.id=s.player_id ORDER BY s.score DESC,s.level_reached DESC,s.played_at ASC LIMIT 10")
            return [dict(x) for x in c.fetchall()]
    def close(self):
        if self.conn and not self.conn.closed: self.conn.close()
