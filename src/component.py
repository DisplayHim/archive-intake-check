from collections import Counter
import re


def _catalogue_id(row: object) -> str | None:
    value = row.get("catalogue_id") if isinstance(row, dict) else None
    if isinstance(value, str) and re.fullmatch(r"ARC-[0-9]{4}", value):
        return value
    return None


def _valid_file(entry: object) -> bool:
    if not isinstance(entry, dict):
        return False

    name = entry.get("name")
    return (
        isinstance(name, str)
        and bool(name.strip())
        and entry.get("role") in ("master", "access")
    )


def validate_manifest(manifest: object) -> list[tuple[int, str]]:
    """Return rejection reasons for each row of a parsed JSON manifest."""
    rows = manifest.get("objects") if isinstance(manifest, dict) else None
    if not isinstance(rows, list) or not rows:
        raise ValueError("Manifest must contain a nonempty objects list")

    catalogue_ids = [_catalogue_id(row) for row in rows]
    counts = Counter(catalogue_ids)
    rejections = []

    for row_number, (row, catalogue_id) in enumerate(zip(rows, catalogue_ids), start=1):
        if not isinstance(row, dict):
            rejections.append((row_number, "invalid_object"))
            continue

        if catalogue_id is None:
            rejections.append((row_number, "invalid_catalogue_id"))
        elif counts[catalogue_id] > 1:
            rejections.append((row_number, "duplicate_catalogue_id"))

        files = row.get("files")
        if not isinstance(files, list) or not all(_valid_file(entry) for entry in files):
            rejections.append((row_number, "invalid_files"))
        elif sum(entry["role"] == "master" for entry in files) != 1:
            rejections.append((row_number, "invalid_master_count"))

    return rejections
