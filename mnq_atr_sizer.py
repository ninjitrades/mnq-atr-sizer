#!/usr/bin/env python3
"""MNQ position sizing from a fixed dollar risk, with an ATR stop-width check.

    contracts = floor(risk_dollars / (stop_points * DOLLARS_PER_POINT))

Micro E-mini Nasdaq-100 (MNQ) futures move $2 per index point, per contract.
If the stop is wider than `max_stop_atr` x ATR(14) on the 5-minute chart
(default 1.5), the trade is skipped: a stop that wide for the current
volatility usually means the setup is too loose for the risk budget.
"""

from __future__ import annotations

import argparse
import math
import sys
from dataclasses import dataclass

DOLLARS_PER_POINT = 2.0  # MNQ: $0.50 per 0.25-point tick
DEFAULT_MAX_STOP_ATR = 1.5


@dataclass(frozen=True)
class SizingResult:
    risk_dollars: float
    stop_points: float
    atr_points: float
    max_stop_atr: float
    contracts: int
    skip: bool
    reason: str

    @property
    def risk_per_contract(self) -> float:
        return self.stop_points * DOLLARS_PER_POINT

    @property
    def total_risk(self) -> float:
        return self.contracts * self.risk_per_contract

    @property
    def stop_atr_ratio(self) -> float:
        return self.stop_points / self.atr_points


def size_position(
    risk_dollars: float,
    stop_points: float,
    atr_points: float,
    max_stop_atr: float = DEFAULT_MAX_STOP_ATR,
) -> SizingResult:
    """Return the contract count for a fixed dollar risk and whether to skip."""
    for name, value in (
        ("risk", risk_dollars),
        ("stop", stop_points),
        ("atr", atr_points),
        ("max-stop-atr", max_stop_atr),
    ):
        if not math.isfinite(value) or value <= 0:
            raise ValueError(f"--{name} must be a positive number (got {value})")

    ratio = stop_points / atr_points
    if ratio > max_stop_atr:
        return SizingResult(
            risk_dollars, stop_points, atr_points, max_stop_atr, 0, True,
            f"stop is {ratio:.2f}x ATR, above the {max_stop_atr:g}x limit",
        )

    contracts = math.floor(risk_dollars / (stop_points * DOLLARS_PER_POINT))
    if contracts < 1:
        return SizingResult(
            risk_dollars, stop_points, atr_points, max_stop_atr, 0, True,
            f"risk budget ${risk_dollars:,.2f} is smaller than one contract's risk "
            f"${stop_points * DOLLARS_PER_POINT:,.2f}",
        )

    return SizingResult(
        risk_dollars, stop_points, atr_points, max_stop_atr, contracts, False,
        f"stop is {ratio:.2f}x ATR, within the {max_stop_atr:g}x limit",
    )


def format_result(r: SizingResult) -> str:
    lines = [
        "MNQ position size",
        f"  Risk budget:        ${r.risk_dollars:,.2f}",
        f"  Stop distance:      {r.stop_points:g} pts  (${r.risk_per_contract:,.2f} per contract)",
        f"  ATR(14), 5-min:     {r.atr_points:g} pts",
        f"  Stop / ATR:         {r.stop_atr_ratio:.2f}x  (limit {r.max_stop_atr:g}x)",
    ]
    if r.skip:
        lines.append(f"  Decision:           SKIP - {r.reason}")
    else:
        lines.append(f"  Contracts:          {r.contracts}")
        lines.append(f"  Risk if stopped:    ${r.total_risk:,.2f}")
        lines.append(f"  Decision:           TAKE - {r.reason}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Size an MNQ trade from a fixed dollar risk, with an ATR stop-width check.",
    )
    p.add_argument("--risk", type=float, required=True, help="fixed dollar risk for the trade")
    p.add_argument("--stop", type=float, required=True, help="stop distance in index points")
    p.add_argument("--atr", type=float, required=True, help="ATR(14) on the 5-minute chart, in points")
    p.add_argument(
        "--max-stop-atr", type=float, default=DEFAULT_MAX_STOP_ATR,
        help=f"skip if stop > this multiple of ATR (default {DEFAULT_MAX_STOP_ATR})",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = size_position(args.risk, args.stop, args.atr, args.max_stop_atr)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(format_result(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
