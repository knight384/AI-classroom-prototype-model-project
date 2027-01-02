from collections.abc import AsyncIterator
from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from classroom.admission import Admission, Lane, classify
from classroom.auth import (
    AuthenticationUnavailable,
    InvalidAuthentication,
    Principal,
    TokenVerifier,
)
from classroom.storage.catalog import LearnerAccount
from classroom.storage.contracts import StorageError

router = APIRouter()
bearer = HTTPBearer(auto_error=False, bearerFormat="JWT")


class AccountError(Exception):
    def __init__(self, status: int, code: str, message: str):
        self.status = status
        self.code = code
        self.message = message


async def authenticated_principal(
    request: Request, credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]
) -> AsyncIterator[Principal]:
    guard: Admission | None = request.app.state.admission
    verifier: TokenVerifier | None = getattr(request.app.state, "verifier", None)
    principal = None
    if credentials is not None and len(request.headers.getlist("authorization")) == 1:
        if verifier is None:
            raise AccountError(503, "authentication_unavailable", "Authentication is unavailable.")
        try:
            principal = await verifier.verify(credentials.credentials)
        except InvalidAuthentication:
            pass
        except AuthenticationUnavailable:
            raise AccountError(
                503, "authentication_unavailable", "Authentication is unavailable."
            ) from None
    if principal is None:
        if guard is not None:
            with guard.reserve(Lane.INVALID, None):
                raise AccountError(401, "unauthenticated", "Sign in to continue.")
        raise AccountError(401, "unauthenticated", "Sign in to continue.")
    if guard is None:
        yield principal
    else:
        with guard.reserve(
            classify(request.method, request.scope["route"].path), principal.learner_id
        ):
            yield principal


@router.get("/v1/me", response_model=LearnerAccount)
async def me(
    request: Request, principal: Annotated[Principal, Depends(authenticated_principal)]
) -> LearnerAccount:
    try:
        account = await request.app.state.accounts.provision_learner(principal.learner_id)
    except StorageError:
        raise AccountError(503, "account_unavailable", "Account is unavailable.") from None
    if account.status != "active":
        raise AccountError(403, "account_inactive", "Account access is disabled.")
    return account
