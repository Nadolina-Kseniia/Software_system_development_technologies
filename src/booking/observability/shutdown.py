"""Graceful shutdown handler."""

import asyncio

import structlog
import uvicorn

logger = structlog.get_logger()


class GracefulShutdownServer(uvicorn.Server):
    def install_signal_handlers(self) -> None:
        # Do not install uvicorn's default signal handlers
        pass

    async def handle_exit(self, sig: int, frame) -> None:
        # 1. Mark as not ready
        logger.info("shutdown_started", signal=sig)
        self.app.state.is_shutting_down = True

        # 2. Wait 3 seconds for load balancer to notice
        await asyncio.sleep(3)

        # 3. Tell uvicorn to shut down (waits for active requests)
        logger.info("shutdown_waiting_for_requests")
        await super().handle_exit(sig, frame)
