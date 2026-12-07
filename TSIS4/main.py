import pygame
from game import SnakeGame
from db import Database
from config import DB_CONFIG,load_settings,save_settings
W,H=800,640
def main():
    pygame.init(); pygame.display.set_caption("TSIS 4 — Snake"); screen=pygame.display.set_mode((W,H)); clock=pygame.time.Clock()
    settings=load_settings(); db=Database(DB_CONFIG); db.initialize(); game=SnakeGame(W,H,settings)
    page="menu"; name=""; best=0; rows=[]; saved=False; running=True
    while running:
        now=pygame.time.get_ticks(); clock.tick(60)
        for e in pygame.event.get():
            if e.type==pygame.QUIT: running=False
            elif page=="menu":
                a=game.ui.menu_event(e)
                if a=="play": page="username"; name=""
                elif a=="leaderboard": rows=db.top_scores(); page="leaderboard"
                elif a=="settings": page="settings"
                elif a=="quit": running=False
            elif page=="username":
                if e.type==pygame.KEYDOWN:
                    if e.key==pygame.K_RETURN:
                        name=name.strip()[:50] or "Player"; best=db.personal_best(name); game.start(name,best); saved=False; page="playing"
                    elif e.key==pygame.K_BACKSPACE: name=name[:-1]
                    elif e.unicode.isprintable() and len(name)<50: name+=e.unicode
                if e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and game.ui.username_back.collidepoint(e.pos): page="menu"
            elif page=="settings":
                if game.ui.settings_event(e,settings): save_settings(settings); game.apply_settings(settings); page="menu"
            elif page=="leaderboard":
                if game.ui.back_event(e) or (e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE): page="menu"
            elif page=="playing":
                if e.type==pygame.KEYDOWN and e.key==pygame.K_ESCAPE: page="paused"
                game.handle_event(e)
            elif page=="paused":
                if e.type==pygame.KEYDOWN:
                    if e.key==pygame.K_ESCAPE: page="playing"
                    elif e.key==pygame.K_m: page="menu"
            elif page=="gameover":
                a=game.ui.gameover_event(e)
                if a=="retry": best=db.personal_best(name); game.start(name,best); saved=False; page="playing"
                elif a=="menu": page="menu"
        if page=="playing":
            game.update(now)
            if game.over and not saved:
                try: db.save_result(name,game.score,game.level); best=db.personal_best(name)
                except Exception as exc: print("Database save failed:",exc)
                game.best=max(best,game.score); saved=True; page="gameover"
        if page=="playing": game.draw(screen); game.ui.draw_hud(screen,game)
        elif page=="menu": game.ui.draw_menu(screen)
        elif page=="username": game.ui.draw_username(screen,name)
        elif page=="settings": game.ui.draw_settings(screen,settings)
        elif page=="leaderboard": game.ui.draw_leaderboard(screen,rows)
        elif page=="gameover": game.ui.draw_gameover(screen,game)
        elif page=="paused": game.draw(screen); game.ui.draw_pause(screen)
        pygame.display.flip()
    save_settings(settings); db.close(); pygame.quit()
if __name__=="__main__": main()
