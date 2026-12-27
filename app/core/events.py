"""Tiny thread-safe pub/sub used for the dashboard's live activity feed.

Publishers (indexer, watcher) run in plain threads. Subscribers are async
generators serving Server-Sent Events, so each subscriber owns an
asyncio.Queue and publish() hands events over with call_soon_threadsafe.
"""
import asyncio
import threading
from collections import deque
from datetime import datetime, timezone


class EventBus:
    def __init__(self, history: int = 50) -> None:
        self._lock = threading.Lock()
        self._subscribers: set[tuple[asyncio.AbstractEventLoop, asyncio.Queue]] = set()
        self.history: deque[dict] = deque(maxlen=history)

    def publish(self, type: str, **data) -> dict:
        """Called from any thread. Stores the event and wakes every subscriber."""
        event = {"type": type, "time": datetime.now(timezone.utc).isoformat(), **data}
        with self._lock:
            self.history.append(event)
            subscribers = list(self._subscribers)
        for loop, queue in subscribers:
            try:
                loop.call_soon_threadsafe(queue.put_nowait, event)
            except RuntimeError:          # that loop is closed (client gone, shutdown)
                pass
        return event

    def subscribe(self):
        """Called from the event loop. Returns (queue, token, backlog)."""
        loop = asyncio.get_running_loop()
        queue: asyncio.Queue = asyncio.Queue()
        token = (loop, queue)
        with self._lock:
            self._subscribers.add(token)
            backlog = list(self.history)  # snapshot taken under the same lock: no gap, no duplicate
        return queue, token, backlog

    def unsubscribe(self, token) -> None:
        with self._lock:
            self._subscribers.discard(token)