"""1008 in the 2013 TW client. Decimal field offsets, hexadecimal PE addresses."""

from client import publish

ENTRY = 0x4C6CE0
EMPTY = 0x4E89B0
SHORT = 0x4F80F0
HOST = 0xA50180
APPLY = 0x50CEC0
CATCH = 0x4E8B50
DUNK = 0x4E90F0
INSIDE = 0x4F4300
OUT = 0x50DC30
END = 0x50E070


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[火鍋與截球](../block.md) · [投失搶板](../rebound.md) · [上一球](../jumper.md) · [出手與場上動作](../court.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'block-{name}.md', lines, check)
