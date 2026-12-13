"""Bound API bodies before multipart parsing, including streamed requests."""

from fastapi.responses import JSONResponse


class RequestLimit:
    def __init__(self, app, maximum=11 * 1024**2):
        self.app = app
        self.maximum = maximum

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http" or not scope["path"].startswith("/api/"):
            return await self.app(scope, receive, send)
        headers = dict(scope["headers"])
        length = headers.get(b"content-length", b"0")
        if not length.isdigit() or len(length) > 20:
            return await JSONResponse(
                {"detail": "So‘rov hajmi noto‘g‘ri."}, status_code=400
            )(scope, receive, send)
        if int(length) > self.maximum:
            return await self.reject(scope, receive, send)
        messages = []
        size = 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            size += len(message.get("body", b""))
            if size > self.maximum:
                return await self.reject(scope, receive, send)
            messages.append(message)
            if not message.get("more_body", False):
                break
        iterator = iter(messages)

        async def replay():
            message = next(iterator, None)
            return message if message is not None else await receive()

        await self.app(scope, replay, send)

    async def reject(self, scope, receive, send):
        await JSONResponse({"detail": "Fayl hajmi 10 MB dan oshdi."}, status_code=413)(
            scope, receive, send
        )
