# Security / Segurança

**Synthetic fixtures only.** Never use real judicial documents, client records, identity material, digital certificates, private keys, personal data or untrusted PDFs in this educational MVP.

The scanner:
- Opens a local regular file in binary read-only mode, bounded to 20 MiB.
- Limits ByteRange candidates to 64 and each array scan to 512 bytes.
- Uses fixed byte-pattern matching, bounded integer tokens and explicit offset/length checks.
- Outputs digests, size, offsets and marker counts, not document text or signature contents.
- Does not launch a parser, decode streams, execute PDF code, contact a network or use an external binary.

Residual risks:
- Not a general PDF parser. A string in a comment, stream or unreferenced object can resemble a signature marker. Encoded names, comments inside arrays, cross-references, indirect objects or complex structures can produce false positives/negatives.
- Bounds and shape checks are application-specific observations; they do not validate PDF syntax, CMS, signed revision integrity, identity, certificate trust, timestamp, document transformation permissions or legal validity.
- No acquisition chain, immutable evidence store, input stability guarantee, sandbox, independent signature verifier, resource exhaustion assessment or malware scanning. Do not inspect hostile files.
- No network-isolated subprocess integration. pdfsig availability alone is insufficient to guarantee an offline analysis; any future integration requires isolation and process/resource limits.
- Reports contain file basename and hashes. Do not publish real document metadata or reports.

Report a vulnerability privately to the repository owner using synthetic fixtures only. No dedicated security support or production warranty is offered.
