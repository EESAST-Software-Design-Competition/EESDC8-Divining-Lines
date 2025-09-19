from yi import game_basic
from yi.game_basic import screen
import pygame
import random
import math

def fast_exclude(p1, p2, p3, p4):
    return not (max(p1[0], p2[0]) < min(p3[0], p4[0]) or max(p3[0], p4[0]) < min(p1[0], p2[0]) or max(p1[1], p2[1]) < min(p3[1], p4[1]) or max(p3[1], p4[1]) < min(p1[1], p2[1]))

def straddle(p1, p2, p3, p4):
    if ((p2[0] - p1[0]) * (p3[1] - p1[1]) - (p2[1] - p1[1]) * (p3[0] - p1[0])) < 0:
        return ((p2[0] - p1[0]) * (p4[1] - p1[1]) - (p2[1] - p1[1]) * (p4[0] - p1[0])) > 0
    else:
        return ((p2[0] - p1[0]) * (p4[1] - p1[1]) - (p2[1] - p1[1]) * (p4[0] - p1[0])) < 0

def cross_point(p1, p2, p3, p4):
    u = (p2[0] - p4[0], p2[1] - p4[1])
    a = (p2[0] - p1[0], p2[1] - p1[1])
    b = (p4[0] - p3[0], p4[1] - p3[1])
    t = abs(u[0] * b[1] - u[1] * b[0]) / abs(a[0] * b[1] - a[1] * b[0])
    pc = (p2[0] - t * a[0], p2[1] - t * a[1])
    return pc

def intersect(p1, p2, p3, p4):
    if fast_exclude(p1, p2, p3, p4) and straddle(p1, p2, p3, p4) and straddle(p3, p4, p1, p2):
        return cross_point(p1, p2, p3, p4)
    else:
        return False

def poly_intersect(poly1, poly2):
    x1_max = max(i[0] for i in poly1)
    x2_min = min(i[0] for i in poly2)
    if x1_max < x2_min:
        return False
    x2_max = max(i[0] for i in poly2)
    x1_min = min(i[0] for i in poly1)
    if x2_max < x1_min:
        return False
    y1_max = max(i[1] for i in poly1)
    y2_min = min(i[1] for i in poly2)
    if y1_max < y2_min:
        return False
    y2_max = max(i[1] for i in poly2)
    y1_min = min(i[1] for i in poly1)
    if y2_max < y1_min:
        return False
    res_list = []
    for i in range(len(poly1)):
        for j in range(len(poly2)):
            res = intersect(poly1[i], poly1[(i + 1) % len(poly1)], poly2[j], poly2[(j + 1) % len(poly2)])
            if res:
                res_list.append(res)
                if len(res_list) > 1:
                    return res_list
    if len(res_list) == 0:
        return False

class Pen:
    def __init__(self, length, width, mass_dist, mu_dist, pos = (0,0), shape = None):
        self.length = length
        self.width = width
        if shape is None:
            self.shape = [(-length * 0.375, width / 2), (-length / 2, 0), (-length * 0.375, -width / 2), (length / 2, -width / 2), (length / 2, width / 2)]
        self.mass = mass_dist
        self.total_mass = sum(mass_dist)
        self.mu = mu_dist
        self.center_pos = 0
        i = 0
        while sum(mass_dist[:i+1]) < self.total_mass / 2:
            i += 1
        self.center_pos = self.length * (i + (self.total_mass - 2 * sum(mass_dist[:i])) / (2 * mass_dist[i])) / len(mass_dist) - self.length / 2
        self.shape = [(i[0] - self.center_pos, i[1]) for i in self.shape]
        delta_l = self.length / len(mass_dist)
        self.rot_i = sum([mass_dist[i] * (3 * i * (i + 1) + 1) * delta_l ** 2 for i in range(len(mass_dist))]) - self.total_mass * (self.center_pos + self.length / 2) ** 2
        if len(self.mass) != len(self.mu):
            gcd = math.gcd(len(self.mass), len(self.mu))
            self.mass = [i for i in [[j / (len(self.mu) // gcd)] * (len(self.mu) // gcd) for j in self.mass]]
            self.mu = [i for i in [[j / (len(self.mass) // gcd)] * (len(self.mass) // gcd) for j in self.mu]]
        self.x = pos[0]
        self.y = pos[1]
        self.vx = 0
        self.vy = 0
        self.angle = 0
        self.omega = 0
        self.image = pygame.image.load("images/pencil.png")
        self.image = pygame.transform.scale(self.image, (self.length, self.width))

    def outline(self):
        return [(self.x + i[0] * math.cos(self.angle) - i[1] * math.sin(self.angle), self.y + i[0] * math.sin(self.angle) + i[1] * math.cos(self.angle)) for i in self.shape]

    def impulse(self, ix, iy, pos):
        self.vx += ix / self.total_mass
        self.vy += iy / self.total_mass
        if isinstance(pos, float) or isinstance(pos, int):
            pos_vec = (pos * math.cos(self.angle), pos * math.sin(self.angle))
        elif isinstance(pos, tuple):
            pos_vec = (pos[0] - self.x, pos[1] - self.y)
        else:
            pos_vec = (0, 0)
        self.omega -= ix * pos_vec[1] / self.rot_i
        self.omega += iy * pos_vec[0] / self.rot_i

    f1 = lambda r, v, omega, phi: (math.cos(phi) * math.sqrt(v ** 2 + (omega * r) ** 2 + 2 * omega * r * v * math.cos(phi)) + v * math.sin(phi) ** 2 * math.asinh(1 / math.tan(phi) + omega * r / (v * math.sin(phi)))) / (math.atan(math.tan(omega + math.pi)))
    f2 = lambda r, v, omega, phi: (math.sin(phi) * math.sqrt(v ** 2 + (omega * r) ** 2 + 2 * omega * r * v * math.cos(phi))) / (math.atan(math.tan(omega + math.pi)))

    def friction(self, dt):
        v = math.sqrt(self.vx ** 2 + self.vy ** 2)
        if v == 0:
            return
        f = 400
        v_new = v - f * dt
        if v_new < 0:
            v_new = 0
        self.vx *= v_new / v
        self.vy *= v_new / v
        self.omega *= v_new / v
    def damp(self, dt):
        self.vx *= 0.2 ** dt
        self.vy *= 0.2 ** dt
        self.omega *= 0.5 ** dt
        if abs(self.vx) < 5:
            self.vx = 0
        if abs(self.vy) < 5:
            self.vy = 0
    def update(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.angle += self.omega * dt
        self.friction(dt)
        #self.damp(dt)

    def draw(self):
        rotated_image = pygame.transform.rotate(self.image, -self.angle / math.pi * 180)
        rect = rotated_image.get_rect(center=(self.x - self.center_pos * math.cos(self.angle), self.y - self.center_pos * math.sin(self.angle)))
        screen.blit(rotated_image, rect.topleft)
        #pygame.draw.circle(screen, (255,255,255), (self.x, self.y), 2)
        #pygame.draw.polygon(screen, "green", self.outline(), 2)

def collide(pen1: Pen, pen2: Pen, c_points):
    e = 0.8
    i_pos = ((c_points[0][0] + c_points[1][0]) / 2, (c_points[0][1] + c_points[1][1]) / 2)
    normal = (c_points[0][1] - c_points[1][1], c_points[1][0] - c_points[0][0])
    l_normal = math.sqrt(normal[0] * normal[0] + normal[1] * normal[1])
    normal = (normal[0] / l_normal, normal[1] / l_normal)
    if normal[0] * (pen1.x - i_pos[0]) + normal[1] * (pen1.y - i_pos[1]) < 0:
        normal = (-normal[0], -normal[1])
    r_1 = (i_pos[0] - pen1.x, i_pos[1] - pen1.y)
    r_2 = (i_pos[0] - pen2.x, i_pos[1] - pen2.y)
    vp = (pen1.vx - pen1.omega * r_1[1] - pen2.vx + pen2.omega * r_2[1], pen1.vy + pen1.omega * r_1[0] - pen2.vy - pen2.omega * r_2[0])
    v_rel = (vp[0] * normal[0] + vp[1] * normal[1])
    j = (1 + e) * v_rel / (1 / pen1.total_mass + 1 / pen2.total_mass + (r_1[0] * normal[1] - r_1[1] * normal[0]) ** 2 / pen1.rot_i + (r_2[0] * normal[1] - r_2[1] * normal[0]) ** 2 / pen2.rot_i)
    pen1.impulse(-j * normal[0], -j * normal[1], i_pos)
    pen2.impulse(j * normal[0], j * normal[1], i_pos)

def scatter(pen1: Pen, pen2: Pen):
    step = 1
    vec = (pen1.x - pen2.x, pen1.y - pen2.y)
    l_vec = math.sqrt(vec[0] * vec[0] + vec[1] * vec[1])
    if l_vec == 0:
        return
    vec = (vec[0] / l_vec, vec[1] / l_vec)

    while poly_intersect(pen1.outline(), pen2.outline()):
        pen1.x += vec[0] * step
        pen1.y += vec[1] * step
        pen2.x -= vec[0] * step
        pen2.y -= vec[1] * step

margin = 50
table_outline = [(190, 96), (161, 647), (1022, 640), (993, 94)]

sign = lambda x: 1 if x > 0 else (-1 if x < 0 else 0)

collide_sound = pygame.mixer.Sound("sounds/pen_hit.wav")

class PenScene(game_basic.Scene):
    def __init__(self):
        super().__init__()
        self.pens = [Pen(128, 8, [1, 7, 12, 12, 12, 12, 12, 12], [0, 0, 0.5, 0.5, 0.5, 0.5, 0.5, 0.5], (screen.get_width() / 2, screen.get_height() / 2 + i * 16)) for i in range(5)]
        self.active_pen = None
        self.collide_buffer = []
        self.charging = False
        self.charge_pos = None
        self.cp_rel = None
        self.bg_image = pygame.transform.scale(pygame.image.load("images/bg_pen.png"), (screen.get_width(), screen.get_height()))
        self.bg_shown = False
        self.esc_func = lambda: None

    def set_esc_func(self, func):
        self.esc_func = func

    def handle_event(self, event):
        if game_basic.Scene.handle_event(self, event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN:
            line = ((0, 0), (event.pos[0], event.pos[1]))
            for pen in self.pens:
                outline = pen.outline()
                p_num = 0
                for i in range(len(outline)):
                    outline_line = (outline[i], outline[(i + 1) % len(outline)])
                    p_num += 1 if intersect(line[0], line[1], outline_line[0], outline_line[1]) else 0
                if p_num % 2 == 1:
                    self.active_pen = pen
                    self.charging = True
                    self.charge_pos = line[1]
                    r = math.sqrt((pen.x - event.pos[0]) ** 2 + (pen.y - event.pos[1]) ** 2)
                    theta = math.atan2(event.pos[1] - pen.y, event.pos[0] - pen.x) - pen.angle
                    self.cp_rel = (r, theta)
                    break
        if event.type == pygame.MOUSEBUTTONUP:
            self.charging = False
            j = 100
            if self.active_pen:
                self.active_pen.impulse(j * (event.pos[0] - self.charge_pos[0]), j * (event.pos[1] - self.charge_pos[1]), self.charge_pos)
                self.active_pen = None
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.esc_func()

    def update(self, dt):
        game_basic.Scene.update(self, dt)
        if self.charging and self.active_pen:
            self.charge_pos = (self.active_pen.x + self.cp_rel[0] * math.cos(self.active_pen.angle + self.cp_rel[1]), self.active_pen.y + self.cp_rel[0] * math.sin(self.active_pen.angle + self.cp_rel[1]))
        for pen in self.pens:
            pen.update(dt)
        if pygame.key.get_pressed()[pygame.K_n] or len(self.pens) < 2:
            self.pens.append(Pen(128, 8, [1, 7] + ([12] * 6), [0], (screen.get_width() / 2 + random.random(), screen.get_height() / 2 + random.random())))
        for i in range(len(self.pens)):
            for j in range(i + 1, len(self.pens)):
                c_points = poly_intersect(self.pens[i].outline(), self.pens[j].outline())
                if c_points:
                    if (i, j) not in self.collide_buffer:
                        self.collide_buffer.append((i, j))
                        collide(self.pens[i], self.pens[j], c_points)
                        collide_sound.play()
                    else:
                        scatter(self.pens[i], self.pens[j])
                else:
                    if (i, j) in self.collide_buffer:
                        self.collide_buffer.remove((i, j))
        for pen in self.pens:
            line = ((0, 0), (pen.x, pen.y))
            p_num = 0
            for i in range(len(table_outline)):
                outline_line = (table_outline[i], table_outline[(i + 1) % len(table_outline)])
                p_num += 1 if intersect(line[0], line[1], outline_line[0], outline_line[1]) else 0
            if p_num % 2 == 0:
                self.pens.remove(pen)

    def draw(self):
        if self.bg_shown:
            screen.blit(self.bg_image, (0, 0))
        else:
            screen.fill("black")
            pygame.draw.polygon(screen, "blue", table_outline, 3)
        for pen in self.pens:
            pen.draw()
            if not self.bg_shown:
                pygame.draw.polygon(screen, "green", pen.outline(), 1)
        if pygame.mouse.get_pressed()[0] and self.charging:
            pygame.draw.line(screen, "red", pygame.mouse.get_pos(), self.charge_pos, 2)
        game_basic.Scene.draw(self)

