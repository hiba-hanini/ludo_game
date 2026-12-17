"""Interactive Pygame GUI for 1-player Ludo using existing game/ logic."""

from __future__ import annotations

import math
import random
import sys
from typing import Dict, List, Optional, Tuple

import pygame

import game.config as config
from game.actions import get_legal_actions
from game.config import DICE_FACES, NUMBER_OF_TOKENS, FINAL_POSITION
from game.states_optim import GameState

from mdp.value_iteration import value_iteration
from mdp.policy_iteration import policy_iteration
from mdp.exact_dp import solve

from visuals.layout import (
    compute_arm_length,
    compute_token_pixel_positions,
    get_grid_size,
    get_red_yard_slots,
)

# Color palette
BG_COLOR = (245, 246, 250)
BOARD_BG = (255, 255, 255)
GRID_LINE = (60, 65, 75)
TEXT_DARK = (30, 35, 45)
TEXT_LIGHT = (255, 255, 255)

RED = (220, 53, 69)
RED_LIGHT = (248, 200, 205)
GREEN = (40, 167, 69)
GREEN_LIGHT = (195, 235, 205)
YELLOW = (241, 196, 15)
YELLOW_LIGHT = (252, 238, 175)
BLUE = (0, 123, 255)
BLUE_LIGHT = (190, 222, 255)

HIGHLIGHT_COLOR = (255, 215, 0)
BUTTON_COLOR = (45, 108, 223)
BUTTON_DISABLED = (160, 170, 185)
RESTART_COLOR = (90, 98, 110)


class LudoGameController:
    """Manages game state and user/AI interactions via game/ rules."""

    def __init__(self, ai_mode: bool = False, algorithm:str = "PI") -> None:
        self.ai_mode: bool = ai_mode
        self.algorithm = algorithm.upper()
        self.policy: Optional[Dict[GameState, Dict[int, Optional[int]]]] = None
        self.state: GameState = GameState()
        self.dice_roll: Optional[int] = None
        self.legal_actions: List[int] = []
        self.turns: int = 0
        self.message: str = "Press SPACE or click 'Roll Dice' to start."
        if self.ai_mode:
            self._init_ai_policy()


    def _init_ai_policy(self) -> None:
            all_states = self.state.get_all_states()
            if self.algorithm=="PI":
                values, self.policy, iters = policy_iteration(all_states, epsilon=1e-6)
            if self.algorithm=="VI":
                values, self.policy, iters = value_iteration(all_states, epsilon=1e-6)
            if self.algorithm== "DIRECT":
                values, self.policy = solve(num_tokens=NUMBER_OF_TOKENS, final_position=FINAL_POSITION)
            self.message = (
                f"AI ready. Press SPACE!"
            )

    def toggle_ai_mode(self) -> None:
        self.ai_mode = not self.ai_mode
        self.restart()
        if self.ai_mode:
            self._init_ai_policy()

    def restart(self) -> None:
        self.state = GameState()
        self.dice_roll = None
        self.legal_actions = []
        self.turns = 0
        self.message = "Game restarted. Roll the dice!"

    def roll_dice(self) -> None:
        if self.state.is_final_state() or self.dice_roll is not None:
            return
        self.dice_roll = random.randint(1, DICE_FACES)
        self.turns += 1
        self.legal_actions = get_legal_actions(self.state, self.dice_roll)

        if not self.legal_actions:
            self.message = f"Rolled {self.dice_roll}: No legal moves available. Roll again!"
            self.dice_roll = None
        # elif self.ai_mode and self.policy is not None:
        #     best_token = self.policy[self.state][self.dice_roll]
        #     if best_token is not None:
        #         rolled = self.dice_roll
        #         self.select_token(best_token)
        #         if not self.state.is_final_state():
        #             self.message = f"AI rolled {rolled} -> moved T{best_token}."
        
        elif self.ai_mode and self.policy is not None:
            canonical_state = tuple(sorted(self.state.positions))

            best_position = self.policy[canonical_state][self.dice_roll]

            if best_position is not None:
                # Convert position -> token_id
                best_token = next(
                    token_id
                    for token_id in self.legal_actions
                    if self.state.positions[token_id - 1] == best_position
                )

                rolled = self.dice_roll
                self.select_token(best_token)

                if not self.state.is_final_state():
                    self.message = f"AI rolled {rolled} -> moved T{best_token}."
        
        else:
            tokens_str = ", ".join(f"T{t}" for t in self.legal_actions)
            self.message = f"Rolled {self.dice_roll}: Click a highlighted token ({tokens_str})."

    def select_token(self, token_id: int) -> None:
        if self.dice_roll is None or token_id not in self.legal_actions:
            return
        self.state = self.state.move_token(token_id, self.dice_roll)
        self.dice_roll = None
        self.legal_actions = []

        if self.state.is_final_state():
            self.message = f"Victory! All {NUMBER_OF_TOKENS} tokens reached home in {self.turns} turns!"
        else:
            self.message = "Moved! Roll the dice for the next turn."


class LudoRenderer:
    """Handles all Pygame rendering for the Ludo board and HUD."""

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.font_title = pygame.font.SysFont("arial", 20, bold=True)
        self.font_ui = pygame.font.SysFont("arial", 16, bold=True)
        self.font_token = pygame.font.SysFont("arial", 13, bold=True)

    def get_layout_metrics(self) -> Tuple[Tuple[int, int], float, pygame.Rect, pygame.Rect]:
        w, h = self.screen.get_size()
        hud_height = 84
        board_area = min(w - 32, h - hud_height - 24)
        board_area = max(board_area, 300)
        grid_size = get_grid_size(config.FINAL_POSITION)
        cell_size = board_area / grid_size
        ox = int((w - board_area) / 2)
        oy = hud_height
        roll_rect = pygame.Rect(20, 18, 130, 44)
        restart_rect = pygame.Rect(w - 130, 18, 110, 44)
        return (ox, oy), cell_size, roll_rect, restart_rect

    def draw_board(self, ox: int, oy: int, cs: float) -> None:
        L = compute_arm_length(config.FINAL_POSITION)
        N = 2 * L + 3

        # Cross cells
        for c in range(N):
            for r in range(N):
                if (L <= c <= L + 2) or (L <= r <= L + 2):
                    rect = pygame.Rect(ox + c * cs, oy + r * cs, cs, cs)
                    pygame.draw.rect(self.screen, BOARD_BG, rect)
                    pygame.draw.rect(self.screen, GRID_LINE, rect, 1)

        # 4 Corner Yards (L x L)
        yards = [
            (0, 0, RED),
            (L + 3, 0, GREEN),
            (L + 3, L + 3, YELLOW),
            (0, L + 3, BLUE),
        ]
        for yc, yr, color in yards:
            outer = pygame.Rect(ox + yc * cs, oy + yr * cs, L * cs, L * cs)
            pygame.draw.rect(self.screen, color, outer)
            pygame.draw.rect(self.screen, GRID_LINE, outer, 2)
            if L >= 3:
                inner = pygame.Rect(ox + (yc + 1) * cs, oy + (yr + 1) * cs, (L - 2) * cs, (L - 2) * cs)
                pygame.draw.rect(self.screen, BOARD_BG, inner)
                pygame.draw.rect(self.screen, GRID_LINE, inner, 1)

        # Decorative yard slots for all 4 colors
        slots = get_red_yard_slots(L)
        for idx in range(config.NUMBER_OF_TOKENS):
            sc, sr = slots[idx % len(slots)]
            for dx, dy, col in [
                (sc, sr, RED_LIGHT),
                (sc + L + 3, sr, GREEN_LIGHT),
                (sc + L + 3, sr + L + 3, YELLOW_LIGHT),
                (sc, sr + L + 3, BLUE_LIGHT),
            ]:
                center = (int(ox + (dx + 0.5) * cs), int(oy + (dy + 0.5) * cs))
                pygame.draw.circle(self.screen, col, center, max(4, int(cs * 0.25)))
                pygame.draw.circle(self.screen, GRID_LINE, center, max(4, int(cs * 0.25)), 1)

        # Home stretches (L - 1 cells each)
        for i in range(1, L):
            for hc, hr, col in [
                (i, L + 1, RED_LIGHT),
                (L + 1, i, GREEN_LIGHT),
                (N - 1 - i, L + 1, YELLOW_LIGHT),
                (L + 1, N - 1 - i, BLUE_LIGHT),
            ]:
                rect = pygame.Rect(ox + hc * cs, oy + hr * cs, cs, cs)
                pygame.draw.rect(self.screen, col, rect)
                pygame.draw.rect(self.screen, GRID_LINE, rect, 1)

        # Start cells
        for sc, sr, col in [
            (1, L, RED),
            (L + 2, 1, GREEN),
            (N - 2, L + 2, YELLOW),
            (L, N - 2, BLUE),
        ]:
            rect = pygame.Rect(ox + sc * cs, oy + sr * cs, cs, cs)
            pygame.draw.rect(self.screen, col, rect)
            pygame.draw.rect(self.screen, GRID_LINE, rect, 1)

        # Center Home (3 x 3)
        cx, cy = ox + (L + 1.5) * cs, oy + (L + 1.5) * cs
        tl = (ox + L * cs, oy + L * cs)
        tr = (ox + (L + 3) * cs, oy + L * cs)
        br = (ox + (L + 3) * cs, oy + (L + 3) * cs)
        bl = (ox + L * cs, oy + (L + 3) * cs)
        for pts, col in [
            ([tl, bl, (cx, cy)], RED),
            ([tl, tr, (cx, cy)], GREEN),
            ([tr, br, (cx, cy)], YELLOW),
            ([bl, br, (cx, cy)], BLUE),
        ]:
            pygame.draw.polygon(self.screen, col, pts)
            pygame.draw.polygon(self.screen, GRID_LINE, pts, 1)

    def draw_tokens(
        self,
        controller: LudoGameController,
        origin: Tuple[int, int],
        cs: float,
    ) -> List[Tuple[int, Tuple[float, float], float]]:
        pixel_positions = compute_token_pixel_positions(
            controller.state.positions,
            origin,
            cs,
            final_position=config.FINAL_POSITION,
        )
        token_radius = max(10.0, cs * 0.30)
        hitboxes: List[Tuple[int, Tuple[float, float], float]] = []

        for idx, (px, py) in enumerate(pixel_positions):
            token_id = idx + 1
            is_legal = token_id in controller.legal_actions

            if is_legal:
                pygame.draw.circle(
                    self.screen,
                    HIGHLIGHT_COLOR,
                    (int(px), int(py)),
                    int(token_radius + 5),
                )

            pygame.draw.circle(self.screen, RED, (int(px), int(py)), int(token_radius))
            pygame.draw.circle(self.screen, TEXT_DARK, (int(px), int(py)), int(token_radius), 2)

            label = self.font_token.render(f"T{token_id}", True, TEXT_LIGHT)
            self.screen.blit(label, label.get_rect(center=(int(px), int(py))))
            hitboxes.append((token_id, (px, py), token_radius + 5))

        return hitboxes

    def draw_hud(
        self,
        controller: LudoGameController,
        roll_rect: pygame.Rect,
        restart_rect: pygame.Rect,
    ) -> None:
        can_roll = (controller.dice_roll is None) and (not controller.state.is_final_state())
        roll_col = BUTTON_COLOR if can_roll else BUTTON_DISABLED
        pygame.draw.rect(self.screen, roll_col, roll_rect, border_radius=8)
        roll_txt = self.font_ui.render("Roll Dice", True, TEXT_LIGHT)
        self.screen.blit(roll_txt, roll_txt.get_rect(center=roll_rect.center))

        pygame.draw.rect(self.screen, RESTART_COLOR, restart_rect, border_radius=8)
        res_txt = self.font_ui.render("Restart (R)", True, TEXT_LIGHT)
        self.screen.blit(res_txt, res_txt.get_rect(center=restart_rect.center))

        dice_str = f"Dice: {controller.dice_roll}" if controller.dice_roll is not None else "Dice: -"
        dice_surf = self.font_title.render(f"{dice_str}  |  Turns: {controller.turns}", True, TEXT_DARK)
        w = self.screen.get_width()
        self.screen.blit(dice_surf, dice_surf.get_rect(center=(w // 2, 28)))

        msg_color = GREEN if controller.state.is_final_state() else TEXT_DARK
        msg_surf = self.font_ui.render(controller.message, True, msg_color)
        self.screen.blit(msg_surf, msg_surf.get_rect(center=(w // 2, 58)))

    def render(
        self,
        controller: LudoGameController,
    ) -> Tuple[pygame.Rect, pygame.Rect, List[Tuple[int, Tuple[float, float], float]]]:
        self.screen.fill(BG_COLOR)
        origin, cs, roll_rect, restart_rect = self.get_layout_metrics()
        self.draw_board(origin[0], origin[1], cs)
        hitboxes = self.draw_tokens(controller, origin, cs)
        self.draw_hud(controller, roll_rect, restart_rect)
        pygame.display.flip()
        return roll_rect, restart_rect, hitboxes


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((800, 800), pygame.RESIZABLE)
    pygame.display.set_caption("Ludo 1-Player")
    clock = pygame.time.Clock()

    ai_mode = "--ai" in sys.argv
    if "--vi" in sys.argv:
        algorithm = "VI"
    elif "--pi" in sys.argv:
        algorithm = "PI"
    else:
        algorithm= "DIRECT"


    controller = LudoGameController(
        ai_mode=ai_mode,
        algorithm=algorithm
    )

    renderer = LudoRenderer(screen)

    running = True
    while running:
        roll_rect, restart_rect, hitboxes = renderer.render(controller)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    controller.roll_dice()
                elif event.key == pygame.K_r:
                    controller.restart()
                elif event.key == pygame.K_a:
                    controller.toggle_ai_mode()
                elif not controller.ai_mode and event.key in (
                    pygame.K_1,
                    pygame.K_2,
                    pygame.K_3,
                    pygame.K_4,
                ):
                    controller.select_token(event.key - pygame.K_0)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                if roll_rect.collidepoint(mx, my):
                    controller.roll_dice()
                elif restart_rect.collidepoint(mx, my):
                    controller.restart()
                elif not controller.ai_mode:
                    for token_id, (tx, ty), rad in hitboxes:
                        if math.hypot(mx - tx, my - ty) <= rad:
                            controller.select_token(token_id)
                            break

        clock.tick(30)

    pygame.quit()


if __name__ == "__main__":
    main()
