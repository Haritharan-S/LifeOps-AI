import hmac
import logging
import os
import threading
import time
from collections import defaultdict, deque

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

logger = logging.getLogger(__name__)

bearer_scheme = HTTPBearer(auto_error=False)


def is_production() -> bool:
    app_env = os.getenv("APP_ENV", "").strip().lower()
    on_render = os.getenv("RENDER", "").strip().lower() == "true"
    return app_env == "production" or on_render


def get_api_key() -> str:
    return os.getenv("API_KEY", "").strip()


def validate_security_config() -> None:
    """Fail fast in production when API_KEY is missing."""
    configured_key = get_api_key()

    if is_production() and not configured_key:
        raise RuntimeError(
            "API_KEY must be set when running in production "
            "(APP_ENV=production or RENDER=true)."
        )

    if not configured_key:
        logger.warning(
            "API_KEY is not set; authentication is disabled for local development."
        )


def verify_api_key(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
) -> None:
    """Verify Authorization: Bearer <API_KEY> using constant-time comparison."""
    configured_key = get_api_key()

    if not configured_key:
        if is_production():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or missing API key",
                headers={"WWW-Authenticate": "Bearer"},
            )
        return

    if (
        credentials is None
        or credentials.scheme.lower() != "bearer"
        or not hmac.compare_digest(credentials.credentials, configured_key)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key",
            headers={"WWW-Authenticate": "Bearer"},
        )


class InMemoryRateLimiter:
    """Lightweight sliding-window rate limiter for single-instance demos.

    NOTE: In-memory state is NOT shared across multiple workers or instances.
    Use a shared store (e.g. Redis) or API gateway rate limiting for
    multi-instance production deployments.
    """

    def __init__(self) -> None:
        self._hits: dict[tuple[str, str], deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def _get_limits(self) -> tuple[int, int]:
        max_requests = int(os.getenv("RATE_LIMIT_MAX_REQUESTS", "20"))
        window_seconds = int(os.getenv("RATE_LIMIT_WINDOW_SECONDS", "60"))
        return max(1, max_requests), max(1, window_seconds)

    def check(self, client_key: str, route_key: str) -> None:
        max_requests, window_seconds = self._get_limits()
        now = time.monotonic()
        cutoff = now - window_seconds
        bucket_key = (client_key, route_key)

        with self._lock:
            if len(self._hits) > 1024:
                expired_keys = [
                    key
                    for key, timestamps in self._hits.items()
                    if not timestamps or timestamps[-1] <= cutoff
                ]
                for key in expired_keys:
                    del self._hits[key]

            timestamps = self._hits[bucket_key]
            while timestamps and timestamps[0] <= cutoff:
                timestamps.popleft()

            if len(timestamps) >= max_requests:
                retry_after = max(1, int(window_seconds - (now - timestamps[0])) + 1)
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Too many requests. Please try again later.",
                    headers={"Retry-After": str(retry_after)},
                )

            timestamps.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


source_rate_limiter = InMemoryRateLimiter()


def _get_client_identifier(request: Request) -> str:
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()

    if request.client and request.client.host:
        return request.client.host

    return "unknown"


def rate_limit_sources(request: Request) -> None:
    """Rate limit expensive extraction endpoints under /sources."""
    client_id = _get_client_identifier(request)
    route_key = f"{request.method}:{request.url.path}"
    source_rate_limiter.check(client_id, route_key)
