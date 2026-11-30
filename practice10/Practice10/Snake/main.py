"""A complete grid-based Snake game with walls, food, score, and levels."""

import random
import sys

import pygame


# The playfield is a square grid. The header sits above the grid.
CELL_SIZE = 30
GRID_COLUMNS = 20
GRID_ROWS = 20
HEADER_HEIGHT = 78
WIDTH = GRID_COLUMNS * CELL_SIZE
HEIGHT = HEADER_HEIGHT + GRID_ROWS * CELL_SIZE
FPS = 60

# Each level is reached after collecting this many food pieces.
FOODS_PER_LEVEL = 4
STARTING_SPEED = 8
SPEED_PER_LEVEL = 2
MAX_SPEED = 24

BACKGROUND = (20, 24, 30)
BOARD = (29, 36, 43)
GRID = (38, 47, 55)
GREEN = (75, 210, 115)
LIGHT_GREEN = (145, 245, 155)
RED = (240, 85, 90)
TEXT = (240, 244, 248)


def choose_food(snake: list[tuple[int, int]]) -> tuple[int, int] | None:
    """Choose an unoccupied board cell, or None if the board is full."""
    free_cells = [
        (x, y)
        for y in range(GRID_ROWS)
        for x in range(GRID_COLUMNS)
        if (x, y) not in snake
    ]
    return random.choice(free_cells) if free_cells else None


def reset_game() -> tuple[list[tuple[int, int]], tuple[int, int], tuple[int, int]]:
    """Return a centered three-cell snake, a free food cell, and its direction."""
    start_x, start_y = GRID_COLUMNS // 2, GRID_ROWS // 2
    snake = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
    direction = (1, 0)
    food = choose_food(snake)
    # The board cannot be full immediately after reset, so this is always set.
    assert food is not None
    return snake, food, direction


def draw_cell(screen: pygame.Surface, cell: tuple[int, int], color: tuple[int, int, int],
              inset: int = 3) -> None:
    """Draw a rounded grid cell, translating board coordinates to pixels."""
    x, y = cell
    rect = pygame.Rect(
        x * CELL_SIZE + inset,
        HEADER_HEIGHT + y * CELL_SIZE + inset,
        CELL_SIZE - inset * 2,
        CELL_SIZE - inset * 2,
    )
    pygame.draw.rect(screen, color, rect, border_radius=7)


def main() -> None:
    """Run the Snake event loop and update the board on timer events."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Practice 10 - Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 23, bold=True)
    small_font = pygame.font.SysFont("arial", 17)

    MOVE_EVENT = pygame.USEREVENT + 1
    snake, food, direction = reset_game()
    pygame.time.set_timer(MOVE_EVENT, 1000 // STARTING_SPEED)
    score = 0
    level = 1
    foods_in_level = 0
    game_over = False
    board_filled = False
    running = True

    # Map each direction key to a board movement vector.
    direction_keys = {
        pygame.K_UP: (0, -1), pygame.K_w: (0, -1),
        pygame.K_DOWN: (0, 1), pygame.K_s: (0, 1),
        pygame.K_LEFT: (-1, 0), pygame.K_a: (-1, 0),
        pygame.K_RIGHT: (1, 0), pygame.K_d: (1, 0),
    }

    while running:
        clock.tick(FPS)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif game_over and event.key == pygame.K_r:
                    # Reset all run statistics and return the snake to center.
                    snake, food, direction = reset_game()
                    score, level, foods_in_level = 0, 1, 0
                    game_over = False
                    board_filled = False
                    pygame.time.set_timer(MOVE_EVENT, 1000 // STARTING_SPEED)
                elif not game_over and event.key in direction_keys:
                    requested = direction_keys[event.key]
                    # A 180-degree turn would place the head into the neck.
                    if requested != (-direction[0], -direction[1]):
                        direction = requested
            elif event.type == MOVE_EVENT and not game_over:
                head_x, head_y = snake[0]
                new_head = (head_x + direction[0], head_y + direction[1])
                is_eating = new_head == food

                # If not eating, the tail vacates this tick, so it is safe to enter.
                body_to_check = snake if is_eating else snake[:-1]
                outside = not (
                    0 <= new_head[0] < GRID_COLUMNS
                    and 0 <= new_head[1] < GRID_ROWS
                )
                if outside or new_head in body_to_check:
                    game_over = True
                    continue

                snake.insert(0, new_head)
                if is_eating:
                    score += 1
                    foods_in_level += 1
                    food = choose_food(snake)
                    if food is None:
                        # Filling every cell is a win rather than a crash.
                        game_over = True
                        board_filled = True
                    elif foods_in_level >= FOODS_PER_LEVEL:
                        # Advancing a level makes the timer tick more often.
                        level += 1
                        foods_in_level = 0
                        speed = min(STARTING_SPEED + (level - 1) * SPEED_PER_LEVEL,
                                    MAX_SPEED)
                        pygame.time.set_timer(MOVE_EVENT, max(35, 1000 // speed))
                else:
                    snake.pop()

        # Paint the board and a simple grid behind the snake.
        screen.fill(BACKGROUND)
        pygame.draw.rect(screen, BOARD, (0, HEADER_HEIGHT, WIDTH, HEIGHT - HEADER_HEIGHT))
        for x in range(0, WIDTH, CELL_SIZE):
            pygame.draw.line(screen, GRID, (x, HEADER_HEIGHT), (x, HEIGHT))
        for y in range(HEADER_HEIGHT, HEIGHT, CELL_SIZE):
            pygame.draw.line(screen, GRID, (0, y), (WIDTH, y))

        # Score and level stay visible in the top panel.
        score_text = font.render(f"Score: {score}", True, TEXT)
        level_text = font.render(f"Level: {level}", True, TEXT)
        help_text = small_font.render(
            f"Eat {FOODS_PER_LEVEL} food to level up  |  Arrows/WASD to move",
            True, (175, 190, 200)
        )
        screen.blit(score_text, (18, 10))
        screen.blit(level_text, (WIDTH - level_text.get_width() - 18, 10))
        screen.blit(help_text, (18, 48))

        if food is not None and not board_filled:
            draw_cell(screen, food, RED, inset=5)
            # A small highlight gives the food a simple apple-like appearance.
            pygame.draw.circle(
                screen, (255, 195, 195),
                (food[0] * CELL_SIZE + 12, HEADER_HEIGHT + food[1] * CELL_SIZE + 11), 3
            )
        for index, segment in enumerate(snake):
            draw_cell(screen, segment, LIGHT_GREEN if index == 0 else GREEN)

        if game_over:
            # A translucent panel keeps the final score visible behind the message.
            shade = pygame.Surface((WIDTH, HEIGHT - HEADER_HEIGHT), pygame.SRCALPHA)
            shade.fill((8, 12, 16, 185))
            screen.blit(shade, (0, HEADER_HEIGHT))
            message = "BOARD CLEARED!" if board_filled else "GAME OVER"
            title = pygame.font.SysFont("arial", 42, bold=True).render(message, True, TEXT)
            hint = font.render("Press R to restart  |  Esc to quit", True, TEXT)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 20)))
            screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 28)))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
