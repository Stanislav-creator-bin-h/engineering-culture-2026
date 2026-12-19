"""Exit zero only when the service answers HTTP 200 at /health."""

import sys
import urllib.error
import urllib.request


def main():
    base = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:8000"
    try:
        with urllib.request.urlopen(base.rstrip("/") + "/health", timeout=3) as response:
            return 0 if response.status == 200 else 1
    except (urllib.error.URLError, TimeoutError, OSError, ValueError):
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
