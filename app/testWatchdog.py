from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler
import time, threading

class MyHandler(FileSystemEventHandler):

    def on_created(self, event):
        print("Created:", event.src_path)

    def on_modified(self, event):
        print("Modified:", event.src_path)

    def on_deleted(self, event):
        print("Deleted:", event.src_path)

    def on_moved(self, event):
        print("Moved:", event.src_path, "->", event.dest_path)

    # def on_any_event(self, event):
    #         print("Event type:", event.event_type)
    #         print("File path:", event.src_path)
    #         print("Is directory:", event.is_directory)
    #         print("----------------------")

class Handler(FileSystemEventHandler):
    def __init__(self):
        self.pending = {}                    # rel path -> time of last event
        self.lock = threading.Lock()

    def on_any_event(self, event):
        print("Event type:", event.event_type)
        print("File path:", event.src_path)
        print("Is directory:", event.is_directory)
        print("----------------------")

observer = Observer()
observer.schedule(Handler(), "./p1/test/", recursive=True)

observer.start()
try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    observer.stop()

observer.join()

