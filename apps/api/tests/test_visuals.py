import pytest
from pydantic import TypeAdapter, ValidationError

from classroom.storage.contracts import StorageError
from classroom.visual_contracts import Block, Graph, ReviewedVisual
from classroom.visuals import reviewed_visual


def test_reviewed_ohms_law_scene_is_deterministic():
    scene = reviewed_visual("ohms-law")
    assert scene == reviewed_visual("ohms-law")
    assert ReviewedVisual.model_validate_json(scene.model_dump_json()) == scene
    graph = scene.steps[1].blocks[0]
    assert isinstance(graph, Graph)
    assert graph.points[-1] == (3, 6)
    with pytest.raises(StorageError):
        reviewed_visual("unreviewed-topic")


@pytest.mark.parametrize(
    "block",
    [
        {"kind": "graph", "horizontal": "x", "vertical": "y", "points": [[1, 3], [0, 2]]},
        {
            "kind": "graph",
            "horizontal": "x",
            "vertical": "y",
            "points": [[0, 1], [1, float("inf")]],
        },
        {"kind": "equation", "expression": "V=IR", "explanation": "Ohm's law", "html": "<script>"},
        {"kind": "geometry", "vertices": [[0, 0], [1, 1]]},
        {"kind": "flowchart", "steps": ["x"] * 13},
        {"kind": "svg", "content": "<svg/>"},
    ],
)
def test_invalid_visual_data_is_rejected(block):
    with pytest.raises(ValidationError):
        TypeAdapter(Block).validate_python(block)
