#!/usr/bin/env python3
"""Точечный рестайл battle-HUD в game.gui.

Скрипт не пересобирает весь GUI, а:
- меняет текстуры/цвета/размеры ключевых узлов;
- прячет текстовые подписи и старые HP-полоски;
- добавляет новые узлы: пауза, прогресс героя, быстрый апгрейд, x2-награда.
"""

from pathlib import Path
import re

ROOT = Path(__file__).resolve().parent.parent
GUI = ROOT / "Smash Arena" / "main" / "game.gui"


def split_items(text):
    lines = text.replace("\r\n", "\n").split("\n")
    items = []
    current = None
    for line in lines:
        if line == "nodes {":
            current = [line]
            continue
        if current is not None:
            current.append(line)
            if line == "}" and len(current) > 1:
                items.append(("node", "\n".join(current)))
                current = None
            continue
        items.append(("text", line))
    if current:
        items.append(("node", "\n".join(current)))
    return items


def node_id(block):
    m = re.search(r'(?m)^\s*id:\s*"([^"]+)"', block)
    return m.group(1) if m else None


def set_field(block, key, value):
    pattern = re.compile(r'(?m)^(\s*)' + re.escape(key) + r':\s*.*$')
    if pattern.search(block):
        return pattern.sub(lambda m: f"{m.group(1)}{key}: {value}", block, count=1)
    # Вставляем перед id.
    return re.sub(r'(?m)^(\s*)id:', lambda m: f"{m.group(1)}{key}: {value}\n{m.group(1)}id:", block, count=1)


def set_block(block, name, body):
    # Удаляем существующий блок.
    pattern = re.compile(r'(?ms)^(\s*)' + re.escape(name) + r'\s*\{\n.*?^\1\}')
    replacement = "\n".join(["  " + name + " {"] + ["    " + line for line in body.split("\n")] + ["  }"])
    if pattern.search(block):
        return pattern.sub(replacement, block, count=1)
    return re.sub(r'(?m)^(\s*)id:', lambda m: replacement + "\n" + m.group(1) + "id:", block, count=1)


def set_position(block, x=None, y=None):
    m = re.search(r'(?ms)^(\s*)position\s*\{\n(.*?)^\1\}', block)
    if not m:
        body = []
        if x is not None:
            body.append(f"  x: {x}")
        if y is not None:
            body.append(f"  y: {y}")
        return set_block(block, "position", "\n".join(body))
    inner = m.group(2)
    if x is not None:
        if re.search(r'(?m)^\s*x:', inner):
            inner = re.sub(r'(?m)^(\s*)x:\s*.*$', lambda mm: f"{mm.group(1)}x: {x}", inner, count=1)
        else:
            inner = f"  x: {x}\n" + inner
    if y is not None:
        if re.search(r'(?m)^\s*y:', inner):
            inner = re.sub(r'(?m)^(\s*)y:\s*.*$', lambda mm: f"{mm.group(1)}y: {y}", inner, count=1)
        else:
            inner = f"  y: {y}\n" + inner
    return block[:m.start()] + f"{m.group(1)}position {{\n{inner}{m.group(1)}}}" + block[m.end():]


def set_size(block, w=None, h=None):
    m = re.search(r'(?ms)^(\s*)size\s*\{\n(.*?)^\1\}', block)
    if not m:
        body = []
        if w is not None:
            body.append(f"  x: {w}")
        if h is not None:
            body.append(f"  y: {h}")
        return set_block(block, "size", "\n".join(body))
    inner = m.group(2)
    if w is not None:
        if re.search(r'(?m)^\s*x:', inner):
            inner = re.sub(r'(?m)^(\s*)x:\s*.*$', lambda mm: f"{mm.group(1)}x: {w}", inner, count=1)
        else:
            inner = f"  x: {w}\n" + inner
    if h is not None:
        if re.search(r'(?m)^\s*y:', inner):
            inner = re.sub(r'(?m)^(\s*)y:\s*.*$', lambda mm: f"{mm.group(1)}y: {h}", inner, count=1)
        else:
            inner = f"  y: {h}\n" + inner
    return block[:m.start()] + f"{m.group(1)}size {{\n{inner}{m.group(1)}}}" + block[m.end():]


def set_color(block, r, g, b, a=None):
    body = f"  x: {r}\n  y: {g}\n  z: {b}"
    if a is not None:
        body += f"\n  w: {a}"
    return set_block(block, "color", body)


def set_slice9(block, x=16, y=16, z=16, w=16):
    return set_block(block, "slice9", f"  x: {x}\n  y: {y}\n  z: {z}\n  w: {w}")


def hide_node(block):
    return set_field(block, "visible", "false")


def add_text_node(nid, parent, x, y, w, h, text, font="druid_text_bold",
                  color=None, scale=None, alpha=None, enabled=None, pivot="PIVOT_C"):
    lines = [
        "nodes {",
        "  position {", f"    x: {x}", f"    y: {y}", "  }",
        "  size {", f"    x: {w}", f"    y: {h}", "  }",
        "  type: TYPE_TEXT",
        f'  text: "{text}"',
        f'  font: "{font}"',
        f'  id: "{nid}"',
        f'  parent: "{parent}"',
        "  inherit_alpha: true",
    ]
    if color:
        lines += ["  color {", f"    x: {color[0]}", f"    y: {color[1]}",
                  f"    z: {color[2]}", "  }"]
    if scale:
        lines += ["  scale {", f"    x: {scale}", f"    y: {scale}", "  }"]
    if alpha is not None:
        lines.append(f"  alpha: {alpha}")
    if enabled is not None:
        lines.append(f"  enabled: {str(enabled).lower()}")
    lines.append("}")
    return "\n".join(lines)


def add_box_node(nid, parent, x, y, w, h, texture=None, color=None, alpha=None,
                 enabled=None, slice9=None, pivot=None):
    lines = [
        "nodes {",
        "  position {", f"    x: {x}", f"    y: {y}", "  }",
        "  size {", f"    x: {w}", f"    y: {h}", "  }",
        "  type: TYPE_BOX",
    ]
    if color:
        lines += ["  color {", f"    x: {color[0]}", f"    y: {color[1]}",
                  f"    z: {color[2]}", "  }"]
    if texture:
        lines.append(f'  texture: "{texture}"')
    lines += [f'  id: "{nid}"', f'  parent: "{parent}"', "  inherit_alpha: true"]
    if alpha is not None:
        lines.append(f"  alpha: {alpha}")
    if enabled is not None:
        lines.append(f"  enabled: {str(enabled).lower()}")
    if pivot:
        lines.append(f"  pivot: {pivot}")
    if slice9:
        lines += ["  slice9 {", f"    x: {slice9}", f"    y: {slice9}",
                  f"    z: {slice9}", f"    w: {slice9}", "  }"]
    lines.append("}")
    return "\n".join(lines)


def main():
    text = GUI.read_text(encoding="utf-8")
    if 'id: "double_reward_btn"' in text:
        print("GUI already restyled")
        return
    items = split_items(text)
    by_id = {node_id(block): i for i, (kind, block) in enumerate(items) if kind == "node"}

    def change(nid, fn):
        i = by_id[nid]
        items[i] = ("node", fn(items[i][1]))

    # Верхняя панель врагов.
    def header(b):
        b = set_field(b, "texture", '"gui/hud_bar"')
        b = set_color(b, 1, 1, 1, 1)
        b = set_field(b, "alpha", "1.0")
        b = set_position(b, 0, 340)
        b = set_size(b, 390, 78)
        return set_slice9(b, 24)

    change("header", header)

    # Нижняя панель игрока.
    def queue(b):
        b = set_field(b, "texture", '"gui/hud_bar"')
        b = set_color(b, 1, 1, 1, 1)
        b = set_field(b, "alpha", "1.0")
        b = set_position(b, 0, -332)
        b = set_size(b, 390, 82)
        return set_slice9(b, 24)

    change("queue_panel", queue)
    change("box2", lambda b: set_field(b, "visible", "false"))
    change("text2", hide_node)
    change("text3", hide_node)
    change("turn_text", hide_node)

    # Компактная пауза вместо оранжевого креста.
    def pause(b):
        b = set_field(b, "texture", '"gui/pause_btn"')
        b = set_size(b, 46, 46)
        b = set_position(b, 162, 0)
        b = set_field(b, "alpha", "1.0")
        return b

    change("quit_btn", pause)
    change("box4", lambda b: set_field(b, "visible", "false"))

    # Круглые иконки очереди: общий белый кант, цвет задаёт код.
    for i in range(1, 9):
        x = [-120, -50, 20, 90][(i - 1) % 4]
        def icon(b, x=x):
            b = set_field(b, "texture", '"gui/chip_ring"')
            b = set_color(b, 1, 1, 1, 1)
            b = set_field(b, "alpha", "1.0")
            b = set_size(b, 62, 62)
            return set_position(b, x, 0)

        change(f"unit_icon_{i}", icon)

    # Подсказка-стрелка и tutorial-текст.
    change("finger", lambda b: set_size(b, 44, 84))
    change("help_text", hide_node)

    # Старые награды и кнопки на экране победы.
    change("chest_icon", lambda b: set_position(b, 0, 32))
    change("end_match_btn", lambda b: set_position(b, 0, -196))

    # Новые узлы: быстрый апгрейд и x2-награда.
    new_nodes = []
    new_nodes.append(add_box_node(
        "double_reward_btn", "end_screen", 0, -62, 230, 46,
        texture="gui/btn_purple", color=(1, 1, 1), enabled=False, slice9=16))
    new_nodes.append(add_text_node(
        "double_reward_txt", "double_reward_btn", 0, 0, 230, 40, "x2 REWARD (AD)",
        color=(1, 1, 1), scale=0.55))
    new_nodes.append(add_box_node(
        "quick_upgrade_btn", "end_screen", 0, -118, 250, 52,
        texture="gui/btn_blue", color=(1, 1, 1), enabled=False, slice9=16))
    new_nodes.append(add_text_node(
        "quick_upgrade_txt", "quick_upgrade_btn", 0, 0, 250, 40, "UPGRADE",
        color=(1, 1, 1), scale=0.55))

    # Тост о новом герое.
    new_nodes.append(add_text_node(
        "unlock_toast", "main_game", 0, 240, 360, 54, "",
        color=(1.0, 0.82, 0.25), scale=0.7, alpha=0.0, enabled=True))

    # Полоска прогресса следующего героя в хабе.
    new_nodes.append(add_box_node(
        "hero_progress_panel", "tab_play", 0, 296, 360, 48,
        texture="gui/panel", color=(1, 1, 1), slice9=16))
    new_nodes.append(add_box_node(
        "next_hero_icon", "hero_progress_panel", -150, 0, 34, 34,
        texture="units/paladin", color=(0.12, 0.14, 0.2), alpha=1.0))
    new_nodes.append(add_text_node(
        "hero_progress_title", "hero_progress_panel", 32, 9, 250, 22,
        "NEXT HERO 0/3", color=(0.1, 0.13, 0.2), scale=0.5, pivot="PIVOT_W"))
    new_nodes.append(add_box_node(
        "hero_progress_bg", "hero_progress_panel", 32, -12, 190, 10,
        color=(0.1, 0.13, 0.2), alpha=0.22))
    new_nodes.append(add_box_node(
        "hero_progress_fill", "hero_progress_bg", -95, 0, 0, 10,
        color=(0.18, 0.44, 0.96), alpha=1.0, pivot="PIVOT_W"))

    # Собираем файл: исходный порядок + новые узлы перед финальными top-level полями.
    out = []
    inserted = False
    for kind, value in items:
        if kind == "text" and value.strip().startswith("material:") and not inserted:
            out.extend(new_nodes)
            inserted = True
        out.append(value)
    if not inserted:
        out.extend(new_nodes)

    GUI.write_text("\n".join(out), encoding="utf-8")
    print("GUI restyled")


if __name__ == "__main__":
    main()
