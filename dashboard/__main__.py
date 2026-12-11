"""Run the development server with the next-available-port rule.

The preferred port (PORT env, default 5000) is a preference, not a
demand: probe-bind upward from it (10 attempts), start on the first
free port, and log the actual URL loudly when it differs. Never fail
startup on a taken port and never kill whatever holds it.
"""

from __future__ import annotations

import os
import socket
import sys

from . import create_app


def find_available_port(preferred: int, attempts: int = 10) -> int:
    for offset in range(attempts):
        port = preferred + offset
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            try:
                probe.bind(("127.0.0.1", port))
            except OSError:
                continue
            return port
    raise RuntimeError(
        f"No free port in {preferred}-{preferred + attempts - 1}."
    )


def main() -> None:
    preferred = int(os.environ.get("PORT", "5000"))
    port = find_available_port(preferred)
    if port != preferred:
        print(
            f"NOTE: port {preferred} is taken; using {port} instead.",
            file=sys.stderr,
        )
    print(f"Serving at http://127.0.0.1:{port}/", file=sys.stderr)
    app = create_app()
    app.run(host="127.0.0.1", port=port)


if __name__ == "__main__":
    main()
