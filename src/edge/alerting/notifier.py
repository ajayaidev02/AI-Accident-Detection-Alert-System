import logging
import requests
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class Notifier:
    def __init__(self, webhook_url: Optional[str], recipients: List[str]):
        self.webhook_url = webhook_url
        self.recipients = recipients

    def send_alert(self, payload: Dict[str, Any]) -> None:
        if self.webhook_url:
            try:
                requests.post(self.webhook_url, json=payload, timeout=5)
            except Exception as exc:  # pragma: no cover
                logger.warning("Alert dispatch failed: %s", exc)
        logger.info("Alert: %s", payload)
