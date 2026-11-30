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

## Run the validator

```powershell
python -m src examples/valid-batch.json
```

For a manifest check, the command writes one JSON result to stdout. Exit code `0` means an accepted batch, `1` means a batch that failed the intake rules, and `2` means an unreadable file or invalid manifest structure. When a batch is rejected, the result lists the row numbers and reason codes. Timestamped log messages go to stderr and omit raw records, file paths, and catalogue IDs.

The integration tests invoke the command in a separate process with synthetic JSON files. They check the exit status, output contract, and log contents together. The duplicate-ID case also checks that an upstream caller can see both affected rows and stop the import.

## Build and run the container

```powershell
docker build -t archive-intake-check:local .
docker run --rm archive-intake-check:local
```

The image runs the bundled synthetic example by default. It uses a non-root user and contains the Python component and example. To supply a different manifest, mount its folder read-only and pass the path inside the container.

## Jenkins pipeline

Use a Windows Jenkins agent with Git, Python 3.11 or newer, and access to Docker running in Linux-container mode. Create a **Pipeline** job and choose **Pipeline script from SCM** with Git, this repository URL, and script path `Jenkinsfile`. The `PYTHON_EXE` build parameter accepts an absolute Python executable path if Python is unavailable on the agent's PATH.

Checkout records the commit. Dependency setup creates a clean virtual environment. Unit tests check the validation rules, and integration tests check the CLI contract. A test failure stops the run before Docker build and release packaging. Jenkins publishes the JUnit reports from both test stages after pytest executes, even on failure. Passing builds then build a tagged image, run the bundled example in the image, and archive a ZIP made from the checked-out Git commit. The Docker tag and ZIP filename include the build number and abbreviated commit SHA.
