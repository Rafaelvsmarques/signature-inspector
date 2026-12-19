import argparse
import json
import sys

from .inspect_pdf import inspect_file, InspectionError


def main(argv=None):
    parser = argparse.ArgumentParser(description="Static structure inspection of synthetic PDF fixtures (not signature validation).")
    parser.add_argument("pdf", help="Synthetic local PDF file, up to 20 MiB")
    args = parser.parse_args(argv)
    try:
        print(json.dumps(inspect_file(args.pdf), indent=2, ensure_ascii=False))
        return 0
    except (InspectionError, OSError) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
