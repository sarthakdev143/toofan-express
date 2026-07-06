"""Client factory - returns Mock or Real client based on USE_MOCK env var."""
from __future__ import annotations

import os

from toofan_shared.logging import get_logger

log = get_logger(__name__)


def get_client():
    use_mock = os.environ.get("USE_MOCK", "true").lower() == "true"
    if use_mock:
        from app.clients.mock_client import MockClient
        log.debug("client.factory.mock")
        return MockClient()
    else:
        from app.clients.real_client import RealClient
        log.debug("client.factory.real")
        return RealClient()
