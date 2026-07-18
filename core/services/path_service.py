import os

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