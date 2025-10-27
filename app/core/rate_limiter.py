import logging
from fastapi import FastAPI, Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from redis.asyncio import Redis
from redis.exceptions import RedisError
from app.core.config import settings

logger = logging.getLogger("rate_limiter")

redis = Redis.from_url(
    settings.get_redis_url(),
    decode_responses=True,
    encoding="utf-8",
    socket_timeout=2,
    socket_connect_timeout=2,
)


class RateLimitMiddleware(BaseHTTPMiddleware):
    """
    Middleware for limiting requests globally.
    The limit and period can be configured via settings.GLOBAL_RATE_LIMIT.
    """

    def __init__(self, app: FastAPI):
        super().__init__(app)
        self.limit, self.period = settings.GLOBAL_RATE_LIMIT

    async def dispatch(self, request: Request, call_next):
        client_ip = request.client.host or "unknown"
        path_key = request.url.path.replace("/", "_")
        key = f"rate:{client_ip}:{path_key}"

        try:
            count = await redis.incr(key)
            if count == 1:
                await redis.expire(key, self.period)

            if count > self.limit:
                ttl = await redis.ttl(key)
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Try again in {ttl} seconds."
                )

        except RedisError as e:
            logger.warning(f"Redis error in rate limiter: {e}")

        response = await call_next(request)
        return response