"""Common scope for the post-contact ball reports. No live client, timer or transport."""

from client import publish

BALL = 0x107E0E4
SYSTEM = 0x10B9FCC


def document(name, title, sections, check):
    lines = [
        f'# {title}',
        '',
        '[掉球與爭搶](../pickup.md) · [移動與碰撞](../movement.md) · [球狀態](ball-states.md) · [發球與復位](restarts.md)',
        '',
    ]
    for section in sections:
        lines.extend([*section, ''])
    publish(f'pick-{name}.md', lines, check)


def arguments(c, caller, expected):
    """Check the full ordered call list and all three stack values against the original instructions."""
    import wire
    from client import require

    code = c.asm(caller)
    found = {}
    for i, (pc, op, arg) in enumerate(code):
        if op == 'call' and arg == '0x4e1910':
            group, no, last = map(wire.integer, wire.push_args(code, i, 3))
            require(group == 23, '4E1910 group')
            found[pc] = (no, last)
    require(list(found.items()) == list(expected.items()), f'{caller:X} → pickup arguments')
