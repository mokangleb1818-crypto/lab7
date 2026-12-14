import os
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status

from app.models import ItemCreate, ItemRead
from app.repository import ItemRepository

app = FastAPI(title="Secure Items API", version="1.0.0")


def get_repository() -> ItemRepository:
    return ItemRepository()


Repository = Annotated[ItemRepository, Depends(get_repository)]


def verify_write_token(x_api_token: Annotated[str | None, Header()] = None) -> None:
    expected_token = os.getenv("APP_API_TOKEN")
    if expected_token and x_api_token != expected_token:
        raise HTTPException(status_code=401, detail="Invalid API token")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/items", response_model=ItemRead, status_code=status.HTTP_201_CREATED,
          dependencies=[Depends(verify_write_token)])
def create_item(payload: ItemCreate, repository: Repository) -> dict:
    return repository.create(payload.model_dump())


@app.get("/items/search", response_model=list[ItemRead])
def search_items(q: str = Query(min_length=1, max_length=100), repository: Repository = Depends(get_repository)) -> list[dict]:
    return repository.search(q)


@app.get("/items/{item_id}", response_model=ItemRead)
def get_item(item_id: int, repository: Repository) -> dict:
    item = repository.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.get("/items", response_model=list[ItemRead])
def list_items(
    repository: Repository,
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[dict]:
    return repository.list(limit, offset)


@app.put("/items/{item_id}", response_model=ItemRead, dependencies=[Depends(verify_write_token)])
def update_item(item_id: int, payload: ItemCreate, repository: Repository) -> dict:
    item = repository.update(item_id, payload.model_dump())
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT,
            dependencies=[Depends(verify_write_token)])
def delete_item(item_id: int, repository: Repository) -> None:
    if not repository.delete(item_id):
        raise HTTPException(status_code=404, detail="Item not found")
