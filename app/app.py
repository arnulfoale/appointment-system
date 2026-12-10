from flask import Flask, render_template, request, redirect, url_for, flash

from config import Config
from models import Appointment, STATUSES
from repository import create_repository
from service import AppointmentService, SlotTakenError

app = Flask(__name__)
app.secret_key = "dev-only-not-a-real-secret"  # flash messages only, no sensitive data

service = AppointmentService(create_repository(Config))


def _from_form(appt_id=None) -> Appointment:
    f = request.form
    return Appointment(
        id=appt_id,
        patient_name=f["patient_name"].strip(),
        doctor=f["doctor"].strip(),
        date=f["date"],
        time=f["time"],
        status=f.get("status", "Scheduled"),
        notes=f.get("notes", "").strip(),
    )


@app.route("/")
def index():
    return render_template("index.html", appointments=service.list_appointments())


@app.route("/new", methods=["GET", "POST"])
def new():
    if request.method == "POST":
        try:
            service.book(_from_form())
            flash("Appointment booked.", "ok")
            return redirect(url_for("index"))
        except SlotTakenError as e:
            flash(str(e), "error")
    return render_template("form.html", appt=None, statuses=STATUSES)


@app.route("/edit/<int:appt_id>", methods=["GET", "POST"])
def edit(appt_id):
    appt = service.get(appt_id)
    if not appt:
        return redirect(url_for("index"))
    if request.method == "POST":
        try:
            service.change(_from_form(appt_id))
            flash("Appointment updated.", "ok")
            return redirect(url_for("index"))
        except (SlotTakenError, ValueError) as e:
            flash(str(e), "error")
    return render_template("form.html", appt=appt, statuses=STATUSES)


@app.route("/delete/<int:appt_id>", methods=["POST"])
def delete(appt_id):
    service.remove(appt_id)
    flash("Appointment deleted.", "ok")
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"status": "ok", "backend": Config.REPO_BACKEND}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)
