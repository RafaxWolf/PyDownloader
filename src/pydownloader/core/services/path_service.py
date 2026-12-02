import os
import re

INVALID_FILENAME_CHARS = re.compile(r'[<>:"/\\|?*\x00-\x1f\x7f]')
RESERVED_WINDOWS_NAMES = {
    "CON", "PRN", "AUX", "NUL",
    *(f"COM{i}" for i in range(1, 10)),
    *(f"LPT{i}" for i in range(1, 10)),
}

def sanitize_filename(name: str) -> str:
    name = INVALID_FILENAME_CHARS.sub("", name or "")
    name = name.strip().rstrip(". ")

    stem = name.partition(".")[0]
    if stem.upper() in RESERVED_WINDOWS_NAMES:
        name = "_" + name

    return name or "_"

def existing_path(path):
    if not os.path.exists(path):
        os.makedirs(path)

def verify_path(pre_save):
    # If no path is provided or invalid, use default "Audio" folder in current directory
    if not pre_save or not os.path.isdir(pre_save) or pre_save == "" or pre_save == "." or pre_save == "./" or pre_save == " ":
        default_path = os.getcwd() + "/Audio"

        existing_path(default_path)
        save_path = default_path

        # If valid path is provided, use it
    else:
        existing_path(pre_save)
        save_path = pre_save

    return save_path