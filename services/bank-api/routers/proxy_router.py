from fastapi import APIRouter, Request, Response, HTTPException
import httpx
import logging

logger = logging.getLogger("rage.proxy")
CORE_URL = "http://localhost:8001"

def create_proxy_router(prefix: str, tags: list = None):
    """
    Creates a router that proxies all requests to the rage Core service.
    """
    router = APIRouter(tags=tags or ["rage Core Proxy"])

    @router.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS"])
    async def proxy_request(request: Request, path: str):
        target_url = f"{CORE_URL}/{prefix}/{path}"
        
        # Log proxy attempt
        logger.info(f"🔄 Proxying {request.method} {target_url}")

        async with httpx.AsyncClient() as client:
            try:
                # Forward Headers (exclude host to avoid conflicts)
                headers = dict(request.headers)
                headers.pop("host", None)
                headers.pop("content-length", None)
                
                # Get body
                body = await request.body()

                # Execute Request
                response = await client.request(
                    method=request.method,
                    url=target_url,
                    headers=headers,
                    content=body,
                    params=request.query_params,
                    timeout=10.0
                )

                # Return Response
                return Response(
                    content=response.content,
                    status_code=response.status_code,
                    headers=dict(response.headers)
                )

            except httpx.ConnectError:
                logger.error(f"❌ rage Core Unreachable at {CORE_URL}")
                raise HTTPException(status_code=503, detail="rageGuard Core Service Unavailable")
            except Exception as e:
                logger.error(f"❌ Proxy Error: {str(e)}")
                raise HTTPException(status_code=500, detail="Internal Proxy Error")

    return router
