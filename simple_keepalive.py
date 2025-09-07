import time
import logging
import random
import requests


import os

HEALTH_URL = os.getenv("HEALTH_URL", "https://alexa-secure-shutdown2-2.onrender.com/health")
SLEEP_MIN_SECONDS = int(os.getenv("KEEPALIVE_MIN", "300"))   # 5 minutes
SLEEP_MAX_SECONDS = int(os.getenv("KEEPALIVE_MAX", "600"))   # 10 minutes

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("keepalive.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("simple-keepalive")


def main() -> None:
    session = requests.Session()
    backoff = 5
    while True:
        try:
            resp = session.get(HEALTH_URL, timeout=10)
            logger.info("GET %s -> %s", HEALTH_URL, resp.status_code)
            backoff = 5  # reset backoff on success
        except Exception as exc:
            logger.exception("Keepalive failed: %s", exc)
            # brief backoff retry once
            try:
                time.sleep(backoff)
                resp2 = session.get(HEALTH_URL, timeout=10)
                logger.info("Retry GET %s -> %s", HEALTH_URL, resp2.status_code)
            except Exception as exc2:
                logger.exception("Retry failed: %s", exc2)
            backoff = min(backoff * 2, 60)
        # jittered sleep
        low = min(SLEEP_MIN_SECONDS, SLEEP_MAX_SECONDS)
        high = max(SLEEP_MIN_SECONDS, SLEEP_MAX_SECONDS)
        delay = random.uniform(low, high)
        time.sleep(delay)


if __name__ == "__main__":
    main()


