from fastapi import APIRouter

from classroom.http.classroom import Owner
from classroom.visual_contracts import ReviewedVisual
from classroom.visuals import reviewed_visual

router = APIRouter(prefix="/v1/study/visuals")


@router.get("/{topic_id}")
async def reviewed_scene(topic_id: str, owner: Owner) -> ReviewedVisual:
    return reviewed_visual(topic_id)
