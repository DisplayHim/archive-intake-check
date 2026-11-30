# Archive Intake Check

Archive Intake Check helps a small museum review a digitisation batch before it enters its catalogue. This CSY3056 AS1 project implements the manifest validation component.

## Intake rules

The component accepts the parsed contents of a JSON manifest. The top level must be an object with a nonempty `objects` list. An invalid batch structure raises `ValueError`.

```json
{
  "objects": [
    {
      "catalogue_id": "ARC-0001",
      "files": [
        {"name": "scan.tif", "role": "master"},
        {"name": "preview.jpg", "role": "access"}
      ]
    }
  ]
}
```

| Rule | Rejection reason |
| --- | --- |
| Each list entry must be an object. | `invalid_object` |
| A catalogue ID must be `ARC-` followed by four ASCII digits. Matching is case-sensitive. | `invalid_catalogue_id` |
| Each valid catalogue ID must appear only once. Every row that shares a valid ID is flagged, even when one of the rows has another error. | `duplicate_catalogue_id` |
| Each object needs a files list. Each file entry must provide a nonblank name and a role of `master` or `access`. | `invalid_files` |
| An object with a well-formed files list must have exactly one master. | `invalid_master_count` |

The validator returns a list of `(row_number, reason)` pairs in input order, starting at row 1. Each row reports applicable reasons in the order shown above. An empty result means the batch passes. The component checks manifest metadata. The catalogue import and physical file checks are outside this slice.

## Run the tests

Use Python 3.11 or newer. From the repository root, install the test dependency and run pytest.

```powershell
python -m pip install -r requirements.txt
python -m pytest -q
```
