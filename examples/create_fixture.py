"""Create a fictional PDF exclusively; never overwrite an existing file."""
import argparse
from pathlib import Path
import sys

# Run directly from the repository root without installing.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from signature_inspector.fixtures import minimal_pdf

parser = argparse.ArgumentParser()
parser.add_argument("output")
parser.add_argument("--variant", choices=("unsigned", "placeholder", "appended"), default="placeholder")
args = parser.parse_args()
try:
    with Path(args.output).open("xb") as stream:
        stream.write(minimal_pdf(args.variant != "unsigned", args.variant == "appended"))
except FileExistsError:
    parser.exit(1, "Refusing to overwrite existing file\n")
print("Created synthetic fixture; no real digital signature.")
