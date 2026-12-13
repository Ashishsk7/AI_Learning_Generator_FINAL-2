"""Local and Google Drive (synchronised folder) storage.

The app only copies files into a folder. If that folder belongs to the Google
Drive desktop app, Drive syncs it later. The app cannot confirm that the upload
finished, so it reports "copied to sync folder", never "synced".
"""
import json
import os
import re
import shutil
from datetime import datetime
from pathlib import Path

from modules.pdf_generator import build_pdf

ROOT = Path(__file__).resolve().parent.parent
LOCAL_DIR = ROOT / "generated_materials"
CONFIG_FILE = ROOT / "storage_config.json"


def get_drive_folder() -> str:
    if CONFIG_FILE.exists():
        try:
            val = json.loads(CONFIG_FILE.read_text()).get("drive_folder", "")
            if val:
                return val
        except (json.JSONDecodeError, OSError):
            pass
    return os.getenv("DRIVE_SYNC_FOLDER", "")


def set_drive_folder(path: str):
    """Validate and store the Drive-synchronised folder. Returns (ok, message)."""
    if not path.strip():
        CONFIG_FILE.write_text(json.dumps({"drive_folder": ""}))
        return True, "Drive folder cleared. Only local storage will be used."
    folder = Path(path).expanduser()
    if not folder.is_dir():
        return False, f"Folder not found: {folder}. Install Google Drive for desktop, sign in, then create or choose a folder inside 'My Drive'."
    if not os.access(folder, os.W_OK):
        return False, f"Folder is not writable: {folder}"
    CONFIG_FILE.write_text(json.dumps({"drive_folder": str(folder)}))
    return True, f"Drive folder set to {folder}"


def make_filename(subject, topic, level, when=None) -> str:
    when = when or datetime.now()
    slug = lambda s: re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")[:40] or "x"
    return f"{slug(subject)}_{slug(topic)}_{slug(level)}_{when.strftime('%Y%m%d-%H%M%S')}"


def save_material(data: dict, meta: dict, local_dir: Path = LOCAL_DIR) -> dict:
    """Write PDF + JSON sidecar locally, then copy the PDF to the Drive folder if configured."""
    local_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    base = make_filename(meta["subject"], meta["topic"], meta["level"], now)
    meta = {**meta, "generated_at": now.strftime("%d %b %Y %H:%M"), "base_name": base}
    pdf_path, json_path = local_dir / f"{base}.pdf", local_dir / f"{base}.json"
    build_pdf(data, meta, str(pdf_path))
    json_path.write_text(json.dumps({"meta": meta, "data": data}, indent=2), encoding="utf-8")
    result = {"local_path": str(pdf_path), "drive_status": "NOT CONFIGURED", "drive_path": "", "message": ""}

    drive = get_drive_folder()
    if drive:
        folder = Path(drive).expanduser()
        try:
            if not folder.is_dir():
                result["drive_status"] = "FOLDER NOT FOUND"
                result["message"] = f"Saved locally only. Drive folder missing: {folder}"
            else:
                shutil.copy2(pdf_path, folder / pdf_path.name)
                result["drive_status"] = "COPIED TO SYNC FOLDER"
                result["drive_path"] = str(folder / pdf_path.name)
                result["message"] = "Copied into the Drive folder. Upload is done by the Google Drive app; check Drive to confirm."
        except OSError as exc:
            result["drive_status"] = "COPY FAILED"
            result["message"] = f"Saved locally only. Drive copy failed: {exc}"
    else:
        result["message"] = "Saved locally. No Drive folder configured."
    return result


def list_materials(local_dir: Path = LOCAL_DIR) -> list:
    items = []
    for jf in sorted(local_dir.glob("*.json"), reverse=True):
        try:
            meta = json.loads(jf.read_text(encoding="utf-8"))["meta"]
        except (json.JSONDecodeError, KeyError, OSError):
            continue
        pdf = jf.with_suffix(".pdf")
        if pdf.exists():
            items.append({**meta, "pdf_path": str(pdf), "file_name": pdf.name})
    return items
