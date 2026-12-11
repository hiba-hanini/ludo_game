"""Non-graphical layout and coordinate mapping helpers for a dynamic Ludo board."""

from __future__ import annotations

import math
from typing import Dict, List, Tuple

from game.config import FINAL_POSITION, INITIAL_POSITION


def compute_arm_length(final_position: int = FINAL_POSITION) -> int:
    """Compute arm length L from `final_position - 1 = (L - 1) + 8*L + 3 = 9*L + 2`."""
    return max(1, round((final_position - 3) / 9))


def get_grid_size(final_position: int = FINAL_POSITION) -> int:
    """Return grid dimension N = 2*L + 3."""
    return 2 * compute_arm_length(final_position) + 3


def build_red_track(arm_length: int) -> List[Tuple[int, int]]:
    """Build the 1-player Red track of length (9*L + 2) on a (2*L + 3)x(2*L + 3) grid."""
    L = arm_length
    track: List[Tuple[int, int]] = []
    # Top-left arm -> top
    track.extend((c, L) for c in range(1, L))
    track.extend((L, r) for r in range(L - 1, -1, -1))
    track.extend([(L + 1, 0), (L + 2, 0)])
    # Top -> right arm
    track.extend((L + 2, r) for r in range(1, L))
    track.extend((c, L) for c in range(L + 3, 2 * L + 3))
    track.extend([(2 * L + 2, L + 1), (2 * L + 2, L + 2)])
    # Right -> bottom arm
    track.extend((c, L + 2) for c in range(2 * L + 1, L + 2, -1))
    track.extend((L + 2, r) for r in range(L + 3, 2 * L + 3))
    track.extend([(L + 1, 2 * L + 2), (L, 2 * L + 2)])
    # Bottom -> left arm
    track.extend((L, r) for r in range(2 * L + 1, L + 2, -1))
    track.extend((c, L + 2) for c in range(L - 1, -1, -1))
    track.append((0, L + 1))
    # Red home stretch (L - 1 cells)
    track.extend((c, L + 1) for c in range(1, L))
    return track


def get_red_yard_slots(arm_length: int) -> List[Tuple[float, float]]:
    """Return 4 token slot coordinates inside the top-left L x L Red yard."""
    L = arm_length
    return [
        (L * 0.25 - 0.5, L * 0.25 - 0.5),
        (L * 0.75 - 0.5, L * 0.25 - 0.5),
        (L * 0.25 - 0.5, L * 0.75 - 0.5),
        (L * 0.75 - 0.5, L * 0.75 - 0.5),
    ]


def get_red_home_center(arm_length: int) -> Tuple[float, float]:
    """Return the center of Red's home triangle."""
    return (arm_length + 0.35, arm_length + 1.0)


# Default L=6 constants for backward compatibility
GRID_SIZE = get_grid_size(FINAL_POSITION)
RED_TRACK = build_red_track(compute_arm_length(FINAL_POSITION))
RED_YARD_SLOTS = get_red_yard_slots(compute_arm_length(FINAL_POSITION))
RED_HOME_CENTER = get_red_home_center(compute_arm_length(FINAL_POSITION))


def position_to_grid(
    position: int,
    token_index: int,
    final_position: int = FINAL_POSITION,
) -> Tuple[float, float]:
    """Map a logical GameState position (0..final_position) to dynamic grid coordinates."""
    L = compute_arm_length(final_position)
    if position == INITIAL_POSITION:
        slots = get_red_yard_slots(L)
        return slots[token_index % len(slots)]
    if position >= final_position:
        return get_red_home_center(L)
    track = build_red_track(L)
    col, row = track[min(position - 1, len(track) - 1)]
    return (float(col), float(row))


def grid_to_pixel(
    col: float,
    row: float,
    board_origin: Tuple[int, int],
    cell_size: float,
) -> Tuple[float, float]:
    """Convert grid coordinates to pixel center coordinates."""
    ox, oy = board_origin
    return (ox + (col + 0.5) * cell_size, oy + (row + 0.5) * cell_size)


def compute_token_offsets(count: int, cell_size: float) -> List[Tuple[float, float]]:
    """Compute (dx, dy) pixel offsets so `count` tokens on the same cell do not overlap."""
    if count <= 1:
        return [(0.0, 0.0)]
    radius = cell_size * 0.22
    offsets: List[Tuple[float, float]] = []
    for i in range(count):
        angle = (2.0 * math.pi * i) / count - math.pi / 4.0
        offsets.append((radius * math.cos(angle), radius * math.sin(angle)))
    return offsets


def compute_token_pixel_positions(
    positions: Tuple[int, ...],
    board_origin: Tuple[int, int],
    cell_size: float,
    final_position: int = FINAL_POSITION,
) -> List[Tuple[float, float]]:
    """Return pixel (x, y) for each token in `positions`, handling shared cells cleanly."""
    grouped: Dict[Tuple[float, float], List[int]] = {}
    grid_coords: List[Tuple[float, float]] = []

    for idx, pos in enumerate(positions):
        gc = position_to_grid(pos, idx, final_position=final_position)
        grid_coords.append(gc)
        grouped.setdefault(gc, []).append(idx)

    pixel_positions: List[Tuple[float, float]] = [(0.0, 0.0)] * len(positions)
    for gc, indices in grouped.items():
        cx, cy = grid_to_pixel(gc[0], gc[1], board_origin, cell_size)
        offsets = compute_token_offsets(len(indices), cell_size)
        for idx, (dx, dy) in zip(indices, offsets):
            pixel_positions[idx] = (cx + dx, cy + dy)

    return pixel_positions
