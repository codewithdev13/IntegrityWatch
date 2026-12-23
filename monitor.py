"""Core logic: hashing, signed baseline, change detection, activity log."""
import hashlib
import hmac
import json
import os
import secrets
from datetime import datetime
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
BASELINE = DATA / "baseline.json"
STATE = DATA / "last_scan.json"
LOG = DATA / "activity.log"
KEY_FILE = Path.home() / ".integritywatch.key"


def _key():
    """Signing key: environment variable first, else a file in the home folder."""
    if os.environ.get("INTEGRITYWATCH_KEY"):
        return os.environ["INTEGRITYWATCH_KEY"].encode()
    if not KEY_FILE.exists():
        KEY_FILE.write_text(secrets.token_hex(32))
        KEY_FILE.chmod(0o600)
    return KEY_FILE.read_text().strip().encode()


def _sign(body):
    message = json.dumps(body, sort_keys=True).encode()
    return hmac.new(_key(), message, hashlib.sha256).hexdigest()


def hash_file(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        while chunk := handle.read(65536):
            digest.update(chunk)
    return digest.hexdigest()


def check_folder(folder):
    root = Path(folder).expanduser().resolve()
    if not root.is_dir():
        raise ValueError(f"Folder not found: {root}")
    if root == DATA or root in DATA.parents or DATA in root.parents:
        raise ValueError("Choose a folder that does not contain IntegrityWatch's data folder.")
    return root


def snapshot(root):
    files = {}
    for path in root.rglob("*"):
        if path.is_file() and not path.is_symlink():
            name = path.relative_to(root).as_posix()
            try:
                files[name] = hash_file(path)
            except OSError:
                files[name] = "UNREADABLE"
    return files


def log(event, detail):
    DATA.mkdir(exist_ok=True)
    entry = {"time": datetime.now().isoformat(timespec="seconds"), "event": event, "detail": detail}
    with open(LOG, "a", encoding="utf-8") as handle:
        handle.write(json.dumps(entry) + "\n")


def read_log():
    if not LOG.exists():
        return []
    return [json.loads(line) for line in LOG.read_text(encoding="utf-8").splitlines() if line]


def create_baseline(folder):
    root = check_folder(folder)
    body = {"folder": str(root), "files": snapshot(root)}
    DATA.mkdir(exist_ok=True)
    BASELINE.write_text(json.dumps({"body": body, "signature": _sign(body)}, indent=2))
    STATE.unlink(missing_ok=True)
    log("BASELINE", f"{len(body['files'])} files in {root}")
    return len(body["files"])


def load_baseline():
    if not BASELINE.exists():
        raise ValueError("No baseline yet. Create one first.")
    try:
        saved = json.loads(BASELINE.read_text())
        valid = hmac.compare_digest(saved["signature"], _sign(saved["body"]))
    except (json.JSONDecodeError, KeyError, TypeError):
        valid = False
    if not valid:
        raise ValueError("Baseline signature is invalid: the file was altered or the key changed.")
    return saved["body"]


def scan():
    """Compare the folder with the baseline. Log only newly seen changes."""
    body = load_baseline()
    old, new = body["files"], snapshot(check_folder(body["folder"]))
    changes = [("CREATED", n) for n in new.keys() - old.keys()]
    changes += [("DELETED", n) for n in old.keys() - new.keys()]
    changes += [("MODIFIED", n) for n in old.keys() & new.keys() if old[n] != new[n]]
    changes.sort(key=lambda c: c[1])

    seen = json.loads(STATE.read_text()) if STATE.exists() else {}
    current = {name: f"{kind}:{new.get(name, '')}" for kind, name in changes}
    for kind, name in changes:
        if seen.get(name) != current[name]:
            log(kind, name)
    for name in seen.keys() - current.keys():
        log("RESTORED", name)
    STATE.write_text(json.dumps(current))
    return {"folder": body["folder"], "total": len(new), "changes": changes}


def to_csv(rows):
    import csv
    import io

    def safe(value):  # stop spreadsheet formula injection from crafted file names
        text = str(value)
        return "'" + text if text.startswith(("=", "+", "-", "@")) else text

    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["time", "event", "detail"])
    for row in rows:
        writer.writerow([safe(row[k]) for k in ("time", "event", "detail")])
    return out.getvalue()
