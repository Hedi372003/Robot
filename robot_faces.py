import pygame
import time
import socket
import threading

pygame.init()

# ================= CONFIG =================

WIDTH, HEIGHT = 600, 600
FPS = 60

BG_COLOR = (200, 200, 200)
SCREEN_BORDER = (50, 50, 50)
SCREEN_INNER = (10, 10, 10)

BLUE = (0, 200, 255)
RED = (255, 60, 60)
PINK = (255, 0, 200)
WHITE = (255, 255, 255)

# ================= ROBOT =================

class RobotFace:

    def __init__(self, screen):
        self.screen = screen
        self.expression = "happy"

        self.blink = False
        self.last_blink = time.time()

        self.expressions = {
            "happy": self.draw_happy,
            "angry": self.draw_angry,
            "sad": self.draw_sad,
            "dizzy": self.draw_dizzy,
            "cry": self.draw_cry,
            "sleepy": self.draw_sleepy,
            "love": self.draw_love,
            "dead": self.draw_dead,
            "surprised": self.draw_surprised,
            "battery": self.draw_battery
        }

        # serveur socket (communication avec Flask)
        threading.Thread(target=self.start_server, daemon=True).start()

    # ================= SOCKET =================

    def start_server(self):
        HOST = "0.0.0.0"
        PORT = 5001

        server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        server.bind((HOST, PORT))
        server.listen(5)

        print("🤖 Robot prêt sur port 5001...")

        while True:
            conn, addr = server.accept()
            data = conn.recv(1024).decode()

            if data:
                cmd = data.strip().lower()
                print("📩 Commande reçue:", cmd)

                if cmd in self.expressions:
                    self.expression = cmd
                else:
                    print("❌ Commande inconnue:", cmd)

            conn.close()

    # ================= DRAW BASE =================

    def draw_screen(self):
        pygame.draw.rect(self.screen, SCREEN_BORDER, (100,120,400,300), border_radius=30)
        pygame.draw.rect(self.screen, SCREEN_INNER, (110,130,380,280), border_radius=25)

    def draw_eyes(self):
        pygame.draw.circle(self.screen, BLUE, (240,230), 30)
        pygame.draw.circle(self.screen, BLUE, (360,230), 30)

        pygame.draw.circle(self.screen, (0,0,0), (240,230), 10)
        pygame.draw.circle(self.screen, (0,0,0), (360,230), 10)

    # ================= EXPRESSIONS =================

    def draw_happy(self):
        self.draw_eyes()
        pygame.draw.arc(self.screen, BLUE, (230,260,140,100), 0, 3.14, 5)

    def draw_angry(self):
        pygame.draw.line(self.screen, RED, (200,210),(260,240),5)
        pygame.draw.line(self.screen, RED, (400,210),(340,240),5)

        pygame.draw.circle(self.screen, RED, (240,240), 20)
        pygame.draw.circle(self.screen, RED, (360,240), 20)

        pygame.draw.line(self.screen, RED, (250,310),(350,310),5)

    def draw_sad(self):
        self.draw_eyes()
        pygame.draw.arc(self.screen, BLUE, (230,300,140,100), 3.14, 6.28, 5)

    def draw_dizzy(self):
        font = pygame.font.SysFont(None, 70)
        self.screen.blit(font.render("@", True, BLUE), (210,200))
        self.screen.blit(font.render("@", True, BLUE), (350,200))

    def draw_cry(self):
        self.draw_eyes()

        pygame.draw.line(self.screen, BLUE, (240,260),(240,310),4)
        pygame.draw.line(self.screen, BLUE, (360,260),(360,310),4)

        pygame.draw.arc(self.screen, BLUE, (230,300,140,100), 3.14, 6.28, 5)

    def draw_sleepy(self):
        pygame.draw.line(self.screen, BLUE, (190,230),(290,230),6)
        pygame.draw.line(self.screen, BLUE, (310,230),(410,230),6)

        pygame.draw.line(self.screen, BLUE, (250,300),(350,300),4)

    def draw_love(self):
        font = pygame.font.SysFont(None, 70)
        self.screen.blit(font.render("♥", True, PINK), (210,200))
        self.screen.blit(font.render("♥", True, PINK), (350,200))

    def draw_dead(self):
        font = pygame.font.SysFont(None, 70)
        self.screen.blit(font.render("X", True, BLUE), (220,200))
        self.screen.blit(font.render("X", True, BLUE), (360,200))

    def draw_surprised(self):
        self.draw_eyes()
        pygame.draw.circle(self.screen, BLUE, (300,310), 35, 5)

    def draw_battery(self):
        pygame.draw.rect(self.screen, BLUE, (230,250,140,60), 4)
        pygame.draw.rect(self.screen, BLUE, (370,270,15,20))
        pygame.draw.rect(self.screen, BLUE, (235,255,100,50))

    # ================= LOGIC =================

    def update(self):

        # clignement automatique
        if time.time() - self.last_blink > 3:
            self.blink = True
            self.last_blink = time.time()

        if self.blink and time.time() - self.last_blink > 0.2:
            self.blink = False

    def draw(self):
        self.draw_screen()

        print("🎭 Expression:", self.expression)

        if self.blink:
            pygame.draw.line(self.screen, BLUE, (190,230),(290,230),8)
            pygame.draw.line(self.screen, BLUE, (310,230),(410,230),8)
            return

        if self.expression not in self.expressions:
            self.expression = "happy"

        self.expressions[self.expression]()


# ================= MAIN =================

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("🤖 Robot Face Web Control")

clock = pygame.time.Clock()
robot = RobotFace(screen)

running = True

while running:

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(BG_COLOR)

    robot.update()
    robot.draw()

    pygame.display.update()
    clock.tick(FPS)

pygame.quit()