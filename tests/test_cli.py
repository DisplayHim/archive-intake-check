import json
from pathlib import Path
import subprocess
import sys

import pytest


ROOT = Path(__file__).resolve().parents[1]


def run_cli(manifest):
    return subprocess.run(
        [sys.executable, "-m", "src", str(manifest)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        timeout=10,
    )


def test_accepts_reference_batch():
    result = run_cli(ROOT / "examples" / "valid-batch.json")

    assert result.returncode == 0
    assert json.loads(result.stdout) == {"accepted": True, "rejections": []}
    assert "batch_validated outcome=accepted rejections=0" in result.stderr


def test_rejects_duplicate_id_and_reports_each_row(tmp_path):
    manifest = tmp_path / "duplicates.json"
    record = {
        "catalogue_id": "ARC-0008",
        "files": [{"name": "synthetic-master.tif", "role": "master"}],
    }
    manifest.write_text(json.dumps({"objects": [record, record]}), encoding="utf-8")

    result = run_cli(manifest)

    assert result.returncode == 1
    assert json.loads(result.stdout) == {
        "accepted": False,
        "rejections": [
            {"row": 1, "reason": "duplicate_catalogue_id"},
            {"row": 2, "reason": "duplicate_catalogue_id"},
        ],
    }
    assert "batch_validated outcome=rejected rejections=2" in result.stderr
    assert "ARC-0008" not in result.stderr
    assert "synthetic-master.tif" not in result.stderr


@pytest.mark.parametrize("payload", [b"{", b"\xff", b'{"objects":[]}'])
def test_reports_invalid_manifest_without_echoing_input(tmp_path, payload):
    manifest = tmp_path / "synthetic-input.json"
    manifest.write_bytes(payload)

    result = run_cli(manifest)

    assert result.returncode == 2
    assert json.loads(result.stdout) == {"error": "invalid_manifest"}
    assert "batch_read_failed reason=invalid_manifest" in result.stderr
    assert manifest.name not in result.stderr
    assert "Traceback" not in result.stderr


def test_reports_missing_file_without_echoing_path(tmp_path):
    manifest = tmp_path / "missing.json"

    result = run_cli(manifest)

    assert result.returncode == 2
    assert json.loads(result.stdout) == {"error": "unreadable_manifest"}
    assert "batch_read_failed reason=unreadable_manifest" in result.stderr
    assert manifest.name not in result.stderr
