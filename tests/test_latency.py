from __future__ import annotations

import json

import pytest

from voice_agent.cli import main
from voice_agent.latency import (
    LATENCY_ROLE,
    LatencyTracker,
    expand_paths,
    load_latencies,
    make_latency_observer,
    percentile,
    summarize,
)
from voice_agent.transcript import TranscriptLogger


# ------------------------------------------------------------------ tracker
def test_latency_counts_from_real_end_of_speech():
    tracker = LatencyTracker()
    # VAD xác nhận ngừng nói lúc t=10.2 sau 0.2s im lặng -> người dùng ngừng thật lúc t=10.0.
    tracker.user_stopped(vad_timestamp=10.2, stop_secs=0.2)
    assert tracker.bot_started(now=11.5) == pytest.approx(1.5)


def test_greeting_without_user_turn_is_ignored():
    assert LatencyTracker().bot_started(now=5.0) is None


def test_bot_started_twice_counts_once():
    tracker = LatencyTracker()
    tracker.user_stopped(10.0, 0.0)
    assert tracker.bot_started(11.0) == pytest.approx(1.0)
    assert tracker.bot_started(11.0) is None  # frame đi cả upstream lẫn downstream


def test_user_resumes_speaking_uses_last_pause():
    tracker = LatencyTracker()
    tracker.user_stopped(10.0, 0.2)  # ngập ngừng giữa câu
    tracker.user_started()
    tracker.user_stopped(13.2, 0.2)  # nói xong thật lúc 13.0
    assert tracker.bot_started(14.0) == pytest.approx(1.0)


def test_interrupted_before_bot_speaks_resets():
    tracker = LatencyTracker()
    tracker.user_stopped(10.0, 0.2)
    tracker.user_started()
    assert tracker.bot_started(11.0) is None


# ------------------------------------------------------------------ stats
def test_percentile_nearest_rank():
    values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
    assert percentile(values, 50) == 5.0
    assert percentile(values, 90) == 9.0
    assert percentile([2.5], 90) == 2.5


def test_summarize():
    stats = summarize([1.0, 2.0, 3.0])
    assert stats.count == 3
    assert stats.mean == pytest.approx(2.0)
    assert (stats.min, stats.max) == (1.0, 3.0)


def test_summarize_empty_raises():
    with pytest.raises(ValueError):
        summarize([])


def _write_session(tmp_path, session, latencies):
    logger = TranscriptLogger(session, log_dir=tmp_path)
    logger.write("user", "bị bỏng thì làm sao")
    for value in latencies:
        logger.write(LATENCY_ROLE, f"{value:.3f}s", latency_s=value, vad_stop_secs=0.2)
    logger.write("assistant", "Làm mát vết bỏng dưới vòi nước mát 20 phút.")
    return logger.path


def test_load_latencies_reads_only_latency_records(tmp_path):
    path = _write_session(tmp_path, "s1", [1.2, 0.9])
    assert load_latencies([path]) == [1.2, 0.9]


def test_expand_paths_handles_glob_without_shell(tmp_path):
    _write_session(tmp_path, "a", [1.0])
    _write_session(tmp_path, "b", [2.0])
    paths = expand_paths([str(tmp_path / "transcript-*.jsonl")])
    assert [p.name for p in paths] == ["transcript-a.jsonl", "transcript-b.jsonl"]


def test_cli_latency_prints_mean_and_p90(tmp_path, capsys):
    _write_session(tmp_path, "a", [1.0, 2.0])
    _write_session(tmp_path, "b", [3.0])
    assert main(["latency", str(tmp_path / "transcript-*.jsonl")]) == 0
    out = capsys.readouterr().out
    assert "Số lượt     : 3" in out
    assert "Trung bình  : 2.00s" in out
    assert "p50 / p90   : 2.00s / 3.00s" in out


def test_cli_latency_fails_without_measurements(tmp_path, capsys):
    path = tmp_path / "transcript-x.jsonl"
    path.write_text(json.dumps({"role": "user", "text": "xin chào"}) + "\n", encoding="utf-8")
    assert main(["latency", str(path)]) == 1
    assert "Không có số đo" in capsys.readouterr().out


def test_cli_latency_missing_file(tmp_path, capsys):
    assert main(["latency", str(tmp_path / "nope.jsonl")]) == 1
    assert "Không tìm thấy" in capsys.readouterr().out


# ------------------------------------------------------------------ pipecat adapter
async def test_observer_reports_latency_from_pipecat_frames(monkeypatch):
    from pipecat.frames.frames import (
        BotStartedSpeakingFrame,
        VADUserStartedSpeakingFrame,
        VADUserStoppedSpeakingFrame,
    )
    from pipecat.observers.base_observer import FramePushed
    from pipecat.processors.frame_processor import FrameDirection

    measured: list[tuple[float, float]] = []
    observer = make_latency_observer(lambda lat, stop: measured.append((lat, stop)))
    assert observer.observe_every_push is False

    def push(frame):
        return observer.on_push_frame(
            FramePushed(
                source=None,
                destination=None,
                frame=frame,
                direction=FrameDirection.DOWNSTREAM,
                timestamp=0,
            )
        )

    monkeypatch.setattr("time.time", lambda: 101.4)
    await push(BotStartedSpeakingFrame())  # câu chào: bỏ qua
    await push(VADUserStartedSpeakingFrame(timestamp=99.0))
    await push(VADUserStoppedSpeakingFrame(stop_secs=0.2, timestamp=100.2))
    await push(BotStartedSpeakingFrame())

    assert len(measured) == 1
    latency, stop_secs = measured[0]
    assert latency == pytest.approx(1.4)
    assert stop_secs == 0.2
