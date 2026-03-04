
import time
from io import BytesIO
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import boto3
from botocore.exceptions import ClientError
from PIL import Image

from qapilot.utils.config import cfg


class Nova:
    def __init__(
        self,
        *,
        max_attempts: int = 3,
        base_backoff_s: float = 0.75,
        client_kwargs: Optional[Dict[str, Any]] = None,
    ) -> None:
        self._max_attempts = max(1, max_attempts)
        self._base_backoff_s = max(0.0, base_backoff_s)
        self._client_kwargs = client_kwargs or {}
        self._client = boto3.client(
            "bedrock-runtime",
            region_name=cfg.aws_default_region,
            aws_access_key_id=cfg.aws_access_key_id,
            aws_secret_access_key=cfg.aws_secret_access_key,
            **self._client_kwargs,
        )

    def micro(self, prompt: str) -> str:
        return self._text(model_id=cfg.nova_micro_model, prompt=prompt)

    def lite(self, prompt: str) -> str:
        return self._text(model_id=cfg.nova_lite_model, prompt=prompt)

    def pro(self, prompt: str) -> str:
        return self._text(model_id=cfg.nova_pro_model, prompt=prompt)

    def pro_vision(self, screenshot_path: Union[str, Path], prompt: str) -> str:
        image_bytes = self._load_image_as_png_bytes(screenshot_path)
        messages = [
            {
                "role": "user",
                "content": [
                    {"image": {"format": "png", "source": {"bytes": image_bytes}}},
                    {"text": prompt},
                ],
            }
        ]
        response = self._converse_with_retry(model_id=cfg.nova_pro_model, messages=messages)
        return self._extract_text(response)

    def _text(self, *, model_id: str, prompt: str) -> str:
        messages = [{"role": "user", "content": [{"text": prompt}]}]
        response = self._converse_with_retry(model_id=model_id, messages=messages)
        return self._extract_text(response)

    def _converse_with_retry(self, *, model_id: str, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
        last_exc: Optional[Exception] = None
        for attempt in range(1, self._max_attempts + 1):
            try:
                return self._client.converse(modelId=model_id, messages=messages)
            except ClientError as e:
                last_exc = e
                code = (e.response or {}).get("Error", {}).get("Code")
                if code != "ThrottlingException" or attempt >= self._max_attempts:
                    raise
                time.sleep(self._base_backoff_s * (2 ** (attempt - 1)))

        if last_exc is not None:
            raise last_exc
        raise RuntimeError("Bedrock converse failed without an exception")

    def _extract_text(self, response: Dict[str, Any]) -> str:
        content = (((response or {}).get("output") or {}).get("message") or {}).get("content")
        if not isinstance(content, list):
            return ""

        parts: List[str] = []
        for block in content:
            if isinstance(block, dict) and isinstance(block.get("text"), str):
                parts.append(block["text"])
        return "".join(parts).strip()

    def _load_image_as_png_bytes(self, screenshot_path: Union[str, Path]) -> bytes:
        path = Path(screenshot_path)
        raw = path.read_bytes()

        img = Image.open(BytesIO(raw))
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()


nova = Nova()

