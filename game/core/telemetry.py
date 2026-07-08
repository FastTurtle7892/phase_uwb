"""
TelemetryLogger — 게임 플레이 중 UWB/비전 포인터 좌표를 SQLite에 적재.

지금 규모(한 판 50초, 초당 30샘플 -> 약 1500행)에서는 SQLite로 충분합니다.
실제 운영 규모(수백만 row, 자동 보존기간/집계 필요)라면 TimescaleDB/InfluxDB로
교체하는 게 맞고, 그 경우 이 클래스의 인터페이스(start_session/log_sample/
end_session/fetch_session_samples)만 유지한 채 내부 구현만 바꾸면 됩니다.
"""

import os
import sqlite3
import time
from typing import Optional, Tuple

from settings import TELEMETRY_DB_PATH, DATA_DIR


class TelemetryLogger:
    def __init__(self, db_path: str = TELEMETRY_DB_PATH):
        os.makedirs(DATA_DIR, exist_ok=True)  # data/ 폴더 없으면 생성 (폴더 재정리 이후 대비)
        self.conn = sqlite3.connect(db_path, check_same_thread=False)
        self._init_schema()
        self.session_id: Optional[int] = None
        self._pending = 0  # 매 프레임 commit하면 느려서, N개마다 한 번씩 commit

    def _init_schema(self):
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT,
                start_time REAL,
                end_time REAL,
                score INTEGER,
                accuracy_pct REAL
            )
        """)
        self.conn.execute("""
            CREATE TABLE IF NOT EXISTS samples (
                session_id INTEGER,
                t REAL,
                uwb_x REAL, uwb_y REAL,
                vision_x REAL, vision_y REAL
            )
        """)
        self.conn.execute(
            "CREATE INDEX IF NOT EXISTS idx_samples_session_t ON samples(session_id, t)"
        )
        self.conn.commit()

    def start_session(self, user_id: str) -> int:
        cur = self.conn.execute(
            "INSERT INTO sessions (user_id, start_time) VALUES (?, ?)",
            (user_id, time.time()),
        )
        self.conn.commit()
        self.session_id = cur.lastrowid
        return self.session_id

    def log_sample(
        self,
        t: float,
        uwb_pos: Optional[Tuple[float, float]],
        vision_pos: Optional[Tuple[float, float]],
    ) -> None:
        if self.session_id is None:
            return
        ux, uy = uwb_pos if uwb_pos else (None, None)
        vx, vy = vision_pos if vision_pos else (None, None)
        self.conn.execute(
            "INSERT INTO samples (session_id, t, uwb_x, uwb_y, vision_x, vision_y) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (self.session_id, t, ux, uy, vx, vy),
        )
        self._pending += 1
        if self._pending >= 30:  # 대략 1초(30fps)에 한 번 commit
            self.conn.commit()
            self._pending = 0

    def end_session(self, score: int, accuracy_pct: Optional[float]) -> None:
        self.conn.commit()  # 남은 pending 샘플 flush
        self.conn.execute(
            "UPDATE sessions SET end_time=?, score=?, accuracy_pct=? WHERE id=?",
            (time.time(), score, accuracy_pct, self.session_id),
        )
        self.conn.commit()

    def fetch_session_samples(self, session_id: int):
        cur = self.conn.execute(
            "SELECT t, uwb_x, uwb_y, vision_x, vision_y FROM samples "
            "WHERE session_id=? ORDER BY t",
            (session_id,),
        )
        return cur.fetchall()

    def close(self) -> None:
        self.conn.commit()
        self.conn.close()
