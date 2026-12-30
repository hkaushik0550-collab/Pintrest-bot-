
import json

import pytest

from modules.duplicate_checker import (
    calculate_file_hash,
    is_duplicate,
    save_duplicate_record,
)


def test_identifies_identical_images(tmp_path):
    archive = tmp_path / "archive"
    archive.mkdir()

    image1 = archive / "image1.png"
    image2 = tmp_path / "image2.png"

    image1.write_bytes(b"same image content")
    image2.write_bytes(b"same image content")

    assert is_duplicate(image2, archive) is True


def test_allows_different_images(tmp_path):
    archive = tmp_path / "archive"
    archive.mkdir()

    existing = archive / "existing.png"
    new_image = tmp_path / "new.png"

    existing.write_bytes(b"first image")
    new_image.write_bytes(b"different image")

    assert is_duplicate(new_image, archive) is False


def test_calculates_consistent_hash(tmp_path):
    image = tmp_path / "test.png"
    image.write_bytes(b"test image")

    first_hash = calculate_file_hash(image)
    second_hash = calculate_file_hash(image)

    assert first_hash == second_hash
    assert len(first_hash) == 64


def test_saves_duplicate_record(tmp_path):
    image = tmp_path / "image.png"
    image.write_bytes(b"test image")

    records_file = tmp_path / "records" / "hashes.json"

    save_duplicate_record(image, records_file)

    records = json.loads(
        records_file.read_text(encoding="utf-8")
    )

    assert calculate_file_hash(image) in records


def test_does_not_save_same_hash_twice(tmp_path):
    image = tmp_path / "image.png"
    image.write_bytes(b"test image")

    records_file = tmp_path / "hashes.json"

    save_duplicate_record(image, records_file)
    save_duplicate_record(image, records_file)

    records = json.loads(
        records_file.read_text(encoding="utf-8")
    )

    assert len(records) == 1


def test_missing_image_raises_error(tmp_path):
    image = tmp_path / "missing.png"

    with pytest.raises(FileNotFoundError):
        calculate_file_hash(image)
      
