
import pygame
import random
import json
import os

from generator import generate_map

# -------------------------
# НАСТРОЙКИ
# -------------------------

pygame.init()

CELL_SIZE = 28
MAP_WIDTH = 24
MAP_HEIGHT = 18

PANEL_WIDTH = 290
MARGIN = 20

MAP_PIXEL_WIDTH = MAP_WIDTH * CELL_SIZE
MAP_PIXEL_HEIGHT = MAP_HEIGHT * CELL_SIZE

WINDOW_WIDTH = MAP_PIXEL_WIDTH + PANEL_WIDTH + MARGIN * 3
WINDOW_HEIGHT = max(MAP_PIXEL_HEIGHT + 80, 580)

screen = pygame.display.set_mode(
    (WINDOW_WIDTH, WINDOW_HEIGHT)
)

pygame.display.set_caption("Dungeon Architect")

clock = pygame.time.Clock()

font = pygame.font.SysFont("arial", 17)
title_font = pygame.font.SysFont("arial", 25, bold=True)

# -------------------------
# ЦВЕТА
# -------------------------

COLORS = {
    "grass": (115, 155, 83),
    "forest": (42, 91, 58),
    "water": (65, 125, 180),
    "mountain": (125, 120, 115),
    "sand": (210, 190, 130),
    "swamp": (90, 105, 75)
}

OBJECT_COLORS = {
    "road": (180, 145, 95),
    "ruins": (220, 210, 190),
    "village": (220, 165, 80)
}

OBJECT_SYMBOLS = {
    "road": "·",
    "ruins": "R",
    "village": "V"
}

TERRAIN_BRUSHES = {
    pygame.K_1: "grass",
    pygame.K_2: "forest",
    pygame.K_3: "water",
    pygame.K_4: "mountain",
    pygame.K_5: "sand",
    pygame.K_6: "swamp"
}

OBJECT_BRUSHES = {
    pygame.K_7: "road",
    pygame.K_8: "ruins",
    pygame.K_9: "village"
}

BIOME_NAMES = ["Лес", "Болото", "Горы", "Равнина"]

# -------------------------
# СОСТОЯНИЕ ПРОЕКТА
# -------------------------

current_biome = "Лес"
current_seed = random.randint(1000, 999999)

selected_brush = "forest"

world = generate_map(
    MAP_WIDTH,
    MAP_HEIGHT,
    current_biome,
    current_seed
)

os.makedirs("output", exist_ok=True)

# -------------------------
# ГЕНЕРАЦИЯ
# -------------------------

def regenerate(new_seed=False):

    global world, current_seed

    if new_seed:
        current_seed = random.randint(1000, 999999)

    world = generate_map(
        MAP_WIDTH,
        MAP_HEIGHT,
        current_biome,
        current_seed
    )


# -------------------------
# СОХРАНЕНИЕ
# -------------------------

def save_map():

    filename = f"output/location_{current_seed}.json"

    with open(filename, "w", encoding="utf-8") as file:
        json.dump(
            world,
            file,
            ensure_ascii=False,
            indent=4
        )

    print(f"Карта сохранена: {filename}")


# -------------------------
# ЗАГРУЗКА
# -------------------------

def load_map():

    global world, current_seed, current_biome

    filename = f"output/location_{current_seed}.json"

    if not os.path.exists(filename):
        print("Сохранение не найдено.")
        return

    try:
        with open(filename, "r", encoding="utf-8") as file:
            loaded = json.load(file)

        if (
            loaded["width"] != MAP_WIDTH
            or loaded["height"] != MAP_HEIGHT
            or len(loaded["terrain"]) != MAP_HEIGHT
            or any(len(row) != MAP_WIDTH for row in loaded["terrain"])
            or loaded["biome"] not in BIOME_NAMES
            or any(
                tile not in COLORS
                for row in loaded["terrain"]
                for tile in row
            )
            or any(
                obj["type"] not in OBJECT_COLORS
                or not (0 <= obj["x"] < MAP_WIDTH)
                or not (0 <= obj["y"] < MAP_HEIGHT)
                for obj in loaded["objects"]
            )
        ):
            print("Файл карты имеет неправильный формат.")
            return

        world = loaded
        current_seed = world["seed"]
        current_biome = world["biome"]

        print("Карта загружена.")

    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"Ошибка загрузки: {error}")


# -------------------------
# РИСОВАНИЕ КАРТЫ
# -------------------------

def draw_map():

    map_x = MARGIN
    map_y = 55

    for y in range(MAP_HEIGHT):
        for x in range(MAP_WIDTH):

            tile = world["terrain"][y][x]

            rect = pygame.Rect(
                map_x + x * CELL_SIZE,
                map_y + y * CELL_SIZE,
                CELL_SIZE,
                CELL_SIZE
            )

            pygame.draw.rect(
                screen,
                COLORS[tile],
                rect
            )

            pygame.draw.rect(
                screen,
                (35, 40, 35),
                rect,
                1
            )

    # Отрисовка объектов поверх рельефа
    for obj in world["objects"]:

        x = obj["x"]
        y = obj["y"]
        obj_type = obj["type"]

        center = (
            map_x + x * CELL_SIZE + CELL_SIZE // 2,
            map_y + y * CELL_SIZE + CELL_SIZE // 2
        )

        if obj_type == "road":
            pygame.draw.circle(
                screen,
                OBJECT_COLORS[obj_type],
                center,
                3
            )
        else:
            symbol = OBJECT_SYMBOLS[obj_type]

            text = font.render(
                symbol,
                True,
                OBJECT_COLORS[obj_type]
            )

            text_rect = text.get_rect(center=center)
            screen.blit(text, text_rect)


# -------------------------
# РИСОВАНИЕ ИНТЕРФЕЙСА
# -------------------------

def draw_interface():

    panel_x = MAP_PIXEL_WIDTH + MARGIN * 2 + 15

    title = title_font.render(
        "DUNGEON ARCHITECT",
        True,
        (235, 225, 205)
    )

    screen.blit(title, (panel_x, 25))

    lines = [
        f"Биом: {current_biome}",
        f"Seed: {current_seed}",
        "",
        "ТЕРРЕН: ",
        "1 - Трава",
        "2 - Лес",
        "3 - Вода",
        "4 - Горы",
        "5 - Песок",
        "6 - Болото",
        "",
        "ОБЪЕКТЫ:",
        "7 - Дорога",
        "8 - Руины",
        "9 - Деревня",
        "0 - Стереть объект",
        "",
        f"Кисть: {selected_brush}",
        "",
        "УПРАВЛЕНИЕ:",
        "ЛКМ - Рисовать",
        "B - Сменить биом",
        "R - Новая генерация",
        "T - Повторить Seed",
        "S - Сохранить",
        "L - Загрузить",
        "ESC - Выход"
    ]

    for i, line in enumerate(lines):

        color = (210, 210, 195)

        if line.startswith("ТЕРРЕН") or line.startswith("ОБЪЕКТЫ"):
            color = (210, 170, 105)

        if line.startswith("УПРАВЛЕНИЕ"):
            color = (210, 170, 105)

        text = font.render(line, True, color)

        screen.blit(
            text,
            (panel_x, 75 + i * 21)
        )


# -------------------------
# РЕДАКТИРОВАНИЕ КАРТЫ
# -------------------------

def paint_cell(mouse_position):

    mx, my = mouse_position

    map_x = MARGIN
    map_y = 55

    grid_x = (mx - map_x) // CELL_SIZE
    grid_y = (my - map_y) // CELL_SIZE

    if not (
        0 <= grid_x < MAP_WIDTH
        and 0 <= grid_y < MAP_HEIGHT
    ):
        return

    if selected_brush in COLORS:

        world["terrain"][grid_y][grid_x] = selected_brush

    elif selected_brush == "eraser":

        world["objects"] = [
            obj for obj in world["objects"]
            if not (
                obj["x"] == grid_x
                and obj["y"] == grid_y
            )
        ]

    else:

        # Убираем старый объект с этой клетки
        world["objects"] = [
            obj for obj in world["objects"]
            if not (
                obj["x"] == grid_x
                and obj["y"] == grid_y
            )
        ]

        world["objects"].append({
            "x": grid_x,
            "y": grid_y,
            "type": selected_brush
        })


# -------------------------
# ГЛАВНЫЙ ЦИКЛ
# -------------------------

running = True

while running:

    screen.fill((28, 30, 32))

    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:

            if event.key == pygame.K_ESCAPE:
                running = False

            elif event.key in TERRAIN_BRUSHES:
                selected_brush = TERRAIN_BRUSHES[event.key]

            elif event.key in OBJECT_BRUSHES:
                selected_brush = OBJECT_BRUSHES[event.key]

            elif event.key == pygame.K_0:
                selected_brush = "eraser"

            elif event.key == pygame.K_r:
                regenerate(new_seed=True)

            elif event.key == pygame.K_t:
                regenerate(new_seed=False)

            elif event.key == pygame.K_b:

                index = BIOME_NAMES.index(current_biome)
                current_biome = BIOME_NAMES[
                    (index + 1) % len(BIOME_NAMES)
                ]

                regenerate(new_seed=False)

            elif event.key == pygame.K_s:
                save_map()

            elif event.key == pygame.K_l:
                load_map()

        if event.type == pygame.MOUSEBUTTONDOWN:

            if event.button == 1:
                paint_cell(event.pos)

        if event.type == pygame.MOUSEMOTION:

            if pygame.mouse.get_pressed()[0]:
                paint_cell(event.pos)

    draw_map()
    draw_interface()

    pygame.display.flip()
    clock.tick(60)


pygame.quit()
