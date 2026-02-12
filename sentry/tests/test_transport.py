# coding: utf-8
import logging
import socket

import pytest

from sentry_sdk import Client


@pytest.fixture
def make_client():
    """Simplified client factory for socket_options testing."""
    def inner(**kwargs):
        return Client(
            "https://123abc@example.com/123",
            debug=True,
            **kwargs
        )
    return inner


def test_socket_options_valid_list(make_client):
    """Test that socket_options parameter accepts a valid list of tuples."""
    socket_options = [
        (socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1),
        (socket.SOL_TCP, socket.TCP_KEEPINTVL, 10),
        (socket.SOL_TCP, socket.TCP_KEEPCNT, 6),
    ]

    client = make_client(socket_options=socket_options)

    options = client.transport._get_pool_options([])
    assert options["socket_options"] == socket_options


def test_socket_options_none(make_client):
    """Test that socket_options=None is accepted and doesn't break initialization."""
    client = make_client(socket_options=None)

    options = client.transport._get_pool_options([])
    assert options.get("socket_options") is None


def test_socket_options_empty_list(make_client):
    """Test that socket_options can be an empty list."""
    client = make_client(socket_options=[])

    options = client.transport._get_pool_options([])
    assert options["socket_options"] == []


@pytest.mark.parametrize(
    "invalid_value",
    [
        {"socket": "options"},  # dict instead of list
        "invalid",  # string instead of list
        123,  # int instead of list
        (socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1),  # tuple instead of list
    ],
)
def test_socket_options_invalid_format(make_client, caplog, invalid_value):
    """Test that invalid socket_options format is ignored and logs a warning."""
    caplog.set_level(logging.WARNING)
    logger = logging.getLogger("sentry_sdk.errors")
    logger.setLevel(logging.WARNING)
    logger.disabled = False
    logger.propagate = True
    if not logger.handlers:
        logger.addHandler(logging.StreamHandler())

    client = make_client(socket_options=invalid_value)

    # Check that a warning was logged
    assert any(
        "socket_options" in record.message and "unexpected format" in record.message
        for record in caplog.records
    ), f"Expected warning about socket_options format, got: {[r.message for r in caplog.records]}"

    # Check that socket_options was set to None (ignored)
    options = client.transport._get_pool_options([])
    assert options.get("socket_options") is None


def test_socket_options_passed_to_transport(make_client):
    """Test that socket_options is properly passed to the transport layer."""
    socket_options = [
        (socket.SOL_SOCKET, socket.SO_KEEPALIVE, 1),
        (socket.SOL_TCP, socket.TCP_KEEPIDLE, 120),
    ]

    client = make_client(socket_options=socket_options)

    # Verify the options are stored in client options
    assert client.options.get("socket_options") == socket_options

    # Verify they're passed to transport's pool options
    pool_options = client.transport._get_pool_options([])
    assert pool_options["socket_options"] == socket_options
