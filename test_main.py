
import hashlib
import json
from main import hash_file, scan_folder, save_baseline, check_changes


def test_hash_file(tmp_path):
    file = tmp_path / "sample.txt"
    file.write_text("Hello World")

    expected = hashlib.sha256(b"Hello World").hexdigest()
    assert hash_file(str(file)) == expected


def test_scan_folder(tmp_path):
    folder = tmp_path / "test_folder"
    folder.mkdir()

    (folder / "file1.txt").write_text("Python")

    subfolder = folder / "subfolder"
    subfolder.mkdir()
    (subfolder / "file2.txt").write_text("Cyber Security")

    result = scan_folder(str(folder))

    assert "file1.txt" in result
    assert "subfolder\\file2.txt" in result


def test_save_baseline(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    folder = tmp_path / "test_folder"
    folder.mkdir()
    (folder / "file1.txt").write_text("Hello")

    save_baseline(str(folder))

    assert (tmp_path / "baseline.json").exists()


def test_check_changes(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    folder = tmp_path / "test_folder"
    folder.mkdir()

    (folder / "file1.txt").write_text("Original")
    save_baseline(str(folder))

    (folder / "file1.txt").write_text("Modified")
    (folder / "file2.txt").write_text("New file")

    check_changes(str(folder))

    output = capsys.readouterr().out

    assert "file2.txt" in output
    assert "file1.txt" in output


def test_no_changes(tmp_path, monkeypatch, capsys):
    monkeypatch.chdir(tmp_path)

    folder = tmp_path / "test_folder"
    folder.mkdir()
    (folder / "file1.txt").write_text("Hello")

    save_baseline(str(folder))
    check_changes(str(folder))

    output = capsys.readouterr().out

    assert "No changes detected!" in output
