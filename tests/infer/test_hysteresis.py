from src.infer.hysteresis import HysteresisMonitor, HysteresisConfig


def test_hysteresis_opens_and_closes():
    monitor = HysteresisMonitor(HysteresisConfig(tau=0.7, tau_low=0.5, n_consecutive=2, m_consecutive=2, cooldown_sec=0))
    timestamps = [0.0, 0.1, 0.2, 0.3]
    scores = [0.8, 0.8, 0.4, 0.4]
    events = []
    for t, s in zip(timestamps, scores):
        event = monitor.update(track_id=1, score=s, timestamp=t)
        if event:
            events.append(event)
    assert len(events) == 1
    # After dropping below tau_low twice, state should deactivate and allow new events later
    event = monitor.update(1, 0.8, 10.0)
    assert event is None
