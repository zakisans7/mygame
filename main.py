import os
import pyxel

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FPS = 30
TIME_LIMIT = 30
BONUS_TIME = 2
YELLOW_RATE = 0.05
SPAWN_INTERVAL = 15

YELLOW_GIFT = 48

GIFT_TOP = 16
GIFT_BOTTOM = 120 - 32
GIFT_VY_MAX = 0.8
GIFT_TURN_RATE = 0.03


class App:
    def __init__(self):
        pyxel.init(160, 120, title="Go Santa!", fps=FPS)
        self.speed = 0.8
        self.cloud_x = 0
        self.cloud_speed = 1
        pyxel.load(os.path.join(BASE_DIR, "my_resource.pyxres"))
        self.reset()
        pyxel.run(self.update, self.draw)

    def reset(self):
        self.x = 0
        self.y = 50
        self.score = 0
        self.time_left = TIME_LIMIT * FPS
        self.gifts = []
        self.game_over = False
        pyxel.playm(0, loop=True)

    def spawn_gift(self):
        is_yellow = pyxel.rndf(0, 1) < YELLOW_RATE
        self.gifts.append({
            "x": pyxel.width,
            "y": pyxel.rndi(GIFT_TOP, GIFT_BOTTOM),
            "vx": pyxel.rndf(1, 2),
            "vy": pyxel.rndf(-GIFT_VY_MAX, GIFT_VY_MAX),
            "yellow": is_yellow,
            "u": YELLOW_GIFT if is_yellow else pyxel.rndi(0, 2) * 16,
        })

    def update(self):
        if self.game_over:
            if pyxel.btnp(pyxel.KEY_SPACE):
                self.reset()
            return

        if pyxel.btn(pyxel.KEY_LEFT):
            self.x -= self.speed

        if pyxel.btn(pyxel.KEY_RIGHT):
            self.x += self.speed

        if pyxel.btn(pyxel.KEY_UP):
            self.y -= self.speed

        if pyxel.btn(pyxel.KEY_DOWN):
            self.y += self.speed

        self.x = max(0, min(self.x, pyxel.width - 32))
        self.y = max(0, min(self.y, pyxel.height - 16))

        self.cloud_x = (self.cloud_x + self.cloud_speed) % 32

        if pyxel.frame_count % SPAWN_INTERVAL == 0:
            self.spawn_gift()

        for gift in self.gifts[:]:
            gift["x"] -= gift["vx"]
            if pyxel.rndf(0, 1) < GIFT_TURN_RATE:
                gift["vy"] = pyxel.rndf(-GIFT_VY_MAX, GIFT_VY_MAX)
            gift["y"] += gift["vy"]
            if gift["y"] < GIFT_TOP or gift["y"] > GIFT_BOTTOM:
                gift["y"] = max(GIFT_TOP, min(gift["y"], GIFT_BOTTOM))
                gift["vy"] = -gift["vy"]

            if self.hit_santa(gift["x"], gift["y"]):
                self.score += 100
                if gift["yellow"]:
                    self.time_left += BONUS_TIME * FPS
                self.gifts.remove(gift)
            elif gift["x"] < -16:
                self.gifts.remove(gift)

        self.time_left -= 1
        if self.time_left <= 0:
            self.time_left = 0
            self.game_over = True
            pyxel.stop()

    def hit_santa(self, gx, gy):
        sx, sy, sw, sh = self.x + 4, self.y + 3, 24, 10
        gx, gy, gw, gh = gx + 4, gy + 4, 8, 8
        return sx < gx + gw and gx < sx + sw and sy < gy + gh and gy < sy + sh

    def draw_cloud_row(self, offset_x, y, v, flip):
        h = -16 if flip else 16
        for x in range(offset_x - 32, pyxel.width + 32, 32):
            pyxel.blt(x, y, 0, 0, v, 16, h, 0)
            pyxel.blt(x + 16, y, 0, 0, v, -16, h, 0)

    def draw(self):
        pyxel.cls(0)
        pyxel.bltm(0, 0, 0, 0, 0, 160, 120)

        pyxel.rect(0, 0, pyxel.width, 8, 5)
        pyxel.rect(0, pyxel.height - 8, pyxel.width, 8, 5)
        self.draw_cloud_row(16, 8, 80, True)
        self.draw_cloud_row(16, pyxel.height - 24, 80, False)

        for gift in self.gifts:
            pyxel.blt(gift["x"], gift["y"], 0, gift["u"], 16, 16, 16, 2)

        pyxel.blt(self.x, self.y, 0, 0, 32, -32, 16, 0)

        offset = -int(self.cloud_x)
        self.draw_cloud_row(offset, 0, 96, True)
        self.draw_cloud_row(offset, pyxel.height - 16, 96, False)

        seconds = (self.time_left + FPS - 1) // FPS
        pyxel.text(4, 4, f"SCORE:{self.score}", 7)
        pyxel.text(pyxel.width - 36, 4, f"TIME:{seconds}", 7)

        if self.game_over:
            pyxel.text(62, 52, "TIME UP!", 10)
            pyxel.text(42, 62, "PUSH SPACE KEY", 7)


App()
