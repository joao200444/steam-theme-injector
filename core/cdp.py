import asyncio
import json


class Session:
    def __init__(self, ws, on_event):
        self.ws = ws
        self.on_event = on_event
        self.counter = 0
        self.pending = {}
        self.reader = None
        self.closed = asyncio.Event()

    def start(self):
        self.reader = asyncio.create_task(self.read_loop())

    async def read_loop(self):
        try:
            async for raw in self.ws:
                message = json.loads(raw)
                if "id" in message:
                    future = self.pending.pop(message["id"], None)
                    if future and not future.done():
                        future.set_result(message.get("result", {}))
                else:
                    self.on_event(message)
        except Exception:
            pass
        finally:
            for future in self.pending.values():
                if not future.done():
                    future.set_exception(ConnectionError("closed"))
            self.pending.clear()
            self.closed.set()

    async def call(self, method, params=None):
        self.counter += 1
        call_id = self.counter
        future = asyncio.get_running_loop().create_future()
        self.pending[call_id] = future
        await self.ws.send(json.dumps({"id": call_id, "method": method, "params": params or {}}))
        return await future
