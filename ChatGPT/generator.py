
import random
from datetime import datetime

from data import (
    TERRAINS, NPC, ENEMIES, EVENTS,
    TREASURES, SECRETS, NAMES
)


def generate_location(terrain="Лес", danger="Средняя"):

    data = TERRAINS[terrain]

    danger_levels = {
        "Низкая": (1, 2),
        "Средняя": (2, 4),
        "Высокая": (3, 5),
        "Смертельная": (4, 6)
    }

    min_danger, max_danger = danger_levels[danger]

    location = {
        "name": random.choice(NAMES),
        "terrain": terrain,
        "type": random.choice(data["places"]),
        "danger": danger,
        "danger_level": random.randint(min_danger, max_danger),
        "weather": random.choice(data["weather"]),
        "atmosphere": random.choice(data["sounds"]),
        "details": random.sample(data["details"], 2),
        "npcs": random.sample(NPC, 2),
        "enemies": random.sample(ENEMIES, 2),
        "events": random.sample(EVENTS, 2),
        "treasure": random.choice(TREASURES),
        "secret": random.choice(SECRETS),
        "created": datetime.now().strftime("%d.%m.%Y %H:%M")
    }

    return location


def format_location(location):

    return f"""
========================================
           {location['name'].upper()}
========================================

ТИП ЛОКАЦИИ: {location['type']}
МЕСТНОСТЬ: {location['terrain']}
УРОВЕНЬ ОПАСНОСТИ: {location['danger']}
ОЦЕНКА ОПАСНОСТИ: {location['danger_level']}/6

----------------------------------------
АТМОСФЕРА
----------------------------------------

Погода: {location['weather']}
Звуки: {location['atmosphere']}

ОКРУЖЕНИЕ:
{chr(10).join('- ' + x for x in location['details'])}

----------------------------------------
ПЕРСОНАЖИ
----------------------------------------

NPC:
{chr(10).join('- ' + x for x in location['npcs'])}

ПРОТИВНИКИ:
{chr(10).join('- ' + x for x in location['enemies'])}

----------------------------------------
СОБЫТИЯ
----------------------------------------

{chr(10).join('- ' + x for x in location['events'])}

----------------------------------------
НАГРАДА
----------------------------------------

{location['treasure']}

----------------------------------------
СЕКРЕТ ЛОКАЦИИ
----------------------------------------

{location['secret']}

----------------------------------------
Создано: {location['created']}
========================================
"""


def format_markdown(location):

    return f"""# {location['name']}

**Тип:** {location['type']}  
**Местность:** {location['terrain']}  
**Опасность:** {location['danger']} ({location['danger_level']}/6)

## Атмосфера

- Погода: {location['weather']}
- Звуки: {location['atmosphere']}

## Окружение

{chr(10).join('- ' + x for x in location['details'])}

## NPC

{chr(10).join('- ' + x for x in location['npcs'])}

## Противники

{chr(10).join('- ' + x for x in location['enemies'])}

## События

{chr(10).join('- ' + x for x in location['events'])}

## Сокровище

{location['treasure']}

## Секрет

{location['secret']}

---
Создано: {location['created']}
"""
