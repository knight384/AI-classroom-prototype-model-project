"""Apply a small streaming body limit at the direct FastAPI boundary."""

from uuid import uuid4

from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Receive, Scope, Send


class ClassroomBodyLimit:
    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        applies = (
            scope["type"] == "http"
            and scope["method"] in {"POST", "DELETE"}
            and scope["path"].startswith("/v1/")
            and not (scope["method"] == "POST" and scope["path"] == "/v1/study/documents")
        )
        if not applies:
            await self.app(scope, receive, send)
            return
        body = bytearray()
        while True:
            event = await receive()
            if event["type"] == "http.disconnect":
                return
            chunk = event.get("body", b"")
            if len(body) + len(chunk) > 16384:
                request_id = uuid4().hex
                response = JSONResponse(
                    {
                        "code": "request_too_large",
                        "message": "Request is too large.",
                        "request_id": request_id,
                    },
                    status_code=413,
                    headers={"Cache-Control": "private, no-store", "X-Request-ID": request_id},
                )
                await response(scope, receive, send)
                return
            body.extend(chunk)
            if not event.get("more_body"):
                break

        sent = False

        async def replay():
            nonlocal sent
            if sent:
                return await receive()
            sent = True
            return {"type": "http.request", "body": bytes(body), "more_body": False}

        await self.app(scope, replay, send)
