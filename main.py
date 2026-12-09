import hashlib
import os

# Function to calculate SHA-256 hash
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


# Folder containing test files
folder = "test_folder"

print("FILE INTEGRITY MONITOR")
print("-" * 40)

# Calculate hash for every file
for filename in os.listdir(folder):
    path = os.path.join(folder, filename)

    if os.path.isfile(path):
        file_hash = hash_file(path)

        if file_hash:
            print(f"\nFile: {filename}")
            print(f"SHA-256: {file_hash}")
            print("\nTesting missing file:")

result = hash_file("missing.txt")

if result is None:
    print("Missing file handled successfully!")