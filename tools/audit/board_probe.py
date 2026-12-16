"""The rebound immediately after jumper-example. Offsets are decimal, code addresses hexadecimal."""

from client import publish

TRY = 0x50E260
SEND = 0x50ED70
APPLY = 0x50F470
HOST = 0xA512D0
NUMBERS = (1, 3, 5, 7, 9, 10, 11, 12)  # five direction arms including zero; not all of group 16


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[投失搶板](../rebound.md) · [上一球](../jumper.md) · [掉球與撿球](../pickup.md) · [出手與場上動作](../court.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'board-{name}.md', lines, check)
