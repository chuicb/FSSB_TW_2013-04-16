"""Common join keys for the two Alley-Oops paths. Read only, not a live simulation."""

from client import publish, require
from passing_timing import LISTS
from steal_clips import candidates

JUMPS = (18, 19, 20, 42)
PASSES = (59, 60, 61, 62, 63, 64, 92)
SHOTS = (53, 54, 55, 56, 64, 142)
GROUPS = {7: JUMPS, 9: PASSES, 11: SHOTS, 18: tuple(range(22, 32)), 24: (1, 7, 8)}
PAIRS = tuple((g, n) for g, nums in GROUPS.items() for n in nums)
MISSING = {(7, 18, 'F'), (11, 53, 'F'), (11, 54, 'F')}


def collect(idx, motions):
    """A clip per selected name under either BML list, except for three exact-name gaps."""
    result = {}
    for g, n in PAIRS:
        (a,) = motions[g, n]
        require(a.condition == 'direct', f'conditional name {g}:{n}')
        for tag in LISTS:
            if (g, n, tag) in MISSING:
                require(not idx.get(tag, a.name), f'expected gap {tag} {a.name}')
                continue
            options, clip = candidates(idx, tag, a.name)
            require(len(options) == 1, f'first and last {clip.key}')
            result[g, n, tag] = clip
    return result


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        (
            '[空中接力](../alley.md) · [傳接球](../passing.md) · [搶板](../rebound.md) · '
            '[投籃與助攻](../assist.md) · [量表](../gauge.md) · '
            f'[工具](../../tools/audit/alley_{name}.py)'
        ),
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'alley-{name}.md', lines, check)
