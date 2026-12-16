"""Small shared checks for the first step after PassIn. Byte offsets unless explicitly marked."""

from math import isfinite

from client import publish, require, single
from passing_probe import literal


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[移動與碰撞](../movement.md) · [傳接球](../passing.md) · [能力與技能](../gameplay.md) · [開場與復位](../opening.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'step-{name}.md', lines, check)


def reals(c, expected):
    """Check x87 operands against the actual PE constants, not just the disassembly text."""
    for pc, value in expected.items():
        op, _, kind, actual = literal(c, pc)
        require(
            isfinite(actual) and actual == (value if kind == 'd' else single(value)),
            f'{pc:X} {op}: {actual} ≠ {value}',
        )
