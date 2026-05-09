from __future__ import annotations

from dataclasses import dataclass
from typing import List


@dataclass(frozen=True)
class WalkForwardSplit:
    train_start: int
    train_end: int
    test_start: int
    test_end: int

    @property
    def train_size(self) -> int:
        return self.train_end - self.train_start

    @property
    def test_size(self) -> int:
        return self.test_end - self.test_start


def generate_walk_forward_splits(
    n_rows: int,
    *,
    train_size: int,
    test_size: int,
    step_size: int,
    embargo: int = 0,
) -> List[WalkForwardSplit]:
    if n_rows <= 0:
        return []
    if train_size <= 0 or test_size <= 0 or step_size <= 0:
        raise ValueError("train_size, test_size and step_size must be positive.")
    if embargo < 0:
        raise ValueError("embargo must be non-negative.")

    out: List[WalkForwardSplit] = []
    train_start = 0
    while True:
        train_end = train_start + train_size
        test_start = train_end + embargo
        test_end = test_start + test_size
        if test_end > n_rows:
            break
        out.append(
            WalkForwardSplit(
                train_start=train_start,
                train_end=train_end,
                test_start=test_start,
                test_end=test_end,
            )
        )
        train_start += step_size
    return out
