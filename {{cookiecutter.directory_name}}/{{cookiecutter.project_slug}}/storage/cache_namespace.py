from enum import Enum


class CacheNamespace(str, Enum):
    """Backend-agnostic names for the key-value stores this service uses.

    A namespace is a logical grouping. The configured backend decides how it is
    stored (a Mongo collection, a Redis keyspace, an in-memory dict), so adding a
    namespace here never ties callers to one datastore.

    Keys written to a namespace must include the tenant, for example
    ``tenant:<tenantId>:<entity>:<entityId>``, so that one tenant can never read
    another tenant's entries.
    """

    EXAMPLE_CACHE = "example_cache"
