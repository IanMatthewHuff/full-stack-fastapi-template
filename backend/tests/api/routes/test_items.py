import uuid
from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app import crud
from app.core.config import settings
from app.models import ItemCreate
from tests.utils.item import create_random_item


def create_sorting_items(db: Session) -> dict[str, str]:
    marker = uuid.uuid4().hex
    now = datetime.now(UTC)
    created_at_by_suffix = {
        "alpha": now - timedelta(days=2),
        "bravo": now - timedelta(days=1),
        "charlie": now - timedelta(days=3),
    }
    item_ids: dict[str, str] = {}
    for suffix, created_at in created_at_by_suffix.items():
        item = create_random_item(db)
        item.title = f"{marker}-{suffix}"
        item.created_at = created_at
        db.add(item)
        db.commit()
        db.refresh(item)
        item_ids[suffix] = str(item.id)
    return item_ids


def test_create_item(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"title": "Foo", "description": "Fighters"}
    response = client.post(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == data["title"]
    assert content["description"] == data["description"]
    assert "id" in content
    assert "owner_id" in content


def test_read_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == item.title
    assert content["description"] == item.description
    assert content["id"] == str(item.id)
    assert content["owner_id"] == str(item.owner_id)


def test_read_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.get(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_read_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_read_items(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    create_random_item(db)
    create_random_item(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert len(content["data"]) >= 2


@pytest.mark.parametrize(
    ("params", "expected_suffixes"),
    [
        ({}, ["bravo", "alpha", "charlie"]),
        ({"sort_by": "title", "sort_order": "asc"}, ["alpha", "bravo", "charlie"]),
        ({"sort_by": "title", "sort_order": "desc"}, ["charlie", "bravo", "alpha"]),
        (
            {"sort_by": "created_at", "sort_order": "asc"},
            ["charlie", "alpha", "bravo"],
        ),
        (
            {"sort_by": "created_at", "sort_order": "desc"},
            ["bravo", "alpha", "charlie"],
        ),
    ],
)
def test_read_items_sorting(
    client: TestClient,
    superuser_token_headers: dict[str, str],
    db: Session,
    params: dict[str, str],
    expected_suffixes: list[str],
) -> None:
    item_ids = create_sorting_items(db)
    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=superuser_token_headers,
        params={"limit": 1000, **params},
    )

    assert response.status_code == 200
    items = response.json()["data"]
    returned_ids = [item["id"] for item in items if item["id"] in item_ids.values()]
    assert returned_ids == [item_ids[suffix] for suffix in expected_suffixes]


def test_read_items_only_returns_current_users_items(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    current_user = crud.get_user_by_email(session=db, email=settings.EMAIL_TEST_USER)
    assert current_user is not None
    own_item = crud.create_item(
        session=db,
        item_in=ItemCreate(title="Current user's item"),
        owner_id=current_user.id,
    )
    other_item = create_random_item(db)

    response = client.get(
        f"{settings.API_V1_STR}/items/",
        headers=normal_user_token_headers,
    )

    assert response.status_code == 200
    items = response.json()["data"]
    returned_ids = {item["id"] for item in items}
    assert str(own_item.id) in returned_ids
    assert str(other_item.id) not in returned_ids
    assert all(item["owner_id"] == str(current_user.id) for item in items)


def test_update_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["title"] == data["title"]
    assert content["description"] == data["description"]
    assert content["id"] == str(item.id)
    assert content["owner_id"] == str(item.owner_id)


def test_update_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
        json=data,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_update_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    data = {"title": "Updated title", "description": "Updated description"}
    response = client.put(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
        json=data,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"


def test_delete_item(
    client: TestClient, superuser_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.delete(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 200
    content = response.json()
    assert content["message"] == "Item deleted successfully"


def test_delete_item_not_found(
    client: TestClient, superuser_token_headers: dict[str, str]
) -> None:
    response = client.delete(
        f"{settings.API_V1_STR}/items/{uuid.uuid4()}",
        headers=superuser_token_headers,
    )
    assert response.status_code == 404
    content = response.json()
    assert content["detail"] == "Item not found"


def test_delete_item_not_enough_permissions(
    client: TestClient, normal_user_token_headers: dict[str, str], db: Session
) -> None:
    item = create_random_item(db)
    response = client.delete(
        f"{settings.API_V1_STR}/items/{item.id}",
        headers=normal_user_token_headers,
    )
    assert response.status_code == 403
    content = response.json()
    assert content["detail"] == "Not enough permissions"
