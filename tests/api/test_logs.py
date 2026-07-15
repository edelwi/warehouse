import pytest
from httpx import AsyncClient

from app.enums.permission_code import LOG_READ_PERMISSIONS
from tests.factories.log import LogFactory
from tests.factories.user import UserFactory


@pytest.mark.asyncio
async def test_list_logs(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=LOG_READ_PERMISSIONS,
    )
    user = await UserFactory.create_async()
    await LogFactory.create_batch_async(3, user=user)

    response = await client.get(
        "/api/logs/",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["total"] >= 3
    assert len(body["items"]) >= 3

@pytest.mark.asyncio
async def test_get_log(
    client: AsyncClient,
    login_user,
):
    session = await login_user(
        permissions=LOG_READ_PERMISSIONS,
    )
    user = await UserFactory.create_async()
    log = await LogFactory.create_async(user=user)

    response = await client.get(
        f"/api/logs/{log.id}/",
        headers=session.auth_header,
    )

    assert response.status_code == 200

    body = response.json()

    assert body["id"] == str(log.id)
    assert body["description"] == log.description
    assert body["created_at"] is not None

