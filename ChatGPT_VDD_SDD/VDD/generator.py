
import random

BIOMES = {
    "Лес": {
        "grass": 35,
        "forest": 50,
        "water": 5,
        "mountain": 5,
        "swamp": 5
    },
    "Болото": {
        "grass": 15,
        "forest": 15,
        "water": 25,
        "swamp": 45
    },
    "Горы": {
        "grass": 20,
        "forest": 15,
        "water": 5,
        "mountain": 60
    },
    "Равнина": {
        "grass": 65,
        "forest": 15,
        "water": 10,
        "mountain": 5,
        "sand": 5
    }
}


def generate_map(width, height, biome, seed):
    rng = random.Random(seed)
    weights = BIOMES[biome]

    # Создаём первоначальную сетку
    terrain = []

    for y in range(height):
        row = []

        for x in range(width):
            tile = rng.choices(
                list(weights.keys()),
                weights=list(weights.values())
            )[0]

            row.append(tile)

        terrain.append(row)

    # Сглаживаем рельеф, создавая естественные области
    for _ in range(3):
        new_terrain = []

        for y in range(height):
            new_row = []

            for x in range(width):
                neighbors = []

                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        nx = x + dx
                        ny = y + dy

                        if 0 <= nx < width and 0 <= ny < height:
                            neighbors.append(terrain[ny][nx])

                counts = {}

                for tile in neighbors:
                    counts[tile] = counts.get(tile, 0) + 1

                maximum = max(counts.values())

                candidates = [
                    tile for tile, count in counts.items()
                    if count == maximum
                ]

                new_row.append(
                    rng.choice(candidates)
                )

            new_terrain.append(new_row)

        terrain = new_terrain

    # Размещаем объекты отдельным слоем
    objects = []

    # Создаём извилистую дорогу
    road_y = rng.randint(height // 3, height * 2 // 3)

    for x in range(width):
        objects.append({
            "x": x,
            "y": road_y,
            "type": "road"
        })

        road_y += rng.choice([-1, 0, 0, 0, 1])
        road_y = max(0, min(height - 1, road_y))

    # Добавляем интересные точки
    for _ in range(max(2, width * height // 100)):
        x = rng.randrange(width)
        y = rng.randrange(height)

        if not any(
            obj["x"] == x and obj["y"] == y
            for obj in objects
        ):
            objects.append({
                "x": x,
                "y": y,
                "type": rng.choice(["ruins", "village"])
            })

    return {
        "width": width,
        "height": height,
        "biome": biome,
        "seed": seed,
        "terrain": terrain,
        "objects": objects
    }
