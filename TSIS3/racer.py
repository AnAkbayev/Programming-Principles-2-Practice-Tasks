import random
import pygame

LANES = 4
ROAD_WIDTH = 520
ROAD_X = 190

class RacerGame:
    def __init__(self, width, height, settings):
        self.width, self.height = width, height
        self.apply_settings(settings)
        self.player_w, self.player_h = 48, 82
        self.player_y = height - 130
        self.lane = 1
        self.entities = []
        self.particles = []
        self.reset_state()

    def apply_settings(self, settings):
        self.settings = settings
        self.difficulty = settings.get("difficulty", "Normal")
        self.car_color = settings.get("car_color", "Blue")
        self.sound_on = settings.get("sound", True)
        self.speed_factor = {"Easy": 0.82, "Normal": 1.0, "Hard": 1.2}.get(self.difficulty, 1.0)

    def reset_state(self):
        self.elapsed = 0
        self.distance = 0.0
        self.coins = 0
        self.score = 0
        self.base_speed = 270 * self.speed_factor
        self.road_offset = 0
        self.spawn_timer = 0.8
        self.coin_timer = 1.0
        self.power_bonus = 0
        self.power_timer = 3.5
        self.event_timer = 7.0
        self.active_power = None
        self.power_remaining = 0
        self.shield = False
        self.crashes = 0
        self.game_over = False
        self.entities = []
        self.player_invulnerable = 0
        self.event_text = ""
        self.event_text_timer = 0
        self.nitro_bonus = 0

    def start(self, username):
        self.reset_state()
        self.username = username
        self.lane = 1

    def lane_center(self, lane):
        return ROAD_X + ROAD_WIDTH * (lane + 0.5) / LANES

    def player_rect(self):
        return pygame.Rect(int(self.lane_center(self.lane) - self.player_w / 2),
                           self.player_y, self.player_w, self.player_h)

    def handle_event(self, event):
        if event.type == pygame.KEYDOWN and not self.game_over:
            if event.key in (pygame.K_LEFT, pygame.K_a):
                self.lane = max(0, self.lane - 1)
            elif event.key in (pygame.K_RIGHT, pygame.K_d):
                self.lane = min(LANES - 1, self.lane + 1)

    def difficulty_level(self):
        return min(5, int(self.distance // 500))

    def update(self, dt):
        if self.game_over:
            return
        self.elapsed += dt
        level = self.difficulty_level()
        speed = self.base_speed + level * 24 + self.nitro_bonus
        self.distance += speed * dt / 10
        self.road_offset = (self.road_offset + speed * dt) % 80
        self.player_invulnerable = max(0, self.player_invulnerable - dt)
        self.event_text_timer = max(0, self.event_text_timer - dt)

        if self.active_power == "Nitro":
            self.power_remaining -= dt
            if self.power_remaining <= 0:
                self.active_power = None
                self.nitro_bonus = 0

        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn_traffic_or_hazard(speed)
            interval = max(0.42, 1.35 - level * 0.13)
            self.spawn_timer = random.uniform(interval * 0.75, interval * 1.25)

        self.coin_timer -= dt
        if self.coin_timer <= 0:
            self.spawn_coin(speed)
            self.coin_timer = random.uniform(1.0, 1.7)

        self.power_timer -= dt
        if self.power_timer <= 0:
            self.spawn_powerup(speed)
            self.power_timer = random.uniform(7, 11)

        self.event_timer -= dt
        if self.event_timer <= 0:
            self.spawn_road_event(speed)
            self.event_timer = random.uniform(10, 15)

        for item in self.entities[:]:
            item["y"] += item["speed"] * dt
            if item["kind"] == "barrier" and item.get("moving"):
                item["x"] += item["direction"] * 95 * dt
                if item["x"] < ROAD_X + 20 or item["x"] > ROAD_X + ROAD_WIDTH - 20:
                    item["direction"] *= -1
            if item["kind"] == "power":
                item["ttl"] -= dt
                if item["ttl"] <= 0:
                    self.entities.remove(item)
                    continue
            rect = self.entity_rect(item)
            if rect.top > self.height + 50:
                self.entities.remove(item)
                continue
            if rect.colliderect(self.player_rect()):
                self.handle_collision(item)
        self.score = int(self.distance * 2 + self.coins * 100 + self.power_bonus + self.crashes * 25)
        if self.distance >= 5000:
            self.game_over = True
            self.event_text = "FINISH!"
            self.event_text_timer = 5

    def safe_lane(self):
        occupied = {e["lane"] for e in self.entities if e["y"] < 180}
        choices = [i for i in range(LANES) if i not in occupied and i != self.lane]
        if not choices:
            choices = [i for i in range(LANES) if i not in occupied]
        return random.choice(choices) if choices else random.randrange(LANES)

    def spawn_traffic_or_hazard(self, speed):
        lane = self.safe_lane()
        kind = random.choices(["traffic", "oil", "pothole", "barrier"], [45, 22, 20, 13])[0]
        if kind == "barrier":
            lane = random.randrange(LANES)
        self.entities.append({
            "kind": kind, "lane": lane, "x": self.lane_center(lane),
            "y": -100, "speed": speed * random.uniform(0.78, 1.03),
            "moving": False, "direction": random.choice([-1, 1]),
        })

    def spawn_coin(self, speed):
        lane = self.safe_lane()
        value = random.choices([1, 2, 5], [68, 25, 7])[0]
        self.entities.append({"kind": "coin", "lane": lane, "x": self.lane_center(lane),
                              "y": -35, "speed": speed * 0.9, "value": value})

    def spawn_powerup(self, speed):
        lane = self.safe_lane()
        kind = random.choice(["Nitro", "Shield", "Repair"])
        self.entities.append({"kind": "power", "power": kind, "lane": lane,
                              "x": self.lane_center(lane), "y": -50,
                              "speed": speed * 0.8, "ttl": 9.0})

    def spawn_road_event(self, speed):
        event = random.choice(["moving barrier", "speed bump", "nitro strip"])
        lane = self.safe_lane()
        if event == "moving barrier":
            self.entities.append({"kind": "barrier", "lane": lane,
                "x": self.lane_center(lane), "y": -80, "speed": speed * .8,
                "moving": True, "direction": random.choice([-1, 1])})
            self.event_text = "MOVING BARRIER!"
        elif event == "speed bump":
            self.entities.append({"kind": "bump", "lane": lane,
                "x": self.lane_center(lane), "y": -40, "speed": speed})
            self.event_text = "SPEED BUMP!"
        else:
            self.entities.append({"kind": "strip", "lane": lane,
                "x": self.lane_center(lane), "y": -80, "speed": speed})
            self.event_text = "NITRO STRIP!"
        self.event_text_timer = 2.2

    def entity_rect(self, item):
        x, y = int(item["x"]), int(item["y"])
        kind = item["kind"]
        sizes = {"traffic": (48, 82), "oil": (58, 35), "pothole": (48, 35),
                 "barrier": (72, 28), "power": (36, 36), "coin": (28, 28),
                 "bump": (100, 20), "strip": (95, 38)}
        w, h = sizes.get(kind, (40, 40))
        return pygame.Rect(x - w // 2, y - h // 2, w, h)

    def handle_collision(self, item):
        kind = item["kind"]
        if kind == "power":
            self.collect_power(item)
            self.entities.remove(item)
            return
        if kind == "strip":
            self.nitro_bonus = 150
            self.active_power = "Nitro"
            self.power_remaining = 3.5
            self.entities.remove(item)
            return
        if kind == "coin":
            self.coins += item.get("value", 1)
            self.entities.remove(item)
            return
        if kind == "bump":
            self.distance = max(0, self.distance - 3)
            self.entities.remove(item)
            return
        if self.player_invulnerable > 0:
            self.entities.remove(item)
            return
        if self.shield:
            self.shield = False
            self.active_power = None
            self.entities.remove(item)
            self.event_text = "SHIELD BLOCKED HIT!"
            self.event_text_timer = 1.5
            return
        if self.crashes > 0:
            self.crashes -= 1
            self.entities.remove(item)
            self.player_invulnerable = 1.2
            self.event_text = "CRASH AVOIDED — REPAIR USED"
            self.event_text_timer = 1.5
            return
        self.game_over = True

    def collect_power(self, item):
        power = item["power"]
        if self.active_power is not None:
            return
        self.active_power = power
        if power == "Nitro":
            self.nitro_bonus = 170
            self.power_remaining = 4.0
        elif power == "Shield":
            self.shield = True
            self.power_remaining = 0
        elif power == "Repair":
            self.crashes = min(1, self.crashes + 1)
            self.power_bonus += 50
            self.active_power = None
            self.power_remaining = 0
        self.power_bonus += 25
        self.event_text = f"{power.upper()} COLLECTED!"
        self.event_text_timer = 1.5

    def draw(self, screen):
        screen.fill((24, 115, 54))
        pygame.draw.rect(screen, (55, 57, 62), (ROAD_X, 0, ROAD_WIDTH, self.height))
        pygame.draw.rect(screen, (235, 235, 220), (ROAD_X + 8, 0, 5, self.height))
        pygame.draw.rect(screen, (235, 235, 220), (ROAD_X + ROAD_WIDTH - 13, 0, 5, self.height))
        for i in range(1, LANES):
            x = ROAD_X + ROAD_WIDTH * i / LANES
            for y in range(-80, self.height, 80):
                yy = int(y + self.road_offset)
                pygame.draw.rect(screen, (210, 210, 195), (int(x - 2), yy, 4, 42))
        for item in self.entities:
            self.draw_entity(screen, item)
        color = {"Blue": (50, 145, 245), "Red": (225, 65, 65),
                 "Green": (60, 190, 100), "Yellow": (235, 195, 55)}.get(self.car_color, (50,145,245))
        rect = self.player_rect()
        pygame.draw.rect(screen, color, rect, border_radius=9)
        pygame.draw.rect(screen, (25, 30, 38), (rect.x + 7, rect.y + 12, rect.width - 14, 22), border_radius=5)
        pygame.draw.rect(screen, (235, 235, 235), (rect.x + 7, rect.y + 4, 8, 6))
        pygame.draw.rect(screen, (235, 235, 235), (rect.right - 15, rect.y + 4, 8, 6))
        if self.shield:
            pygame.draw.ellipse(screen, (80, 210, 255), rect.inflate(18, 18), 3)
        if self.player_invulnerable > 0 and int(self.elapsed * 12) % 2 == 0:
            pygame.draw.rect(screen, (255,255,255), rect, 3, border_radius=9)

    def draw_entity(self, screen, item):
        rect = self.entity_rect(item)
        kind = item["kind"]
        if kind == "traffic":
            pygame.draw.rect(screen, (190, 65, 65), rect, border_radius=8)
            pygame.draw.rect(screen, (35, 40, 48), (rect.x+7, rect.y+12, rect.width-14, 20), border_radius=4)
        elif kind == "oil":
            pygame.draw.ellipse(screen, (18, 20, 25), rect)
            pygame.draw.ellipse(screen, (75, 80, 90), rect, 2)
        elif kind == "pothole":
            pygame.draw.ellipse(screen, (25, 25, 25), rect)
            pygame.draw.ellipse(screen, (95, 95, 95), rect, 3)
        elif kind == "barrier":
            pygame.draw.rect(screen, (235, 130, 35), rect, border_radius=4)
            for x in range(rect.left+5, rect.right, 18):
                pygame.draw.line(screen, (255, 235, 190), (x, rect.top+3), (x+10, rect.bottom-3), 4)
        elif kind == "coin":
            pygame.draw.circle(screen, (245, 195, 45), rect.center, 13)
            pygame.draw.circle(screen, (255, 235, 135), rect.center, 13, 2)
            font = pygame.font.SysFont("arial", 15, bold=True)
            screen.blit(font.render(str(item.get("value", 1)), True, (80, 55, 10)),
                        (rect.centerx-4, rect.centery-9))
        elif kind == "power":
            colors = {"Nitro": (40, 160, 255), "Shield": (70, 220, 230), "Repair": (75, 220, 110)}
            pygame.draw.circle(screen, colors[item["power"]], rect.center, 17)
            pygame.draw.circle(screen, (255,255,255), rect.center, 17, 2)
            font = pygame.font.SysFont("arial", 17, bold=True)
            letter = {"Nitro":"N", "Shield":"S", "Repair":"R"}[item["power"]]
            screen.blit(font.render(letter, True, (20,30,40)), (rect.centerx-5, rect.centery-10))
        elif kind == "bump":
            pygame.draw.rect(screen, (240, 190, 55), rect, border_radius=5)
            pygame.draw.line(screen, (80, 70, 50), (rect.left+8, rect.centery), (rect.right-8, rect.centery), 3)
        elif kind == "strip":
            pygame.draw.rect(screen, (40, 175, 245), rect, border_radius=5)
            for x in range(rect.left+5, rect.right, 20):
                pygame.draw.line(screen, (220,245,255), (x, rect.top+5), (x+10, rect.bottom-5), 4)
