import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))
from models import Appointment
from repository import InMemoryAppointmentRepository
from service import AppointmentService, SlotTakenError


def make():
    return AppointmentService(InMemoryAppointmentRepository())


def test_book_and_list():
    s = make()
    s.book(Appointment("Ana", "Dr. Reyes", "2026-12-15", "09:00"))
    assert len(s.list_appointments()) == 1


def test_double_booking_blocked():
    s = make()
    s.book(Appointment("Ana", "Dr. Reyes", "2026-12-15", "09:00"))
    try:
        s.book(Appointment("Ben", "Dr. Reyes", "2026-12-15", "09:00"))
        assert False
    except SlotTakenError:
        pass


def test_update_and_delete():
    s = make()
    a = s.book(Appointment("Ana", "Dr. Reyes", "2026-12-15", "09:00"))
    a.status = "Completed"
    s.change(a)
    assert s.get(a.id).status == "Completed"
    s.remove(a.id)
    assert s.get(a.id) is None
