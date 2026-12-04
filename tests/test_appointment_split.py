from appointment_split import Appointment, notification_for


def test_same_user_keeps_the_notification_variant(monkeypatch):
    calls = []

    class Flags:
        def get_value(self, key, user_id):
            calls.append((key, user_id))
            return {"value": True}

    import appointment_split

    monkeypatch.setattr(appointment_split, "auth_user_get", lambda user_id: calls.append(("user", user_id)))
    monkeypatch.setattr(appointment_split.infrai, "flags", Flags())
    appointment = Appointment("apt-1", "patient-1", "sms", "Friday at 10:00")

    first = notification_for(appointment, "user-7")
    second = notification_for(appointment, "user-7")

    assert first["variant"] == second["variant"] == "treatment"
    assert first["patient_id"] == "patient-1"
    assert calls == [("user", "user-7"), ("appointment-reminder-copy-v1", "user-7"),
                     ("user", "user-7"), ("appointment-reminder-copy-v1", "user-7")]
