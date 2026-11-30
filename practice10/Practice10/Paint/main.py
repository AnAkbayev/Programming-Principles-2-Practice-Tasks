"""A compact Pygame paint program with brush, shapes, eraser, and palette."""

import sys

import pygame


# The canvas fills the right side of the window; the toolbar stays on the left.
WIDTH, HEIGHT = 1000, 700
PANEL_WIDTH = 200
CANVAS_WIDTH = WIDTH - PANEL_WIDTH
BACKGROUND = (248, 248, 245)
PANEL = (35, 41, 49)
PANEL_LIGHT = (49, 57, 67)
TEXT = (245, 247, 250)
MUTED = (184, 193, 202)

# Clicking a swatch selects the color used by freehand and shape tools.
PALETTE = [
    (25, 28, 34), (235, 65, 65), (250, 145, 45), (245, 210, 50),
    (90, 190, 90), (40, 165, 200), (60, 105, 225), (150, 85, 200),
    (235, 115, 165), (255, 255, 255),
]
TOOLS = ("Freehand", "Rectangle", "Circle", "Eraser")


def draw_button(screen: pygame.Surface, rect: pygame.Rect, label: str,
                selected: bool, font: pygame.font.Font) -> None:
    """Draw a labeled tool button and highlight the selected tool."""
    fill = (62, 132, 190) if selected else PANEL_LIGHT
    pygame.draw.rect(screen, fill, rect, border_radius=7)
    pygame.draw.rect(screen, (100, 112, 125), rect, width=1, border_radius=7)
    image = font.render(label, True, TEXT)
    screen.blit(image, image.get_rect(center=rect.center))


def shape_bounds(start: tuple[int, int], end: tuple[int, int]) -> pygame.Rect:
    """Make a positive-size rectangle from two drag points."""
    left = min(start[0], end[0])
    top = min(start[1], end[1])
    return pygame.Rect(left, top, abs(end[0] - start[0]), abs(end[1] - start[1]))


def draw_preview(screen: pygame.Surface, tool: str, start: tuple[int, int],
                 end: tuple[int, int], color: tuple[int, int, int], width: int) -> None:
    """Show an outline of a rectangle or circle before the mouse is released."""
    if tool == "Rectangle":
        rect = shape_bounds(start, end)
        if rect.width > 0 and rect.height > 0:
            pygame.draw.rect(screen, color, rect, max(1, width))
    elif tool == "Circle":
        radius = round(pygame.Vector2(end).distance_to(start))
        if radius > 0:
            pygame.draw.circle(screen, color, start, radius, max(1, width))


def main() -> None:
    """Set up the drawing surface and handle toolbar and mouse input."""
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Practice 10 - Paint")
    clock = pygame.time.Clock()
    title_font = pygame.font.SysFont("arial", 25, bold=True)
    button_font = pygame.font.SysFont("arial", 16, bold=True)
    label_font = pygame.font.SysFont("arial", 15)

    # Keep canvas pixels on their own surface so the artwork persists each frame.
    canvas = pygame.Surface((CANVAS_WIDTH, HEIGHT))
    canvas.fill(BACKGROUND)
    tool = "Freehand"
    color = PALETTE[0]
    brush_width = 6
    drawing = False
    start = (PANEL_WIDTH, 0)
    last = (PANEL_WIDTH, 0)
    current = (PANEL_WIDTH, 0)

    tool_buttons = {
        name: pygame.Rect(14, 70 + index * 43, 172, 34)
        for index, name in enumerate(TOOLS)
    }
    clear_button = pygame.Rect(14, 527, 172, 36)
    smaller_button = pygame.Rect(14, 585, 80, 34)
    larger_button = pygame.Rect(106, 585, 80, 34)
    swatches = []
    for index, swatch_color in enumerate(PALETTE):
        column = index % 5
        row = index // 5
        swatches.append((swatch_color, pygame.Rect(18 + column * 34, 390 + row * 39, 26, 26)))

    running = True
    while running:
        clock.tick(60)
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                    brush_width = min(50, brush_width + 2)
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    brush_width = max(1, brush_width - 2)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if event.pos[0] < PANEL_WIDTH:
                    # Toolbar clicks change the selected tool, color, or canvas.
                    for name, rect in tool_buttons.items():
                        if rect.collidepoint(event.pos):
                            tool = name
                    for swatch_color, rect in swatches:
                        if rect.collidepoint(event.pos):
                            color = swatch_color
                    if clear_button.collidepoint(event.pos):
                        canvas.fill(BACKGROUND)
                    if smaller_button.collidepoint(event.pos):
                        brush_width = max(1, brush_width - 2)
                    if larger_button.collidepoint(event.pos):
                        brush_width = min(50, brush_width + 2)
                else:
                    # Start a stroke or a shape only when the canvas is clicked.
                    drawing = True
                    start = (event.pos[0] - PANEL_WIDTH, event.pos[1])
                    last = start
                    current = event.pos
                    if tool in ("Freehand", "Eraser"):
                        stroke_color = BACKGROUND if tool == "Eraser" else color
                        radius = max(1, brush_width // 2)
                        pygame.draw.circle(canvas, stroke_color, start, radius)
            elif event.type == pygame.MOUSEMOTION:
                current = event.pos
                if drawing and event.pos[0] >= PANEL_WIDTH and tool in ("Freehand", "Eraser"):
                    point = (event.pos[0] - PANEL_WIDTH, event.pos[1])
                    stroke_color = BACKGROUND if tool == "Eraser" else color
                    # A thick line plus round endpoints makes a smooth brush stroke.
                    pygame.draw.line(canvas, stroke_color, last, point, brush_width)
                    pygame.draw.circle(canvas, stroke_color, point, max(1, brush_width // 2))
                    last = point
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
                end = (event.pos[0] - PANEL_WIDTH, event.pos[1])
                if tool == "Rectangle":
                    rect = shape_bounds(start, end)
                    if rect.width > 0 and rect.height > 0:
                        pygame.draw.rect(canvas, color, rect, max(1, brush_width))
                elif tool == "Circle":
                    radius = round(pygame.Vector2(end).distance_to(start))
                    if radius > 0:
                        pygame.draw.circle(canvas, color, start, radius, max(1, brush_width))
                drawing = False

        # Draw the left toolbar and the persistent canvas.
        screen.fill(PANEL)
        pygame.draw.rect(screen, (20, 24, 30), (0, 0, PANEL_WIDTH, 54))
        screen.blit(title_font.render("Practice 10", True, TEXT), (14, 10))
        screen.blit(label_font.render("Paint", True, MUTED), (143, 19))

        screen.blit(label_font.render("TOOLS", True, MUTED), (15, 53))
        for name, rect in tool_buttons.items():
            draw_button(screen, rect, name, tool == name, button_font)

        screen.blit(label_font.render("COLORS", True, MUTED), (15, 365))
        for swatch_color, rect in swatches:
            pygame.draw.rect(screen, swatch_color, rect, border_radius=5)
            outline = (255, 255, 255) if swatch_color == color else (110, 120, 130)
            pygame.draw.rect(screen, outline, rect, width=2, border_radius=5)

        draw_button(screen, clear_button, "Clear canvas", False, button_font)
        screen.blit(label_font.render(f"Brush size: {brush_width}px", True, TEXT), (14, 570))
        draw_button(screen, smaller_button, "− Smaller", False, button_font)
        draw_button(screen, larger_button, "+ Larger", False, button_font)
        screen.blit(label_font.render("Drag on canvas to draw", True, MUTED), (14, 635))
        screen.blit(label_font.render("Esc closes the window", True, MUTED), (14, 655))

        screen.blit(canvas, (PANEL_WIDTH, 0))
        pygame.draw.rect(screen, (105, 115, 125),
                         (PANEL_WIDTH, 0, CANVAS_WIDTH, HEIGHT), width=2)
        # Draw temporary outlines on top of the canvas while a shape is dragged.
        if drawing and tool in ("Rectangle", "Circle"):
            draw_preview(screen, tool, (start[0] + PANEL_WIDTH, start[1]),
                         current, color, brush_width)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
