"""
Уроки для Питон-Тренажёра.

Каждый урок — это объект Lesson с теорией, заданием, автопроверкой,
подсказками и эталонным решением. Добавить новый урок очень просто:
скопируй любой блок ниже и поменяй поля.
"""

from dataclasses import dataclass, field
from typing import Callable, List, Optional, Tuple


@dataclass
class Lesson:
    id: str
    module: str
    title: str
    theory: str
    task: str
    check: Callable
    solution: str
    hints: List[str] = field(default_factory=list)
    starter: str = ""
    stdin: Optional[List[str]] = None
    xp: int = 10


# ---------------------------------------------------------------------------
# Помощники для автопроверки. Каждый возвращает функцию check(env, out)->(bool, str)
# env  — переменные и функции, которые создал ученик
# out  — то, что программа вывела на экран (через print/input)
# ---------------------------------------------------------------------------

def out_contains(*needles: str) -> Callable:
    def chk(env, out):
        for n in needles:
            if n not in out:
                return False, f"Не нашёл в выводе: {n!r}. Проверь текст и пробелы."
        return True, "Вывод верный!"
    return chk


def var_equals(name: str, value) -> Callable:
    def chk(env, out):
        if name not in env:
            return False, f"Не вижу переменную с именем '{name}'."
        if env[name] != value:
            return False, f"'{name}' = {env[name]!r}, а должно быть {value!r}."
        return True, "Переменная верная!"
    return chk


def func_check(name: str, cases: List[Tuple[tuple, object]]) -> Callable:
    def chk(env, out):
        if name not in env or not callable(env[name]):
            return False, f"Нужна функция с именем '{name}'. Используй def {name}(...):"
        f = env[name]
        for args, expected in cases:
            try:
                got = f(*args)
            except Exception as e:
                return False, f"Функция упала на аргументах {args}: {type(e).__name__}: {e}"
            if got != expected:
                return (
                    False,
                    f"{name}{args!r} вернула {got!r}, а ожидалось {expected!r}.",
                )
        return True, f"Все {len(cases)} проверки пройдены!"
    return chk


def all_checks(*checks: Callable) -> Callable:
    def chk(env, out):
        for c in checks:
            ok, msg = c(env, out)
            if not ok:
                return False, msg
        return True, "Всё верно!"
    return chk


def custom(fn: Callable) -> Callable:
    return fn


# ---------------------------------------------------------------------------
# МОДУЛЬ 1. Питон с нуля до уверенности
# ---------------------------------------------------------------------------

M1 = "Модуль 1. Питон с нуля до уверенности"

LESSONS: List[Lesson] = [
    Lesson(
        id="01_print",
        module=M1,
        title="Вывод на экран",
        xp=10,
        theory=(
            "Программа умеет говорить с нами через функцию print().\n"
            "Текст (строку) берут в кавычки.\n\n"
            "Пример:\n"
            '    print("Привет!")'
        ),
        task='Выведи на экран ровно такой текст: Привет, мир!',
        starter='print("...")',
        hints=[
            "Используй функцию print().",
            'Текст пиши в кавычках: print("Привет, мир!")',
        ],
        solution='print("Привет, мир!")',
        check=out_contains("Привет, мир!"),
    ),
    Lesson(
        id="02_vars",
        module=M1,
        title="Переменные",
        xp=10,
        theory=(
            "Переменная — это коробка с именем, в которую кладут значение.\n\n"
            "    age = 25\n"
            "    print(age)\n\n"
            "Слева имя, справа значение, между ними знак =."
        ),
        task="Создай переменную age со значением 25 и выведи её на экран через print(age).",
        starter="age = ...\nprint(age)",
        hints=[
            "Число пишут без кавычек: age = 25",
            "Потом выведи: print(age)",
        ],
        solution="age = 25\nprint(age)",
        check=all_checks(var_equals("age", 25), out_contains("25")),
    ),
    Lesson(
        id="03_fstring",
        module=M1,
        title="f-строки (красивый текст)",
        xp=15,
        theory=(
            "Чтобы вставить значение переменной прямо в текст, есть f-строки.\n"
            "Перед кавычками ставят букву f, а переменные пишут в {фигурных скобках}.\n\n"
            '    name = "Аня"\n'
            '    print(f"Привет, {name}!")'
        ),
        task=(
            "1) Создай переменную name = \"Аня\"\n"
            "2) Создай переменную age = 25\n"
            "3) Выведи через f-строку текст: Меня зовут Аня, мне 25"
        ),
        starter='name = "Аня"\nage = 25\nprint(f"...")',
        hints=[
            'Формат: f"Меня зовут {name}, мне {age}"',
            'Целиком: print(f"Меня зовут {name}, мне {age}")',
        ],
        solution='name = "Аня"\nage = 25\nprint(f"Меня зовут {name}, мне {age}")',
        check=out_contains("Меня зовут Аня, мне 25"),
    ),
    Lesson(
        id="04_int_input",
        module=M1,
        title="Ввод и числа",
        xp=15,
        theory=(
            "input() читает то, что ввёл пользователь — но всегда как ТЕКСТ (строку).\n"
            "Чтобы считать с этим математику, текст превращают в число через int().\n\n"
            '    num = int(input("Введи число: "))\n\n'
            "В этом задании пользователь как будто вводит два числа (мы их подставим за тебя)."
        ),
        task=(
            "Считай два числа через int(input()), сложи их и выведи результат.\n"
            "(тестовый ввод: 10 и 5, должно получиться 15)"
        ),
        starter="a = int(input())\nb = int(input())\nprint(...)",
        stdin=["10", "5"],
        hints=[
            "Оберни input в int: a = int(input())",
            "Сумму выведи: print(a + b)",
        ],
        solution="a = int(input())\nb = int(input())\nprint(a + b)",
        check=out_contains("15"),
    ),
    Lesson(
        id="05_if",
        module=M1,
        title="Условие if / else",
        xp=15,
        theory=(
            "Программа умеет принимать решения через if (если) и else (иначе).\n"
            "Обрати внимание на двоеточие : и на отступ (4 пробела) у тела.\n\n"
            "    temp = 30\n"
            "    if temp > 25:\n"
            '        print("Жарко")\n'
            "    else:\n"
            '        print("Норм")'
        ),
        task=(
            "Считай температуру через int(input()).\n"
            "Если она больше 25 — выведи: Жарко, иначе выведи: Норм.\n"
            "(тестовый ввод: 30 → ожидаем 'Жарко')"
        ),
        starter="temp = int(input())\nif ...:\n    ...\nelse:\n    ...",
        stdin=["30"],
        hints=[
            "Сравнение больше: if temp > 25:",
            "Не забудь двоеточие и отступ в 4 пробела под if и под else.",
        ],
        solution=(
            'temp = int(input())\n'
            'if temp > 25:\n'
            '    print("Жарко")\n'
            'else:\n'
            '    print("Норм")'
        ),
        check=out_contains("Жарко"),
    ),
    Lesson(
        id="06_while_sum",
        module=M1,
        title="Цикл while и функция",
        xp=20,
        theory=(
            "Функция — это собственная команда, которую ты создаёшь через def.\n"
            "Она получает данные и через return отдаёт результат.\n\n"
            "    def double(x):\n"
            "        return x * 2\n\n"
            "Цикл while повторяет код, пока условие истинно."
        ),
        task=(
            "Напиши функцию sum_to(n), которая возвращает сумму всех чисел от 1 до n.\n"
            "Например: sum_to(5) = 1+2+3+4+5 = 15"
        ),
        starter="def sum_to(n):\n    total = 0\n    # твой цикл здесь\n    return total",
        hints=[
            "Заведи накопитель: total = 0",
            "Можно через for: for i in range(1, n + 1): total += i",
            "В конце верни: return total",
        ],
        solution=(
            "def sum_to(n):\n"
            "    total = 0\n"
            "    for i in range(1, n + 1):\n"
            "        total += i\n"
            "    return total"
        ),
        check=func_check("sum_to", [((5,), 15), ((10,), 55), ((1,), 1), ((100,), 5050)]),
    ),
    Lesson(
        id="07_list",
        module=M1,
        title="Списки",
        xp=15,
        theory=(
            "Список хранит много значений в одной переменной. Пишут в [квадратных скобках].\n\n"
            '    fruits = ["яблоко", "банан"]\n'
            '    fruits.append("груша")   # добавить в конец\n'
            "    print(len(fruits))        # сколько элементов"
        ),
        task=(
            "1) Создай список fruits из трёх любых фруктов.\n"
            '2) Добавь четвёртый фрукт "слива" через append.\n'
            "3) Выведи количество фруктов через print(len(fruits))."
        ),
        starter='fruits = ["...", "...", "..."]\nfruits.append("слива")\nprint(len(fruits))',
        hints=[
            "Список: fruits = [\"яблоко\", \"банан\", \"груша\"]",
            'Добавь: fruits.append("слива")',
            "Длина: print(len(fruits)) → должно быть 4",
        ],
        solution=(
            'fruits = ["яблоко", "банан", "груша"]\n'
            'fruits.append("слива")\n'
            'print(len(fruits))'
        ),
        check=custom(
            lambda env, out: (
                (True, "Список из 4 элементов готов!")
                if isinstance(env.get("fruits"), list)
                and len(env["fruits"]) == 4
                and "слива" in env["fruits"]
                else (False, 'Нужен список fruits из 4 элементов, включая "слива".')
            )
        ),
    ),
    Lesson(
        id="08_for_total",
        module=M1,
        title="Перебор списка (for)",
        xp=20,
        theory=(
            "Цикл for проходит по каждому элементу списка.\n\n"
            "    for price in prices:\n"
            "        print(price)\n\n"
            "Так удобно что-то суммировать или искать."
        ),
        task=(
            "Напиши функцию total(prices), которая возвращает сумму всех чисел в списке.\n"
            "Например: total([100, 200, 50]) = 350"
        ),
        starter="def total(prices):\n    s = 0\n    for price in prices:\n        ...\n    return s",
        hints=[
            "Накопитель: s = 0",
            "В цикле прибавляй: s += price",
            "Подсказка: это можно сделать и встроенной функцией sum(prices).",
        ],
        solution="def total(prices):\n    return sum(prices)",
        check=func_check(
            "total",
            [(([100, 200, 50],), 350), (([],), 0), (([5],), 5), (([1, 1, 1, 1],), 4)],
        ),
    ),
    Lesson(
        id="09_dict",
        module=M1,
        title="Словари",
        xp=20,
        theory=(
            "Словарь хранит пары «ключ: значение». Пишут в {фигурных скобках}.\n\n"
            '    user = {"name": "Иван", "age": 30}\n'
            '    print(user["name"])   # Иван\n'
            '    print(user["age"])    # 30'
        ),
        task=(
            'Создай словарь user с ключами "name" = "Иван" и "age" = 30.\n'
            "Затем выведи возраст: print(user[\"age\"])."
        ),
        starter='user = {"name": "Иван", "age": 30}\nprint(user["age"])',
        hints=[
            'Словарь: user = {"name": "Иван", "age": 30}',
            'Достать значение по ключу: user["age"]',
        ],
        solution='user = {"name": "Иван", "age": 30}\nprint(user["age"])',
        check=all_checks(
            custom(
                lambda env, out: (
                    (True, "Словарь готов!")
                    if isinstance(env.get("user"), dict)
                    and env["user"].get("age") == 30
                    and env["user"].get("name") == "Иван"
                    else (False, 'Нужен словарь user с "name"="Иван" и "age"=30.')
                )
            ),
            out_contains("30"),
        ),
    ),
    Lesson(
        id="10_even",
        module=M1,
        title="Логика: чёт / нечёт",
        xp=20,
        theory=(
            "Оператор % (остаток от деления) помогает понять, делится ли число.\n"
            "Если n % 2 == 0 — число чётное.\n\n"
            "    7 % 2  →  1  (нечётное)\n"
            "    8 % 2  →  0  (чётное)"
        ),
        task=(
            'Напиши функцию even(n): верни "чёт", если число чётное, и "нечёт", если нет.'
        ),
        starter='def even(n):\n    if ...:\n        return "чёт"\n    else:\n        return "нечёт"',
        hints=[
            "Проверка чётности: if n % 2 == 0:",
            'Верни строки именно так: "чёт" и "нечёт".',
        ],
        solution=(
            "def even(n):\n"
            "    if n % 2 == 0:\n"
            '        return "чёт"\n'
            "    else:\n"
            '        return "нечёт"'
        ),
        check=func_check(
            "even", [((4,), "чёт"), ((7,), "нечёт"), ((0,), "чёт"), ((-3,), "нечёт")]
        ),
    ),
    Lesson(
        id="11_safe_div",
        module=M1,
        title="Обработка ошибок (try/except)",
        xp=25,
        theory=(
            "Иногда код может «упасть» — например, деление на ноль.\n"
            "try/except ловит ошибку, и программа продолжает работать.\n\n"
            "    try:\n"
            "        x = a / b\n"
            "    except ZeroDivisionError:\n"
            "        x = 0"
        ),
        task=(
            "Напиши функцию safe_div(a, b): верни a / b,\n"
            'но если делят на ноль — верни строку "ошибка" (без падения программы).'
        ),
        starter=(
            "def safe_div(a, b):\n"
            "    try:\n"
            "        return ...\n"
            "    except ZeroDivisionError:\n"
            '        return "ошибка"'
        ),
        hints=[
            "В try верни деление: return a / b",
            'В except верни строку: return "ошибка"',
        ],
        solution=(
            "def safe_div(a, b):\n"
            "    try:\n"
            "        return a / b\n"
            "    except ZeroDivisionError:\n"
            '        return "ошибка"'
        ),
        check=func_check(
            "safe_div",
            [((10, 2), 5.0), ((9, 3), 3.0), ((5, 0), "ошибка"), ((0, 4), 0.0)],
        ),
    ),
    Lesson(
        id="12_average",
        module=M1,
        title="Мини-проект: среднее значение",
        xp=30,
        theory=(
            "Собираем всё вместе: список, сумма, длина, деление и защита от ошибки.\n"
            "Среднее = сумма всех чисел / количество чисел.\n"
            "Но что если список пустой? Деление на ноль! Это нужно предусмотреть."
        ),
        task=(
            "Напиши функцию average(nums), которая возвращает среднее чисел в списке.\n"
            "Если список пустой — верни 0.\n"
            "Например: average([10, 20]) = 15.0, average([]) = 0"
        ),
        starter=(
            "def average(nums):\n"
            "    if len(nums) == 0:\n"
            "        return 0\n"
            "    return ..."
        ),
        hints=[
            "Сначала проверь пустоту: if len(nums) == 0: return 0",
            "Среднее: return sum(nums) / len(nums)",
        ],
        solution=(
            "def average(nums):\n"
            "    if len(nums) == 0:\n"
            "        return 0\n"
            "    return sum(nums) / len(nums)"
        ),
        check=func_check(
            "average",
            [(([10, 20],), 15.0), (([1, 2, 3],), 2.0), (([],), 0), (([5],), 5.0)],
        ),
    ),
]


def modules_in_order() -> List[str]:
    """Список модулей в порядке появления."""
    seen = []
    for lesson in LESSONS:
        if lesson.module not in seen:
            seen.append(lesson.module)
    return seen
