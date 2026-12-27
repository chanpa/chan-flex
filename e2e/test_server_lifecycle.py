import socket
from urllib.parse import urlsplit

import pytest


@pytest.fixture(scope="module", autouse=True)
def server_addresses():
    # Start before the app so this check runs after its module teardown,
    # before the next module can freeze the worker's clock.
    addresses = []
    yield addresses
    for address in addresses:
        with pytest.raises(ConnectionRefusedError):
            with socket.create_connection(address, timeout=1):
                pytest.fail("Browser server still accepts connections")


def test_server_stops_at_module_boundary(browser_app, server_addresses):
    url = urlsplit(browser_app["base_url"])
    address = (url.hostname, url.port)
    with socket.create_connection(address, timeout=1):
        server_addresses.append(address)
