from __future__ import annotations

import math
import time
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class TargetPerson:
    person_id: str
    name: str
    embeddings: list[list[float]]


@dataclass(frozen=True)
class MatchResult:
    person_id: str
    name: str
    score: float


class MatchEngine:
    def __init__(self, threshold: float = 0.45) -> None:
        self.threshold = threshold

    def best_match(
        self, live_embedding: list[float], targets: list[TargetPerson]
    ) -> MatchResult | None:
        best: MatchResult | None = None
        for target in targets:
            person_best: float | None = None
            for reference in target.embeddings:
                score = cosine_similarity(live_embedding, reference)
                if score is None:
                    continue
                if person_best is None or score > person_best:
                    person_best = score
            if person_best is None:
                continue
            candidate = MatchResult(target.person_id, target.name, person_best)
            if best is None or candidate.score > best.score:
                best = candidate
        if best is None or best.score < self.threshold:
            return None
        return best


class DebouncedAlertGate:
    def __init__(
        self,
        *,
        required_hits: int = 2,
        window_size: int = 3,
        cooldown_seconds: float = 60,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self.required_hits = required_hits
        self.window_size = window_size
        self.cooldown_seconds = cooldown_seconds
        self.clock = clock or time.monotonic
        self._history: dict[str, deque[str]] = defaultdict(lambda: deque(maxlen=window_size))
        self._last_alert_at: dict[str, float] = {}

    def accept(self, camera_id: str, match: MatchResult) -> bool:
        now = self.clock()
        last_alert_at = self._last_alert_at.get(match.person_id)
        if last_alert_at is not None and now - last_alert_at < self.cooldown_seconds:
            return False

        history = self._history[camera_id]
        history.append(match.person_id)
        if sum(person_id == match.person_id for person_id in history) < self.required_hits:
            return False

        self._last_alert_at[match.person_id] = now
        history.clear()
        return True


def cosine_similarity(left: list[float], right: list[float]) -> float | None:
    if len(left) != len(right) or not left:
        return None
    dot = sum(a * b for a, b in zip(left, right, strict=True))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0.0 or right_norm == 0.0:
        return None
    return dot / (left_norm * right_norm)
