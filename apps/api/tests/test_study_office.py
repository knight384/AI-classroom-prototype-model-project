import asyncio
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile

import pytest

from classroom.document_processing import extract_document
from classroom.study_office import (
    DOCX,
    DRAW_NS,
    PACKAGE_REL_NS,
    PPTX,
    PRESENTATION_NS,
    REL_NS,
    SLIDE_REL_TYPE,
    TYPES_NS,
    WORD_NS,
    office_pages,
)


def ns(value: str) -> str:
    return value.strip("{}")


def package(parts: dict[str, str]) -> bytes:
    stream = BytesIO()
    with ZipFile(stream, "w", compression=ZIP_DEFLATED) as archive:
        for name, value in parts.items():
            archive.writestr(name, value)
    return stream.getvalue()


def manifest(part: str, media: str) -> str:
    return (
        f'<Types xmlns="{ns(TYPES_NS)}">'
        f'<Override PartName="/{part}" ContentType="{media}.main+xml"/></Types>'
    )


def test_office_text_order():
    word = {
        "[Content_Types].xml": manifest("word/document.xml", DOCX),
        "word/document.xml": (
            f'<document xmlns="{ns(WORD_NS)}"><body>'
            "<p><r><t>First</t></r></p><p><r><t>Second</t></r></p></body></document>"
        ),
    }
    assert asyncio.run(extract_document(DOCX, package(word))) == ["First\nSecond"]
    presentation = {
        "[Content_Types].xml": manifest("ppt/presentation.xml", PPTX),
        "ppt/presentation.xml": (
            f'<presentation xmlns="{ns(PRESENTATION_NS)}" xmlns:r="{ns(REL_NS)}">'
            '<sldIdLst><sldId r:id="b"/><sldId r:id="a"/></sldIdLst></presentation>'
        ),
        "ppt/_rels/presentation.xml.rels": (
            f'<Relationships xmlns="{ns(PACKAGE_REL_NS)}">'
            f'<Relationship Id="a" Target="slides/slide1.xml" Type="{SLIDE_REL_TYPE}"/>'
            f'<Relationship Id="b" Target="slides/slide2.xml" Type="{SLIDE_REL_TYPE}"/>'
            "</Relationships>"
        ),
    }
    for index in (1, 2):
        presentation[f"ppt/slides/slide{index}.xml"] = (
            f'<p:sld xmlns:p="{ns(PRESENTATION_NS)}" xmlns:a="{ns(DRAW_NS)}">'
            f"<a:p><a:r><a:t>Slide {index}</a:t></a:r></a:p></p:sld>"
        )
    assert asyncio.run(extract_document(PPTX, package(presentation))) == ["Slide 2", "Slide 1"]
    with pytest.raises(ValueError):
        office_pages(package(presentation), PPTX, 1, 60000)


@pytest.mark.parametrize(
    "entry,value",
    [
        ("../outside.xml", "blocked"),
        ("word/vbaProject.bin", "macros"),
        ("word/unbounded.xml", "x" * 300_000),
        ("word/document.xml", '<!DOCTYPE x [<!ENTITY y SYSTEM "file:///not-allowed">]><x/>'),
    ],
)
def test_office_rejects_unsafe_packages(entry, value):
    entries = {"[Content_Types].xml": manifest("word/document.xml", DOCX), entry: value}
    with pytest.raises(ValueError):
        office_pages(package(entries), DOCX, 32, 60000)
