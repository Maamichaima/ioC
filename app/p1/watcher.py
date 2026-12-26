from time import sleep, monotonic
from os.path import exists
from .scanner import scan_project, is_ignored
import threading
import os

from .indexer import Indexer

from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler

class Watcher:
    def __init__(self, root, indexer: Indexer):
        self.pending = {}
        self.snapshot = {}
        self.delay = 1.0
        self.root = root
        self.indexer = indexer
        self.lock = threading.Lock()

    def on_event(self, path, kind):
        rel = os.path.relpath(path, self.root)
        # if is_ignored(rel):
        #     return
        with self.lock:
            print(f"{path} is {kind}")
            self.pending[rel] = {"kind": kind, "last_event": monotonic()}

    # def poll(self):
    #     current = snapshot_files(self.root)
    #     for rel, stat in current.items():
    #         if self.snapshot.get(rel) != stat:
    #             self.on_event(os.path.join(self.root, rel), "changed")
    #     for rel in self.snapshot:
    #         if rel not in current:
    #             self.on_event(os.path.join(self.root, rel), "deleted")
    #     self.snapshot = current

    def worker(self):
        while True:
            sleep(0.2)
            now = monotonic()
            with self.lock:
                ready = [p for p, v in self.pending.items() if now - v["last_event"] > self.delay]
                batch = {p: self.pending.pop(p)["kind"] for p in ready}
            for rel, kind in batch.items():
                try:
                    if kind == "deleted" or not exists(os.path.join(self.root, rel)):
                        self.indexer.delete_file(rel)
                    else:
                        self.indexer.sync_file(rel)
                except Exception as e:
                    print(f"watcher error on {rel}: {e}")

    def start(self):
        # self.snapshot = snapshot_files(self.root)      # baseline for polling

        self.observer = Observer()
        self.observer.schedule(Handler(self), self.root, recursive=True)
        self.observer.start()

        # threading.Thread(target=self.poll_loop, daemon=True).start()
        threading.Thread(target=self.worker, daemon=True).start()
    
    # 3. the polling loop
    # def poll_loop(self):
    #     while True:
    #         sleep(10)
    #         self.poll()


class Handler(FileSystemEventHandler):
    def __init__(self, watcher: Watcher):
        self.watcher = watcher

    def on_created(self, event):
        if not event.is_directory:
            self.watcher.on_event(event.src_path, "changed")

    def on_modified(self, event):
        if not event.is_directory:
            self.watcher.on_event(event.src_path, "changed")

    def on_deleted(self, event):
        if not event.is_directory:
            self.watcher.on_event(event.src_path, "deleted")

    def on_moved(self, event):
        if not event.is_directory:
            self.watcher.on_event(event.src_path, "deleted")
            self.watcher.on_event(event.dest_path, "changed")

# def snapshot_files(root):
#     snap = {}
#     for dirpath, dirnames, filenames in os.walk(root):
#         dirnames[:] = [d for d in dirnames if not is_ignored(os.path.relpath(os.path.join(dirpath, d), root))]
#         for name in filenames:
#             full = os.path.join(dirpath, name)
#             rel = os.path.relpath(full, root)
#             if is_ignored(rel):
#                 continue
#             try:
#                 st = os.stat(full)
#             except FileNotFoundError:
#                 continue
#             snap[rel] = (st.st_mtime, st.st_size)
#     return snap