"""Bounded retry of idempotent live GitHub GET transport only."""
from http.client import IncompleteRead, RemoteDisconnected
import time

TRANSIENT = (RemoteDisconnected, IncompleteRead, ConnectionResetError,
             ConnectionAbortedError, BrokenPipeError, TimeoutError)
DELAYS = (0.25, 0.5)


def retry_get(get, path, *, sleep=time.sleep):
    for delay in (*DELAYS, None):
        try:
            return get(path)
        except TRANSIENT:
            if delay is None:
                raise
            sleep(delay)
