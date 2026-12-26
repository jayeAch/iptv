#!/usr/bin/env python3
"""Run a script with automatic retries on transient urllib failures.

Usage: python retry_fetch.py filter_m3u.py [args...]
"""
import random
import runpy
import sys
import time
import urllib.error
import urllib.request

TRIES = 6
RETRY_CODES = {429, 500, 502, 503, 504}
_open = urllib.request.OpenerDirector.open


def open_with_retry(self, fullurl, *args, **kwargs):
    url = getattr(fullurl, "full_url", fullurl)
    for attempt in range(1, TRIES + 1):
        try:
            return _open(self, fullurl, *args, **kwargs)
        except urllib.error.HTTPError as e:
            if e.code not in RETRY_CODES or attempt == TRIES:
                raise
            reason = f"HTTP {e.code}"
        except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
            if attempt == TRIES:
                raise
            reason = str(e)
        delay = min(5 * 2 ** (attempt - 1), 60) + random.uniform(0, 3)
        print(f"retry {attempt}/{TRIES - 1} in {delay:.0f}s ({reason}): {url}",
              file=sys.stderr, flush=True)
        time.sleep(delay)


if __name__ == "__main__":
    urllib.request.OpenerDirector.open = open_with_retry
    sys.argv = sys.argv[1:]
    runpy.run_path(sys.argv[0], run_name="__main__")
