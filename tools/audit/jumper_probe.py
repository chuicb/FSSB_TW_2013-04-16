"""The 22:2 → 11:3 branch of this build. Shared notation for static, finite probes."""

from client import publish

SHOT = (11, 3)
NAME = 'B_STAND_3SECOND_SHOOT_1'
CHOOSE = 0x49BDC0
APPLY = 0x4E2E80
RELEASE = 0x4E6960
TICK = 0x4E4270
SAMPLE = 0x5DE030
EDGES = 0x5DE830


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[被抄時的投籃](../jumper.md) · [上一步](../steal.md) · [出手與得分](../court.md) · [軌跡庫](solutions.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'jumper-{name}.md', lines, check)
