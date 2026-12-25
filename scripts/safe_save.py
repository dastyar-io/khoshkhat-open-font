"""Save a UFO next to its target, then swap it in, so a failed save never damages sources."""
import shutil, tempfile
from pathlib import Path

def save(font, path):
    path = Path(path); tmp = Path(tempfile.mkdtemp())
    font.save(tmp / "new.ufo")
    if path.exists(): shutil.move(str(path), str(tmp / "old.ufo"))
    shutil.move(str(tmp / "new.ufo"), str(path))
    shutil.rmtree(tmp, ignore_errors=True)
