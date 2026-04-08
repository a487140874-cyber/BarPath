from __future__ import annotations

from collections import deque


class MovingAverageSmoother:
    """简单滑动平均，优先保证稳定而不是复杂度。"""

    def __init__(self, window_size: int = 5) -> None:
        self.window_size = max(1, window_size)
        self._buffer: deque[float] = deque(maxlen=self.window_size)

    def update(self, value: float) -> float:
        self._buffer.append(value)
        return sum(self._buffer) / len(self._buffer)
