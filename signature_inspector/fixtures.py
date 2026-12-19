"""Generate minimal, fictional PDF fixtures; no real certificates or signatures."""
from __future__ import annotations


PLACEHOLDER_ARRAY = b"[0000000000 0000000000 0000000000 0000000000]"
HEX_GAP = b"<" + b"00" * 128 + b">"


def minimal_pdf(with_placeholder: bool = True, append_revision: bool = False) -> bytes:
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 200 200] /Contents 4 0 R >>",
        b"<< /Length 0 >>\nstream\n\nendstream"
    ]
    # O objeto sem referência, com formato de assinatura, é propositalmente uma falsa assinatura de teste.
    if with_placeholder:
        objects.append(b"<< /Type /Sig /ByteRange " + PLACEHOLDER_ARRAY +
                       b" /Contents " + HEX_GAP + b" >>")
    data = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = [0]
    for index, obj in enumerate(objects, 1):
        offsets.append(len(data))
        data.extend(f"{index} 0 obj\n".encode() + obj + b"\nendobj\n")
    xref = len(data)
    data.extend(f"xref\n0 {len(offsets)}\n0000000000 65535 f \n".encode())
    for offset in offsets[1:]:
        data.extend(f"{offset:010d} 00000 n \n".encode())
    data.extend(f"trailer\n<< /Root 1 0 R /Size {len(offsets)} >>\nstartxref\n{xref}\n%%EOF\n".encode())
    if with_placeholder:
        gap_start = data.index(HEX_GAP)
        gap_end = gap_start + len(HEX_GAP)
        actual = f"[{0:010d} {gap_start:010d} {gap_end:010d} {len(data)-gap_end:010d}]".encode()
        start = data.index(PLACEHOLDER_ARRAY)
        data[start:start + len(actual)] = actual
    if append_revision:
        new_id = len(offsets)
        offset = len(data)
        data.extend(f"{new_id} 0 obj\n<< /Synthetic true >>\nendobj\n".encode())
        newer_xref = len(data)
        data.extend(f"xref\n{new_id} 1\n{offset:010d} 00000 n \n".encode())
        data.extend(f"trailer\n<< /Root 1 0 R /Size {new_id+1} /Prev {xref} >>\n"
                    f"startxref\n{newer_xref}\n%%EOF\n".encode())
    return bytes(data)
