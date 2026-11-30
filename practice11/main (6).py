"""A grid-based Snake game with weighted food and a food expiration timer."""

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
FOOD_LIFETIME_MS = 8000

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


def create_food(snake: list[tuple[int, int]]) -> tuple[tuple[int, int], int] | None:
    """Choose a free cell and a random point weight for the next food."""
    position = choose_food(snake)
    if position is None:
        return None
    # Valuable food is less common, but is worth more score points.
    weight = random.choice((1, 1, 1, 2, 2, 3))
    return position, weight


def reset_game() -> tuple[list[tuple[int, int]], tuple[tuple[int, int], int], tuple[int, int]]:
    """Return a centered snake, weighted food in a free cell, and its direction."""
    start_x, start_y = GRID_COLUMNS // 2, GRID_ROWS // 2
    snake = [(start_x, start_y), (start_x - 1, start_y), (start_x - 2, start_y)]
    direction = (1, 0)
    food = create_food(snake)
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
    pygame.display.set_caption("Practice 11 - Snake")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("arial", 23, bold=True)
    small_font = pygame.font.SysFont("arial", 17)
    food_font = pygame.font.SysFont("arial", 14, bold=True)

    MOVE_EVENT = pygame.USEREVENT + 1
    snake, food, direction = reset_game()
    food_spawned_at = pygame.time.get_ticks()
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
                    food_spawned_at = pygame.time.get_ticks()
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
                is_eating = food is not None and new_head == food[0]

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
                    # Food weight changes the score, while each food counts as
                    # one item toward level progression.
                    score += food[1]
                    foods_in_level += 1
                    food = create_food(snake)
                    food_spawned_at = pygame.time.get_ticks()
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

        # Expired food disappears and a fresh weighted food is placed elsewhere.
        current_time = pygame.time.get_ticks()
        if not game_over and food is not None and current_time - food_spawned_at >= FOOD_LIFETIME_MS:
            food = create_food(snake)
            food_spawned_at = current_time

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
            f"Each food lasts {FOOD_LIFETIME_MS // 1000}s  |  Arrows/WASD to move",
            True, (175, 190, 200)
        )
        screen.blit(score_text, (18, 10))
        screen.blit(level_text, (WIDTH - level_text.get_width() - 18, 10))
        screen.blit(help_text, (18, 48))

        # A slim progress bar shows how much time remains for the current food.
        time_left = max(0, FOOD_LIFETIME_MS - (current_time - food_spawned_at))
        progress = time_left / FOOD_LIFETIME_MS
        pygame.draw.rect(screen, (59, 69, 78), (18, 70, WIDTH - 36, 5), border_radius=3)
        pygame.draw.rect(screen, (100, 210, 145),
                         (18, 70, int((WIDTH - 36) * progress), 5), border_radius=3)

        if food is not None and not board_filled:
            food_position, food_weight = food
            food_colors = {1: RED, 2: (255, 155, 55), 3: (95, 195, 255)}
            draw_cell(screen, food_position, food_colors[food_weight], inset=4)
            weight_image = food_font.render(f"+{food_weight}", True, TEXT)
            pygame.draw.circle(
                screen, (255, 235, 220),
                (food_position[0] * CELL_SIZE + 10,
                 HEADER_HEIGHT + food_position[1] * CELL_SIZE + 10), 3
            )
            screen.blit(weight_image, weight_image.get_rect(center=(
                food_position[0] * CELL_SIZE + CELL_SIZE // 2,
                HEADER_HEIGHT + food_position[1] * CELL_SIZE + CELL_SIZE // 2,
            )))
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
