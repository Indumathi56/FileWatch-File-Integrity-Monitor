
import hashlib
import os
import json
import sys
import time
import logging
import fnmatch


logging.basicConfig(
    filename="filewatch.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)



def load_config():
    with open("config.json", "r") as file:
        return json.load(file)


config = load_config()
IGNORE_PATTERNS = config["ignore_patterns"]
SCAN_INTERVAL = config["scan_interval"]


def hash_file(path):
    sha256 = hashlib.sha256()

    try:
        with open(path, "rb") as file:
            while True:
                data = file.read(4096)

                if not data:
                    break

                sha256.update(data)

        return sha256.hexdigest()

    except (FileNotFoundError, PermissionError, OSError) as e:
        logging.error("Error reading %s: %s", path, e)
        print(f"Error reading {path}: {e}")
        return None

def is_ignored(path):
    name = os.path.basename(path)

    for pattern in IGNORE_PATTERNS:
        if fnmatch.fnmatch(name, pattern):
            return True

    return False


def scan_folder(folder):
    file_hashes = {}

    for root, dirs, files in os.walk(folder):

        dirs[:] = [d for d in dirs if not is_ignored(d)]

        for filename in files:

            # Ignore unwanted files
            if is_ignored(filename):
                continue

            path = os.path.join(root, filename)
            file_hash = hash_file(path)

            if file_hash:
                relative_path = os.path.relpath(path, folder)
                file_hashes[relative_path] = file_hash

    return file_hashes



def save_baseline(folder):
    data = scan_folder(folder)

    with open("baseline.json", "w") as file:
        json.dump(data, file, indent=4)

    print("Baseline saved successfully!")
    print(f"Total files: {len(data)}")
    logging.info("Baseline saved. Total files: %d", len(data))


def check_changes(folder):
    if not os.path.exists("baseline.json"):
        print("Baseline not found! Run baseline first.")
        return

    with open("baseline.json", "r") as file:
        old_data = json.load(file)

    new_data = scan_folder(folder)

    old_files = set(old_data.keys())
    new_files = set(new_data.keys())

    added = new_files - old_files
    deleted = old_files - new_files

    modified = {
        name for name in old_files & new_files
        if old_data[name] != new_data[name]
    }

    print("\nFILE INTEGRITY REPORT")
    print("-" * 40)

    print("\nAdded files:")
    for name in sorted(added):
        print(name)

    print("\nModified files:")
    for name in sorted(modified):
        print(name)

    print("\nDeleted files:")
    for name in sorted(deleted):
        print(name)

    if not added and not modified and not deleted:
        print("\nNo changes detected!")



def watch_folder(folder):
    print("FileWatch monitoring started...")
    print("Press Ctrl + C to stop.")

    previous_files = scan_folder(folder)

    try:
        while True:
            time.sleep(SCAN_INTERVAL)

            current_files = scan_folder(folder)

            added = set(current_files) - set(previous_files)
            deleted = set(previous_files) - set(current_files)

            modified = {
                name for name in previous_files.keys() & current_files.keys()
                if previous_files[name] != current_files[name]
            }

            for name in sorted(added | deleted | modified):

                if is_ignored(name):
                    continue

                message = f"File change detected: {name}"
                print("\nALERT:", message)
                logging.info(message)

            previous_files = current_files

    except KeyboardInterrupt:
        print("\nFileWatch stopped safely.")
        logging.info("Monitoring stopped by user.")


if __name__ == "__main__":

    folder = config["watch_folder"]

    if len(sys.argv) < 2:
        print("Usage: python main.py baseline/check/watch")

    elif sys.argv[1] == "baseline":
        save_baseline(folder)

    elif sys.argv[1] == "check":
        check_changes(folder)

    elif sys.argv[1] == "watch":
        watch_folder(folder)

    else:
        print("Invalid command!")
