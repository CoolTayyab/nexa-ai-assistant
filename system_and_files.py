import os
import sys
import subprocess
import shutil
import logging
from pathlib import Path
from livekit.agents import function_tool

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# -------------------------
# Power controls
# -------------------------

@function_tool
async def shutdown_system(confirm: bool = False) -> str:
    """
    Shut down the Windows PC.

    Args:
        confirm: Must be True to actually shut down. If False, the assistant
                 should first ask the user to confirm before calling this again
                 with confirm=True.
    """
    if not confirm:
        return "Shutdown ke liye pehle user se confirmation lo, phir confirm=True ke saath dobara call karo."
    try:
        subprocess.run(["shutdown", "/s", "/t", "5"], check=True)
        return "System 5 second me shutdown ho raha hai."
    except Exception as e:
        logger.error(f"Shutdown error: {e}")
        return f"Shutdown fail hua: {e}"


@function_tool
async def sleep_system() -> str:
    """
    Put the Windows PC to sleep.
    """
    try:
        subprocess.run(
            ["rundll32.exe", "powrprof.dll,SetSuspendState", "0", "1", "0"],
            check=True,
        )
        return "System sleep mode me ja raha hai."
    except Exception as e:
        logger.error(f"Sleep error: {e}")
        return f"Sleep fail hua: {e}"


@function_tool
async def lock_screen() -> str:
    """
    Lock the Windows screen immediately.
    """
    try:
        subprocess.run(["rundll32.exe", "user32.dll,LockWorkStation"], check=True)
        return "Screen lock ho gayi."
    except Exception as e:
        logger.error(f"Lock error: {e}")
        return f"Lock fail hua: {e}"


@function_tool
async def cancel_shutdown() -> str:
    """
    Cancel a pending shutdown/restart that was scheduled earlier.
    """
    try:
        subprocess.run(["shutdown", "/a"], check=True)
        return "Pending shutdown cancel ho gaya."
    except Exception as e:
        return f"Koi pending shutdown nahi mila ya cancel nahi ho saka: {e}"


# -------------------------
# Exit / close NEXA itself
# -------------------------

@function_tool
async def exit_assistant() -> str:
    """
    Close/exit the NEXA assistant itself. Call this ONLY when the user clearly
    says something like "exit", "close", "band ho jao", "band kar do",
    "shut down NEXA", "quit" - referring to the assistant program, not the PC.
    """
    logger.info("🛑 Exit command received. Shutting down NEXA...")

    def _delayed_exit():
        import time
        time.sleep(1.5)
        os._exit(0)

    import threading
    threading.Thread(target=_delayed_exit, daemon=True).start()

    return "Theek hai Sir, NEXA band ho raha hai. Alvida!"


# -------------------------
# Save-location prompt
# -------------------------

SAVE_LOCATIONS = {
    "desktop": Path.home() / "Desktop",
    "documents": Path.home() / "Documents",
    "downloads": Path.home() / "Downloads",
    "project": Path(__file__).resolve().parent,
}


@function_tool
async def create_file_with_location(
    file_name: str,
    content: str = "",
    location: str = None,
    custom_path: str = None,
) -> str:
    """
    Create a new file. If 'location' and 'custom_path' are both empty, DO NOT
    guess - instead ask the user where to save it first: "project folder",
    "Desktop", "Documents", "Downloads", or a custom path. Only call this tool
    once the user has told you where to save.

    Args:
        file_name: Name of the file to create, e.g. "notes.txt".
        content: Text content to write into the file (can be empty).
        location: One of "desktop", "documents", "downloads", "project".
        custom_path: A full custom folder path, used if location is not one
                     of the presets above.
    """
    if custom_path:
        target_dir = Path(custom_path)
    elif location and location.lower() in SAVE_LOCATIONS:
        target_dir = SAVE_LOCATIONS[location.lower()]
    else:
        return "Location clear nahi hai - user se poocho: project folder, Desktop, Documents, Downloads, ya koi custom path?"

    try:
        target_dir.mkdir(parents=True, exist_ok=True)
        file_path = target_dir / file_name
        file_path.write_text(content, encoding="utf-8")
        return f"File ban gayi: {file_path}"
    except Exception as e:
        logger.error(f"File create error: {e}")
        return f"File create nahi ho saki: {e}"


@function_tool
async def create_folder_with_location(
    folder_name: str,
    location: str = None,
    custom_path: str = None,
) -> str:
    """
    Create a new folder. If 'location' and 'custom_path' are both empty, DO NOT
    guess - ask the user where to create it first (same options as
    create_file_with_location).

    Args:
        folder_name: Name of the folder to create.
        location: One of "desktop", "documents", "downloads", "project".
        custom_path: A full custom parent folder path.
    """
    if custom_path:
        parent_dir = Path(custom_path)
    elif location and location.lower() in SAVE_LOCATIONS:
        parent_dir = SAVE_LOCATIONS[location.lower()]
    else:
        return "Location clear nahi hai - user se poocho: project folder, Desktop, Documents, Downloads, ya koi custom path?"

    try:
        new_folder = parent_dir / folder_name
        new_folder.mkdir(parents=True, exist_ok=True)
        return f"Folder ban gaya: {new_folder}"
    except Exception as e:
        logger.error(f"Folder create error: {e}")
        return f"Folder create nahi ho saka: {e}"


# -------------------------
# Open file/folder in VS Code (or default app)
# -------------------------

@function_tool
async def open_in_vscode(path: str) -> str:
    """
    Open a file or folder in VS Code.

    Args:
        path: Full path to the file or folder to open in VS Code.
    """
    try:
        code_cmd = shutil.which("code")
        if code_cmd:
            subprocess.Popen([code_cmd, path], shell=False)
        else:
            fallback = Path(os.environ.get("LOCALAPPDATA", "")) / "Programs" / "Microsoft VS Code" / "Code.exe"
            if fallback.exists():
                subprocess.Popen([str(fallback), path])
            else:
                return "VS Code 'code' command PATH me nahi mila. VS Code install karte waqt 'Add to PATH' checkbox check karna hoga."
        return f"VS Code me khol raha hoon: {path}"
    except Exception as e:
        logger.error(f"VS Code open error: {e}")
        return f"VS Code me open nahi ho saka: {e}"


@function_tool
async def open_path_default(path: str) -> str:
    """
    Open any file or folder with the default Windows application
    (e.g. a folder opens in File Explorer, a .txt opens in Notepad, etc).

    Args:
        path: Full path to the file or folder to open.
    """
    try:
        os.startfile(path)
        return f"Khol raha hoon: {path}"
    except Exception as e:
        logger.error(f"Open path error: {e}")
        return f"Open nahi ho saka: {e}"