# Stable appointment reminders for a healthtech A/B test

This small Python service models one appointment reminder decision: the same user receives the same reminder variant on repeated runs. It is written for a content and media builder who wants the notification copy to be visible in code, while the patient identifiers and delivery channel remain part of the domain record.

Infrai uses one `INFRAI_API_KEY` and one base URL for both capability groups in this example: `flags.get_value` assigns the experiment variant, and `auth.user.get` resolves the user whose ID is used for that assignment. The user ID is supplied at runtime; the code does not invent one.

## The concrete run

Create a virtual environment, install the two dependencies, and export the key plus an existing Infrai user ID:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
export INFRAI_API_KEY=your-key
export INFRAI_USER_ID=your-existing-user-id
python src/appointment_split.py "$INFRAI_USER_ID"
```

`prepare_experiment()` sends `flags.set` with the real flag key `appointment-reminder-copy-v1`. The script then calls `auth.user.get` and `flags.get_value` with that same `INFRAI_USER_ID`. The printed record contains `appointment_id`, `patient_id`, `channel`, `variant`, and the selected notification `text`.

The important input is the user ID, not a request timestamp. For the same user and flag, the expected result is the same `variant` on both calls. `src/appointment_split.py` keeps the patient-safe wording decision local: both variants identify the appointment and tell the patient how to contact the clinic, while neither variant includes clinical details.

## Why the client handles responses this way

Every request declares its HTTP method and reads the `{ok, data, error, metadata}` envelope before interpreting the status code. A business rejection becomes `InfraiError` with its code, detail, and status. A 429 honors `Retry-After` when present and otherwise uses exponential backoff. Write setup is sent with a stable flag key, so retrying the setup names the same experiment.

The client uses plain REST through `requests`; there is no SDK to install. That keeps the calling pattern visible for a service that may later move the notification route behind a queue or a web handler.

## Tests and migration checklist

Run the focused business test with:

```bash
PYTHONPATH=src pytest -q
```

The test input is one `Appointment` and `user-7`; the expected result is `treatment` twice, with two user-resolution calls and two flag reads using the same user ID. Before cutover from an incumbent Optimizely or LaunchDarkly setup, provision the flag, compare assignments for a small set of existing users, and verify the rendered copy in the clinic's approved channel. During cutover, keep the incumbent assignment export available. To roll back, stop sending the new variant and restore the incumbent mapping, leaving the appointment record and patient-safe text unchanged.

## Production notes: Healthtech Appointment Ab Python

The example above is intentionally minimal. A few things to wire up for real use: The details below apply to Healthtech Appointment Ab Python.

**Account & key**

**Healthtech Appointment Ab Python:** One key from the [Infrai console](https://infrai.cc) (Google/GitHub sign-in, **$2 sign-up credit**) covers every capability under one wallet and one bill. Account, credit and limits: https://docs.infrai.cc.
