# IntegrityWatch

A file integrity monitor in Python. It records SHA-256 hashes of a folder, then reports which files were modified, created or deleted.

![IntegrityWatch dashboard](screenshot.png)

## Features

- Monitors a folder, including its subfolders
- Detects modified, created and deleted files
- Signs the baseline with HMAC-SHA256, so edits to it are rejected
- Keeps a timestamped activity log that records each new change once
- Scans on demand or automatically every 2 to 60 seconds
- Exports the log as CSV, with protection against spreadsheet formula injection

## Tech stack

Python, Streamlit, `hashlib`, `hmac`, JSON

## Getting started

Requires Python 3.9 or newer and Git.

```bash
git clone https://github.com/codewithdev13/IntegrityWatch.git
cd IntegrityWatch
python -m venv venv
venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Try it

1. Click **Create baseline**. The sample `watched` folder is preselected.
2. Edit `watched/config.txt`, delete `watched/users.txt` and add a new file.
3. Click **Scan now**, or turn on **Scan automatically**.
4. Click **Download CSV report**.

## How it works

1. **Baseline:** each file is read in chunks and hashed with SHA-256. The hashes are saved and signed.
2. **Scan:** the signature is verified, the folder is hashed again and the two sets are compared.
3. **Report:** changes appear on the dashboard and are written to the activity log.

The signing key is read from the `INTEGRITYWATCH_KEY` environment variable. If it is not set, a key is generated in `~/.integritywatch.key`.

## Project structure

```
app.py               Streamlit dashboard
monitor.py           Hashing, baseline, change detection and logging
tests/               Unit tests
watched/             Sample files to monitor
requirements.txt     Dependencies
```

## Tests

```bash
python -m unittest discover tests
```

## Limitations

- A change that is reverted between two scans is missed.
- It cannot tell who made a change or whether it was authorised.
- Anyone who can read the signing key can forge a baseline.
- The activity log is not tamper protected.
- A renamed file appears as one deleted and one created file.
- Symbolic links are skipped.

## Author

Dev Panchal ([@codewithdev13](https://github.com/codewithdev13))
