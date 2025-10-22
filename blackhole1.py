# blackhole1.py

import pygame
import sys
import math
import time

# ---------- CONFIG ----------
WIDTH, HEIGHT = 900, 640
BG_COLOR = (6, 8, 20)
RAY_COLOR = (255, 230, 170)
MASS_COLOR = (220, 70, 70)
NUM_RAYS = 75           # moderate number for performance
MAX_STEPS = 850         # steps per ray
DT = 0.6                # step size for ray marching
DRAW_EVERY_N = 1        # draw every Nth point (1 = full detail; increase to reduce GPU)
G = 1000.0              # gravitational scale (visual)
CAPTURE_RADIUS = 6.0    # if ray comes closer than this, it's considered trapped
GR_MODE = "GR"          # mode name label
NEWTON_MODE = "NEWTON"  # mode name label

# Heuristics / tuning for GR-like deflection (not physically exact; visually pleasing)
GR_THETA_SCALE = 4000.0   # larger => stronger GR bending
GR_EXPONENT = 1.4         # affect falloff with distance

# performance tuning: limit per-frame ray recalculation if not needed (mass moved/changed)
# we'll simply recompute each frame because mass is interactive; fine for interactivity.
# ----------------------------

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Black Hole — Upgraded Light Bending")
clock = pygame.time.Clock()
font = pygame.font.Font(None, 22)

# central mass initial state
mass_pos = pygame.Vector2(WIDTH // 2, HEIGHT // 2)
mass_value = 200.0

# state
rays_on = True
mode = NEWTON_MODE
show_vectors = False

# utility
def limit_vec(v, max_len):
    if v.length_squared() > max_len * max_len:
        v.scale_to_length(max_len)

def trace_ray_newton(origin, direction, mass_pos, mass_value):
    """Ray tracing using Newtonian-like acceleration (educational)."""
    pos = pygame.Vector2(origin)
    vel = pygame.Vector2(direction)
    path = [pos.copy()]
    trapped = False

    for step in range(MAX_STEPS):
        r = pos - mass_pos
        dist_sq = r.length_squared()
        if dist_sq < 1.0:
            path.append(mass_pos.copy())
            trapped = True
            break

        # Newtonian-like acceleration magnitude
        acc_mag = G * mass_value / dist_sq
        # direction toward mass
        acc = (-r.normalize()) * acc_mag
        # scale acceleration visually so it doesn't blow up
        vel += acc * (DT / 1000.0)
        pos += vel * DT

        path.append(pos.copy())

        # stop if ray leaves screen region bounds
        if pos.x < -80 or pos.x > WIDTH + 80 or pos.y < -80 or pos.y > HEIGHT + 80:
            break

    return path, trapped, vel

def trace_ray_gr(origin, direction, mass_pos, mass_value):
    """Ray tracing using a GR-approximation: rotate velocity slightly toward mass each step.
    This avoids the full geodesic calculation but produces smooth curved paths.
    """
    pos = pygame.Vector2(origin)
    vel = pygame.Vector2(direction)
    path = [pos.copy()]
    trapped = False

    for step in range(MAX_STEPS):
        r = pos - mass_pos
        dist = r.length()
        if dist < 1.0:
            path.append(mass_pos.copy())
            trapped = True
            break

        # heuristic small-angle rotation magnitude (radians per step)
        # theta ~ scale * M / (r^exponent) scaled by DT
        theta = (GR_THETA_SCALE * mass_value) / (max(dist, 1.0) ** GR_EXPONENT)
        theta *= (DT / 1000.0)  # scale with DT for frame-rate stability

        # rotate vel slightly toward the mass center (choose rotation sign using cross product)
        # compute sign: cross(vel, -r) positive means -r is to left of vel; we rotate vel toward -r
        cross = vel.x * (-r.y) - vel.y * (-r.x)
        sign = -1 if cross < 0 else 1
        # limit theta so it doesn't jump
        theta = max(-0.25, min(0.25, sign * theta))

        vel.rotate_ip(theta * (180.0 / math.pi))  # rotate in degrees
        pos += vel * DT
        path.append(pos.copy())

        # stop if off-screen
        if pos.x < -80 or pos.x > WIDTH + 80 or pos.y < -80 or pos.y > HEIGHT + 80:
            break

    return path, trapped, vel

def draw_mass(surface, pos, value):
    radius = max(6, int(min(72, value * 0.15)))
    pygame.draw.circle(surface, MASS_COLOR, (int(pos.x), int(pos.y)), radius)
    pygame.draw.circle(surface, (255, 255, 255), (int(pos.x), int(pos.y)), radius, 1)

def draw_path(surface, points, color, width=1):
    if len(points) < 2:
        return
    # reduce drawing density for performance
    if DRAW_EVERY_N <= 1:
        pygame.draw.lines(surface, color, False, [(int(p.x), int(p.y)) for p in points], width)
    else:
        pts = [(int(points[i].x), int(points[i].y)) for i in range(0, len(points), DRAW_EVERY_N)]
        if len(pts) >= 2:
            pygame.draw.lines(surface, color, False, pts, width)

def draw_vector(surface, origin, vec, color=(180,200,255)):
    end = origin + vec * 12.0  # scale for visibility
    pygame.draw.line(surface, color, (int(origin.x), int(origin.y)), (int(end.x), int(end.y)), 2)
    # small head
    try:
        ang = math.atan2(vec.y, vec.x)
        head1 = end - pygame.Vector2(math.cos(ang - 0.4), math.sin(ang - 0.4)) * 8
        head2 = end - pygame.Vector2(math.cos(ang + 0.4), math.sin(ang + 0.4)) * 8
        pygame.draw.polygon(surface, color, [(int(end.x), int(end.y)), (int(head1.x), int(head1.y)), (int(head2.x), int(head2.y))])
    except Exception:
        pass

def main():
    global mass_pos, mass_value, rays_on, mode, show_vectors

    dragging = False
    last_mouse = pygame.Vector2(0, 0)
    frame_timer = time.time()

    # For average deflection computation
    deflection_samples = []

    while True:
        dt_ms = clock.tick(60)  # cap to 60 FPS, get actual ms between frames
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit(0)
                if event.key == pygame.K_SPACE:
                    rays_on = not rays_on
                if event.key == pygame.K_m:
                    mode = GR_MODE if mode == NEWTON_MODE else NEWTON_MODE
                if event.key == pygame.K_v:
                    show_vectors = not show_vectors
                if event.key == pygame.K_s:
                    # save screenshot
                    pygame.image.save(screen, f"blackhole_snapshot_{int(time.time())}.png")
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # left click
                    mx, my = event.pos
                    if pygame.Vector2(mx, my).distance_to(mass_pos) < 48:
                        dragging = True
                        last_mouse = pygame.Vector2(mx, my)
                elif event.button == 4:  # scroll up
                    mass_value += 10
                elif event.button == 5:  # scroll down
                    mass_value = max(10, mass_value - 10)
            elif event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    dragging = False
            elif event.type == pygame.MOUSEMOTION and dragging:
                mx, my = event.pos
                mass_pos = pygame.Vector2(mx, my)

        screen.fill(BG_COLOR)

        trapped_count = 0
        deflection_samples.clear()
        sample_vector_info = None

        if rays_on:
            spacing = HEIGHT / (NUM_RAYS + 1)
            # emit rays from left edge
            for i in range(1, NUM_RAYS + 1):
                y = spacing * i
                origin = pygame.Vector2(-30, y)
                direction = pygame.Vector2(1.0, 0.0)  # initial rightwards
                if mode == NEWTON_MODE:
                    path, trapped, final_vel = trace_ray_newton(origin, direction, mass_pos, mass_value)
                else:
                    path, trapped, final_vel = trace_ray_gr(origin, direction, mass_pos, mass_value)

                if trapped:
                    trapped_count += 1

                # compute deflection angle between initial (1,0) and final velocity
                # clamp lengths
                if final_vel.length() > 0:
                    ang = math.degrees(math.acos(max(-1.0, min(1.0, (final_vel.normalize().dot(pygame.Vector2(1.0, 0.0)))))))
                    deflection_samples.append(ang)

                # draw path (reduced density for perf)
                draw_path(screen, path, RAY_COLOR, 1)

                # optionally draw vectors for the middle ray as example
                if show_vectors and i == NUM_RAYS // 2 and len(path) > 0:
                    sample_vector_info = (path[len(path)//2].copy(), final_vel.copy())

        # draw mass and HUD
        draw_mass(screen, mass_pos, mass_value)

        # HUD info
        avg_deflection = (sum(deflection_samples) / len(deflection_samples)) if deflection_samples else 0.0
        fps = int(clock.get_fps())
        hud_lines = [
            f"Mode: {mode}   Mass: {int(mass_value)}   Rays: {'On' if rays_on else 'Off'}   Trapped: {trapped_count}",
            f"Avg deflection (deg): {avg_deflection:.2f}    Rays: {NUM_RAYS}    Steps: {MAX_STEPS}    FPS: {fps}"
        ]
        for idx, line in enumerate(hud_lines):
            txt = font.render(line, True, (210, 210, 210))
            screen.blit(txt, (10, 8 + idx * 22))

        tip = "Controls: SPACE toggle rays | M switch mode | V show vectors | Scroll mass | Drag mass | S save image"
        ttxt = font.render(tip, True, (150, 150, 180))
        screen.blit(ttxt, (10, HEIGHT - 26))

        # draw sample vectors if present
        if sample_vector_info:
            pos_sample, vel_sample = sample_vector_info
            draw_vector(screen, pos_sample, vel_sample, color=(170, 220, 255))

        pygame.display.flip()

if __name__ == '__main__':
    main()
