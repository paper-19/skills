import os
import threading
import time

last_progress = time.time()


def beat():
    global last_progress
    last_progress = time.time()


def watch(limit_s=300):
    while True:
        time.sleep(5)
        if time.time() - last_progress > limit_s:
            print("no progress for 5 minutes, exiting", flush=True)
            os._exit(3)


threading.Thread(target=watch, daemon=True).start()
