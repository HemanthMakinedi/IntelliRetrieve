import logging
import sys
import time
from contextlib import contextmanager

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger("IntelliRetrieve")

@contextmanager
def log_execution_time(stage_name: str):
    """Context manager to measure and log execution latency for a RAG stage."""
    start_time = time.perf_counter()
    logger.info(f"Starting stage: {stage_name}")
    try:
        yield
    finally:
        elapsed = (time.perf_counter() - start_time) * 1000.0
        logger.info(f"Completed stage: {stage_name} in {elapsed:.2f} ms")
