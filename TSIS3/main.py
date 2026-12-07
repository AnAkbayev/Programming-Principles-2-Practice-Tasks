import pygame
from racer import RacerGame
from ui import UI
from persistence import load_settings, save_settings, load_leaderboard, add_score

WIDTH, HEIGHT = 900, 700
FPS = 60

def main():
    pygame.init()
    pygame.display.set_caption("TSIS 3 — Racer")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()

    settings = load_settings()
    leaderboard = load_leaderboard()
    game = RacerGame(WIDTH, HEIGHT, settings)
    ui = UI(WIDTH, HEIGHT)

    screen_name = "menu"
    username = ""
    input_active = False
    game_result_saved = False
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)
        events = pygame.event.get()

        for event in events:
            if event.type == pygame.QUIT:
                running = False
            elif screen_name == "menu":
                action = ui.handle_menu_event(event)
                if action == "play":
                    screen_name, username, input_active = "name", "", True
                elif action == "leaderboard":
                    screen_name = "leaderboard"
                elif action == "settings":
                    screen_name = "settings"
                elif action == "quit":
                    running = False
            elif screen_name == "name":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        username = username.strip() or "Driver"
                        game.start(username)
                        game_result_saved = False
                        screen_name = "game"
                    elif event.key == pygame.K_BACKSPACE:
                        username = username[:-1]
                    elif event.unicode.isprintable() and len(username) < 16:
                        username += event.unicode
            elif screen_name == "settings":
                action = ui.handle_settings_event(event, settings)
                if action == "back":
                    save_settings(settings)
                    game.apply_settings(settings)
                    screen_name = "menu"
            elif screen_name == "leaderboard":
                if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
                    screen_name = "menu"
                if ui.handle_back_event(event):
                    screen_name = "menu"
            elif screen_name == "game":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    screen_name = "pause"
                elif screen_name == "pause":
                    pass
                game.handle_event(event)
            elif screen_name == "pause":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        screen_name = "game"
                    elif event.key == pygame.K_m:
                        screen_name = "menu"
            elif screen_name == "gameover":
                action = ui.handle_gameover_event(event)
                if action == "retry":
                    game.start(username)
                    game_result_saved = False
                    screen_name = "game"
                elif action == "menu":
                    screen_name = "menu"

        if screen_name == "game":
            game.update(dt)
            if game.game_over and not game_result_saved:
                record = {
                    "name": username,
                    "score": game.score,
                    "distance": round(game.distance, 1),
                    "coins": game.coins,
                }
                leaderboard = add_score(record)
                game_result_saved = True
                screen_name = "gameover"

        if screen_name == "game":
            game.draw(screen)
            ui.draw_hud(screen, game)
        elif screen_name == "menu":
            ui.draw_menu(screen)
        elif screen_name == "name":
            ui.draw_name_entry(screen, username)
        elif screen_name == "settings":
            ui.draw_settings(screen, settings)
        elif screen_name == "leaderboard":
            ui.draw_leaderboard(screen, leaderboard)
        elif screen_name == "gameover":
            ui.draw_gameover(screen, game)
        elif screen_name == "pause":
            game.draw(screen)
            ui.draw_pause(screen)

        pygame.display.flip()

    save_settings(settings)
    pygame.quit()

if __name__ == "__main__":
    main()
