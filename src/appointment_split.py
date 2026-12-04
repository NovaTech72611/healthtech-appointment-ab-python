from dataclasses import dataclass

from infrai import auth_user_get, infrai


FLAG_KEY = "appointment-reminder-copy-v1"


@dataclass(frozen=True)
class Appointment:
    appointment_id: str
    patient_id: str
    channel: str
    reminder_text: str


def prepare_experiment() -> None:
    infrai.flags.set(
        key=FLAG_KEY,
        description="Appointment reminder copy experiment",
        type="bool",
        default_value=False,
        enabled=True,
    )


def notification_for(appointment: Appointment, user_id: str) -> dict:
    auth_user_get(user_id)
    assignment = infrai.flags.get_value(key=FLAG_KEY, user_id=user_id)
    treatment = bool(assignment.get("value", assignment.get("enabled", False)))
    text = appointment.reminder_text
    if treatment:
        text = f"Your appointment is scheduled for {text}. Reply to confirm or call the clinic."
    else:
        text = f"Appointment reminder: {text}. Please contact the clinic with questions."
    return {
        "appointment_id": appointment.appointment_id,
        "patient_id": appointment.patient_id,
        "channel": appointment.channel,
        "variant": "treatment" if treatment else "control",
        "text": text,
    }


if __name__ == "__main__":
    import sys

    if len(sys.argv) != 2:
        raise SystemExit("Usage: python src/appointment_split.py USER_ID")
    prepare_experiment()
    sample = Appointment("apt-100", "patient-100", "sms", "tomorrow at 09:30")
    print(notification_for(sample, sys.argv[1]))
