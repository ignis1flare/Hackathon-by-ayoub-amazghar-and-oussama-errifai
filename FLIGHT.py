import sys
import random
import os
from PyQt5.QtWidgets import QApplication, QWidget, QPushButton, QLabel
from PyQt5.QtGui import QPainter, QPixmap, QColor, QFont
from PyQt5.QtCore import Qt, QTimer, QRect, QUrl
from PyQt5.QtMultimedia import QMediaPlayer, QMediaContent

WIDTH = 900
HEIGHT = 700

class Game(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Space Shooter")
        self.setFixedSize(WIDTH, HEIGHT)

        BASE_DIR = os.path.dirname(os.path.abspath(__file__))

        self.background = QPixmap(os.path.join(BASE_DIR, "Space Background (2).png"))
        self.player_img = QPixmap(os.path.join(BASE_DIR, "flight.png"))
        self.enemy_img = QPixmap(os.path.join(BASE_DIR, "enemy.png"))
        self.gameover_img = QPixmap(os.path.join(BASE_DIR, "GAME_OVER.png"))

        self.music = QMediaPlayer()
        self.music.setMedia(QMediaContent(QUrl.fromLocalFile(os.path.join(BASE_DIR, "music.mp3"))))
        self.music.setVolume(50)
        self.music.play()

        self.game_started = False
        self.game_over = False

        self.player_x = WIDTH // 2
        self.player_y = HEIGHT - 140

        self.speed = 7
        self.keys = set()

        self.bullets = []
        self.enemies = []

        self.score = 0
        self.spawn_timer = 0
        self.max_enemies = 6

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_game)
        self.timer.start(16)

        # ===== MENU (FIXED & CLEAN) =====
        self.menu_panel = QLabel(self)
        self.menu_panel.setGeometry(WIDTH//2 - 220, HEIGHT//2 - 200, 440, 320)
        self.menu_panel.setStyleSheet("""
            background-color: rgba(0, 0, 0, 200);
            border-radius: 25px;
            border: 2px solid cyan;
        """)

        self.title = QLabel("SPACE SHOOTER", self.menu_panel)
        self.title.setGeometry(0, 40, 440, 60)
        self.title.setAlignment(Qt.AlignCenter)
        self.title.setFont(QFont("Arial", 26, QFont.Bold))
        self.title.setStyleSheet("color: cyan;")

        self.subtitle = QLabel("WASD to move • Mouse to shoot", self.menu_panel)
        self.subtitle.setGeometry(0, 110, 440, 40)
        self.subtitle.setAlignment(Qt.AlignCenter)
        self.subtitle.setFont(QFont("Arial", 11))
        self.subtitle.setStyleSheet("color: white;")

        self.start_btn = QPushButton("START GAME", self.menu_panel)
        self.start_btn.setGeometry(120, 200, 200, 60)
        self.start_btn.setFont(QFont("Arial", 14, QFont.Bold))
        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #00bcd4;
                color: black;
                border-radius: 15px;
            }
            QPushButton:hover {
                background-color: #00ffff;
            }
        """)
        self.start_btn.clicked.connect(self.start_game)

    def start_game(self):
        self.game_started = True
        self.menu_panel.hide()

    def spawn_enemy(self):
        self.enemies.append({
            "x": random.randint(50, WIDTH - 120),
            "y": random.randint(-500, -50),
            "dir": random.choice([-1, 1])
        })

    # ===== MOUSE SHOOT =====
    def mousePressEvent(self, event):
        if not self.game_started or self.game_over:
            return

        if event.button() == Qt.LeftButton:
            self.bullets.append({
                "x": self.player_x + 36,
                "y": self.player_y,
                "dy": -20
            })

    def update_game(self):
        if not self.game_started or self.game_over:
            self.update()
            return

        # enemy spawn slowly
        if self.spawn_timer < 60:
            self.spawn_timer += 1

        if len(self.enemies) < self.max_enemies and self.spawn_timer >= 60:
            self.spawn_enemy()
            self.spawn_timer = 0

        # ===== MOVEMENT (WASD FIXED) =====
        if Qt.Key_A in self.keys:
            self.player_x -= self.speed
        if Qt.Key_D in self.keys:
            self.player_x += self.speed
        if Qt.Key_W in self.keys:
            self.player_y -= self.speed
        if Qt.Key_S in self.keys:
            self.player_y += self.speed

        self.player_x = max(0, min(self.player_x, WIDTH - 80))
        self.player_y = max(0, min(self.player_y, HEIGHT - 80))

        # bullets
        for b in self.bullets:
            b["y"] += b["dy"]

        self.bullets = [b for b in self.bullets if b["y"] > -30]

        # enemies
        for e in self.enemies:
            e["y"] += 4
            e["x"] += e["dir"] * 3

            if e["x"] <= 0 or e["x"] >= WIDTH - 80:
                e["dir"] *= -1

            if e["y"] > HEIGHT:
                e["y"] = random.randint(-400, -100)
                e["x"] = random.randint(50, WIDTH - 100)

        player_rect = QRect(self.player_x, self.player_y, 80, 80)

        for e in self.enemies:
            if player_rect.intersects(QRect(e["x"], e["y"], 70, 70)):
                self.game_over = True

        for b in self.bullets[:]:
            br = QRect(b["x"], b["y"], 10, 20)

            for e in self.enemies[:]:
                er = QRect(e["x"], e["y"], 70, 70)

                if br.intersects(er):
                    if b in self.bullets:
                        self.bullets.remove(b)
                    if e in self.enemies:
                        self.enemies.remove(e)
                    self.score += 1
                    self.spawn_enemy()
                    break

        self.update()

    def paintEvent(self, event):
        p = QPainter(self)

        if not self.background.isNull():
            p.drawPixmap(0, 0, WIDTH, HEIGHT, self.background)
        else:
            p.fillRect(self.rect(), QColor(0, 0, 0))

        if self.game_started and not self.game_over:
            if not self.player_img.isNull():
                p.drawPixmap(self.player_x, self.player_y, 80, 80, self.player_img)

        for b in self.bullets:
            p.setBrush(QColor("cyan"))
            p.setPen(Qt.NoPen)
            p.drawRect(b["x"], b["y"], 8, 20)

        for e in self.enemies:
            if not self.enemy_img.isNull():
                p.drawPixmap(e["x"], e["y"], 70, 70, self.enemy_img)
            else:
                p.setBrush(QColor("red"))
                p.drawRect(e["x"], e["y"], 70, 70)

        p.setPen(Qt.white)
        p.setFont(QFont("Arial", 18))
        p.drawText(20, 40, f"Score: {self.score}")

        if self.game_over:
            p.setFont(QFont("Arial", 22, QFont.Bold))
            p.drawText(WIDTH//2 - 90, HEIGHT//2, "GAME OVER")

    def keyPressEvent(self, event):
        if not self.game_started:
            return
        self.keys.add(event.key())

    def keyReleaseEvent(self, event):
        if event.key() in self.keys:
            self.keys.remove(event.key())

if __name__ == "__main__":
    app = QApplication(sys.argv)
    g = Game()
    g.show()
    sys.exit(app.exec_())