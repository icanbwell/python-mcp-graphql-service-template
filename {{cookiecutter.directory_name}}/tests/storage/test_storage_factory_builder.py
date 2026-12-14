from typing import Any

import pytest
from key_value.aio.stores.base import BaseStore
from key_value.aio.stores.memory import MemoryStore
from oidcauthlib.storage.memory_storage_factory import MemoryStorageFactory
from oidcauthlib.storage.mongo_storage_factory import MongoStoreFactory
from oidcauthlib.storage.storage_factory import StorageFactory

from {{cookiecutter.project_slug}}.storage.cache_namespace import CacheNamespace
from {{cookiecutter.project_slug}}.storage.storage_factory_builder import (
    create_storage_factory,
)


@pytest.mark.parametrize(
    ("provider", "expected_type"),
    [
        ("memory", MemoryStorageFactory),
        ("MEMORY", MemoryStorageFactory),
        ("mongodb", MongoStoreFactory),
    ],
)
def test_cache_provider_selects_backend(
    monkeypatch: pytest.MonkeyPatch, provider: str, expected_type: type[Any]
) -> None:
    monkeypatch.setenv("CACHE_PROVIDER", provider)

    factory: StorageFactory = create_storage_factory()

    assert isinstance(factory, expected_type)


def test_mongodb_is_the_default_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("CACHE_PROVIDER", raising=False)

    assert isinstance(create_storage_factory(), MongoStoreFactory)


@pytest.mark.parametrize(
    ("provider", "expected_error"),
    [("redis", NotImplementedError), ("nonsense", ValueError)],
)
def test_unsupported_provider_fails_fast(
    monkeypatch: pytest.MonkeyPatch, provider: str, expected_error: type[Exception]
) -> None:
    monkeypatch.setenv("CACHE_PROVIDER", provider)

    with pytest.raises(expected_error):
        create_storage_factory()


def test_mongo_store_for_unmapped_namespace_is_rejected(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CACHE_PROVIDER", "mongodb")
    monkeypatch.setenv("MONGO_URL", "mongodb://localhost:27017")
    monkeypatch.setenv("MONGO_DB_NAME", "test")
    factory = create_storage_factory(collection_names={})

    with pytest.raises(ValueError, match="No collection mapping"):
        factory.get_store(CacheNamespace.EXAMPLE_CACHE)


async def test_memory_store_round_trips_and_is_shared_per_namespace(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("CACHE_PROVIDER", "memory")
    factory = create_storage_factory()

    store: BaseStore = factory.get_store(CacheNamespace.EXAMPLE_CACHE)
    await store.put(key="tenant:t1:item:1", value={"name": "synthetic"})

    assert isinstance(store, MemoryStore)
    assert factory.get_store(CacheNamespace.EXAMPLE_CACHE) is store
    assert await store.get(key="tenant:t1:item:1") == {"name": "synthetic"}
    assert await store.get(key="tenant:t2:item:1") is None
