"""Генератор локаций для DnD с экспортом в TXT, Markdown и JSON.

Запуск: python main.py
Используются только стандартные библиотеки Python.
"""

from __future__ import annotations

import json
import random
import re
import tkinter as tk
from dataclasses import asdict, dataclass
from pathlib import Path
from tkinter import filedialog, messagebox, scrolledtext, ttk


BIOMES = [
    "Случайно",
    "Лес",
    "Горы",
    "Болото",
    "Побережье",
    "Пустыня",
    "Равнина",
    "Подземье",
    "Заснеженные земли",
]

LOCATION_TYPES = [
    "Случайно",
    "Деревня",
    "Таверна",
    "Руины",
    "Подземелье",
    "Лагерь",
    "Башня",
    "Святилище",
    "Порт",
]

LOCATION_NAMES = {
    "Лес": [
        "Приют Серого Оленя",
        "Чаша Шёпотов",
        "Заросший Дозор",
        "Дом под Корнями",
        "Тропа Семи Костров",
        "Лагерь Тихой Стрелы",
    ],
    "Горы": [
        "Крепость Разлома",
        "Приют над Облаками",
        "Зал Каменного Эха",
        "Врата Северного Ветра",
        "Сторожка Орлиного Пика",
        "Обитель Грозы",
    ],
    "Болото": [
        "Деревня на Сваях",
        "Топь Мёртвых Фонарей",
        "Затонувший Причал",
        "Круг Плакучих Ив",
        "Хижина Синего Огня",
        "Остров Гнилых Корон",
    ],
    "Побережье": [
        "Гавань Разбитой Луны",
        "Маяк Солёных Тайн",
        "Поселение Трёх Приливов",
        "Порт Чайного Пера",
        "Бухта Молчаливого Колокола",
        "Дом Отступившего Моря",
    ],
    "Пустыня": [
        "Колодец Алого Полудня",
        "Караванный Дом Миража",
        "Сады Погребённых Стен",
        "Оазис Медного Солнца",
        "Врата Песчаного Шёпота",
        "Башня Последней Тени",
    ],
    "Равнина": [
        "Перекрёсток Дальних Дорог",
        "Холм Девяти Знамён",
        "Ферма Вечернего Колокола",
        "Застава Золотой Травы",
        "Село Двух Мельниц",
        "Лагерь Странствующих Мастеров",
    ],
    "Подземье": [
        "Галереи Хрустального Мрака",
        "Город Потухших Печей",
        "Обитель Глубинного Эха",
        "Мост над Бездной",
        "Чертоги Каменного Сна",
        "Станция Забытого Поезда",
    ],
    "Заснеженные земли": [
        "Приют Белого Пламени",
        "Крепость Ледяного Зова",
        "Деревня Подснежников",
        "Зал Замёрзших Голосов",
        "Охотничий Дом Метели",
        "Святилище Полярной Зари",
    ],
}

DESCRIPTIONS = {
    "Лес": [
        "Между стволами висят связки сухих трав и маленькие защитные знаки.",
        "Старые корни проросли сквозь камни, а крыши покрыты живым мхом.",
        "Дорогу отмечают резные деревянные фигурки, повёрнутые к редким огням.",
        "Туман держится низко, и иногда в нём слышны далёкие шаги.",
    ],
    "Горы": [
        "Уступы соединены узкими мостами и лестницами, выбитыми прямо в скале.",
        "Ветер раскачивает цепи и заставляет старые знамёна хлопать, словно крылья.",
        "Стены сложены из грубого камня и укреплены против лавин.",
        "В расщелинах мерцают кристаллы, освещая дорогу после заката.",
    ],
    "Болото": [
        "Дома стоят на сваях, а между ними перекинуты скрипучие дощатые мостки.",
        "Над водой дрейфуют бледные огни, которых местные стараются не замечать.",
        "Пахнет влажной землёй, дымом и резкими целебными травами.",
        "В стоячей воде отражаются огни, хотя небо над ними совершенно тёмное.",
    ],
    "Побережье": [
        "Солёный ветер треплет паруса, сети и выцветшие флаги.",
        "На камнях остаются странные раковины, появляющиеся только после отлива.",
        "Деревянные постройки посерели от морской воды и вечного ветра.",
        "Из гавани доносится колокольный звон, отмечающий смену прилива.",
    ],
    "Пустыня": [
        "Тканевые навесы защищают дворы от солнца, а стены хранят ночную прохладу.",
        "Песок заносит улицы, и каждое утро жители заново откапывают двери.",
        "Вода здесь дороже многих украшений и хранится под замком.",
        "На закате руины отбрасывают тени, похожие на указующие руки.",
    ],
    "Равнина": [
        "Дороги сходятся к центру поселения, где всегда слышен стук мастеров.",
        "Высокая трава скрывает старые пограничные столбы и чьи-то свежие следы.",
        "С холмов видны далёкие костры, но никто не знает их владельцев.",
        "Ветер приносит запах дождя, хлева и дымка от кузницы.",
    ],
    "Подземье": [
        "Свет грибов и кристаллов заменяет здесь солнце.",
        "Каждый звук повторяется эхом, будто за говорящим кто-то отвечает.",
        "Мосты и лестницы соединяют пещеры над тёмной бездной.",
        "На стенах сохранились карты глубин, но часть тоннелей на них не отмечена.",
    ],
    "Заснеженные земли": [
        "Окна светятся тёплым светом, а тропы между домами расчищены до утра.",
        "Снег скрывает старые строения, обнажая их только во время метели.",
        "У входов висят шкуры и колокольчики, предупреждающие о приближении гостей.",
        "Лёд на реке иногда издаёт звуки, похожие на далёкие голоса.",
    ],
}

ATMOSPHERES = [
    "Жители насторожены, но готовы говорить с теми, кто предложит реальную помощь.",
    "Здесь слишком спокойно: даже обычные бытовые звуки будто приглушены.",
    "Местность живёт обычной жизнью, однако каждый старается закончить дела до темноты.",
    "Недавнее происшествие разделило жителей на тех, кто хочет бежать, и тех, кто хочет сражаться.",
    "Путников встречают с любопытством, но расспрашивают о дороге с неожиданной настойчивостью.",
]

FEATURES = [
    "скрытая дверь за старой кладкой",
    "колодец, из которого доносится тихая музыка",
    "комната, где огонь горит без топлива",
    "стена с именами исчезнувших путников",
    "запертая клетка, открытая изнутри",
    "карта с отметкой за пределами известных земель",
    "сад растений, цветущих только ночью",
    "лестница, у которой меняется число ступеней",
    "зеркало, отражающее помещение с задержкой",
    "алтарь, очищенный совсем недавно",
    "старый маячный огонь на недоступной высоте",
    "следы тяжёлых колёс, обрывающиеся у глухой стены",
]

NPC_NAMES = [
    "Алиса Ветрова",
    "Борис Кремень",
    "Вейла Тихая",
    "Гаррет Соль",
    "Дара Лисья",
    "Касс Молот",
    "Лиора Серебро",
    "Мирон Ясень",
    "Надя Иней",
    "Оррик Долгий",
    "Сельма Речная",
    "Теон Ворон",
]

NPC_ROLES = [
    "хозяйка таверны",
    "местный целитель",
    "капитан стражи",
    "торговец редкостями",
    "хранитель архива",
    "проводник",
    "кузнец",
    "жрец старой веры",
    "глава поселения",
    "отставной искатель приключений",
]

NPC_TRAITS = [
    "говорит очень тихо и никогда не перебивает",
    "постоянно проверяет, заперты ли двери",
    "смеётся не вовремя и коллекционирует странные монеты",
    "помнит имена всех гостей, но называет их прошлыми профессиями",
    "носит перчатки даже в жару",
    "всегда имеет при себе мел, верёвку и сухой паёк",
    "задаёт больше вопросов, чем задаёт цену",
    "никогда не садится спиной к окну",
]

NPC_MOTIVES = [
    "хочет вернуть пропавшего родственника",
    "пытается сохранить поселение любой ценой",
    "ищет честного посредника для опасной сделки",
    "надеется искупить старую вину",
    "мечтает покинуть это место после последнего дела",
    "защищает тайну, которую считает опаснее любого врага",
    "хочет доказать, что местные слухи правдивы",
]

NPC_SECRETS = [
    "видел(а) главного противника и до сих пор скрывает это",
    "состоит в тайном союзе с одной из местных группировок",
    "знает безопасный путь через опасную зону",
    "присвоил(а) вещь, принадлежавшую пропавшему человеку",
    "на самом деле служит совсем не тому хозяину, которого называет",
    "оставил(а) часть правды в зашифрованном дневнике",
]

ENEMIES = {
    "Лес": ["волки", "бандиты", "гоблины", "ожившие растения", "лесные духи"],
    "Горы": ["горные разбойники", "гarpii", "каменные элементали", "орки", "голодные тролли"],
    "Болото": ["болотные нежить", "гигантские змеи", "болотные гоблины", "воли-в-огоньке", "культисты"],
    "Побережье": ["морские разбойники", "сахуагины", "призраки моряков", "гигантские крабы", "контрабандисты"],
    "Пустыня": ["песчаные бандиты", "скорпионы", "мумии", "пепельные духи", "наёмники культа"],
    "Равнина": ["разбойники", "гоблины", "дикие звери", "наёмники", "ожившие доспехи"],
    "Подземье": ["подземные гоблины", "пауки", "нежить", "каменные стражи", "безглазые охотники"],
    "Заснеженные земли": ["ледяные волки", "снежные разбойники", "морозная нежить", "йети", "ледяные духи"],
}

# Исправление случайной латинской опечатки в отдельной записи.
ENEMIES["Горы"][1] = "гарпии"

ENCOUNTER_IDEAS = [
    "устраивают засаду там, где дорога становится уже",
    "охраняют недавно занятый лагерь и ждут подкрепление",
    "пытаются уйти с добычей, а не вступать в честный бой",
    "преследуют раненого местного жителя",
    "ошибочно принимают партию за своих врагов",
    "защищают детёныша или гнездо и атакуют только при приближении",
    "готовы к переговорам, если герои первыми опустят оружие",
]

SECRETS = [
    "Под главным зданием находится более древний комплекс помещений.",
    "Местный праздник на самом деле является частью защитного ритуала.",
    "Один из жителей регулярно оставляет припасы для предполагаемых чудовищ.",
    "Исчезновения связаны не с нападениями, а с добровольным уходом людей.",
    "Карта местности меняется после каждого полнолуния.",
    "Враг уже знает имена героев благодаря предателю в окружении нанимателя.",
    "Сокровище является ключом к защите всей местности.",
    "Слухи о проклятии скрывают вполне земной и выгодный кому-то замысел.",
]

HOOKS = [
    "Наниматель просит найти караван, который опаздал уже на три дня.",
    "Ребёнок приносит вещь пропавшего искателя приключений и утверждает, что получил её от тени.",
    "Во время ночного отдыха кто-то оставляет у снаряжения партии карту без подписи.",
    "Местный житель предлагает награду за спасение человека, официально считающегося мёртвым.",
    "Герои становятся свидетелями нападения, но выживший просит не сообщать страже.",
    "Письмо с просьбой о помощи написано почерком давно умершего знакомого одного из героев.",
    "Торговец случайно продаёт партии предмет, за которым уже идёт погоня.",
    "За одну ночь все животные покидают окрестности, и жители готовятся к худшему.",
]

TREASURE = [
    "зелье лечения",
    "свиток с полезным заклинанием по выбору мастера",
    "серебряный амулет с неизвестным гербом",
    "карта соседней локации и ключ к её тайнику",
    "набор редких алхимических компонентов",
    "кинжал, светящийся рядом с потайными дверями",
    "камень, один раз в день записывающий короткое сообщение",
    "сумка с монетами нескольких далёких королевств",
]

ZONES = {
    "Деревня": ["центральная площадь", "дом старосты", "мастерская", "заброшенная усадьба"],
    "Таверна": ["общий зал", "кухня и кладовая", "постоялые комнаты", "подвал с тайным ходом"],
    "Руины": ["разрушенные ворота", "зал колонн", "обвалившаяся галерея", "склеп под мозаикой"],
    "Подземелье": ["стражевой зал", "лабиринт коридоров", "затопленный уровень", "зал с алтарём"],
    "Лагерь": ["посты часовых", "палатка командира", "загон и склад", "скрытая тропа отхода"],
    "Башня": ["нижняя стража", "библиотека", "обсерватория", "запертый верхний этаж"],
    "Святилище": ["притвор", "зал молитв", "комнаты служителей", "древняя усыпальница"],
    "Порт": ["причалы", "склад контрабандистов", "таверна моряков", "маяк"],
}


@dataclass
class Location:
    name: str
    location_type: str
    biome: str
    party_level: int
    party_size: int
    seed: int
    summary: str
    appearance: list[str]
    atmosphere: str
    zones: list[str]
    npcs: list[dict[str, str]]
    encounters: list[dict[str, str]]
    secrets: list[str]
    hooks: list[str]
    treasure: list[str]
    difficulty_note: str


def generate_location(
    party_level: int = 3,
    party_size: int = 4,
    biome: str = "Случайно",
    location_type: str = "Случайно",
    seed: int | None = None,
) -> Location:
    """Создаёт локацию. Одинаковые аргументы и seed дают одинаковый результат."""
    if not 1 <= party_level <= 20:
        raise ValueError("Уровень партии должен быть от 1 до 20.")
    if not 1 <= party_size <= 12:
        raise ValueError("Размер партии должен быть от 1 до 12.")
    if biome not in BIOMES:
        raise ValueError(f"Неизвестный биом: {biome}")
    if location_type not in LOCATION_TYPES:
        raise ValueError(f"Неизвестный тип локации: {location_type}")

    if seed is None:
        seed = random.SystemRandom().randint(1, 2**32 - 1)
    rng = random.Random(seed)

    selected_biome = rng.choice(BIOMES[1:]) if biome == "Случайно" else biome
    selected_type = (
        rng.choice(LOCATION_TYPES[1:])
        if location_type == "Случайно"
        else location_type
    )
    name = rng.choice(LOCATION_NAMES[selected_biome])

    if party_level <= 4:
        tier = "низкоуровневой партии"
    elif party_level <= 10:
        tier = "партии среднего уровня"
    elif party_level <= 16:
        tier = "опытной партии"
    else:
        tier = "легендарной партии"

    summary = (
        f"{name} — {selected_type.lower()} в регионе «{selected_biome}». "
        f"Материал рассчитан как отправная точка для {tier}: "
        f"{party_size} персонаж(ей) {party_level}-го уровня."
    )

    npcs = []
    for npc_name, role in zip(
        rng.sample(NPC_NAMES, 3), rng.sample(NPC_ROLES, 3), strict=True
    ):
        npcs.append(
            {
                "name": npc_name,
                "role": role,
                "trait": rng.choice(NPC_TRAITS),
                "motive": rng.choice(NPC_MOTIVES),
                "secret": rng.choice(NPC_SECRETS),
            }
        )

    encounters = []
    for index in range(1, 4):
        count = max(1, round(party_size * rng.uniform(0.4, 1.1)))
        encounters.append(
            {
                "title": f"Сцена {index}",
                "enemies": f"{count} × {rng.choice(ENEMIES[selected_biome])}",
                "situation": rng.choice(ENCOUNTER_IDEAS),
                "twist": rng.choice(SECRETS),
            }
        )

    gold = rng.randint(4, 12) * party_level * party_size
    treasure = [f"Примерно {gold} золотых монет в общей ценности находок."]
    treasure.extend(rng.sample(TREASURE, 3))

    return Location(
        name=name,
        location_type=selected_type,
        biome=selected_biome,
        party_level=party_level,
        party_size=party_size,
        seed=seed,
        summary=summary,
        appearance=rng.sample(DESCRIPTIONS[selected_biome], 2)
        + [f"Особенность: {rng.choice(FEATURES)}."],
        atmosphere=rng.choice(ATMOSPHERES),
        zones=rng.sample(ZONES[selected_type], 4),
        npcs=npcs,
        encounters=encounters,
        secrets=rng.sample(SECRETS, 2),
        hooks=rng.sample(HOOKS, 3),
        treasure=treasure,
        difficulty_note=(
            "Количество противников и награда — ориентиры, а не строгий расчёт баланса. "
            "Учитывайте состав партии, отдых, ресурсы и опасность конкретных существ; "
            "при необходимости меняйте число врагов и их характеристики."
        ),
    )


def render_text(location: Location) -> str:
    """Превращает локацию в обычный текст."""
    lines = [
        location.name.upper(),
        "=" * len(location.name),
        f"Тип: {location.location_type}",
        f"Биом: {location.biome}",
        f"Партия: {location.party_size} чел., уровень {location.party_level}",
        f"Seed: {location.seed}",
        "",
        "КРАТКОЕ ОПИСАНИЕ",
        location.summary,
        location.atmosphere,
        "",
        "ВНЕШНИЙ ВИД",
    ]
    lines.extend(f"- {item}" for item in location.appearance)
    lines.extend(["", "КЛЮЧЕВЫЕ ЗОНЫ"])
    lines.extend(f"{index}. {zone}" for index, zone in enumerate(location.zones, 1))

    for npc in location.npcs:
        lines.extend(
            [
                "",
                f"NPC: {npc['name']} — {npc['role']}",
                f"Черта: {npc['trait']}",
                f"Цель: {npc['motive']}",
                f"Тайна: {npc['secret']}",
            ]
        )

    lines.extend(["", "СЦЕНЫ И ПРОТИВНИКИ"])
    for encounter in location.encounters:
        lines.extend(
            [
                f"{encounter['title']}: {encounter['enemies']}",
                f"Ситуация: {encounter['situation']}",
                f"Неожиданная деталь: {encounter['twist']}",
                "",
            ]
        )

    lines.append("ЗАВЯЗКИ")
    lines.extend(f"- {item}" for item in location.hooks)
    lines.extend(["", "ТАЙНЫ ЛОКАЦИИ"])
    lines.extend(f"- {item}" for item in location.secrets)
    lines.extend(["", "НАГРАДЫ"])
    lines.extend(f"- {item}" for item in location.treasure)
    lines.extend(["", "ЗАМЕТКА О СЛОЖНОСТИ", location.difficulty_note, ""])
    return "\n".join(lines)


def render_markdown(location: Location) -> str:
    """Превращает локацию в Markdown."""
    lines = [
        f"# {location.name}",
        "",
        f"**Тип:** {location.location_type}  ",
        f"**Биом:** {location.biome}  ",
        f"**Партия:** {location.party_size} чел., уровень {location.party_level}  ",
        f"**Seed:** `{location.seed}`",
        "",
        "## Краткое описание",
        "",
        location.summary,
        "",
        location.atmosphere,
        "",
        "## Внешний вид",
        "",
    ]
    lines.extend(f"- {item}" for item in location.appearance)
    lines.extend(["", "## Ключевые зоны", ""])
    lines.extend(f"{index}. {zone}" for index, zone in enumerate(location.zones, 1))

    lines.extend(["", "## NPC", ""])
    for npc in location.npcs:
        lines.extend(
            [
                f"### {npc['name']} — {npc['role']}",
                "",
                f"- **Черта:** {npc['trait']}",
                f"- **Цель:** {npc['motive']}",
                f"- **Тайна:** {npc['secret']}",
                "",
            ]
        )

    lines.extend(["## Сцены и противники", ""])
    for encounter in location.encounters:
        lines.extend(
            [
                f"### {encounter['title']}: {encounter['enemies']}",
                "",
                f"- **Ситуация:** {encounter['situation']}",
                f"- **Неожиданная деталь:** {encounter['twist']}",
                "",
            ]
        )

    for title, items in [
        ("Завязки", location.hooks),
        ("Тайны локации", location.secrets),
        ("Награды", location.treasure),
    ]:
        lines.extend([f"## {title}", ""])
        lines.extend(f"- {item}" for item in items)
        lines.append("")

    lines.extend(["## Заметка о сложности", "", location.difficulty_note, ""])
    return "\n".join(lines)


def export_location(location: Location, path: str | Path) -> None:
    """Экспортирует локацию. Формат определяется расширением файла."""
    output_path = Path(path)
    suffix = output_path.suffix.lower()

    if suffix == ".json":
        content = json.dumps(asdict(location), ensure_ascii=False, indent=2)
    elif suffix == ".md":
        content = render_markdown(location)
    elif suffix == ".txt":
        content = render_text(location)
    else:
        raise ValueError("Поддерживаются только файлы .txt, .md и .json.")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(content, encoding="utf-8")


def safe_filename(name: str) -> str:
    """Убирает символы, запрещённые в именах файлов Windows."""
    cleaned = re.sub(r'[<>:"/\\|?*]+', "", name).strip()
    return cleaned.replace(" ", "_") or "dnd_location"


class LocationGeneratorApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Генератор локаций DnD")
        self.geometry("1050x780")
        self.minsize(820, 620)
        self.current_location: Location | None = None

        self.level_var = tk.StringVar(value="3")
        self.size_var = tk.StringVar(value="4")
        self.biome_var = tk.StringVar(value=BIOMES[0])
        self.type_var = tk.StringVar(value=LOCATION_TYPES[0])
        self.seed_var = tk.StringVar()
        self.status_var = tk.StringVar(value="Задайте параметры и нажмите «Сгенерировать».")

        self._build_interface()

    def _build_interface(self) -> None:
        container = ttk.Frame(self, padding=12)
        container.pack(fill=tk.BOTH, expand=True)

        settings = ttk.LabelFrame(container, text="Параметры", padding=10)
        settings.pack(fill=tk.X)

        ttk.Label(settings, text="Уровень партии:").grid(row=0, column=0, sticky=tk.W)
        ttk.Spinbox(settings, from_=1, to=20, width=6, textvariable=self.level_var).grid(
            row=0, column=1, padx=(6, 18), sticky=tk.W
        )

        ttk.Label(settings, text="Число героев:").grid(row=0, column=2, sticky=tk.W)
        ttk.Spinbox(settings, from_=1, to=12, width=6, textvariable=self.size_var).grid(
            row=0, column=3, padx=(6, 18), sticky=tk.W
        )

        ttk.Label(settings, text="Биом:").grid(row=0, column=4, sticky=tk.W)
        ttk.Combobox(
            settings,
            textvariable=self.biome_var,
            values=BIOMES,
            state="readonly",
            width=20,
        ).grid(row=0, column=5, padx=(6, 18), sticky=tk.W)

        ttk.Label(settings, text="Тип:").grid(row=0, column=6, sticky=tk.W)
        ttk.Combobox(
            settings,
            textvariable=self.type_var,
            values=LOCATION_TYPES,
            state="readonly",
            width=16,
        ).grid(row=0, column=7, padx=6, sticky=tk.W)

        ttk.Label(settings, text="Seed (необязательно):").grid(
            row=1, column=0, columnspan=2, pady=(10, 0), sticky=tk.W
        )
        ttk.Entry(settings, textvariable=self.seed_var, width=22).grid(
            row=1, column=2, columnspan=2, pady=(10, 0), sticky=tk.W
        )
        ttk.Label(
            settings,
            text="Пустое поле = новый случайный результат",
            foreground="#555555",
        ).grid(row=1, column=4, columnspan=4, pady=(10, 0), sticky=tk.W)

        buttons = ttk.Frame(container)
        buttons.pack(fill=tk.X, pady=10)
        ttk.Button(buttons, text="Сгенерировать", command=self.generate).pack(side=tk.LEFT)
        ttk.Button(buttons, text="Экспорт TXT / MD / JSON", command=self.export).pack(
            side=tk.LEFT, padx=8
        )
        ttk.Button(buttons, text="Копировать текст", command=self.copy_text).pack(side=tk.LEFT)

        self.output = scrolledtext.ScrolledText(
            container,
            wrap=tk.WORD,
            font=("Consolas", 10),
            padx=10,
            pady=10,
        )
        self.output.pack(fill=tk.BOTH, expand=True)

        ttk.Label(container, textvariable=self.status_var, foreground="#365f91").pack(
            fill=tk.X, pady=(8, 0)
        )

    def generate(self) -> None:
        try:
            level = int(self.level_var.get())
            size = int(self.size_var.get())
            seed_text = self.seed_var.get().strip()
            seed = int(seed_text) if seed_text else None

            self.current_location = generate_location(
                party_level=level,
                party_size=size,
                biome=self.biome_var.get(),
                location_type=self.type_var.get(),
                seed=seed,
            )
            self.seed_var.set(str(self.current_location.seed))
            text = render_text(self.current_location)
            self.output.delete("1.0", tk.END)
            self.output.insert(tk.END, text)
            self.status_var.set(
                f"Создано: {self.current_location.name}. "
                "Перед экспортом можно отредактировать текст в окне."
            )
        except (ValueError, tk.TclError) as error:
            messagebox.showerror("Проверьте параметры", str(error))

    def export(self) -> None:
        if self.current_location is None:
            messagebox.showwarning("Нет локации", "Сначала сгенерируйте локацию.")
            return

        initial_name = safe_filename(self.current_location.name) + ".md"
        selected_path = filedialog.asksaveasfilename(
            title="Экспортировать локацию",
            initialfile=initial_name,
            defaultextension=".md",
            filetypes=[
                ("Markdown", "*.md"),
                ("Текстовый файл", "*.txt"),
                ("JSON", "*.json"),
            ],
        )
        if not selected_path:
            return

        path = Path(selected_path)
        if not path.suffix:
            path = path.with_suffix(".md")

        try:
            export_location(self.current_location, path)
            self.status_var.set(f"Файл сохранён: {path}")
            messagebox.showinfo("Экспорт завершён", f"Локация сохранена:\n{path}")
        except (OSError, ValueError) as error:
            messagebox.showerror("Ошибка экспорта", str(error))

    def copy_text(self) -> None:
        text = self.output.get("1.0", tk.END).strip()
        if not text:
            messagebox.showwarning("Нет текста", "Сначала сгенерируйте локацию.")
            return
        self.clipboard_clear()
        self.clipboard_append(text)
        self.status_var.set("Текст скопирован в буфер обмена.")


def main() -> None:
    app = LocationGeneratorApp()
    app.mainloop()


if __name__ == "__main__":
    main()
