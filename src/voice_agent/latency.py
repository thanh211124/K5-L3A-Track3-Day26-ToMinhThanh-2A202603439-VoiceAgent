"""Đo latency tự động cho từng lượt (bài nâng cao C).

Latency của một lượt = từ lúc người dùng THẬT SỰ ngừng nói đến lúc bot bắt đầu phát âm thanh::

    lúc ngừng nói = VADUserStoppedSpeakingFrame.timestamp - stop_secs
    latency       = thời điểm BotStartedSpeakingFrame - lúc ngừng nói

VAD chỉ xác nhận "đã ngừng" sau ``stop_secs`` giây im lặng, nên phải trừ lại khoảng đó; nhờ
vậy số đo đã bao gồm thời gian chờ VAD (khớp định nghĩa trong ARCHITECTURE.md mục 4).

Logic tính toán (``LatencyTracker``, ``summarize``, ``load_latencies``) thuần Python để test
offline; ``make_latency_observer`` chỉ là adapter mỏng cho Pipecat.
"""

from __future__ import annotations

import glob
import json
import math
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from pathlib import Path

LATENCY_ROLE = "latency"


class LatencyTracker:
    """Máy trạng thái nhỏ: ghép lần ngừng nói gần nhất với lần bot bắt đầu nói kế tiếp."""

    def __init__(self) -> None:
        self._user_stopped_at: float | None = None

    def user_started(self) -> None:
        """Người dùng nói tiếp (ngập ngừng giữa câu, hoặc ngắt lời): huỷ mốc đang chờ."""
        self._user_stopped_at = None

    def user_stopped(self, vad_timestamp: float, stop_secs: float) -> None:
        self._user_stopped_at = vad_timestamp - max(stop_secs, 0.0)

    def bot_started(self, now: float) -> float | None:
        """Trả latency (giây) nếu lượt này có mốc người dùng ngừng nói, rồi xoá mốc.

        Câu chào đầu phiên không có mốc nên trả ``None``. BotStartedSpeakingFrame được đẩy cả
        lên và xuống pipeline; lần thứ hai cũng trả ``None`` vì mốc đã bị xoá.
        """
        if self._user_stopped_at is None:
            return None
        latency = max(now - self._user_stopped_at, 0.0)
        self._user_stopped_at = None
        return latency


@dataclass(frozen=True)
class LatencyStats:
    count: int
    mean: float
    p50: float
    p90: float
    min: float
    max: float


def percentile(values: list[float], q: float) -> float:
    """Percentile kiểu nearest-rank (q trong [0, 100]); không cần numpy."""
    if not values:
        raise ValueError("Không có số đo latency nào")
    ordered = sorted(values)
    rank = max(1, math.ceil(q / 100 * len(ordered)))
    return ordered[rank - 1]


def summarize(values: Iterable[float]) -> LatencyStats:
    data = list(values)
    if not data:
        raise ValueError("Không có số đo latency nào")
    return LatencyStats(
        count=len(data),
        mean=sum(data) / len(data),
        p50=percentile(data, 50),
        p90=percentile(data, 90),
        min=min(data),
        max=max(data),
    )


def expand_paths(patterns: Iterable[str]) -> list[Path]:
    """Tự mở rộng glob (PowerShell không mở rộng ``logs/transcript-*.jsonl`` như bash)."""
    paths: list[Path] = []
    for pattern in patterns:
        matches = sorted(glob.glob(pattern))
        # Không khớp gì thì giữ nguyên để báo "không tìm thấy file" rõ ràng.
        paths.extend(Path(m) for m in matches or [pattern])
    return paths


def load_latencies(paths: Iterable[Path]) -> list[float]:
    values: list[float] = []
    for path in paths:
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            if record.get("role") == LATENCY_ROLE and "latency_s" in record:
                values.append(float(record["latency_s"]))
    return values


def make_latency_observer(on_latency: Callable[[float, float], None]):
    """Observer Pipecat gọi ``on_latency(latency_s, vad_stop_secs)`` sau mỗi lượt trả lời."""
    import time

    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        VADUserStartedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import BaseObserver, FramePushed

    class LatencyObserver(BaseObserver):
        def __init__(self) -> None:
            # Mỗi frame chỉ cần xử lý một lần, không phải ở mọi processor nó đi qua.
            super().__init__(observe_every_push=False)
            self.tracker = LatencyTracker()
            self._stop_secs = 0.0

        async def on_push_frame(self, data: FramePushed) -> None:
            frame = data.frame
            if isinstance(frame, VADUserStartedSpeakingFrame):
                self.tracker.user_started()
            elif isinstance(frame, VADUserStoppedSpeakingFrame):
                self._stop_secs = frame.stop_secs
                self.tracker.user_stopped(frame.timestamp, frame.stop_secs)
            elif isinstance(frame, BotStartedSpeakingFrame):
                latency = self.tracker.bot_started(time.time())
                if latency is not None:
                    on_latency(latency, self._stop_secs)

    return LatencyObserver()
