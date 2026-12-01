# Copyright 2026 Marimo. All rights reserved.
from __future__ import annotations

import errno
from unittest.mock import Mock, call, patch

import pytest

from marimo._utils.net import find_free_port


def test_find_free_port_skips_excluded_ports_after_busy_port() -> None:
    sock = Mock()
    with patch(
        "marimo._utils.net._bind_sockets",
        side_effect=[OSError(errno.EADDRINUSE, "Address in use"), [sock]],
    ) as bind:
        assert (
            find_free_port(
                8000, attempts=2, addr="127.0.0.1", exclude={8001, 8002}
            )
            == 8003
        )

    assert bind.call_args_list == [
        call(8000, "127.0.0.1"),
        call(8003, "127.0.0.1"),
    ]
    sock.close.assert_called_once()


def test_find_free_port_excluded_final_port_exhausts_search() -> None:
    with (
        patch("marimo._utils.net._bind_sockets") as bind,
        pytest.raises(RuntimeError, match="No more ports available"),
    ):
        find_free_port(65535, exclude={65535})
    bind.assert_not_called()
