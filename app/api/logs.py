import typing
from uuid import UUID

import fastapi
from advanced_alchemy.filters import LimitOffset
from fastapi import Query, Depends
from modern_di_fastapi import FromDI
from starlette import status

from app.auth.permissions import RequirePermission
from app.enums.permission_code import PermissionCode
from app.services import LogsService
from app.schemas import log

ROUTER: typing.Final = fastapi.APIRouter(
    tags=["logs"],
)


@ROUTER.get(
    "/logs/",
    response_model=log.PaginatedLog,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.LOGS_READ,
            ),
        ),
    ],
)
async def list_logs(
    logs_service: LogsService = FromDI(LogsService),
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
) -> log.PaginatedLog:
    try:
        logs, total = await logs_service.get_many_and_count(
            LimitOffset(limit=limit, offset=offset),
        )
    except Exception as e:
        import traceback

        traceback.print_exc()

        print(type(e))
        print(repr(e))
        print(e.__cause__)
        print(e.__context__)

        raise
    return log.PaginatedLog(
        items=[log.Log.model_validate(r) for r in logs],
        total=total,
        limit=limit,
        offset=offset,
    )

@ROUTER.get(
    "/logs/{log_id}/",
    response_model=log.Log,
    status_code=status.HTTP_200_OK,
    dependencies=[
        Depends(
            RequirePermission(
                PermissionCode.LOGS_READ,
            ),
        ),
    ],
)
async def get_log(
    log_id: UUID,
    logs_service: LogsService = FromDI(LogsService),
) -> log.Log:
    instance = await logs_service.require(log_id)
    return log.Log.model_validate(instance)
