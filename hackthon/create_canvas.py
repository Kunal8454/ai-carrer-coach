import random, math, os
from PIL import Image, ImageDraw, ImageFont

random.seed(42)

W, H = 3508, 4961

RAW_UMBER = (61, 49, 38)
TERRE_VERTE = (88, 110, 82)
DEEP_CLAY = (89, 64, 44)
MANGANESE_BLACK = (22, 18, 15)
IRON_OCHRE = (168, 120, 48)
COPPER_OXIDE = (62, 127, 84)
LIMESTONE = (219, 212, 196)
CALCITE_WHITE = (240, 236, 228)
WARM_BLACK = (35, 30, 25)
PALE_MINERAL = (195, 188, 172)
DEEP_GLAUCONITE = (48, 76, 56)
OCHRE_VEIN = (184, 138, 60)
RUST_SEAM = (148, 72, 38)
QUIET_GREEN = (72, 100, 68)

bg_color = MANGANESE_BLACK
img = Image.new('RGB', (W, H), bg_color)
draw = ImageDraw.Draw(img, 'RGBA')

MARGIN_L = 300
MARGIN_R = 300
MARGIN_T = 340
MARGIN_B = 340
FIELD_W = W - MARGIN_L - MARGIN_R
FIELD_H = H - MARGIN_T - MARGIN_B

def draw_horizon(y, x_start, x_end, color, base_width=1, jitter=0.3, alpha=255):
    x = x_start
    while x < x_end:
        local_alpha = alpha + int(random.gauss(0, 8))
        local_alpha = max(20, min(255, local_alpha))
        local_width = base_width + random.gauss(0, jitter * 0.35)
        local_width = max(0.4, local_width)
        seg_len = random.randint(3, 16)
        seg_end = min(x + seg_len, x_end)
        c = color + (local_alpha,)
        draw.rectangle([x, y - local_width / 2, seg_end, y + local_width / 2], fill=c)
        x = seg_end + random.randint(0, 2)

def draw_stratum(y_top, height, colors, density=0.6):
    for row in range(int(height)):
        y = y_top + row
        depth_ratio = row / max(height, 1)
        if random.random() > density:
            continue
        color = random.choice(colors)
        alpha = int(35 + depth_ratio * 110 + random.gauss(0, 18))
        alpha = max(12, min(210, alpha))
        x = MARGIN_L + random.randint(-25, 25)
        x_end = MARGIN_L + FIELD_W + random.randint(-25, 25)
        lw = random.choice([0.5, 0.7, 0.9, 1.1])
        draw_horizon(y, x, x_end, color, base_width=lw, jitter=0.18, alpha=alpha)

def draw_mineral_vein(y_center, thickness, color, x_start=None, x_end=None, waviness=0.4):
    if x_start is None:
        x_start = MARGIN_L + random.randint(0, 180)
    if x_end is None:
        x_end = MARGIN_L + FIELD_W - random.randint(0, 180)
    x = x_start
    y = y_center
    while x < x_end:
        y += random.gauss(0, waviness)
        y = max(y_center - thickness * 2.5, min(y_center + thickness * 2.5, y))
        seg = random.randint(5, 25)
        seg_end = min(x + seg, x_end)
        alpha = random.randint(110, 195)
        c = color + (alpha,)
        tw = thickness * random.uniform(0.5, 1.3)
        draw.rectangle([x, y - tw / 2, seg_end, y + tw / 2], fill=c)
        x = seg_end

def draw_furrows(y_top, count, spacing, colors, length_ratio=0.7):
    for i in range(count):
        y = y_top + i * spacing + random.gauss(0, spacing * 0.15)
        furrow_len = FIELD_W * length_ratio * random.uniform(0.25, 1.0)
        x_start = MARGIN_L + random.randint(0, int(FIELD_W * (1 - length_ratio)))
        x_end = x_start + furrow_len
        color = random.choice(colors)
        alpha = random.randint(18, 70)
        lw = random.choice([0.3, 0.4, 0.6])
        draw_horizon(y, x_start, x_end, color, base_width=lw, jitter=0.12, alpha=alpha)

def draw_root_traces(y_top, height, density, color):
    for _ in range(int(density)):
        x = MARGIN_L + random.randint(0, FIELD_W)
        y = y_top + random.randint(0, int(height))
        angle = random.gauss(82, 12)
        length = random.randint(6, 55)
        x_end = x + int(length * math.cos(math.radians(angle)))
        y_end = y + int(length * math.sin(math.radians(angle)))
        alpha = random.randint(10, 48)
        c = color + (alpha,)
        draw.line([(x, y), (x_end, y_end)], fill=c, width=1)

def draw_index_line(x, y_top, y_bot, color, base_alpha=15):
    for yy in range(y_top, y_bot, 3):
        if random.random() > 0.65:
            continue
        alpha = base_alpha + random.randint(-5, 8)
        alpha = max(5, min(35, alpha))
        c = color + (alpha,)
        draw.rectangle([x, yy, x + 0.5, yy + 2], fill=c)

def draw_boundary_hlines(y_start, count, spacing, color, alpha_range=(100, 200)):
    for i in range(count):
        y = y_start - i * spacing + random.gauss(0, 1)
        alpha = random.randint(*alpha_range)
        draw_horizon(y, MARGIN_L, MARGIN_L + FIELD_W, color, base_width=1.2, jitter=0.08, alpha=alpha)

# ====================================================================
# COMPOSITION: Geological cross-section, bottom to top
# ====================================================================

y_cursor = MARGIN_T + FIELD_H

# 1. Deep substratum
draw_stratum(y_cursor - 550, 550, [MANGANESE_BLACK, WARM_BLACK, RAW_UMBER], density=0.82)
draw_root_traces(y_cursor - 550, 550, 280, TERRE_VERTE)
draw_mineral_vein(y_cursor - 420, 1.8, IRON_OCHRE, waviness=0.55)
draw_mineral_vein(y_cursor - 280, 1.3, RUST_SEAM, waviness=0.3)
y_cursor -= 550

# 2. Compact clay
draw_stratum(y_cursor - 320, 320, [DEEP_CLAY, RAW_UMBER, WARM_BLACK], density=0.72)
draw_mineral_vein(y_cursor - 190, 2.8, COPPER_OXIDE, waviness=0.28)
draw_mineral_vein(y_cursor - 100, 1.0, LIMESTONE, waviness=0.12)
draw_furrows(y_cursor - 290, 22, 13, [RAW_UMBER, DEEP_CLAY])
y_cursor -= 320

# 3. Glauconite zone
draw_stratum(y_cursor - 230, 230, [DEEP_GLAUCONITE, TERRE_VERTE, WARM_BLACK], density=0.68)
draw_mineral_vein(y_cursor - 160, 2.2, COPPER_OXIDE, waviness=0.22)
draw_root_traces(y_cursor - 230, 230, 140, QUIET_GREEN)
draw_furrows(y_cursor - 200, 28, 7, [QUIET_GREEN, TERRE_VERTE])
y_cursor -= 230

# 4. Boundary horizon
draw_boundary_hlines(y_cursor, 7, 2, LIMESTONE, alpha_range=(120, 210))
y_cursor -= 14

# 5. Ochre seam (key chromatic event)
draw_stratum(y_cursor - 90, 90, [IRON_OCHRE, OCHRE_VEIN, WARM_BLACK], density=0.88)
draw_mineral_vein(y_cursor - 60, 4, OCHRE_VEIN, waviness=0.18)
draw_mineral_vein(y_cursor - 30, 1.8, IRON_OCHRE, waviness=0.3)
y_cursor -= 90

# 6. Upper transition
draw_boundary_hlines(y_cursor, 4, 3, PALE_MINERAL, alpha_range=(80, 150))
y_cursor -= 12

# 7. Quiet green zone
draw_stratum(y_cursor - 280, 280, [QUIET_GREEN, TERRE_VERTE, DEEP_GLAUCONITE], density=0.62)
draw_furrows(y_cursor - 260, 36, 7, [QUIET_GREEN, TERRE_VERTE, COPPER_OXIDE])
draw_root_traces(y_cursor - 280, 280, 180, COPPER_OXIDE)
draw_mineral_vein(y_cursor - 190, 1.4, COPPER_OXIDE, waviness=0.4)
y_cursor -= 280

# 8. Pale mineral horizon
draw_boundary_hlines(y_cursor, 3, 2, LIMESTONE, alpha_range=(70, 130))
y_cursor -= 6

# 9. Upper loose stratum
draw_stratum(y_cursor - 420, 420, [RAW_UMBER, WARM_BLACK, TERRE_VERTE], density=0.52)
draw_furrows(y_cursor - 400, 55, 7, [RAW_UMBER, DEEP_CLAY, PALE_MINERAL], length_ratio=0.5)
draw_root_traces(y_cursor - 420, 420, 220, TERRE_VERTE)
y_cursor -= 420

# 10. Limestone near top
draw_mineral_vein(y_cursor - 25, 1.2, LIMESTONE, waviness=0.15)
draw_boundary_hlines(y_cursor - 55, 3, 18, CALCITE_WHITE, alpha_range=(35, 75))
y_cursor -= 80

# 11. Topmost stratum
draw_stratum(y_cursor - 220, 220, [WARM_BLACK, RAW_UMBER, MANGANESE_BLACK], density=0.32)
draw_furrows(y_cursor - 210, 18, 10, [WARM_BLACK, RAW_UMBER], length_ratio=0.3)

# === FINE FURROW FIELD (center reference to cultivation) ===
furrow_y_start = MARGIN_T + FIELD_H * 0.33
furrow_y_end = MARGIN_T + FIELD_H * 0.67
furrow_count = 100
furrow_spacing = (furrow_y_end - furrow_y_start) / furrow_count
for i in range(furrow_count):
    y = furrow_y_start + i * furrow_spacing + random.gauss(0, furrow_spacing * 0.18)
    x_s = MARGIN_L + random.randint(-40, 70)
    x_e = MARGIN_L + FIELD_W + random.randint(-70, 40)
    alpha = random.randint(8, 38)
    color = random.choice([RAW_UMBER, TERRE_VERTE, PALE_MINERAL, WARM_BLACK])
    draw_horizon(y, x_s, x_e, color, base_width=0.35, jitter=0.08, alpha=alpha)

# === VERTICAL INDEX LINES ===
for idx in range(4):
    x = MARGIN_L + int(FIELD_W * (0.12 + idx * 0.25))
    draw_index_line(x, MARGIN_T + 30, MARGIN_T + FIELD_H - 30, LIMESTONE, base_alpha=10)

# === SCALE TICKS (left margin) ===
tick_y = MARGIN_T
tick_interval = 220
scale_counter = 0
while tick_y < MARGIN_T + FIELD_H:
    tick_len = 20 if scale_counter % 5 == 0 else 9
    alpha = 75 if scale_counter % 5 == 0 else 35
    c = LIMESTONE + (alpha,)
    draw.line([(MARGIN_L - tick_len - 10, tick_y), (MARGIN_L - 10, tick_y)], fill=c, width=1)
    tick_y += tick_interval
    scale_counter += 1

# ====================================================================
# TYPOGRAPHY
# ====================================================================

FONT_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "canvas-fonts")
font_path_thin = os.path.join(FONT_DIR, 'calibril.ttf')
font_path_mono = os.path.join(FONT_DIR, 'consola.ttf')

font_title = ImageFont.truetype(font_path_thin, 30)
font_word = ImageFont.truetype(font_path_thin, 18)
font_micro = ImageFont.truetype(font_path_mono, 9)
font_label = ImageFont.truetype(font_path_mono, 10)
font_scale = ImageFont.truetype(font_path_mono, 8)

# Title: whisper-quiet, top-left
text_color_title = LIMESTONE + (165,)
text_color_sub = LIMESTONE + (100,)
text_color_micro = LIMESTONE + (70,)
text_color_label = COPPER_OXIDE + (90,)

draw.text((MARGIN_L, MARGIN_T - 80), 'TERRACED', font=font_title, fill=text_color_title)
draw.text((MARGIN_L, MARGIN_T - 48), 'SILENCE', font=font_title, fill=text_color_title)

# Micro label below title
draw.text((MARGIN_L, MARGIN_T - 12), 'a cross-section of sediment', font=font_micro, fill=text_color_sub)

# Scale numbers on left margin (at major ticks)
major_tick_y = MARGIN_T
depth_num = 0
tick_idx = 0
while major_tick_y < MARGIN_T + FIELD_H:
    if tick_idx % 5 == 0:
        label = f'{depth_num}'
        c = LIMESTONE + (55,)
        draw.text((MARGIN_L - 55, major_tick_y - 4), label, font=font_scale, fill=c)
        depth_num += 220
    major_tick_y += 220 * 5
    tick_idx += 1

# Right margin: mineral register labels
register_labels = [
    (MARGIN_T + FIELD_H * 0.08, 'SUBSOIL'),
    (MARGIN_T + FIELD_H * 0.22, 'LOESS'),
    (MARGIN_T + FIELD_H * 0.38, 'GLAUCONITE'),
    (MARGIN_T + FIELD_H * 0.52, 'CLAY'),
    (MARGIN_T + FIELD_H * 0.68, 'FURROW'),
    (MARGIN_T + FIELD_H * 0.82, 'HUMUS'),
    (MARGIN_T + FIELD_H * 0.94, 'BEDROCK'),
]
for ry, label in register_labels:
    c = LIMESTONE + (40,)
    draw.text((MARGIN_L + FIELD_W + 18, ry), label, font=font_label, fill=c)
    draw.line([(MARGIN_L + FIELD_W + 5, ry + 4), (MARGIN_L + FIELD_W + 15, ry + 4)], fill=LIMESTONE + (30,), width=1)

# Single embedded word deep in the ochre seam
ochre_seam_y = MARGIN_T + FIELD_H * 0.52
c_embed = OCHRE_VEIN + (45,)
draw.text((MARGIN_L + FIELD_W * 0.6, ochre_seam_y - 5), 'cultivation', font=font_label, fill=c_embed)

# Bottom-right: clinical notation
draw.text((MARGIN_L + FIELD_W - 180, MARGIN_T + FIELD_H + 30), 'STRAT.7/22  |  N=2200  |  d=0.0025', font=font_micro, fill=text_color_micro)
draw.text((MARGIN_L, MARGIN_T + FIELD_H + 30), '47.3711 N  |  8.5417 E  |  DEPTH 0--4.4m', font=font_micro, fill=text_color_micro)

# Bottom center
draw.text((W // 2 - 60, MARGIN_T + FIELD_H + 55), 'TERRACED SILENCE', font=font_micro, fill=LIMESTONE + (50,))

# Convert RGBA back to RGB for PNG
bg_rgba = Image.new('RGBA', (W, H), MANGANESE_BLACK + (255,))
bg_rgba.paste(img, (0, 0))
final = bg_rgba.convert('RGB')

output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'terraced_silence.png')
final.save(output_path, 'PNG', dpi=(300, 300))
print(f'Saved to {output_path}')
print(f'Size: {W}x{H}')
