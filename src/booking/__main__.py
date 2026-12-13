"""Entry point."""

import asyncio

import uvicorn

from booking.config import get_settings
from booking.observability.shutdown import GracefulShutdownServer


def main() -> None:
    settings = get_settings()
    config = uvicorn.Config(
        "booking.app:create_app",
        factory=True,
        host="0.0.0.0",
        port=settings.port,
        log_config=None,
        timeout_graceful_shutdown=30,
    )
    server = GracefulShutdownServer(config)
    asyncio.run(server.serve())


if __name__ == "__main__":
    main()
