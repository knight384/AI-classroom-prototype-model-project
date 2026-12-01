from typing import Annotated

from fastapi import APIRouter, Depends, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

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
) -> Principal:
    if credentials is None or len(request.headers.getlist("authorization")) != 1:
        raise AccountError(401, "unauthenticated", "Sign in to continue.")
    verifier: TokenVerifier | None = getattr(request.app.state, "verifier", None)
    if verifier is not None:
        try:
            return await verifier.verify(credentials.credentials)
        except InvalidAuthentication:
            raise AccountError(401, "unauthenticated", "Sign in to continue.") from None
        except AuthenticationUnavailable:
            pass
    raise AccountError(503, "authentication_unavailable", "Authentication is unavailable.")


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
