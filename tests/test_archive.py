import pytest

from app import archive


def test_average_includes_current_sample():
    window = archive.RecentWindow()
    assert window.observe(3) is None
    assert window.observe(6) is None
    assert window.observe(12) == 7.0


def test_window_survives_multiple_rotations(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(archive.time, "monotonic", lambda: clock[0])
    window = archive.RecentWindow()
    for epoch in range(4):
        clock[0] = epoch * (archive.WINDOW_SECONDS + 1)
        assert window.observe(0) is None
        assert window.observe(0) is None
        assert window.observe(0) == 0.0


@pytest.mark.parametrize("count", [0, 1, 100])
def test_first_rotated_sample_is_safe(monkeypatch, count):
    window = archive.RecentWindow()
    window._started -= archive.WINDOW_SECONDS + 1
    for _ in range(9):
        window.observe(count)
