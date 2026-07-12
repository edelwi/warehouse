from typing import TYPE_CHECKING

import pytest
from fastapi import status

from tests import factories

if TYPE_CHECKING:
    from httpx import AsyncClient


pytestmark = [pytest.mark.usefixtures("set_async_session_in_base_sqlalchemy_factory")]


async def test_get_roles_empty(client: AsyncClient) -> None:
    response = await client.get("/api/roles/")
    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()["items"]) == 0


async def test_get_role_not_exist(client: AsyncClient) -> None:
    response = await client.get("/api/roles/0/")
    assert response.status_code == status.HTTP_404_NOT_FOUND


async def test_get_roles(client: AsyncClient) -> None:
    role = await factories.RoleModelFactory.create_async()

    response = await client.get("/api/roles/")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert len(data["items"]) == 1

    for k, v in data["items"][0].items():
        assert v == getattr(role, k)


async def test_get_one_role(client: AsyncClient) -> None:
    role = await factories.RoleModelFactory.create_async()

    response = await client.get(f"/api/roles/{role.id}/")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    for k, v in data.items():
        assert v == getattr(role, k)


@pytest.mark.parametrize(
    ("name", "description", "status_code"),
    [
        (None, None, status.HTTP_422_UNPROCESSABLE_CONTENT),
        ("Administrator", None, status.HTTP_200_OK),
        ("Administrator", "System administrator", status.HTTP_200_OK),
    ],
)
async def test_post_roles(
    client: AsyncClient,
    name: str,
    description: str | None,
    status_code: int,
) -> None:
    response = await client.post(
        "/api/roles/",
        json={
            "name": name,
            "description": description,
        },
    )

    assert response.status_code == status_code

    if status_code == status.HTTP_200_OK:
        role_id = response.json()["id"]

        response = await client.get(f"/api/roles/{role_id}/")
        assert response.status_code == status.HTTP_200_OK

        result = response.json()
        assert result["id"] == role_id
        assert result["name"] == name
        assert result["description"] == description


async def test_put_roles_wrong_body(client: AsyncClient) -> None:
    role = await factories.RoleModelFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/",
        json={
            "name": None,
            "description": None,
        },
    )

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT


async def test_put_roles_not_exist(client: AsyncClient) -> None:
    response = await client.put(
        "/api/roles/999/",
        json={
            "name": "Administrator",
            "description": "System administrator",
        },
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.parametrize(
    ("name", "description"),
    [
        ("Moderator", None),
        ("Moderator", "Forum moderator"),
    ],
)
async def test_put_roles(
    client: AsyncClient,
    name: str,
    description: str | None,
) -> None:
    role = await factories.RoleModelFactory.create_async()

    response = await client.put(
        f"/api/roles/{role.id}/",
        json={
            "name": name,
            "description": description,
        },
    )

    assert response.status_code == status.HTTP_200_OK

    role_id = response.json()["id"]

    response = await client.get(f"/api/roles/{role_id}/")
    assert response.status_code == status.HTTP_200_OK

    result = response.json()
    assert result["name"] == name
    assert result["description"] == description


async def test_post_roles_duplicate_name(client: AsyncClient) -> None:
    await factories.RoleModelFactory.create_async(name="Administrator")

    response = await client.post(
        "/api/roles/",
        json={
            "name": "Administrator",
            "description": "Duplicate",
        },
    )

    assert response.status_code == status.HTTP_409_CONFLICT