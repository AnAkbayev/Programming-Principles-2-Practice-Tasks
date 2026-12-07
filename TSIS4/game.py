import random, pygame
from ui import GameUI
CELL=20; COLS=30; ROWS=24; X0=100; Y0=90
class SnakeGame:
    def __init__(self,w,h,settings):
        self.w,self.h=w,h; self.ui=GameUI(w,h); self.apply_settings(settings); self.start("Player")
    def apply_settings(self,s):
        self.color=tuple(s["snake_color"]); self.grid=s["grid"]; self.sound=s["sound"]
    def start(self,name,best=0):
        self.username=name; self.best=best; self.snake=[(15,12),(14,12),(13,12)]; self.direction=(1,0); self.next=(1,0)
        self.score=0; self.level=1; self.eaten=0; self.over=False; self.blocks=[]; self.food=None; self.poison=None
        self.power=None; self.power_deadline=0; self.active=None; self.active_deadline=0; self.last=pygame.time.get_ticks()
        self.spawn_food(); self.spawn_poison(); self.spawn_power()
    def occupied(self):
        a=set(self.snake)|set(self.blocks)
        for p in (self.food,self.poison): 
            if p: a.add(p)
        if self.power: a.add(self.power["pos"])
        return a
    def empty(self):
        cells=[(x,y) for x in range(COLS) for y in range(ROWS) if (x,y) not in self.occupied()]
        return random.choice(cells) if cells else None
    def spawn_food(self):
        self.food=self.empty(); self.value=random.choices([1,2,3,5],[55,25,15,5])[0]
        self.food_deadline=pygame.time.get_ticks()+random.randint(7000,11000) if self.food and random.random()<.35 else 0
    def spawn_poison(self): self.poison=self.empty()
    def spawn_power(self):
        if self.power: return
        p=self.empty()
        if p: self.power={"pos":p,"kind":random.choice(["Speed boost","Slow motion","Shield"])}; self.power_deadline=pygame.time.get_ticks()+8000
    def add_blocks(self):
        hx,hy=self.snake[0]; safe={(hx+dx,hy+dy) for dx in range(-3,4) for dy in range(-3,4)}
        candidates=[(x,y) for x in range(1,COLS-1) for y in range(1,ROWS-1) if (x,y) not in safe and (x,y) not in self.occupied()]
        random.shuffle(candidates); self.blocks.extend(candidates[:min(4+self.level*2,len(candidates))])
    def handle_event(self,e):
        if e.type==pygame.KEYDOWN:
            d={pygame.K_UP:(0,-1),pygame.K_w:(0,-1),pygame.K_DOWN:(0,1),pygame.K_s:(0,1),pygame.K_LEFT:(-1,0),pygame.K_a:(-1,0),pygame.K_RIGHT:(1,0),pygame.K_d:(1,0)}.get(e.key)
            if d and d!=(-self.direction[0],-self.direction[1]): self.next=d
    def update(self,now):
        if self.over: return
        if self.active in ("Speed boost","Slow motion") and now>=self.active_deadline: self.active=None
        if self.power and now>=self.power_deadline: self.power=None
        if self.food and self.food_deadline and now>=self.food_deadline: self.food=None; self.spawn_food()
        delay=max(55,150-(self.level-1)*12)
        if self.active=="Speed boost": delay=max(35,int(delay*.65))
        if self.active=="Slow motion": delay=int(delay*1.65)
        if now-self.last<delay: return
        self.last=now; self.direction=self.next; hx,hy=self.snake[0]; head=(hx+self.direction[0],hy+self.direction[1])
        eating=head==self.food
        collision=head[0]<0 or head[0]>=COLS or head[1]<0 or head[1]>=ROWS or head in (self.snake if eating else self.snake[:-1]) or head in self.blocks
        if collision:
            if self.active=="Shield": self.active=None; return
            self.over=True; return
        self.snake.insert(0,head)
        if eating:
            self.score+=self.value*10; self.eaten+=1; self.food=None; self.spawn_food()
            if self.eaten%5==0:
                self.level+=1
                if self.level>=3: self.add_blocks()
        elif head==self.poison:
            self.poison=None
            for _ in range(2):
                if len(self.snake)>1: self.snake.pop()
            if len(self.snake)<=1: self.over=True; return
            self.spawn_poison()
        elif self.power and head==self.power["pos"]:
            self.active=self.power["kind"]; self.active_deadline=now+5000 if self.active!="Shield" else 0
            self.power=None; self.spawn_power()
        else: self.snake.pop()
        if not self.power and random.random()<.025: self.spawn_power()
    def cell_rect(self,p,pad=1): return (X0+p[0]*CELL+pad,Y0+p[1]*CELL+pad,CELL-2*pad,CELL-2*pad)
    def draw(self,s):
        s.fill((18,25,34)); pygame.draw.rect(s,(28,39,48),(X0,Y0,COLS*CELL,ROWS*CELL))
        pygame.draw.rect(s,(190,205,215),(X0,Y0,COLS*CELL,ROWS*CELL),3)
        if self.grid:
            for x in range(COLS+1): pygame.draw.line(s,(43,56,66),(X0+x*CELL,Y0),(X0+x*CELL,Y0+ROWS*CELL))
            for y in range(ROWS+1): pygame.draw.line(s,(43,56,66),(X0,Y0+y*CELL),(X0+COLS*CELL,Y0+y*CELL))
        for p in self.blocks: pygame.draw.rect(s,(115,125,140),self.cell_rect(p))
        if self.food: pygame.draw.rect(s,(245,190,55),self.cell_rect(self.food,3),border_radius=5)
        if self.poison: pygame.draw.rect(s,(155,35,55),self.cell_rect(self.poison,3),border_radius=5)
        if self.power:
            col={"Speed boost":(45,155,255),"Slow motion":(160,115,235),"Shield":(55,220,220)}[self.power["kind"]]
            pygame.draw.rect(s,col,self.cell_rect(self.power["pos"],2),border_radius=5)
        for p in self.snake[1:]: pygame.draw.rect(s,self.color,self.cell_rect(p,2),border_radius=5)
        pygame.draw.rect(s,tuple(min(255,c+25) for c in self.color),self.cell_rect(self.snake[0],1),border_radius=5)
