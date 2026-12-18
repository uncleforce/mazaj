"""Sound and desktop notification when the tea is ready.

Every function here is "best effort": if something is missing or fails,
it quietly gives up and returns False. The tea is ready either way, so an
alert problem should never crash mazaj.
"""

import contextlib
import io
import shutil
import subprocess
import sys
from pathlib import Path

MAC_SOUND = Path("/System/Library/Sounds/Glass.aiff")


def play_sound() -> bool:
    """Play a short sound. Return True if a real sound was played."""
    if sys.platform == "darwin" and shutil.which("afplay") and MAC_SOUND.exists():
        try:
            subprocess.run(["afplay", str(MAC_SOUND)], check=True, timeout=5)
            return True
        except (OSError, subprocess.SubprocessError):
            pass  # fall through to the terminal bell

    # The terminal bell: works almost everywhere, but some terminals mute it.
    print("\a", end="", flush=True)
    return False


def notify(title: str, message: str) -> bool:
    """Show a desktop notification. Return True if one was shown."""
    if _notify_with_plyer(title, message):
        return True
    if sys.platform == "darwin":
        return _notify_with_osascript(title, message)
    return False


def _notify_with_plyer(title: str, message: str) -> bool:
    try:
        from plyer import notification

        # When plyer has no backend (on macOS it needs pyobjus), it prints a
        # full traceback to stderr before raising. Hide that noise.
        with contextlib.redirect_stderr(io.StringIO()):
            notification.notify(title=title, message=message, app_name="mazaj")
        return True
    except Exception:
        # plyer can raise many different errors depending on the platform,
        # so catching everything is the honest choice here.
        return False


def _notify_with_osascript(title: str, message: str) -> bool:
    if not shutil.which("osascript"):
        return False
    # Pass title and message as arguments (argv) instead of pasting them into
    # the script text, so quotes in them can never break the AppleScript.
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
    """Notify and play a sound. Never raises."""
    notify(title, message)
    play_sound()
