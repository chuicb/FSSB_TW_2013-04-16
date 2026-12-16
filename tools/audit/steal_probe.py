"""Shared notation for active steals in this build. No execution, transport or live inputs."""

from client import publish, single
from opening_probe import compact
from step_spatial import diff, length

TRY = 0x51B390
APPLY = 0x51E890


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[主動抄截](../steal.md) · [掉球與爭搶](../pickup.md) · [移動與碰撞](../movement.md) · [能力與技能](../gameplay.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'steal-{name}.md', lines, check)


def number(value):
    return (
        ''
        if value is None
        else (str(int(value)) if abs(value) < 1000000 and value == int(value) else compact(value))
    )


def flat(xyz):
    x, _, z = xyz
    return single(x), 0.0, single(z)


def distance(a, b):
    return length(flat(diff(a, b)))
