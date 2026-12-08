import uuid
from typing import Any

from fastapi import APIRouter, HTTPException
from sqlmodel import col, func, select

from app.api.deps import CurrentUser, SessionDep
from app.models import Item, ItemCreate, ItemPublic, ItemsPublic, ItemUpdate, Message

router = APIRouter(prefix="/items", tags=["items"])


def _get_items_response(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    is_deleted: bool,
    skip: int = 0,
    limit: int = 100,
) -> ItemsPublic:
    filters = [Item.is_deleted == is_deleted]
    if not current_user.is_superuser:
        filters.append(Item.owner_id == current_user.id)

    count_statement = select(func.count()).select_from(Item).where(*filters)
    count = session.exec(count_statement).one()
    statement = (
        select(Item)
        .where(*filters)
        .order_by(col(Item.created_at).desc())
        .offset(skip)
        .limit(limit)
    )
    items = session.exec(statement).all()
    return ItemsPublic(
        data=[ItemPublic.model_validate(item) for item in items], count=count
    )


def _get_item(
    *, session: SessionDep, current_user: CurrentUser, id: uuid.UUID, is_deleted: bool
) -> Item:
    item = session.get(Item, id)
    if not item or item.is_deleted != is_deleted:
        raise HTTPException(status_code=404, detail="Item not found")
    if not current_user.is_superuser and item.owner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not enough permissions")
    return item


@router.get("/", response_model=ItemsPublic)
def read_items(
    session: SessionDep, current_user: CurrentUser, skip: int = 0, limit: int = 100
) -> Any:
    """
    Retrieve items.
    """
    return _get_items_response(
        session=session,
        current_user=current_user,
        is_deleted=False,
        skip=skip,
        limit=limit,
    )


@router.get("/recycle-bin", response_model=ItemsPublic)
def read_recycle_bin(
    session: SessionDep,
    current_user: CurrentUser,
    skip: int = 0,
    limit: int = 100,
) -> ItemsPublic:
    """
    Retrieve deleted items.
    """
    return _get_items_response(
        session=session,
        current_user=current_user,
        is_deleted=True,
        skip=skip,
        limit=limit,
    )


@router.get("/{id}", response_model=ItemPublic)
def read_item(session: SessionDep, current_user: CurrentUser, id: uuid.UUID) -> Any:
    """
    Get item by ID.
    """
    return _get_item(
        session=session, current_user=current_user, id=id, is_deleted=False
    )


@router.post("/", response_model=ItemPublic)
def create_item(
    *, session: SessionDep, current_user: CurrentUser, item_in: ItemCreate
) -> Any:
    """
    Create new item.
    """
    item = Item.model_validate(item_in, update={"owner_id": current_user.id})
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.put("/{id}", response_model=ItemPublic)
def update_item(
    *,
    session: SessionDep,
    current_user: CurrentUser,
    id: uuid.UUID,
    item_in: ItemUpdate,
) -> Any:
    """
    Update an item.
    """
    item = _get_item(
        session=session, current_user=current_user, id=id, is_deleted=False
    )
    update_dict = item_in.model_dump(exclude_unset=True)
    item.sqlmodel_update(update_dict)
    session.add(item)
    session.commit()
    session.refresh(item)
    return item


@router.delete("/{id}")
def delete_item(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    """
    Delete an item.
    """
    item = _get_item(
        session=session, current_user=current_user, id=id, is_deleted=False
    )
    item.is_deleted = True
    session.add(item)
    session.commit()
    return Message(message="Item deleted successfully")


@router.post("/{id}/restore")
def restore_item(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    """
    Restore an item from the recycle bin.
    """
    item = _get_item(session=session, current_user=current_user, id=id, is_deleted=True)
    item.is_deleted = False
    session.add(item)
    session.commit()
    return Message(message="Item restored successfully")


@router.delete("/{id}/permanent")
def permanently_delete_item(
    session: SessionDep, current_user: CurrentUser, id: uuid.UUID
) -> Message:
    """
    Permanently delete an item from the recycle bin.
    """
    item = _get_item(session=session, current_user=current_user, id=id, is_deleted=True)
    session.delete(item)
    session.commit()
    return Message(message="Item permanently deleted successfully")
