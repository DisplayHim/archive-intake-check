import argparse
import json
import logging
from pathlib import Path

from src.component import validate_manifest


def main() -> int:
    parser = argparse.ArgumentParser(description="Check a museum intake manifest.")
    parser.add_argument("manifest", type=Path, help="Path to a UTF-8 JSON file")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    try:
        with args.manifest.open(encoding="utf-8") as manifest_file:
            manifest = json.load(manifest_file)
        rejections = validate_manifest(manifest)
    except OSError:
        logging.error("batch_read_failed reason=unreadable_manifest")
        print(json.dumps({"error": "unreadable_manifest"}))
        return 2
    except ValueError:
        logging.error("batch_read_failed reason=invalid_manifest")
        print(json.dumps({"error": "invalid_manifest"}))
        return 2

    accepted = not rejections
    logging.info(
        "batch_validated outcome=%s rejections=%d",
        "accepted" if accepted else "rejected",
        len(rejections),
    )
    print(
        json.dumps(
            {
                "accepted": accepted,
                "rejections": [
                    {"row": row, "reason": reason} for row, reason in rejections
                ],
            }
        )
    )
    return 0 if accepted else 1


if __name__ == "__main__":
    raise SystemExit(main())
