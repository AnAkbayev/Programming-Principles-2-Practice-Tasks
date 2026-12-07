import pygame
BG=(18,25,34); PANEL=(34,48,62); WHITE=(240,245,250); ACCENT=(80,190,230); MUTED=(165,180,195)
class GameUI:
    def __init__(self,w,h):
        self.w,self.h=w,h; self.font=pygame.font.SysFont("arial",23); self.small=pygame.font.SysFont("arial",16); self.title=pygame.font.SysFont("arial",48,True); self.buttons={}; self.setting_rects={}; self.username_back=pygame.Rect(w//2-90,480,180,48)
    def text(self,s,t,x,y,f=None,c=WHITE):
        a=(f or self.font).render(str(t),True,c); s.blit(a,a.get_rect(center=(x,y)))
    def button(self,s,label,r,key):
        pygame.draw.rect(s,PANEL,r,border_radius=9); pygame.draw.rect(s,ACCENT,r,2,border_radius=9); self.text(s,label,r.centerx,r.centery); self.buttons[key]=r
    def draw_menu(self,s):
        s.fill(BG); self.text(s,"SNAKE",self.w//2,150,self.title,ACCENT); self.text(s,"TSIS 4 • PostgreSQL Edition",self.w//2,205,self.small,MUTED)
        for i,label in enumerate(["Play","Leaderboard","Settings","Quit"]): self.button(s,label,pygame.Rect(self.w//2-145,260+i*75,290,55),label.lower())
    def menu_event(self,e):
        if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
            for k,r in self.buttons.items():
                if r.collidepoint(e.pos): return k
    def draw_username(self,s,name):
        s.fill(BG); self.text(s,"ENTER USERNAME",self.w//2,220,self.title,ACCENT); self.text(s,"Type your name and press ENTER",self.w//2,290,self.small)
        pygame.draw.rect(s,PANEL,(self.w//2-210,335,420,65),border_radius=8); pygame.draw.rect(s,ACCENT,(self.w//2-210,335,420,65),2,border_radius=8); self.text(s,name+"▌",self.w//2,367); self.button(s,"Back",self.username_back,"username_back")
    def draw_hud(self,s,g):
        self.text(s,f"Player: {g.username}",105,20,self.small); self.text(s,f"Score: {g.score}",105,43,self.small); self.text(s,f"Level: {g.level}",105,66,self.small)
        self.text(s,f"Personal best: {g.best}",440,20,self.small); power=g.active or "None"
        if g.active in ("Speed boost","Slow motion"): power+=f" {max(0,(g.active_deadline-pygame.time.get_ticks())/1000):.1f}s"
        self.text(s,f"Power: {power}",440,43,self.small); self.text(s,"Arrows/WASD • ESC pause",440,66,self.small,MUTED)
    def draw_settings(self,s,d):
        s.fill(BG); self.text(s,"SETTINGS",self.w//2,100,self.title,ACCENT); rows=[("Grid overlay","On" if d["grid"] else "Off"),("Sound","On" if d["sound"] else "Off"),("Snake color",str(d["snake_color"]))]; self.setting_rects={}
        for i,(label,val) in enumerate(rows):
            y=235+i*100; self.text(s,label,self.w//2-130,y); r=pygame.Rect(self.w//2+40,y-22,250,48); self.button(s,val,r,f"set{i}"); self.setting_rects[f"set{i}"]=r
        self.button(s,"Save & Back",pygame.Rect(self.w//2-130,565,260,55),"settings_back")
    def settings_event(self,e,d):
        if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
            for k,r in self.setting_rects.items():
                if r.collidepoint(e.pos):
                    if k=="settings_back": return True
                    if k=="set0": d["grid"]=not d["grid"]
                    elif k=="set1": d["sound"]=not d["sound"]
                    else:
                        colors=[[80,210,120],[70,155,245],[235,90,85],[240,195,65],[190,110,225]]
                        d["snake_color"]=colors[(colors.index(d["snake_color"])+1)%len(colors)] if d["snake_color"] in colors else colors[0]
        return False
    def draw_leaderboard(self,s,rows):
        s.fill(BG); self.text(s,"TOP 10 SCORES",self.w//2,85,self.title,ACCENT)
        for label,x in [("#",95),("Username",225),("Score",415),("Level",535),("Date",675)]: self.text(s,label,x,160,self.small,ACCENT)
        for i,r in enumerate(rows[:10]):
            y=205+i*32; date=r["played_at"].strftime("%Y-%m-%d") if r.get("played_at") else "—"
            for val,x in [(i+1,95),(r["username"],225),(r["score"],415),(r["level_reached"],535),(date,675)]: self.text(s,val,x,y,self.small)
        if not rows: self.text(s,"No scores yet — be the first!",self.w//2,260,self.small,MUTED)
        self.button(s,"Back",pygame.Rect(self.w//2-90,570,180,48),"back")
    def back_event(self,e): return e.type==pygame.MOUSEBUTTONDOWN and e.button==1 and self.buttons.get("back",pygame.Rect(0,0,0,0)).collidepoint(e.pos)
    def draw_gameover(self,s,g):
        s.fill(BG); self.text(s,"GAME OVER",self.w//2,145,self.title,(245,105,95)); self.text(s,f"Final score: {g.score}",self.w//2,235); self.text(s,f"Level reached: {g.level}",self.w//2,285); self.text(s,f"Personal best: {g.best}",self.w//2,335)
        self.button(s,"Retry",pygame.Rect(self.w//2-140,420,280,52),"retry"); self.button(s,"Main Menu",pygame.Rect(self.w//2-140,490,280,52),"menu")
    def gameover_event(self,e):
        if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
            for k in ("retry","menu"):
                if self.buttons.get(k,pygame.Rect(0,0,0,0)).collidepoint(e.pos): return k
    def draw_pause(self,s):
        a=pygame.Surface((self.w,self.h),pygame.SRCALPHA); a.fill((0,0,0,175)); s.blit(a,(0,0)); self.text(s,"PAUSED",self.w//2,280,self.title,ACCENT); self.text(s,"ESC — resume    M — main menu",self.w//2,350)
