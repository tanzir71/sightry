from __future__ import annotations

from collections.abc import Mapping


class PrivacyFilter:
    def alert_payload_for_match(
        self, frame_crop: bytes, match: Mapping[str, object] | None
    ) -> bytes | None:
        if match is None:
            return None
        return frame_crop
