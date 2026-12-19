"""Bounded lexical PDF inspection, deliberately not a PDF or CMS parser."""
from __future__ import annotations

import hashlib
from pathlib import Path
import re

MAX_FILE_BYTES = 20 * 1024 * 1024
MAX_CANDIDATES = 64
MAX_ARRAY_BYTES = 512
HEADER = re.compile(rb"%PDF-[12]\.\d")
BYTE_RANGE = re.compile(rb"/ByteRange(?=[\x00\t\n\f\r \[\]<>/()%]|$)")
NUMBER = re.compile(rb"[+-]?\d{1,12}")
WS = b"\x00\t\n\f\r "
SIG_NAME = re.compile(rb"/Type[\x00\t\n\f\r ]+/Sig(?=[\x00\t\n\f\r \[\]<>/()%]|$)")
PREV_NAME = re.compile(rb"/Prev(?=[\x00\t\n\f\r \[\]<>/()%]|$)")
HEX_CONTENT = re.compile(rb"[0-9A-Fa-f\x00\t\n\f\r ]*")


class InspectionError(ValueError):
    """Input outside the supported lexical-inspection scope."""


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def inspect_range(data: bytes, token_end: int, token_start: int) -> dict:
    # Limite a leitura de cada candidato independentemente do tamanho restante do documento.
    snippet = data[token_end:token_end + MAX_ARRAY_BYTES]
    snippet = snippet.lstrip(WS)
    result = {"token_offset": token_start,
              "range_values": None,
              "bounds_valid": False,
              "two_segment_shape": False,
              "issues": [],
              "coverage": None}
    issues = result["issues"]
    if not snippet.startswith(b"[") or b"]" not in snippet:
        issues.append("No bounded simple array after ByteRange token")
        return result
    raw = snippet[1:snippet.index(b"]")]
    # Este subconjunto rejeita de propósito arrays aninhados, comentários e referências indiretas.
    tokens = re.split(rb"[\x00\t\n\f\r ]+", raw.strip(WS)) if raw.strip(WS) else []
    if len(tokens) != 4 or not all(NUMBER.fullmatch(item) for item in tokens):
        issues.append("Expected four bounded integer values (two offset-length pairs)")
        return result
    offset1, length1, offset2, length2 = map(int, tokens)
    result["range_values"] = [offset1, length1, offset2, length2]
    end1, end2 = offset1 + length1, offset2 + length2
    if any(value < 0 for value in result["range_values"]) or end1 > len(data) or end2 > len(data):
        issues.append("Offset or length outside the file")
        return result
    result["bounds_valid"] = True
    if offset1 != 0:
        issues.append("First segment does not start at offset zero")
    if length1 == 0 or length2 == 0:
        issues.append("Segment length is zero")
    if offset2 <= end1:
        issues.append("Segments overlap, are out of order, or leave no signature-shaped gap")
    if issues:
        return result
    result["two_segment_shape"] = True
    gap = data[end1:offset2]
    # Uma lacuna com formato hexadecimal é observação lexical, não prova de um CMS válido.
    hex_shaped = len(gap) >= 2 and gap.startswith(b"<") and gap.endswith(b">") and bool(HEX_CONTENT.fullmatch(gap[1:-1]))
    digest = hashlib.sha256()
    digest.update(data[offset1:end1])
    digest.update(data[offset2:end2])
    result["coverage"] = {
        "segments": [{"offset": offset1, "length": length1, "sha256": sha(data[offset1:end1])},
                     {"offset": offset2, "length": length2, "sha256": sha(data[offset2:end2])}],
        "selected_bytes_sha256": digest.hexdigest(),
        "gap_offset": end1,
        "gap_length": offset2 - end1,
        "gap_looks_like_hex_string": hex_shaped,
        "second_segment_end": end2,
        "bytes_after_second_segment": len(data) - end2,
        "eof_token_after_second_segment": data.find(b"%%EOF", end2) != -1,
        "startxref_token_after_second_segment": data.find(b"startxref", end2) != -1
    }
    if not hex_shaped:
        issues.append("Excluded gap is not a simple hex-shaped lexical string")
    # Uma cauda não nula é apenas um possível indicador de cobertura ou revisão posterior.
    if end2 < len(data):
        issues.append("Bytes follow the second range; possible appended content or partial coverage")
    return result


def inspect_bytes(data: bytes) -> dict:
    if not 0 < len(data) <= MAX_FILE_BYTES:
        raise InspectionError("Input must contain between 1 byte and 20 MiB")
    header = HEADER.search(data[:1024])
    if header is None:
        raise InspectionError("No PDF-like header in first 1024 bytes")
    ranges, truncated = [], False
    for match in BYTE_RANGE.finditer(data):
        if len(ranges) >= MAX_CANDIDATES:
            truncated = True
            break
        ranges.append(inspect_range(data, match.end(), match.start()))
    last_eof = data.rfind(b"%%EOF")
    return {
        "schema_version": 1,
        "file_size_bytes": len(data),
        "file_sha256": sha(data),
        "pdf_header_token": header.group().decode("ascii"),
        "pdf_header_offset": header.start(),
        "lexical_markers": {
            "eof_token_count": data.count(b"%%EOF"),
            "startxref_token_count": data.count(b"startxref"),
            "prev_name_count": sum(1 for _ in PREV_NAME.finditer(data)),
            "type_sig_name_count": sum(1 for _ in SIG_NAME.finditer(data)),
            "non_whitespace_after_last_eof_token": bool(data[last_eof + 5:].strip(WS)) if last_eof >= 0 else None
        },
        "byte_range_candidates": ranges,
        "candidate_limit_reached": truncated,
        "trust_status": "unknown_not_evaluated",
        "limitations": [
            "Lexical scan can misidentify tokens in streams, comments or malformed/unreferenced objects, and miss encoded/indirect structures.",
            "The reported digests are computed over selected bytes, not proof of a CMS match, signer identity, trust chain or timestamp.",
            "ByteRange bounds and revision-like tokens are not proof of a digital signature, document integrity or legal validity."
        ]
    }


def inspect_file(path: str | Path) -> dict:
    path = Path(path)
    if not path.is_file():
        raise InspectionError("Input must be a regular local file")
    with path.open("rb") as stream:
        data = stream.read(MAX_FILE_BYTES + 1)
    report = inspect_bytes(data)
    report["file_name"] = path.name
    return report
