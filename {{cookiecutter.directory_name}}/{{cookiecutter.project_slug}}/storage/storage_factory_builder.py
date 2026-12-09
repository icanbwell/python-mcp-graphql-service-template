import os
from collections.abc import Mapping

from oidcauthlib.storage.storage_factory import StorageFactory
from oidcauthlib.storage.storage_factory_creator import StorageFactoryCreator
from oidcauthlib.utilities.environment.oidc_environment_variables import (
    OidcEnvironmentVariables,
)

from {{cookiecutter.project_slug}}.storage.cache_namespace import CacheNamespace
from {{cookiecutter.project_slug}}.storage.cache_to_collection_mapper import (
    ServiceCacheToCollectionMapper,
)


def default_collection_names() -> dict[str, str]:
    """Collection name for each namespace, overridable per environment."""
    return {
        CacheNamespace.EXAMPLE_CACHE: os.environ.get(
            "EXAMPLE_CACHE_COLLECTION", "example_cache"
        ),
    }


def create_storage_factory(
    *,
    environment_variables: OidcEnvironmentVariables | None = None,
    collection_names: Mapping[str, str] | None = None,
) -> StorageFactory:
    """Build the `StorageFactory` for the backend named by ``CACHE_PROVIDER``.

    ``mongodb`` (the default) and ``memory`` are supported; ``redis`` raises
    `NotImplementedError` until oidcauthlib supports it. Callers depend on
    `StorageFactory` and `key_value.aio.stores.base.BaseStore` only, so switching
    backend is a configuration change.

    Mongo is configured with ``MONGO_URL``, ``MONGO_DB_NAME``,
    ``MONGO_DB_USERNAME`` and ``MONGO_DB_PASSWORD``. The Mongo client is created
    lazily on the first `get_store` call, so building the factory never connects.
    """
    environment = environment_variables or OidcEnvironmentVariables()
    mapper = ServiceCacheToCollectionMapper(
        environment_variables=environment,
        collection_names=(
            default_collection_names() if collection_names is None else collection_names
        ),
    )
    return StorageFactoryCreator(
        environment_variables=environment,
        cache_to_collection_mapper=mapper,
    ).create_storage_factory()
