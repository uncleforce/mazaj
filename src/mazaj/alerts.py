import contextlib
import io
import shutil
import subprocess
import sys
from pathlib import Path

MAC_SOUND = Path("/System/Library/Sounds/Glass.aiff")


def play_sound() -> bool:
    if sys.platform == "darwin" and shutil.which("afplay") and MAC_SOUND.exists():
        try:
            subprocess.run(["afplay", str(MAC_SOUND)], check=True, timeout=5)
            return True
        except (OSError, subprocess.SubprocessError):
            pass

    print("\a", end="", flush=True)
    return False


def notify(title: str, message: str) -> bool:
    if _notify_with_plyer(title, message):
        return True
    if sys.platform == "darwin":
        return _notify_with_osascript(title, message)
    return False


def _notify_with_plyer(title: str, message: str) -> bool:
    try:
        from plyer import notification

        with contextlib.redirect_stderr(io.StringIO()):
            notification.notify(title=title, message=message, app_name="mazaj")
        return True
    except Exception:
        return False


def _notify_with_osascript(title: str, message: str) -> bool:
    if not shutil.which("osascript"):
        return False
    script = [
        "-e", "on run argv",
        "-e", "display notification (item 2 of argv) with title (item 1 of argv)",
        "-e", "end run",
    ]
    try:
        subprocess.run(["osascript", *script, title, message], check=True, timeout=5)
        return True
    except (OSError, subprocess.SubprocessError):
        return False


def alert(title: str, message: str) -> None:
    notify(title, message)
    play_sound()
