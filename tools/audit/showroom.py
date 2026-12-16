"""57B460 / 57C720 → 57B400 → DActor. Keep candidate files, destination and group key distinct."""

import re
from collections import defaultdict
from typing import NamedTuple

from client import instructions, require
from creation_ui import witnesses
from wardrobe import pushes

SCRIPT = 'script/char_type_anim.bml'
# A first load writes the indicated object. For later files the first call fills a temporary object;
# the next call names the destination. The letter in the key describes the filename, NOT this object.
SITES = {
    ('BML', 'M', False): (0x57CFC2, None),
    ('BML', 'M', True): (0x57D0B4, 0x57D0E9),
    ('BML', 'F', False): (0x57E2DB, None),
    ('BML', 'F', True): (0x57E3C1, 0x57E3F6),
    ('numbered', 'M', False): (0x57D38B, None),
    ('numbered', 'M', True): (0x57D563, 0x57D598),
    ('numbered', 'F', False): (0x57E631, None),
    ('numbered', 'F', True): (0x57E816, 0x57E84B),
    ('11B69AC', 'M', True): (0x57D75D, 0x57D792),
    ('11B6A50', 'M', True): (0x57D954, 0x57D989),
    ('11B69C0', 'F', True): (0x57EA10, 0x57EA45),
    ('11B6A4C', 'F', True): (0x57EC07, 0x57EC3C),
    ('11B6A54', 'F', True): (0x57EDFE, 0x57EE33),
}


class Destination(NamedTuple):
    load: int
    append: int | None
    at: int
    offset: int


def targets(c):
    code = c.asm(0x57C720)
    where = {pc: i for i, (pc, _, _) in enumerate(code)}
    require(
        {pc for pc, o, z in code if o == 'call' and z in ('0xb7c2d0', '0xb7c490')}
        == {p for pair in SITES.values() for p in pair if p},
        '57C720 load/merge sites',
    )
    result = {}
    for key, (load, merge) in SITES.items():
        require(code[where[load]][1:] == ('call', '0xb7c2d0'), f'{load:X} load')
        if merge:
            require(code[where[merge]][1:] == ('call', '0xb7c490'), f'{merge:X} merge')
        i = where[merge or load]
        # Last push before resolving v7; read its register, then the member, then the manager.
        j = max(t for t in range(i - 12, i) if code[t][1] == 'push')
        at, op, arg = code[j - 1]
        m = re.fullmatch(r'(e.x), dword ptr \[(e.x) \+ (0x\w+)\]', arg)
        require(
            op == 'mov'
            and m
            and m[1] == code[j][2]
            and code[j - 2][1:] == ('mov', m[2] + ', dword ptr [ebp - 0x46a4]'),
            f'{at:X}: animation destination',
        )
        offset = int(m[3], 0)
        require(offset == (188 if key[1] == 'M' or key[0] == '11B6A54' else 192), f'{at:X}: offset')
        result[key] = Destination(load, merge, at, offset)
    return result


def scripts(sc):
    """Strip and normalize only for a second, explicitly diagnostic index probe."""
    root = sc.game_config[SCRIPT]
    require([t.get('type') for t in root] == list('12345'), 'char_type_anim order')
    for t in root:
        source = t.findtext('animation/pack')
        require(
            t.tag == 'character' and t.find('animation/path') is None and source.count('\\') == 1,
            'pack reference',
        )
        key = source.strip().replace('\\', '/').lower()
        yield int(t.get('type')), source, key, int(key in sc.timelines)


def destination(kind):
    require(1 <= kind <= 5, '57C720 type')
    return 188 if kind <= 3 else 192


def banks(c, idx, record):
    """Construct order-sensitive projections. Conditional flags and numbered gaps stay explicit."""
    sites = targets(c)
    paths = defaultdict(list)
    for f in idx.files:
        if f.group not in ('M', 'F'):
            continue
        dst = sites[f.mode, f.group, f.outer != 1]
        clips = idx.clips.get(f.source, ())
        require(bool(clips) == (f.status == 'exact'), f'{f.source}: SAP status')
        record(
            'showroom-files',
            f.mode,
            f.group,
            f.outer,
            f.inner,
            f.source,
            f.status,
            len(clips),
            f'{dst.load:X}',
            f'{dst.append:X}' if dst.append else '',
            f'{dst.at:X}',
            dst.offset,
        )
        paths[f.mode, dst.offset].extend(clips)
    require(
        {k: len(v) for k, v in paths.items() if v}
        == {
            ('BML', 188): 1534,
            ('BML', 192): 1773,
            ('numbered', 188): 830,
            ('numbered', 192): 955,
            ('11B69C0', 192): 48,
        },
        'projected SAP sizes',
    )
    return paths


def first_binding(entries, kind):
    """57B400: stop at the first matching type. None is not a default to type 1."""
    return next((group for key, group in entries if key == kind), None)


def active(groups, key, name):
    """B40680 for zero delay: last group, then last exact name *within that group*."""
    selected = None
    for current, clips in groups:
        if current == key:
            selected = clips
    match = None
    if selected is not None:
        for clip in selected:
            if clip.name == name:
                match = clip
    return match


def verify(c):
    references = c.xrefs({0x57B460, 0x57C720, 0x583BF0})
    require(
        [references[k] for k in (0x57B460, 0x57C720, 0x583BF0)]
        == [[0xA0BE22], [0x72A4AA], [0x57BDA7, 0x57EF8C]],
        'two entry paths',
    )
    require(not any('[ebp + 8]' in z for _, _, z in c.asm(0x57C720)), '57C720: no direct use of path slot')
    require(
        tuple(c.u32(0x10A8C44 + 4 * i) for i in (10, 11, 26)) == (0xB3FEB0, 0xB40680, 0xB40A80), 'actor methods'
    )
    xml = './script/char_type_anim.xml'
    pushes(
        c,
        {
            0xA0BDFC: xml,
            0x72A484: xml,
            0x57B60D: "/root/character[@type='%d']",
            0x57C8EE: 'animation_list',
            0x57C912: 'amin_list.bml',
            0x57DAA1: 'animation_list',
            0x57DAC5: 'amin_list.bml',
            0x57D2F2: 'sap',
            0x57D316: 'c_common_3.sap',
            0x57D3AE: 'sap%d',
            0x57D5CA: 'sap_kbl',
            0x57D7C1: 'sap_mudo',
            0x57E598: 'sap_f',
            0x57E5BC: 'c_female_1.sap',
            0x57E658: 'sap_f%d',
            0x57E87D: 'sap_kara',
            0x57EA74: 'sap_fx',
            0x57EC6B: 'sap_tara',
            0x57ED9A: 'C_FEMALE_1.sap',
        },
    )
    pushes(
        c,
        {
            0x57B6DD: './animation/path',
            0x57B763: './animation/pack',
            0x57C97E: './root/sap_list',
            0x57CA1D: './filelist',
            0x57CBAB: './files',
            0x57DB34: './root/sap_f_list',
            0x57DBF1: './filelist',
            0x57DDD9: './files',
        },
        wide=True,
    )
    instructions(
        c,
        {
            0xA0BE22: 'call 0x57b460',
            0x72A4AA: 'call 0x57c720',
            0x57B4B7: 'mov ecx, dword ptr [ebp + 8]',
            0x57B4BB: 'call 0xfdff20',
            0x57B559: 'mov eax, dword ptr [edx + 0xe8]',
            0x57B5F3: 'cmp dword ptr [ebp - 0x18], 5',
            0x57B98E: 'call 0x57c350',
            0x57B9B3: 'call 0x57bea0',
            0x57BEBA: 'call 0x57bfc0',
            0x57C36A: 'call 0x57bfc0',
            0x57BABB: 'call 0xb7c2d0',
            0x57BD23: 'call 0xb7c0a0',
            0x57BDC6: 'mov dword ptr [ecx + esi*8], edx',
            0x57BDC9: 'mov dword ptr [ecx + esi*8 + 4], eax',
            0x57C7BA: 'je 0x57d201',
            0x57DA28: 'je 0x57e56b',
            0x57C969: 'call 0x58e1d0',
            0x57DB1F: 'call 0x58e1d0',
            0x57CEBB: 'jne 0x57cfd0',
            0x57E1F4: 'jne 0x57e2e9',
            0x57EF22: 'cmp dword ptr [ebp - 0x10], 5',
            0x57EF49: 'cmp dword ptr [ebp - 0x10], 3',
            0x57EF4D: 'jg 0x57ef63',
            0x57EF55: 'mov eax, dword ptr [edx + 0xbc]',
            0x57EF69: 'mov edx, dword ptr [ecx + 0xc0]',
            0x57EFB1: 'mov dword ptr [eax + esi*8], ecx',
            0x57EFB4: 'mov dword ptr [eax + esi*8 + 4], edx',
            0x57B435: 'mov ecx, dword ptr [edx + eax*8]',
            0x57B438: 'cmp ecx, dword ptr [ebp + 8]',
            0x57B446: 'lea eax, [eax + ecx*8]',
            0x57B449: 'jmp 0x57b44f',
            0x57B44D: 'xor eax, eax',
            0xB7C4A3: 'mov eax, dword ptr [edx + 0xc]',
            0xB3CC76: 'call 0xb43550',
            0xB3CC82: 'call 0xb435d0',
            0xB43585: 'push 0x44',
            0xB43587: 'call 0xb44390',
            0xB4359B: 'imul edx, edx, 0x44',
            0xB435AD: 'call 0xb44dd0',
            0xB435E2: 'je 0xb43655',
            0x903E5A: 'mov dword ptr [eax], 0x10a8c44',
            0x90410D: 'mov dword ptr [eax + 0x714], ecx',
            0x90411F: 'mov eax, dword ptr [edx + 0x28]',
            0x904127: 'mov dword ptr [ecx + 0x71c], eax',
            0xB3FEE2: 'imul ecx, ecx, 0x14',
            0xB3FEF1: 'cmp edx, dword ptr [eax + ecx + 4]',
            0xB3FF06: 'mov eax, dword ptr [eax + edx]',
            0xB3FF09: 'jmp 0xb4011e',
            0xB3FF1B: 'call 0xb44330',
            0xB400C2: 'add eax, 1',
            0xB400E2: 'mov dword ptr [edx + 4], eax',
            0xB406DF: 'imul ecx, ecx, 0x14',
            0xB406EE: 'cmp edx, dword ptr [ecx + eax]',
            0xB40702: 'mov dword ptr [ebp - 0x10], eax',
            0xB40705: 'jmp 0xb406bf',
            0xB40722: 'mov dword ptr [ebp - 0x14], 0',
            0xB40752: 'imul edx, edx, 0x44',
            0xB40769: 'cmp eax, dword ptr [edx]',
            0xB40784: 'mov dword ptr [ebp - 0x14], edx',
            0xB40787: 'jmp 0xb40732',
            0xB40797: 'jne 0xb40857',
            0xB40885: 'mov edx, dword ptr [eax + 0x68]',
            0xB40A89: 'cmp dword ptr [ebp + 0x10], 0',
            0xB40A8F: 'jmp 0xb40eac',
        },
    )
    witnesses(
        c,
        {
            278946: 'lpString',
            279008: '&v104',
            279021: '&v103',
            279023: 'v103 !=',
            279103: 'v104 !=',
            279171: 'v99',
            280039: 'i != 0',
            280063: 'v147[47]',
            280497: 'v147[48]',
            280625: 'v147[48]',
            280667: 'v147[48]',
            280710: 'v147[48]',
            280753: 'v147[47]',
            280781: 'v147[48]',
            280783: 'v147[47]',
            687256: '455',
            956409: '20 * i + 4',
            956453: '258',
            956675: '68 * j',
            956678: 'a9 <= 0.0',
            956803: 'a4 != 0',
            957816: 'a2[1]',
            957820: '68 * i',
        },
    )
