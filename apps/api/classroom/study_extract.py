"""Bounded text-only document extraction child. Reads private bytes from stdin."""

import json
import logging
import sys
from io import BytesIO

from pypdf import PdfReader, overwrite_configuration

from classroom.study_office import DOCX, PPTX, office_pages

MAX_BYTES = 2 * 1024 * 1024
MAX_CHARS = 60_000
MAX_PAGES = 32
STREAM_LIMIT = 2 * 1024 * 1024


def pdf_pages(data: bytes) -> list[str]:
    reader = PdfReader(BytesIO(data), strict=True, xref_stream_maximum_entries=20_000)
    if reader.is_encrypted or not 0 < len(reader.pages) <= MAX_PAGES:
        raise ValueError("Unsupported PDF")
    pages: list[str] = []
    total = 0
    for page in reader.pages:
        content = page.get_contents()
        if content is not None and len(content.get_data()) > STREAM_LIMIT:
            raise ValueError("PDF stream exceeds limit")
        value = page.extract_text().strip()
        total += len(value)
        if total > MAX_CHARS:
            raise ValueError("PDF text exceeds limit")
        pages.append(value)
    if total == 0:
        raise ValueError("No extractable text")
    return pages


def main() -> None:
    logging.disable(logging.CRITICAL)
    overwrite_configuration(
        maximum_declared_stream_length=STREAM_LIMIT,
        array_based_stream_maximum_output_length=STREAM_LIMIT,
        zlib_maximum_output_length=STREAM_LIMIT,
        lzw_maximum_output_length=STREAM_LIMIT,
        run_length_maximum_output_length=STREAM_LIMIT,
        brotli_maximum_output_length=STREAM_LIMIT,
        stream_decoding_work_maximum_length=4 * STREAM_LIMIT,
        jbig2dec_binary=None,
    )
    if sys.platform != "win32":
        import resource

        memory = 256 * 1024 * 1024
        resource.setrlimit(resource.RLIMIT_AS, (memory, memory))
    try:
        data = sys.stdin.buffer.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("Invalid document size")
        media = sys.argv[1] if len(sys.argv) == 2 else "application/pdf"
        if media in (DOCX, PPTX) and data.startswith(b"PK\x03\x04"):
            pages = office_pages(data, media, MAX_PAGES, MAX_CHARS)
        elif media == "application/pdf" and data.startswith(b"%PDF-"):
            pages = pdf_pages(data)
        else:
            raise ValueError("Invalid signature")
        sys.stdout.buffer.write(json.dumps(pages, ensure_ascii=False).encode("utf-8"))
    except Exception:
        raise SystemExit(2) from None


if __name__ == "__main__":
    main()
