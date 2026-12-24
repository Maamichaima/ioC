from time import sleep, monotonic
from datetime import datetime
from os.path import exists
from .scanner import scan_project, is_ignored
import threading

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class Watcher:
    def __init__(self, root, indexer):
        self.pending = {}
        self.snapshot = {}
        self.delay = 1.0
        self.root = root
        self.indexer = indexer

    def on_event(self, event):
        # if is_ignored(path):
        #     return
        with self.lock:
            self.pending[event.src_path] = {"event": event, "last_event": monotonic()}

    # 1b. polling fallback (runs every N seconds)
    def poll(self):
        current = scan_project(self.root)             # {path: (mtime, size)}
        for path in current:
            if self.snapshot.get(path) != current[path]:
                self.on_event(path, "changed")       # new or modified
        for path in self.snapshot:
            if path not in current:
                self.on_event(path, "deleted")
        self.snapshot = current

    def worker(self):
        while True:
            sleep(0.2)
            now = monotonic()
            with self.lock:
                ready = [p for p, v in self.pending.items()
                        if now - v["last_event"] > self.delay]
                batch = {p: self.pending.pop(p)["event"] for p in ready}   # 1. take only the settled paths
            for path, event in batch.items():                              # 2. process outside the lock
                print(f"path: {path}, event: {event}")
                # if event.event_type == "created" or event.event_type == "modified":
                #     self.indexer.sync_file(path)
                # if event.event_type == "deleted" or not exists(path):
                #     self.indexer.delete_file(path)
                # else:
                #     self.indexer.sync_file(path)

    def start(self):
            self.lock = threading.Lock()
            # self.snapshot = scan_project(self.root)       # baseline for polling
    
            observer = Observer()
            observer.schedule(Handler(self), self.root, recursive=True)
            observer.start()
    
            # threading.Thread(target=self.poll_loop, daemon=True).start()   # poll -> on_event
            threading.Thread(target=self.worker, daemon=True).start()      # on_event -> indexer
    
    # 3. the polling loop
    def poll_loop(self):
        while True:
            sleep(10)
            self.poll()


class Handler(FileSystemEventHandler):
    def __init__(self, watcher):
        self.watcher = watcher

    def on_created(self, event):
        if not event.is_directory:
            self.watcher.on_event(event)

    def on_modified(self, event):
        if not event.is_directory:
            self.watcher.on_event(event)

    def on_deleted(self, event):
        self.watcher.on_event(event)

    def on_moved(self, event):
        self.watcher.on_event(event)
