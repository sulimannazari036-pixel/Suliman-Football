import pygame
import math
import random
import sys

pygame.init()

# Suliman Football 2026 - two-player local football game
WIDTH, HEIGHT = 960, 600
FPS = 60
FIELD = pygame.Rect(24, 24, WIDTH - 48, HEIGHT - 48)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Suliman Football 2026")
clock = pygame.time.Clock()

FONT = pygame.font.Font(None, 42)
SMALL = pygame.font.Font(None, 27)
BIG = pygame.font.Font(None, 72)

GREEN_A = (35, 133, 66)
GREEN_B = (41, 145, 72)
WHITE = (245, 245, 235)
BLUE = (40, 115, 245)
RED = (235, 65, 65)
DARK = (20, 30, 25)
YELLOW = (255, 215, 65)

PLAYER_R = 24
BALL_R = 13
PLAYER_SPEED = 4.5
MATCH_SECONDS = 120

p1 = pygame.Vector2(190, HEIGHT / 2)
p2 = pygame.Vector2(WIDTH - 190, HEIGHT / 2)
ball = pygame.Vector2(WIDTH / 2, HEIGHT / 2)
ball_v = pygame.Vector2(0, 0)

score1 = 0
score2 = 0
game_state = "menu"   # menu, playing, finished
start_ticks = 0
last_goal_time = 0
message = "Tap START to play"

# Touch controls: hold a direction circle to move, tap SHOOT to kick.
# Left player controls are on the left; right player controls are on the right.
controls = {
    "p1_up": pygame.Rect(82, 430, 66, 66),
    "p1_down": pygame.Rect(82, 510, 66, 66),
    "p1_left": pygame.Rect(12, 470, 66, 66),
    "p1_right": pygame.Rect(152, 470, 66, 66),
    "p1_shoot": pygame.Rect(220, 475, 112, 70),
    "p2_up": pygame.Rect(WIDTH-148, 430, 66, 66),
    "p2_down": pygame.Rect(WIDTH-148, 510, 66, 66),
    "p2_left": pygame.Rect(WIDTH-218, 470, 66, 66),
    "p2_right": pygame.Rect(WIDTH-78, 470, 66, 66),
    "p2_shoot": pygame.Rect(WIDTH-332, 475, 112, 70),
}
held_touches = set()
mouse_held = False
mouse_pos = (0, 0)

def reset_positions():
    global p1, p2, ball, ball_v
    p1 = pygame.Vector2(190, HEIGHT / 2)
    p2 = pygame.Vector2(WIDTH - 190, HEIGHT / 2)
    ball = pygame.Vector2(WIDTH / 2, HEIGHT / 2)
    ball_v = pygame.Vector2(0, 0)

def start_game():
    global score1, score2, start_ticks, game_state, message
    score1 = score2 = 0
    reset_positions()
    start_ticks = pygame.time.get_ticks()
    game_state = "playing"
    message = ""

def draw_field():
    screen.fill((18, 75, 42))
    stripe_w = FIELD.width // 10
    for i in range(10):
        color = GREEN_A if i % 2 == 0 else GREEN_B
        pygame.draw.rect(screen, color,
                         (FIELD.left + i * stripe_w, FIELD.top, stripe_w, FIELD.height))
    pygame.draw.rect(screen, WHITE, FIELD, 4)
    pygame.draw.line(screen, WHITE, (WIDTH//2, FIELD.top), (WIDTH//2, FIELD.bottom), 3)
    pygame.draw.circle(screen, WHITE, (WIDTH//2, HEIGHT//2), 78, 3)
    pygame.draw.circle(screen, WHITE, (WIDTH//2, HEIGHT//2), 5)
    # Penalty boxes and goals
    pygame.draw.rect(screen, WHITE, (FIELD.left, HEIGHT//2-115, 105, 230), 3)
    pygame.draw.rect(screen, WHITE, (FIELD.right-105, HEIGHT//2-115, 105, 230), 3)
    pygame.draw.rect(screen, (210, 210, 210), (FIELD.left-17, HEIGHT//2-76, 17, 152), 3)
    pygame.draw.rect(screen, (210, 210, 210), (FIELD.right, HEIGHT//2-76, 17, 152), 3)

def draw_player(pos, color, number):
    pygame.draw.circle(screen, (0, 0, 0), (int(pos.x+3), int(pos.y+4)), PLAYER_R)
    pygame.draw.circle(screen, color, (int(pos.x), int(pos.y)), PLAYER_R)
    pygame.draw.circle(screen, WHITE, (int(pos.x), int(pos.y)), PLAYER_R, 3)
    label = SMALL.render(str(number), True, WHITE)
    screen.blit(label, label.get_rect(center=(int(pos.x), int(pos.y))))

def draw_ball():
    pygame.draw.circle(screen, (0, 0, 0), (int(ball.x+3), int(ball.y+4)), BALL_R)
    pygame.draw.circle(screen, WHITE, (int(ball.x), int(ball.y)), BALL_R)
    pygame.draw.circle(screen, DARK, (int(ball.x), int(ball.y)), BALL_R, 2)
    pygame.draw.circle(screen, DARK, (int(ball.x), int(ball.y)), 4)

def draw_button(rect, label, active=False):
    fill = (255, 205, 70) if active else (25, 35, 35)
    pygame.draw.rect(screen, fill, rect, border_radius=15)
    pygame.draw.rect(screen, WHITE, rect, 3, border_radius=15)
    txt = SMALL.render(label, True, DARK if active else WHITE)
    screen.blit(txt, txt.get_rect(center=rect.center))

def draw_touch_controls():
    labels = {
        "p1_up":"UP", "p1_down":"DOWN", "p1_left":"LEFT", "p1_right":"RIGHT",
        "p1_shoot":"SHOOT", "p2_up":"UP", "p2_down":"DOWN",
        "p2_left":"LEFT", "p2_right":"RIGHT", "p2_shoot":"SHOOT"
    }
    for key, rect in controls.items():
        active = key in held_touches
        draw_button(rect, labels[key], active)

def move_player(pos, prefix, keyboard):
    direction = pygame.Vector2(0, 0)
    up, down, left, right = keyboard
    if up in keys or prefix+"_up" in held_touches: direction.y -= 1
    if down in keys or prefix+"_down" in held_touches: direction.y += 1
    if left in keys or prefix+"_left" in held_touches: direction.x -= 1
    if right in keys or prefix+"_right" in held_touches: direction.x += 1
    if direction.length_squared():
        direction = direction.normalize() * PLAYER_SPEED
        pos += direction
    pos.x = max(FIELD.left + PLAYER_R, min(FIELD.right - PLAYER_R, pos.x))
    pos.y = max(FIELD.top + PLAYER_R, min(FIELD.bottom - PLAYER_R, pos.y))
    return pos

def kick(player, prefix, key):
    global ball_v
    if key in keys or prefix+"_shoot" in held_touches:
        delta = ball - player
        distance = delta.length()
        if distance < 78:
            if distance == 0:
                delta = pygame.Vector2(1 if prefix == "p1" else -1, 0)
            else:
                delta = delta.normalize()
            # Aim generally toward the opponent's goal.
            forward = pygame.Vector2(1, 0) if prefix == "p1" else pygame.Vector2(-1, 0)
            direction = (delta * 0.55 + forward * 0.75).normalize()
            ball_v = direction * 12.5

def collide_players():
    global ball, ball_v
    for player in (p1, p2):
        delta = ball - player
        distance = delta.length()
        minimum = PLAYER_R + BALL_R
        if 0 < distance < minimum:
            direction = delta.normalize()
            ball = player + direction * minimum
            ball_v += direction * 1.7

def update_ball():
    global ball, ball_v, score1, score2, last_goal_time, message
    ball += ball_v
    ball_v *= 0.986
    if ball_v.length() < 0.08:
        ball_v.update(0, 0)

    top, bottom = FIELD.top + BALL_R, FIELD.bottom - BALL_R
    if ball.y < top:
        ball.y = top
        ball_v.y *= -0.82
    elif ball.y > bottom:
        ball.y = bottom
        ball_v.y *= -0.82

    goal_top, goal_bottom = HEIGHT//2 - 76, HEIGHT//2 + 76
    if ball.x < FIELD.left:
        if goal_top < ball.y < goal_bottom:
            score2 += 1
            message = "GOAL! Red team scores"
            last_goal_time = pygame.time.get_ticks()
            reset_positions()
        else:
            ball.x = FIELD.left
            ball_v.x *= -0.82
    elif ball.x > FIELD.right:
        if goal_top < ball.y < goal_bottom:
            score1 += 1
            message = "GOAL! Blue team scores"
            last_goal_time = pygame.time.get_ticks()
            reset_positions()
        else:
            ball.x = FIELD.right
            ball_v.x *= -0.82

def draw_hud(remaining):
    score = FONT.render(f"BLUE  {score1}   -   {score2}  RED", True, WHITE)
    screen.blit(score, score.get_rect(center=(WIDTH//2, 42)))
    timer = SMALL.render(f"{remaining//60:02d}:{remaining%60:02d}", True, YELLOW)
    screen.blit(timer, timer.get_rect(center=(WIDTH//2, 83)))
    hint = SMALL.render("P1: WASD + SPACE     P2: ARROWS + ENTER", True, WHITE)
    screen.blit(hint, hint.get_rect(center=(WIDTH//2, HEIGHT-12)))

def draw_menu():
    draw_field()
    title = BIG.render("SULIMAN FOOTBALL 2026", True, WHITE)
    screen.blit(title, title.get_rect(center=(WIDTH//2, 180)))
    subtitle = FONT.render("Two Player Football", True, YELLOW)
    screen.blit(subtitle, subtitle.get_rect(center=(WIDTH//2, 245)))
    start_rect = pygame.Rect(WIDTH//2-125, 315, 250, 78)
    draw_button(start_rect, "START GAME")
    info = SMALL.render("Touch controls on mobile | Keyboard on computer", True, WHITE)
    screen.blit(info, info.get_rect(center=(WIDTH//2, 440)))
    return start_rect

def draw_finished(remaining):
    draw_field()
    draw_player(p1, BLUE, 1)
    draw_player(p2, RED, 2)
    draw_ball()
    title = BIG.render("MATCH FINISHED", True, WHITE)
    screen.blit(title, title.get_rect(center=(WIDTH//2, 190)))
    result = FONT.render(f"BLUE {score1}  -  {score2} RED", True, YELLOW)
    screen.blit(result, result.get_rect(center=(WIDTH//2, 270)))
    winner = "DRAW!" if score1 == score2 else ("BLUE WINS!" if score1 > score2 else "RED WINS!")
    win_txt = FONT.render(winner, True, WHITE)
    screen.blit(win_txt, win_txt.get_rect(center=(WIDTH//2, 330)))
    again = pygame.Rect(WIDTH//2-125, 400, 250, 72)
    draw_button(again, "PLAY AGAIN")
    return again

running = True
while running:
    clock.tick(FPS)
    keys = pygame.key.get_pressed()
    start_rect = None
    again_rect = None

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            game_state = "menu"
        elif event.type == pygame.MOUSEBUTTONDOWN:
            mouse_held = True
            mouse_pos = event.pos
            if game_state == "menu":
                if start_rect and start_rect.collidepoint(event.pos):
                    start_game()
                else:
                    # Menu button is calculated again below; handle its known bounds.
                    if pygame.Rect(WIDTH//2-125, 315, 250, 78).collidepoint(event.pos):
                        start_game()
            elif game_state == "finished":
                if pygame.Rect(WIDTH//2-125, 400, 250, 72).collidepoint(event.pos):
                    start_game()
            else:
                for name, rect in controls.items():
                    if rect.collidepoint(event.pos):
                        held_touches.add(name)
        elif event.type == pygame.MOUSEBUTTONUP:
            mouse_held = False
            held_touches.clear()
        elif event.type == pygame.FINGERDOWN:
            x, y = int(event.x * WIDTH), int(event.y * HEIGHT)
            if game_state == "menu" and pygame.Rect(WIDTH//2-125, 315, 250, 78).collidepoint((x,y)):
                start_game()
            elif game_state == "finished" and pygame.Rect(WIDTH//2-125, 400, 250, 72).collidepoint((x,y)):
                start_game()
            else:
                for name, rect in controls.items():
                    if rect.collidepoint((x,y)):
                        held_touches.add(name)
        elif event.type in (pygame.FINGERUP,):
            held_touches.clear()

    if game_state == "menu":
        start_rect = draw_menu()
    elif game_state == "playing":
        elapsed = (pygame.time.get_ticks() - start_ticks) // 1000
        remaining = max(0, MATCH_SECONDS - elapsed)
        if remaining <= 0:
            game_state = "finished"
        else:
            p1 = move_player(p1, "p1", (pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d))
            p2 = move_player(p2, "p2", (pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT))
            kick(p1, "p1", pygame.K_SPACE)
            kick(p2, "p2", pygame.K_RETURN)
            collide_players()
            update_ball()

        draw_field()
        draw_player(p1, BLUE, 1)
        draw_player(p2, RED, 2)
        draw_ball()
        draw_hud(remaining)
        draw_touch_controls()
        if message and pygame.time.get_ticks() - last_goal_time < 1400:
            msg = FONT.render(message, True, YELLOW)
            screen.blit(msg, msg.get_rect(center=(WIDTH//2, 125)))
    else:
        again_rect = draw_finished(0)

    pygame.display.flip()

pygame.quit()
sys.exit()
