
import hashlib
import os
import json
import sys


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
        print(f"Error reading {path}: {e}")
        return None


def scan_folder(folder):
    file_hashes = {}

    for root, dirs, files in os.walk(folder):
        for filename in files:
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


if __name__ == "__main__":
    folder = "test_folder"

    if len(sys.argv) < 2:
        print("Usage: python main.py baseline/check")
    elif sys.argv[1] == "baseline":
        save_baseline(folder)
    elif sys.argv[1] == "check":
        check_changes(folder)
    else:
        print("Invalid command!")
