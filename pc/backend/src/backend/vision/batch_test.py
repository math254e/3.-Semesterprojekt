from collections import Counter
from pathlib import Path

from .vision import Vision


INPUTS_DIR = Path(__file__).parent / "inputs"


def main() -> int:
    image_paths = sorted(
        path
        for path in INPUTS_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in {".jpg", ".jpeg"}
    )
    if not image_paths:
        print(f"No JPEG images found in {INPUTS_DIR}")
        return 1

    failures: list[tuple[str, str]] = []
    failure_counts: Counter[str] = Counter()

    for image_path in image_paths:
        try:
            Vision(str(image_path)).find_obsticals(robotandend=True)
        except Exception as error:
            reason = f"{type(error).__name__}: {error}"
            failures.append((image_path.name, reason))
            failure_counts[reason] += 1
            print(f"FAIL {image_path.name}: {reason}")
        else:
            print(f"PASS {image_path.name}")

    passed_count = len(image_paths) - len(failures)
    print(f"\nSummary: {passed_count} passed, {len(failures)} failed, {len(image_paths)} total")
    if failure_counts:
        print("Failure counts:")
        for reason, count in sorted(failure_counts.items()):
            print(f"  {count} - {reason}")

    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
