"""Shared presentation for read-only CGaugeSystem evidence. Neither execution nor traffic."""

from client import publish

LAYERS = ('Game', 'GamePlayGround', 'GamePractice')


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        (
            '[量表與加分](../gauge.md) · [投籃與助攻](../assist.md) · [移動](../movement.md) · [比分](../court.md) · '
            f'[工具](../../tools/audit/gauge_{name}.py)'
        ),
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'gauge-{name}.md', lines, check)
