"""SEC-T922-02 (T927): local-server tests must never send a request, or its fake token, to a developer's proxy.

urllib's default ``ProxyHandler`` (kept by every opener of ``scripts/publish-release.py`` and ``scripts/sync-wiki.py``)
reads ``http_proxy``/``https_proxy`` and asks ``proxy_bypass`` at request time, which on Linux reads ``no_proxy`` from
the environment then. Setting both spellings for the whole test makes every lookup bypass the loopback addresses,
whatever the developer's shell sets; the previous values come back at cleanup.
"""
from __future__ import annotations

import os
import unittest
from unittest import mock

LOOPBACK_NO_PROXY = "127.0.0.1,localhost"


def bypass_proxies_for_loopback(test: unittest.TestCase) -> None:
    """For the rest of ``test``: ``no_proxy``/``NO_PROXY`` cover 127.0.0.1, so no request to it goes to a proxy."""
    patcher = mock.patch.dict(os.environ, {"no_proxy": LOOPBACK_NO_PROXY, "NO_PROXY": LOOPBACK_NO_PROXY})
    patcher.start()
    test.addCleanup(patcher.stop)
