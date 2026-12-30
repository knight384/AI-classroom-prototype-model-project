from datetime import UTC, datetime, timedelta

import pytest

from classroom.characters.collections import BUNDLED, OUTPUT, authorized, render, select
from classroom.characters.registry import catalog


def test_release():
    assert render() == render() == OUTPUT.read_text(encoding="utf8")
    assert [select("original", p.id).id for p in catalog()] == [p.id for p in catalog()]
    for pair in [("other", "nera-vale"), ("original", "unknown")]:
        with pytest.raises(ValueError):
            select(*pair)
    assert "owner-g1" not in render()


def test_scale():
    base = BUNDLED[0]
    now = datetime.now(UTC)
    guides = tuple(
        base.guides[0].model_copy(update=dict(id=f"example-{i}", name=f"Example {i}"))
        for i in range(500)
    )
    pack = base.model_copy(update=dict(id="examples", guides=guides))
    assert len(authorized((base, pack), now)) == 507
    for packs in [(pack, pack), (pack.model_copy(update=dict(guides=guides + guides)),)]:
        with pytest.raises(ValueError):
            authorized(packs, now)


@pytest.mark.parametrize(
    "change",
    [
        dict(status="withdrawn"),
        dict(expires=datetime.now(UTC) - timedelta(days=1)),
        dict(scope=()),
        dict(evidence=None),
    ],
)
def test_denied(change):
    base = BUNDLED[0]
    now = datetime.now(UTC)
    grant = base.grant.model_copy(update=change)
    for update in [dict(grant=grant), dict(available=False)]:
        assert not authorized((base.model_copy(update=dict(origin="external", **update)),), now)
        guide = base.guides[0].model_copy(update=update)
        assert not authorized((base.model_copy(update=dict(guides=(guide,))),), now)
