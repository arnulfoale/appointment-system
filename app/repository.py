"""Repository Pattern.

AppointmentRepository is the abstract contract. The rest of the app (service
and routes) only knows this contract, never SQL. We have two implementations:
PostgresAppointmentRepository (real) and InMemoryAppointmentRepository (tests).
"""
import time
from abc import ABC, abstractmethod
from typing import List, Optional

import psycopg2
from psycopg2.extras import RealDictCursor

from models import Appointment


class AppointmentRepository(ABC):
    @abstractmethod
    def add(self, appt: Appointment) -> Appointment: ...

    @abstractmethod
    def get(self, appt_id: int) -> Optional[Appointment]: ...

    @abstractmethod
    def list_all(self) -> List[Appointment]: ...

    @abstractmethod
    def update(self, appt: Appointment) -> None: ...

    @abstractmethod
    def delete(self, appt_id: int) -> None: ...

    @abstractmethod
    def find_slot(self, doctor: str, date: str, time_: str) -> Optional[Appointment]: ...


class PostgresAppointmentRepository(AppointmentRepository):
    def __init__(self, host, port, dbname, user, password):
        self._dsn = dict(host=host, port=port, dbname=dbname, user=user, password=password)
        self._wait_and_init()

    def _connect(self):
        return psycopg2.connect(**self._dsn)

    def _wait_and_init(self, tries=20):
        for _ in range(tries):
            try:
                with self._connect() as conn, conn.cursor() as cur:
                    # Two gunicorn workers start at the same time: the lock makes
                    # only one of them create the table at a time.
                    cur.execute("SELECT pg_advisory_xact_lock(42)")
                    cur.execute(
                        """CREATE TABLE IF NOT EXISTS appointments (
                               id SERIAL PRIMARY KEY,
                               patient_name TEXT NOT NULL,
                               doctor TEXT NOT NULL,
                               date TEXT NOT NULL,
                               time TEXT NOT NULL,
                               status TEXT NOT NULL DEFAULT 'Scheduled',
                               notes TEXT NOT NULL DEFAULT ''
                           )"""
                    )
                return
            except psycopg2.OperationalError:
                time.sleep(2)
        raise RuntimeError("Database is not reachable")

    @staticmethod
    def _row(r) -> Appointment:
        return Appointment(**r)

    def add(self, appt):
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                "INSERT INTO appointments (patient_name, doctor, date, time, status, notes) "
                "VALUES (%s,%s,%s,%s,%s,%s) RETURNING id",
                (appt.patient_name, appt.doctor, appt.date, appt.time, appt.status, appt.notes),
            )
            appt.id = cur.fetchone()[0]
        return appt

    def get(self, appt_id):
        with self._connect() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM appointments WHERE id=%s", (appt_id,))
            r = cur.fetchone()
        return self._row(r) if r else None

    def list_all(self):
        with self._connect() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute("SELECT * FROM appointments ORDER BY date, time")
            return [self._row(r) for r in cur.fetchall()]

    def update(self, appt):
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute(
                "UPDATE appointments SET patient_name=%s, doctor=%s, date=%s, time=%s, status=%s, notes=%s WHERE id=%s",
                (appt.patient_name, appt.doctor, appt.date, appt.time, appt.status, appt.notes, appt.id),
            )

    def delete(self, appt_id):
        with self._connect() as conn, conn.cursor() as cur:
            cur.execute("DELETE FROM appointments WHERE id=%s", (appt_id,))

    def find_slot(self, doctor, date, time_):
        with self._connect() as conn, conn.cursor(cursor_factory=RealDictCursor) as cur:
            cur.execute(
                "SELECT * FROM appointments WHERE doctor=%s AND date=%s AND time=%s AND status='Scheduled' LIMIT 1",
                (doctor, date, time_),
            )
            r = cur.fetchone()
        return self._row(r) if r else None


class InMemoryAppointmentRepository(AppointmentRepository):
    def __init__(self):
        self._data = {}
        self._next = 1

    def add(self, appt):
        appt.id = self._next
        self._next += 1
        self._data[appt.id] = appt
        return appt

    def get(self, appt_id):
        return self._data.get(appt_id)

    def list_all(self):
        return sorted(self._data.values(), key=lambda a: (a.date, a.time))

    def update(self, appt):
        self._data[appt.id] = appt

    def delete(self, appt_id):
        self._data.pop(appt_id, None)

    def find_slot(self, doctor, date, time_):
        for a in self._data.values():
            if a.doctor == doctor and a.date == date and a.time == time_ and a.status == "Scheduled":
                return a
        return None


def create_repository(cfg) -> AppointmentRepository:
    """Chooses the implementation from the REPO_BACKEND setting."""
    if cfg.REPO_BACKEND == "memory":
        return InMemoryAppointmentRepository()
    return PostgresAppointmentRepository(cfg.DB_HOST, cfg.DB_PORT, cfg.DB_NAME, cfg.DB_USER, cfg.DB_PASSWORD)
