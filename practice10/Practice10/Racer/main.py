"""A small, self-contained lane racer made with Pygame.

All graphics are drawn in code, so the project does not need external assets.
"""

import random
import sys

import pygame


# Window and road dimensions. The road leaves a strip of grass on each side.
WIDTH, HEIGHT = 480, 720
ROAD_LEFT, ROAD_RIGHT = 70, 410
ROAD_WIDTH = ROAD_RIGHT - ROAD_LEFT
FPS = 60

# Colors are named to make drawing code easier to read.
GRASS = (42, 130, 67)
ROAD = (55, 58, 64)
WHITE = (245, 245, 235)
YELLOW = (255, 205, 45)
RED = (220, 55, 60)
BLUE = (60, 135, 235)
BLACK = (24, 26, 30)


def make_car(color: tuple[int, int, int]) -> pygame.Surface:
    """Build a simple top-down car sprite using Pygame drawing commands."""
    image = pygame.Surface((48, 82), pygame.SRCALPHA)
    pygame.draw.rect(image, BLACK, (4, 5, 40, 72), border_radius=10)
    pygame.draw.rect(image, color, (7, 4, 34, 72), border_radius=9)
    pygame.draw.rect(image, (175, 220, 235), (12, 17, 24, 18), border_radius=5)
    pygame.draw.rect(image, (35, 55, 72), (12, 43, 24, 17), border_radius=4)
    # Headlights and tail lights make the car direction easy to see.
    pygame.draw.rect(image, (255, 250, 190), (9, 5, 8, 5), border_radius=2)
    pygame.draw.rect(image, (255, 250, 190), (31, 5, 8, 5), border_radius=2)
    pygame.draw.rect(image, RED, (9, 70, 8, 5), border_radius=2)
    pygame.draw.rect(image, RED, (31, 70, 8, 5), border_radius=2)
    return image


class Player(pygame.sprite.Sprite):
    """The player's car, steered left and right with the keyboard."""

    def __init__(self) -> None:
        super().__init__()
        self.image = make_car(BLUE)
        self.rect = self.image.get_rect(midbottom=(WIDTH // 2, HEIGHT - 24))
        self.speed = 330  # Horizontal movement speed in pixels per second.

    def steer(self, keys: pygame.key.ScancodeWrapper, seconds: float) -> None:
        """Move and keep the car inside the road edges."""
        direction = int(keys[pygame.K_RIGHT] or keys[pygame.K_d]) - int(
            keys[pygame.K_LEFT] or keys[pygame.K_a]
        )
        self.rect.x += int(direction * self.speed * seconds)
        self.rect.left = max(ROAD_LEFT + 10, self.rect.left)
        self.rect.right = min(ROAD_RIGHT - 10, self.rect.right)


class EnemyCar(pygame.sprite.Sprite):
    """An oncoming car that travels down the road."""

    def __init__(self) -> None:
        super().__init__()
        self.image = make_car(random.choice((RED, (245, 155, 45), (175, 80, 190))))
        self.rect = self.image.get_rect()
        # Choose a lane center and start above the visible screen.
        lane_centers = (ROAD_LEFT + 70, ROAD_LEFT + 170, ROAD_LEFT + 270)
        self.rect.midtop = (random.choice(lane_centers), -self.rect.height)
        self.y = float(self.rect.y)

    def move_down(self, speed: float, seconds: float) -> None:
        """Update the car's vertical position using elapsed frame time."""
        self.y += speed * seconds
        self.rect.y = round(self.y)


class Coin(pygame.sprite.Sprite):
    """A collectible road coin drawn as a gold token."""

    def __init__(self) -> None:
        super().__init__()
        self.image = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(self.image, (190, 125, 15), (15, 15), 14)
        pygame.draw.circle(self.image, YELLOW, (15, 15), 11)
        pygame.draw.circle(self.image, (255, 235, 115), (15, 15), 6, 2)
        self.rect = self.image.get_rect()
        self.rect.center = (
            random.randint(ROAD_LEFT + 24, ROAD_RIGHT - 24),
            -20,
        )
        self.y = float(self.rect.y)

    def move_down(self, speed: float, seconds: float) -> None:
        """Let coins scroll toward the player with the road traffic."""
        self.y += speed * seconds
        self.rect.y = round(self.y)


def draw_road(screen: pygame.Surface, dash_offset: float) -> None:
    """Draw the road, roadside grass, and animated dashed lane markings."""
    screen.fill(GRASS)
    pygame.draw.rect(screen, ROAD, (ROAD_LEFT, 0, ROAD_WIDTH, HEIGHT))
    pygame.draw.rect(screen, WHITE, (ROAD_LEFT + 7, 0, 5, HEIGHT))
    pygame.draw.rect(screen, WHITE, (ROAD_RIGHT - 12, 0, 5, HEIGHT))
    # Two dashed separators create three lanes. Their offset suggests motion.
    for lane_x in (ROAD_LEFT + ROAD_WIDTH // 3, ROAD_LEFT + 2 * ROAD_WIDTH // 3):
        y = -70 + int(dash_offset)
        while y < HEIGHT:
            pygame.draw.rect(screen, (210, 210, 205), (lane_x - 3, y, 6, 42))
            y += 90


def draw_label(screen: pygame.Surface, font: pygame.font.Font, text: str,
               position: tuple[int, int], right_aligned: bool = False) -> None:
    """Render a small label with a dark backing for contrast."""
    image = font.render(text, True, WHITE)
    if right_aligned:
        position = (position[0] - image.get_width(), position[1])
    background = pygame.Rect(position[0] - 8, position[1] - 4,
                             image.get_width() + 16, image.get_height() + 8)
    pygame.draw.rect(screen, (28, 31, 36), background, border_radius=6)
    screen.blit(image, position)


def reset_game() -> tuple[Player, pygame.sprite.Group, pygame.sprite.Group, int, int]:
    """Create a fresh player and empty sprite groups for a restart."""
    player = Player()
    enemies = pygame.sprite.Group()
    coins = pygame.sprite.Group()
    return player, enemies, coins, 0, 0


def main() -> None:
    """Initialize Pygame and run the game's event/update/draw loop."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Practice 10 - Racer")
    clock = pygame.time.Clock()
    small_font = pygame.font.SysFont("arial", 22, bold=True)
    title_font = pygame.font.SysFont("arial", 48, bold=True)

    # Pygame user events spawn traffic and coins at timed intervals.
    SPAWN_ENEMY = pygame.USEREVENT + 1
    SPAWN_COIN = pygame.USEREVENT + 2
    pygame.time.set_timer(SPAWN_ENEMY, 1000)
    pygame.time.set_timer(SPAWN_COIN, 700)

    player, enemies, coins, score, coin_count = reset_game()
    game_over = False
    road_speed = 280.0
    dash_offset = 0.0
    running = True

    while running:
        seconds = min(clock.tick(FPS) / 1000.0, 0.05)

        # Handle window controls, restarts, and timed sprite creation.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif game_over and event.key == pygame.K_r:
                    player, enemies, coins, score, coin_count = reset_game()
                    game_over = False
                    road_speed = 280.0
            elif not game_over and event.type == SPAWN_ENEMY:
                enemies.add(EnemyCar())
            elif not game_over and event.type == SPAWN_COIN:
                # Random chance creates coins at irregular intervals.
                if random.random() < 0.72:
                    coins.add(Coin())

        if not game_over:
            player.steer(pygame.key.get_pressed(), seconds)
            dash_offset = (dash_offset + road_speed * seconds) % 90
            # Traffic gradually speeds up as the player survives longer.
            road_speed += 1.5 * seconds

            for enemy in list(enemies):
                enemy.move_down(road_speed, seconds)
                if enemy.rect.top > HEIGHT:
                    enemy.kill()
                    score += 1

            for coin in list(coins):
                coin.move_down(road_speed, seconds)
                if coin.rect.top > HEIGHT:
                    coin.kill()

            # A collision ends the current run. Coins use a separate group.
            if pygame.sprite.spritecollideany(player, enemies):
                game_over = True
            for coin in pygame.sprite.spritecollide(player, coins, dokill=True):
                coin_count += 1

        # Draw a fresh frame, then draw sprites and score text over the road.
        draw_road(screen, dash_offset)
        enemies.draw(screen)
        coins.draw(screen)
        screen.blit(player.image, player.rect)
        draw_label(screen, small_font, f"Passed: {score}", (ROAD_LEFT + 18, 16))
        draw_label(screen, small_font, f"Coins: {coin_count}",
                   (ROAD_RIGHT - 18, 16), right_aligned=True)

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((10, 12, 16, 175))
            screen.blit(overlay, (0, 0))
            title = title_font.render("CRASH!", True, WHITE)
            hint = small_font.render("Press R to race again  |  Esc to quit", True, WHITE)
            screen.blit(title, title.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 30)))
            screen.blit(hint, hint.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 28)))

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
