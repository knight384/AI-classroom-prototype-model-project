"""Extract text from bounded Office Open XML packages without opening attachments."""

import re
from io import BytesIO
from pathlib import PurePosixPath
from xml.etree import ElementTree
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

DOCX = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
PPTX = "application/vnd.openxmlformats-officedocument.presentationml.presentation"
WORD_NS = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
DRAW_NS = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
PRESENTATION_NS = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PACKAGE_REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"
SLIDE_REL_TYPE = REL_NS.strip("{}") + "/slide"
TYPES_NS = "{http://schemas.openxmlformats.org/package/2006/content-types}"
MAX_ARCHIVE_BYTES = 12 * 1024 * 1024
MAX_XML_BYTES = 2 * 1024 * 1024


def xml(archive: ZipFile, name: str) -> ElementTree.Element:
    with archive.open(name) as entry:
        source = entry.read(MAX_XML_BYTES + 1)
    text = source.decode("utf-8-sig")
    if len(source) > MAX_XML_BYTES or re.search(r"<!\s*(DOCTYPE|ENTITY)", text, re.IGNORECASE):
        raise ValueError("Unsupported package XML")
    return ElementTree.fromstring(text)


def paragraphs(root: ElementTree.Element, namespace: str) -> str:
    return "\n".join(
        value
        for node in root.iter(namespace + "p")
        if (value := "".join(text.text or "" for text in node.iter(namespace + "t")).strip())
    )


def office_pages(data: bytes, media: str, max_pages: int, max_chars: int) -> list[str]:
    with ZipFile(BytesIO(data)) as archive:
        entries = archive.infolist()
        if not entries or len(entries) > 256:
            raise ValueError("Package entry limit")
        names = {item.filename for item in entries}
        if (
            len(names) != len(entries)
            or sum(item.file_size for item in entries) > MAX_ARCHIVE_BYTES
        ):
            raise ValueError("Invalid or oversized archive")
        for item in entries:
            path = PurePosixPath(item.filename)
            if (
                path.is_absolute()
                or ".." in path.parts
                or "\\" in item.filename
                or ":" in item.filename
                or item.flag_bits & 1
                or item.compress_type not in (ZIP_DEFLATED, ZIP_STORED)
                or "vbaproject" in item.filename.casefold()
                or item.file_size >= 65536
                and item.file_size > 200 * item.compress_size
            ):
                raise ValueError("Unsupported package entry")
        manifest = xml(archive, "[Content_Types].xml")
        types = {
            part.get("PartName"): part.get("ContentType")
            for part in manifest.findall(TYPES_NS + "Override")
        }
        if media == DOCX:
            if types.get("/word/document.xml") != DOCX + ".main+xml":
                raise ValueError("Unsupported Word document")
            root = xml(archive, "word/document.xml")
            if root.tag != WORD_NS + "document":
                raise ValueError("Invalid Word document")
            pages = [paragraphs(root, WORD_NS)]
        elif media == PPTX:
            if types.get("/ppt/presentation.xml") != PPTX + ".main+xml":
                raise ValueError("Unsupported PowerPoint presentation")
            presentation = xml(archive, "ppt/presentation.xml")
            relationships = xml(archive, "ppt/_rels/presentation.xml.rels")
            target = {
                rel.get("Id"): rel.get("Target", "")
                for rel in relationships.findall(PACKAGE_REL_NS + "Relationship")
                if rel.get("TargetMode") != "External" and rel.get("Type") == SLIDE_REL_TYPE
            }
            ids = presentation.findall(PRESENTATION_NS + "sldIdLst/" + PRESENTATION_NS + "sldId")
            if not 0 < len(ids) <= max_pages:
                raise ValueError("Slide limit")
            pages = []
            used = set()
            for slide in ids:
                path = target.get(slide.get(REL_NS + "id"), "")
                if not re.fullmatch(r"slides/slide[1-9][0-9]{0,5}\.xml", path) or path in used:
                    raise ValueError("Invalid internal slide reference")
                used.add(path)
                root = xml(archive, "ppt/" + path)
                if root.tag != PRESENTATION_NS + "sld":
                    raise ValueError("Invalid slide")
                pages.append(paragraphs(root, DRAW_NS))
        else:
            raise ValueError("Unsupported Office type")
        if not 0 < sum(map(len, pages)) <= max_chars:
            raise ValueError("Package text limit")
        return pages
