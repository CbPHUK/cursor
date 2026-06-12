#!/usr/bin/env python3
"""
Питон-Тренажёр — интерактивный курс в одном месте.

Запуск:
    python3 learn.py

Внутри: теория, задачи с автопроверкой, прогресс, очки (XP) и ежедневный стрик.
Всё сохраняется в файл .progress.json рядом со скриптом.
"""

import contextlib
import datetime
import io
import json
import os
import sys
from pathlib import Path

from lessons import LESSONS, modules_in_order

PROGRESS_FILE = Path(__file__).resolve().parent / ".progress.json"
USE_COLOR = sys.stdout.isatty() and os.environ.get("NO_COLOR") is None


# ---------------------------------------------------------------------------
# Цвета и оформление
# ---------------------------------------------------------------------------
class C:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    GREEN = "\033[92m"
    RED = "\033[91m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    CYAN = "\033[96m"
    MAGENTA = "\033[95m"


def paint(text: str, *styles: str) -> str:
    if not USE_COLOR:
        return text
    return "".join(styles) + text + C.RESET


def clear() -> None:
    if USE_COLOR:
        print("\033[2J\033[H", end="")
    else:
        print("\n" * 2)


def line(char: str = "─", n: int = 60) -> str:
    return paint(char * n, C.DIM)


def banner(text: str) -> None:
    print(line("═"))
    print(paint("  " + text, C.BOLD, C.CYAN))
    print(line("═"))


# ---------------------------------------------------------------------------
# Прогресс
# ---------------------------------------------------------------------------
def load_progress() -> dict:
    if PROGRESS_FILE.exists():
        try:
            return json.loads(PROGRESS_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"completed": [], "xp": 0, "streak": 0, "last_active": None}


def save_progress(p: dict) -> None:
    PROGRESS_FILE.write_text(
        json.dumps(p, ensure_ascii=False, indent=2), encoding="utf-8"
    )


def touch_streak(p: dict) -> None:
    today = datetime.date.today()
    last = p.get("last_active")
    if last == today.isoformat():
        return
    if last:
        try:
            last_d = datetime.date.fromisoformat(last)
            gap = (today - last_d).days
        except ValueError:
            gap = 99
        p["streak"] = p.get("streak", 0) + 1 if gap == 1 else 1
    else:
        p["streak"] = 1
    p["last_active"] = today.isoformat()


def level_of(xp: int) -> int:
    return xp // 100 + 1


def progress_bar(done: int, total: int, width: int = 24) -> str:
    if total == 0:
        return ""
    filled = int(width * done / total)
    bar = "█" * filled + "░" * (width - filled)
    return paint(bar, C.GREEN) + f" {done}/{total}"


# ---------------------------------------------------------------------------
# Запуск кода ученика
# ---------------------------------------------------------------------------
def run_user_code(code: str, stdin=None):
    """Выполняет код в изолированном пространстве имён.

    Возвращает (env, stdout, error). input() подменяется на сценарный ввод.
    """
    env: dict = {"__name__": "__main__"}
    out = io.StringIO()
    inputs = list(stdin or [])

    def fake_input(prompt=""):
        out.write(str(prompt))
        value = inputs.pop(0) if inputs else ""
        out.write(value + "\n")
        return value

    env["input"] = fake_input
    error = None
    try:
        with contextlib.redirect_stdout(out):
            exec(compile(code, "<твой код>", "exec"), env)
    except Exception as exc:  # noqa: BLE001 — ловим всё, чтобы показать ученику
        error = exc
    return env, out.getvalue(), error


def read_code():
    """Читает многострочный код. Возвращает (code, command).

    Завершить ввод — поставить точку '.' на отдельной строке.
    Команды: :hint :sol :skip :menu :quit
    """
    print(paint("Пиши код ниже. Когда закончишь — введи точку  .  на отдельной строке.",
                C.DIM))
    print(paint("Команды: :hint — подсказка | :sol — решение | :skip — пропустить | :menu — выход в меню",
                C.DIM))
    lines = []
    commands = {":hint", ":sol", ":skip", ":menu", ":quit"}
    while True:
        prompt = paint("py> " if not lines else "..> ", C.CYAN)
        try:
            current = input(prompt)
        except (EOFError, KeyboardInterrupt):
            return "\n".join(lines), ":menu"
        stripped = current.strip()
        if stripped == ".":
            return "\n".join(lines), None
        if stripped in commands:
            return "\n".join(lines), stripped
        lines.append(current)


# ---------------------------------------------------------------------------
# Один урок
# ---------------------------------------------------------------------------
def show_lesson_intro(lesson, done: bool) -> None:
    clear()
    mark = paint("✓ пройдено", C.GREEN) if done else paint("новый урок", C.YELLOW)
    banner(f"{lesson.title}   [{mark}]")
    print()
    print(paint("ТЕОРИЯ", C.BOLD, C.MAGENTA))
    print(lesson.theory)
    print()
    print(line())
    print(paint("ЗАДАНИЕ", C.BOLD, C.YELLOW))
    print(lesson.task)
    if lesson.starter:
        print()
        print(paint("Заготовка (можешь опираться на неё):", C.DIM))
        for ln in lesson.starter.split("\n"):
            print(paint("    " + ln, C.DIM))
    print(line())


def play_lesson(lesson, p: dict) -> str:
    """Проводит урок. Возвращает 'done', 'skip' или 'quit'."""
    done = lesson.id in p["completed"]
    show_lesson_intro(lesson, done)
    hint_idx = 0
    attempts = 0

    while True:
        code, cmd = read_code()

        if cmd == ":quit":
            return "quit"
        if cmd == ":menu":
            return "skip"
        if cmd == ":skip":
            print(paint("Пропускаем урок. Вернёшься позже!", C.YELLOW))
            return "skip"
        if cmd == ":hint":
            if lesson.hints and hint_idx < len(lesson.hints):
                print(paint("💡 Подсказка: " + lesson.hints[hint_idx], C.BLUE))
                hint_idx += 1
            else:
                print(paint("💡 Подсказок больше нет. Попробуй :sol, чтобы увидеть решение.",
                            C.BLUE))
            continue
        if cmd == ":sol":
            print(paint("Эталонное решение:", C.MAGENTA))
            for ln in lesson.solution.split("\n"):
                print(paint("    " + ln, C.CYAN))
            print(paint("Перепиши его сам и запусти (.), чтобы закрепить.", C.DIM))
            continue

        if not code.strip():
            print(paint("Пока пусто — напиши код и поставь точку для запуска.", C.DIM))
            continue

        env, out, error = run_user_code(code, lesson.stdin)

        if out:
            print(line("·"))
            print(paint("Вывод программы:", C.DIM))
            print(out, end="" if out.endswith("\n") else "\n")
            print(line("·"))

        if error is not None:
            attempts += 1
            print(paint(f"✗ Ошибка: {type(error).__name__}: {error}", C.RED))
            _offer_hint(lesson, hint_idx, attempts)
            continue

        ok, message = lesson.check(env, out)
        if ok:
            return _celebrate(lesson, p, message)

        attempts += 1
        print(paint(f"✗ Почти! {message}", C.RED))
        _offer_hint(lesson, hint_idx, attempts)


def _offer_hint(lesson, hint_idx: int, attempts: int) -> None:
    if attempts >= 2 and lesson.hints and hint_idx < len(lesson.hints):
        print(paint("Застрял? Набери :hint для подсказки или :sol для решения.", C.DIM))


def _celebrate(lesson, p: dict, message: str) -> str:
    print()
    print(paint("✓ " + message, C.BOLD, C.GREEN))
    if lesson.id not in p["completed"]:
        p["completed"].append(lesson.id)
        p["xp"] = p.get("xp", 0) + lesson.xp
        touch_streak(p)
        save_progress(p)
        print(paint(f"+{lesson.xp} XP   (всего {p['xp']} XP, уровень {level_of(p['xp'])})",
                    C.YELLOW))
        print(paint(f"🔥 Стрик: {p['streak']} дн.", C.YELLOW))
    else:
        print(paint("Этот урок уже был засчитан раньше — но повторить полезно!", C.DIM))
    input(paint("\nНажми Enter, чтобы продолжить…", C.DIM))
    return "done"


# ---------------------------------------------------------------------------
# Меню
# ---------------------------------------------------------------------------
def show_menu(p: dict) -> None:
    clear()
    total = len(LESSONS)
    done = len([l for l in LESSONS if l.id in p["completed"]])
    banner("🐍  ПИТОН-ТРЕНАЖЁР")
    print(f"  Уровень {paint(str(level_of(p['xp'])), C.BOLD, C.GREEN)}"
          f"   XP: {paint(str(p.get('xp', 0)), C.BOLD, C.YELLOW)}"
          f"   🔥 Стрик: {paint(str(p.get('streak', 0)), C.BOLD, C.YELLOW)} дн.")
    print("  Прогресс курса: " + progress_bar(done, total))
    print(line())

    number = 1
    for module in modules_in_order():
        print(paint(f"\n  {module}", C.BOLD, C.MAGENTA))
        for lesson in LESSONS:
            if lesson.module != module:
                continue
            is_done = lesson.id in p["completed"]
            box = paint("[✓]", C.GREEN) if is_done else "[ ]"
            print(f"   {number:>2}. {box} {lesson.title}"
                  f"  {paint(f'+{lesson.xp}XP', C.DIM)}")
            number += 1

    print(line())
    print(paint("  Введи номер урока, чтобы начать.", C.CYAN))
    print(paint("  n — следующий невыполненный | s — песочница | r — сброс прогресса | q — выход",
                C.DIM))


def next_unfinished(p: dict):
    for lesson in LESSONS:
        if lesson.id not in p["completed"]:
            return lesson
    return None


def sandbox() -> None:
    clear()
    banner("🧪  ПЕСОЧНИЦА (пиши любой код)")
    print(paint("Экспериментируй свободно. Точка '.' — запуск, :menu — выход.", C.DIM))
    while True:
        code, cmd = read_code()
        if cmd in (":menu", ":quit", ":skip"):
            return
        if not code.strip():
            continue
        _, out, error = run_user_code(code)
        if out:
            print(out, end="" if out.endswith("\n") else "\n")
        if error is not None:
            print(paint(f"Ошибка: {type(error).__name__}: {error}", C.RED))


def reset_progress(p: dict) -> dict:
    confirm = input(paint("Точно сбросить весь прогресс? (да/нет): ", C.RED)).strip().lower()
    if confirm in ("да", "д", "yes", "y"):
        p = {"completed": [], "xp": 0, "streak": 0, "last_active": None}
        save_progress(p)
        print(paint("Прогресс сброшен.", C.YELLOW))
        input(paint("Enter для продолжения…", C.DIM))
    return p


def run_lesson_by_index(idx: int, p: dict) -> str:
    if 0 <= idx < len(LESSONS):
        return play_lesson(LESSONS[idx], p)
    print(paint("Нет такого номера.", C.RED))
    return "skip"


def main() -> None:
    p = load_progress()
    while True:
        show_menu(p)
        choice = input(paint("\n> ", C.CYAN)).strip().lower()

        if choice in ("q", "quit", "exit", "й"):
            done = len([l for l in LESSONS if l.id in p["completed"]])
            print(paint(f"\nДо встречи! Пройдено {done}/{len(LESSONS)}, "
                        f"{p.get('xp', 0)} XP. Возвращайся завтра — держи стрик! 🔥",
                        C.GREEN))
            return
        if choice in ("s", "sandbox", "ы"):
            sandbox()
            continue
        if choice in ("r", "reset"):
            p = reset_progress(p)
            continue
        if choice in ("n", "next"):
            nxt = next_unfinished(p)
            if nxt is None:
                print(paint("Все уроки пройдены! Ты герой. 🎉", C.GREEN))
                input(paint("Enter…", C.DIM))
                continue
            result = play_lesson(nxt, p)
            if result == "quit":
                return
            continue
        if choice.isdigit():
            result = run_lesson_by_index(int(choice) - 1, p)
            if result == "quit":
                return
            continue

        print(paint("Не понял команду. Введи номер урока, n, s, r или q.", C.RED))
        input(paint("Enter…", C.DIM))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(paint("\nВыход. Прогресс сохранён. Пока!", C.GREEN))
