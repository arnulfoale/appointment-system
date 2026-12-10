from typing import List

from models import Appointment, STATUSES
from repository import AppointmentRepository


class SlotTakenError(Exception):
    pass


class AppointmentService:
    """Business rules. It depends on the repository contract, not on SQL."""

    def __init__(self, repo: AppointmentRepository):
        self.repo = repo

    def book(self, appt: Appointment) -> Appointment:
        if self.repo.find_slot(appt.doctor, appt.date, appt.time):
            raise SlotTakenError(f"{appt.doctor} already has an appointment on {appt.date} at {appt.time}.")
        return self.repo.add(appt)

    def list_appointments(self) -> List[Appointment]:
        return self.repo.list_all()

    def get(self, appt_id: int):
        return self.repo.get(appt_id)

    def change(self, appt: Appointment) -> None:
        other = self.repo.find_slot(appt.doctor, appt.date, appt.time)
        if other and other.id != appt.id and appt.status == "Scheduled":
            raise SlotTakenError(f"{appt.doctor} already has an appointment on {appt.date} at {appt.time}.")
        if appt.status not in STATUSES:
            raise ValueError("Invalid status")
        self.repo.update(appt)

    def remove(self, appt_id: int) -> None:
        self.repo.delete(appt_id)
