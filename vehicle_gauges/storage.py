"""Private local storage, independent of the CarPlay desktop installer."""
import json
import os
from pathlib import Path
import sys
import uuid


def data_directory():
    if sys.platform == 'win32':
        root = Path(os.environ.get('LOCALAPPDATA', str(Path.home()/'AppData/Local')))
    elif sys.platform == 'darwin':
        root = Path.home()/'Library/Application Support'
    else:
        root = Path.home()/'.local/share'
    path = root/'NBTGauges'
    path.mkdir(parents=True, exist_ok=True)
    if os.name != 'nt': path.chmod(0o700)
    return path


def private_json(file, value):
    file = Path(file)
    file.parent.mkdir(parents=True, exist_ok=True)
    if os.name != 'nt': file.parent.chmod(0o700)
    temporary = file.with_name(file.name+'.tmp-'+uuid.uuid4().hex)
    try:
        with os.fdopen(os.open(temporary, os.O_CREAT|os.O_EXCL|os.O_WRONLY, 0o600),
                       'w', encoding='utf-8') as output:
            json.dump(value, output, ensure_ascii=False, indent=2)
            output.flush(); os.fsync(output.fileno())
        temporary.replace(file)
    finally:
        temporary.unlink(missing_ok=True)
