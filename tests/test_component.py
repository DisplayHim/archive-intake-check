import pytest

from src.component import process_value as validate_manifest


def archive_object(catalogue_id="ARC-0001", roles=("master",)):
    return {
        "catalogue_id": catalogue_id,
        "files": [
            {"name": f"scan-{index}.tif", "role": role}
            for index, role in enumerate(roles)
        ],
    }


@pytest.mark.parametrize("catalogue_id", ["ARC-0000", "ARC-9999"])
def test_accepts_valid_objects(catalogue_id):
    manifest = {"objects": [archive_object(catalogue_id, ("master", "access"))]}

    assert validate_manifest(manifest) == []


@pytest.mark.parametrize("catalogue_id", ["ARC-123", "ARC-12345", "arc-0001", "ARC-１２３４", None])
def test_rejects_invalid_catalogue_ids(catalogue_id):
    manifest = {"objects": [archive_object(catalogue_id)]}

    assert validate_manifest(manifest) == [(1, "invalid_catalogue_id")]


@pytest.mark.parametrize("roles", [(), ("access",), ("master", "master")])
def test_rejects_zero_or_multiple_masters(roles):
    manifest = {"objects": [archive_object(roles=roles)]}

    assert validate_manifest(manifest) == [(1, "invalid_master_count")]


def test_reports_every_row_with_a_duplicate_id():
    manifest = {
        "objects": [
            archive_object(roles=("access",)),
            archive_object("ARC-0002"),
            archive_object(),
        ]
    }

    assert validate_manifest(manifest) == [
        (1, "duplicate_catalogue_id"),
        (1, "invalid_master_count"),
        (3, "duplicate_catalogue_id"),
    ]


@pytest.mark.parametrize(
    "files",
    [
        None,
        "scan.tif",
        [None],
        [{"role": "master"}],
        [{"name": " ", "role": "master"}],
        [{"name": "scan.tif", "role": "other"}],
    ],
)
def test_rejects_malformed_file_metadata(files):
    manifest = {"objects": [{"catalogue_id": "ARC-0001", "files": files}]}

    assert validate_manifest(manifest) == [(1, "invalid_files")]


def test_reports_a_malformed_row_and_continues():
    manifest = {"objects": [None, archive_object("ARC-0002")]}

    assert validate_manifest(manifest) == [(1, "invalid_object")]


@pytest.mark.parametrize("manifest", [None, [], {}, {"objects": None}, {"objects": []}])
def test_rejects_invalid_batch_structure(manifest):
    with pytest.raises(ValueError, match="nonempty objects list"):
        validate_manifest(manifest)
