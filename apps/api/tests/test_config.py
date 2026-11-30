import pytest
from pydantic import ValidationError

from classroom.config import Settings


@pytest.mark.parametrize(
    "overrides",
    [
        {"database_url": "invalid-database-input"},
        {"database_url": "sqlite:///wrong-driver.db"},
        {"gemini_model": "   "},
        {"cors_origins": ["https://example.org/invalid-path"]},
    ],
)
def test_invalid_settings_hide_input(overrides):
    with pytest.raises(ValidationError) as exc:
        Settings(_env_file=None, **overrides)
    assert "input_value" not in str(exc.value)
    assert "invalid-database-input" not in str(exc.value)
