"""Validate the GEO input and prepare the expression values for both figures."""

import csv
import gzip
import hashlib
import math
import shutil
from collections import Counter
from contextlib import contextmanager
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import urlopen


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MATRIX_NAME = "GSE165177_Log2_RPM_Transient_reprogramming_part2_170621.txt.gz"
MATRIX_URL = f"https://ftp.ncbi.nlm.nih.gov/geo/series/GSE165nnn/GSE165177/suppl/{MATRIX_NAME}"
MATRIX_SHA256 = "fca65676b19599491e139c583971a88f6bf2d177592d49558e57689e18e067e8"
DONORS = ("O1", "O2", "O3")
STAGE_CONDITIONS = (
    ("baseline", "untreated"),
    ("day_10", "reprogramming_arm"),
    ("day_10", "mock_control"),
    ("recovery", "reprogramming_arm"),
    ("recovery", "mock_control"),
)
GENES = ("NANOG", "S100A4")
SAMPLE_COLUMNS = ("geo_sample_id", "donor_id", "stage", "condition")
MAP_COLUMNS = (*SAMPLE_COLUMNS, "expression_column")
OUTPUT_COLUMNS = (*SAMPLE_COLUMNS, "gene", "expression_log2_rpm")


@contextmanager
def temporary_sibling(path):
    """Write beside the destination so the completed file can replace it atomically."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as handle:
        temporary_path = Path(handle.name)
    try:
        yield temporary_path
    finally:
        temporary_path.unlink(missing_ok=True)


def verify_checksum(path):
    with path.open("rb") as source:
        actual = hashlib.file_digest(source, "sha256").hexdigest()
    if actual != MATRIX_SHA256:
        raise ValueError(f"SHA-256 mismatch for {path.name}: expected {MATRIX_SHA256}, found {actual}")


def ensure_matrix(path):
    if path.exists():
        verify_checksum(path)
        return

    with temporary_sibling(path) as download:
        try:
            with urlopen(MATRIX_URL, timeout=60) as response, download.open("wb") as destination:
                shutil.copyfileobj(response, destination)
        except OSError as error:
            raise OSError(f"Could not download the matrix from {MATRIX_URL}: {error}") from error
        verify_checksum(download)
        download.replace(path)


def read_sample_map(path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        if Counter(reader.fieldnames or ()) != Counter(MAP_COLUMNS):
            raise ValueError(f"{path.name} must have these columns: {', '.join(MAP_COLUMNS)}")
        samples = list(reader)

    for line, sample in enumerate(samples, start=2):
        if None in sample or any(not sample[column] for column in MAP_COLUMNS):
            raise ValueError(f"Missing or unexpected fields in {path.name} on line {line}")
    for column in ("geo_sample_id", "expression_column"):
        if len({sample[column] for sample in samples}) != len(samples):
            raise ValueError(f"Duplicate {column} in {path.name}")

    expected = Counter((donor, stage, condition) for donor in DONORS for stage, condition in STAGE_CONDITIONS)
    actual = Counter((sample["donor_id"], sample["stage"], sample["condition"]) for sample in samples)
    if actual != expected:
        missing = list((expected - actual).elements())
        extra = list((actual - expected).elements())
        raise ValueError(f"Unexpected sample assignments. Missing: {missing}. Extra: {extra}.")
    return samples


def read_marker_rows(path, samples):
    with gzip.open(path, "rt", encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, delimiter="\t")
        column_counts = Counter(reader.fieldnames or ())
        required = ["Feature", *(sample["expression_column"] for sample in samples)]
        for column in required:
            if column_counts[column] != 1:
                raise ValueError(f"Expected one matrix column named {column!r}, found {column_counts[column]}")

        markers = {}
        for row in reader:
            gene = (row["Feature"] or "").strip()
            if gene in GENES:
                if gene in markers:
                    raise ValueError(f"Duplicate gene row in matrix: {gene}")
                markers[gene] = row

    for gene in GENES:
        if gene not in markers:
            raise ValueError(f"Missing gene row in matrix: {gene}")
    return markers


def extract_expression(samples, markers):
    rows = []
    for sample in samples:
        identifiers = {column: sample[column] for column in SAMPLE_COLUMNS}
        for gene in GENES:
            value = markers[gene][sample["expression_column"]]
            try:
                numeric = float(value)
            except (TypeError, ValueError):
                numeric = math.nan
            if not math.isfinite(numeric):
                raise ValueError(f"Invalid expression value for {sample['geo_sample_id']} / {gene}: {value!r}")
            # Keep the published text so CSV formatting does not round the value.
            rows.append({**identifiers, "gene": gene, "expression_log2_rpm": value})
    return rows


def main():
    samples = read_sample_map(PROJECT_ROOT / "data" / "samples.csv")
    matrix = PROJECT_ROOT / "data" / "raw" / MATRIX_NAME
    ensure_matrix(matrix)
    rows = extract_expression(samples, read_marker_rows(matrix, samples))

    output = PROJECT_ROOT / "results" / "expression.csv"
    with temporary_sibling(output) as temporary_output:
        with temporary_output.open("w", encoding="utf-8", newline="") as destination:
            writer = csv.DictWriter(destination, fieldnames=OUTPUT_COLUMNS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
        temporary_output.replace(output)
    print(f"Wrote {len(rows)} expression values from {len(samples)} samples to results/expression.csv")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, csv.Error) as error:
        raise SystemExit(f"Preparation failed: {error}") from error
