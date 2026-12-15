"""Reject coerced private source numbers before indexing retrieved excerpts."""

import pytest
from pydantic import ValidationError

from classroom.note_contracts import GeneratedNote
from classroom.tutor_contracts import GeneratedAnswer


@pytest.mark.parametrize("number", [True, False, 1.0, "1", 0, -1, 7])
@pytest.mark.parametrize("model", [GeneratedAnswer, GeneratedNote])
def test_exact_source_numbers(model, number):
    data = (
        {"answer": "Voltage"}
        if model is GeneratedAnswer
        else {
            "title": "Voltage",
            "summary": "Potential difference",
            "definitions": [],
            "formulas": [],
            "examples": [],
            "mistakes": [],
            "revision_questions": [],
        }
    )
    assert model(**data, citations=[1, 6]).citations == (1, 6)
    with pytest.raises(ValidationError):
        model(**data, citations=[number])
