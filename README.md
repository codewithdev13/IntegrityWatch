# IntegrityWatch

A file integrity monitor in Python. It records SHA-256 hashes of a folder, then reports modified, created and deleted files.

## Run it (Python 3.9+)

    python -m venv venv
    venv\Scripts\activate          # Linux/macOS: source venv/bin/activate
    pip install -r requirements.txt
    streamlit run app.py

## Demo

1. Click **Create baseline** (the sample `watched` folder is preselected).
2. Edit `watched/config.txt`, delete `watched/users.txt`, add a new file.
3. Click **Scan now**, or turn on **Scan automatically**.
4. Download the CSV report.

Run tests: `python -m unittest discover tests`

## How it works

- `monitor.py` hashes files in chunks and compares them with the baseline.
- The baseline is signed with HMAC-SHA256, so edits to it are rejected.
- A change is logged once, not on every scan.
- CSV cells are escaped against spreadsheet formula injection.

## Limitations

- Scans periodically, so a change reverted between scans is missed.
- Cannot tell who made a change or whether it was authorised.
- Anyone who can read the signing key (`~/.integritywatch.key` or the `INTEGRITYWATCH_KEY` variable) can forge a baseline.
- The activity log is not tamper protected.
- A renamed file appears as deleted plus created.

## Interview explanation (about 45 seconds)

"IntegrityWatch is a file integrity monitor. I take SHA-256 hashes of a trusted folder as a baseline and sign it with HMAC so it can't be silently rewritten. Each scan re-hashes the files and classifies them as modified, created or deleted, logs new events with timestamps, and shows them on a Streamlit dashboard with CSV export. It detects change, not intent, so a real deployment would add OS audit logs to identify the user."
