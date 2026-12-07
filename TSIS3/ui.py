import pygame

BG = (17, 24, 35)
PANEL = (31, 43, 59)
WHITE = (242, 245, 250)
ACCENT = (70, 170, 245)
MUTED = (165, 178, 195)

class UI:
    def __init__(self, width, height):
        self.width, self.height = width, height
        self.font = pygame.font.SysFont("arial", 25)
        self.small = pygame.font.SysFont("arial", 18)
        self.title = pygame.font.SysFont("arial", 54, bold=True)
        self.buttons = {}
        self.settings_buttons = {}

    def text(self, screen, value, x, y, font=None, color=WHITE, center=True):
        surf = (font or self.font).render(str(value), True, color)
        rect = surf.get_rect(center=(x,y)) if center else surf.get_rect(topleft=(x,y))
        screen.blit(surf, rect)
        return rect

    def button(self, screen, label, rect, key):
        pygame.draw.rect(screen, PANEL, rect, border_radius=10)
        pygame.draw.rect(screen, ACCENT, rect, 2, border_radius=10)
        self.text(screen, label, rect.centerx, rect.centery)
        self.buttons[key] = rect

    def draw_menu(self, screen):
        screen.fill(BG)
        self.text(screen, "RACER", self.width//2, 150, self.title, ACCENT)
        self.text(screen, "TSIS 3 • Arcade Road Challenge", self.width//2, 205, self.small, MUTED)
        for i, label in enumerate(["Play", "Leaderboard", "Settings", "Quit"]):
            self.button(screen, label, pygame.Rect(self.width//2-145, 275+i*76, 290, 56), label.lower())

    def handle_menu_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self.buttons.items():
                if rect.collidepoint(event.pos):
                    return key
        return None

    def draw_name_entry(self, screen, username):
        screen.fill(BG)
        self.text(screen, "WHO'S DRIVING?", self.width//2, 220, self.title, ACCENT)
        self.text(screen, "Enter your name and press ENTER", self.width//2, 300, self.font)
        pygame.draw.rect(screen, PANEL, (self.width//2-190, 350, 380, 62), border_radius=8)
        pygame.draw.rect(screen, ACCENT, (self.width//2-190, 350, 380, 62), 2, border_radius=8)
        self.text(screen, username + "▌", self.width//2, 381)

    def draw_settings(self, screen, settings):
        screen.fill(BG)
        self.text(screen, "SETTINGS", self.width//2, 105, self.title, ACCENT)
        values = [
            ("Sound", "On" if settings.get("sound", True) else "Off"),
            ("Car color", settings.get("car_color", "Blue")),
            ("Difficulty", settings.get("difficulty", "Normal")),
        ]
        self.settings_buttons = {}
        for i, (label, value) in enumerate(values):
            y = 230 + i*105
            self.text(screen, label, self.width//2-120, y, self.font, WHITE, False)
            rect = pygame.Rect(self.width//2+45, y-22, 190, 48)
            self.button(screen, value, rect, f"setting_{i}")
            self.settings_buttons[f"setting_{i}"] = rect
        self.button(screen, "Back / Save", pygame.Rect(self.width//2-130, 570, 260, 55), "settings_back")

    def handle_settings_event(self, event, settings):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self.settings_buttons.items():
                if rect.collidepoint(event.pos):
                    if key == "settings_back":
                        return "back"
                    if key == "setting_0":
                        settings["sound"] = not settings.get("sound", True)
                    elif key == "setting_1":
                        colors = ["Blue", "Red", "Green", "Yellow"]
                        settings["car_color"] = colors[(colors.index(settings.get("car_color", "Blue"))+1) % len(colors)]
                    elif key == "setting_2":
                        levels = ["Easy", "Normal", "Hard"]
                        settings["difficulty"] = levels[(levels.index(settings.get("difficulty", "Normal"))+1) % len(levels)]
        return None

    def draw_hud(self, screen, game):
        pygame.draw.rect(screen, (12, 17, 25), (0,0,self.width,76))
        self.text(screen, f"Score: {game.score}", 105, 24, self.small, WHITE, False)
        self.text(screen, f"Coins: {game.coins}", 105, 51, self.small, WHITE, False)
        self.text(screen, f"Distance: {game.distance:.1f} km", 330, 24, self.small, WHITE, False)
        self.text(screen, f"To finish: {max(0, 5000-game.distance):.1f} km", 330, 51, self.small, WHITE, False)
        power = game.active_power or "None"
        remaining = f" ({game.power_remaining:.1f}s)" if power == "Nitro" else ""
        self.text(screen, f"Power: {power}{remaining}", 650, 24, self.small, WHITE, False)
        self.text(screen, f"Repairs: {game.crashes}", 650, 51, self.small, WHITE, False)
        if game.event_text_timer > 0:
            self.text(screen, game.event_text, self.width//2, 105, self.font, (255,220,90))

    def draw_leaderboard(self, screen, entries):
        screen.fill(BG)
        self.text(screen, "TOP 10 DRIVERS", self.width//2, 90, self.title, ACCENT)
        headers = ["#", "Name", "Score", "Distance"]
        xs = [190, 355, 555, 735]
        for x, h in zip(xs, headers):
            self.text(screen, h, x, 180, self.font, ACCENT)
        for i, row in enumerate(entries[:10]):
            y = 225 + i*38
            vals = [i+1, row.get("name","Driver"), row.get("score",0), f'{row.get("distance",0)} km']
            for x, val in zip(xs, vals):
                self.text(screen, val, x, y, self.small)
        self.button(screen, "Back", pygame.Rect(self.width//2-100, 625, 200, 48), "back")

    def handle_back_event(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and self.buttons.get("back", pygame.Rect(0,0,0,0)).collidepoint(event.pos)

    def draw_gameover(self, screen, game):
        screen.fill(BG)
        self.text(screen, "RACE OVER", self.width//2, 145, self.title, (245,100,90))
        self.text(screen, f"Score: {game.score}", self.width//2, 250)
        self.text(screen, f"Distance: {game.distance:.1f} km", self.width//2, 300)
        self.text(screen, f"Coins collected: {game.coins}", self.width//2, 350)
        self.button(screen, "Retry", pygame.Rect(self.width//2-145, 440, 290, 55), "retry")
        self.button(screen, "Main Menu", pygame.Rect(self.width//2-145, 515, 290, 55), "menu")

    def handle_gameover_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key in ("retry", "menu"):
                if self.buttons.get(key, pygame.Rect(0,0,0,0)).collidepoint(event.pos):
                    return key
        return None

    def draw_pause(self, screen):
        overlay = pygame.Surface((self.width,self.height), pygame.SRCALPHA)
        overlay.fill((0,0,0,170))
        screen.blit(overlay,(0,0))
        self.text(screen, "PAUSED", self.width//2, 280, self.title, ACCENT)
        self.text(screen, "ESC — resume     M — main menu", self.width//2, 355, self.font)
