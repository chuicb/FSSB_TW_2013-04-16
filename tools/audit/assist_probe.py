"""Shared presentation for the static pass-to-basket witnesses. No wire data or client execution."""

from client import publish
from creation_ui import csv


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        (
            '[投籃與助攻](../assist.md) · [傳接球](../passing.md) · [出手](../jumper.md) · [搶板](../rebound.md) · [計次](../legacy.md) · '
            f'[工具](../../tools/audit/assist_{name}.py)'
        ),
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'assist-{name}.md', lines, check)


def display(x):
    """Keep a real zero separate from a call or write that was not reached."""
    if isinstance(x, tuple):
        return csv(x) or '—'
    return '—' if x is None else x
