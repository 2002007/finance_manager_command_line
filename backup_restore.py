
import shutil
from pathlib import Path
from db import DB_FILE

def backup_to(path: str):
    pathp = Path(path)
    pathp.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(DB_FILE, pathp)
    return str(pathp.resolve())

def restore_from(path: str):
    pathp = Path(path)
    if not pathp.exists():
        raise FileNotFoundError('Backup not found')
    shutil.copy2(pathp, DB_FILE)
    return str(DB_FILE.resolve())
