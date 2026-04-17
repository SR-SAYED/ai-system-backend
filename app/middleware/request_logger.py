import time
from starlette.middleware.base import BaseHTTPMiddleware
from fastapi import Request
from app.core.logger import logger


class RequestLogger(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        start = time.time()

        ip = request.client.host
        method = request.method
        path = request.url.path

        try:
            response = await call_next(request)

            logger.info(
                f"REQ | {method} {path} | IP={ip} | STATUS={response.status_code} | TIME={round(time.time()-start,2)}s"
            )

            return response

        except Exception as e:

            logger.error(
                f"ERROR | {method} {path} | IP={ip} | {str(e)}"
            )

            raise
