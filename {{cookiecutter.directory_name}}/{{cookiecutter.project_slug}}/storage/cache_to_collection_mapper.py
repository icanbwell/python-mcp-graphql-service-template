from collections.abc import Mapping
from typing import override

from oidcauthlib.storage.cache_to_collection_mapper import CacheToCollectionMapper
from oidcauthlib.utilities.environment.oidc_environment_variables import (
    OidcEnvironmentVariables,
)


class ServiceCacheToCollectionMapper(CacheToCollectionMapper):
    """Maps this service's cache namespaces to Mongo collection names.

    Only the Mongo backend uses the mapping. A namespace with no entry falls back
    to oidcauthlib's own mapping, and `MongoStoreFactory.get_store` raises
    `ValueError` if that has none either.
    """

    def __init__(
        self,
        *,
        environment_variables: OidcEnvironmentVariables,
        collection_names: Mapping[str, str],
    ) -> None:
        super().__init__(environment_variables=environment_variables)
        self._collection_names = dict(collection_names)

    @override
    def get_collection_for_cache(self, *, cache_name: str) -> str | None:
        return self._collection_names.get(
            cache_name
        ) or super().get_collection_for_cache(cache_name=cache_name)
