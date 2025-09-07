import os
import logging
from tempfile import NamedTemporaryFile
from flask import Flask, jsonify, request


app = Flask(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[
        logging.StreamHandler(),
        logging.FileHandler("app.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger("simple-app")
MAX_BODY_BYTES = 4096  # basic guardrail


@app.get("/")
def index():
    return "OK", 200


@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.post("/shutdown")
def shutdown():
    """Minimal shutdown request handler.
    - On success: returns {message: "shutting down computer"} and creates shutdown.flag
    - On error: returns {message: "trouble connecting to computer"}
    """
    try:
        # Basic size guard; avoid large payloads
        content_length = request.content_length or 0
        if content_length and content_length > MAX_BODY_BYTES:
            logger.warning("Request too large: %s bytes", content_length)
            return jsonify({"message": "trouble connecting to computer"}), 200

        payload = request.get_json(force=True, silent=True) or {}
        logger.info("/shutdown request: %s", payload)

        # Create flag atomically: write temp file then move to target
        base_dir = os.path.dirname(__file__) or "."
        flag_path = os.path.join(base_dir, "shutdown.flag")
        # Idempotency: if a recent flag exists, treat as success
        try:
            if os.path.exists(flag_path):
                try:
                    with open(flag_path, "a", encoding="utf-8"):
                        os.utime(flag_path, None)
                except Exception:
                    pass
                logger.info("Flag already exists at %s; treated as success", flag_path)
                return jsonify({"message": "shutting down computer"}), 200
        except Exception as exist_exc:
            logger.warning("Existence check failed: %s", exist_exc)
        try:
            with NamedTemporaryFile("w", delete=False, dir=base_dir, prefix="shutdown.", suffix=".tmp", encoding="utf-8") as tf:
                tf.write("shutdown")
                temp_name = tf.name
            os.replace(temp_name, flag_path)
        except Exception as file_exc:
            logger.exception("Failed to create shutdown flag: %s", file_exc)
            # Best-effort fallback direct write
            try:
                with open(flag_path, "w", encoding="utf-8") as f:
                    f.write("shutdown")
            except Exception as fallback_exc:
                logger.exception("Fallback flag write failed: %s", fallback_exc)
                return jsonify({"message": "trouble connecting to computer"}), 200

        logger.info("Flag created at %s", flag_path)
        return jsonify({"message": "shutting down computer"}), 200
    except Exception as exc:
        logger.exception("Failed to process shutdown request: %s", exc)
        return jsonify({"message": "trouble connecting to computer"}), 200


if __name__ == "__main__":
    # For local testing: python simple_app.py
    port = int(os.getenv("PORT", "8000"))
    app.run(host="0.0.0.0", port=port)


