from dataclasses import dataclass
from typing import Optional

STATUSES = ("Scheduled", "Completed", "Cancelled")


@dataclass
class Appointment:
    patient_name: str
    doctor: str
    date: str          # YYYY-MM-DD
    time: str          # HH:MM
    status: str = "Scheduled"
    notes: str = ""
    id: Optional[int] = None
