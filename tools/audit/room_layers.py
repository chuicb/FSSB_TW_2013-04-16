"""6025/8070 zero arm: resolve each resource map, then separate command submission and consumption."""

from typing import NamedTuple

from client import instructions, require, row, table
from creation_ui import csv, witnesses
from room_entry import lookup, resource
from room_probe import COMMAND, at, document, immediate
from ui_registry import registration, registry

TABLES = {
    'room-layer-registry': 'map key class writeLine mapVA factoryCall storeVA readVA factoryVA caseVA ctorCall ctor setVT vtable entrySlot entryVA',
    'room-layer-queues': 'map submit countVA arrayOffset countOffset pumpCall consumer case1VA maxActive activeOffset countActive systemOffset virtual callVA',
    'room-layer-requests': 'condition map command key class line lookupPush local submitVA',
    'room-layers': 'type4740 host1644 priorLogic priorRender system requests write160 processOrder entryCalls',
}

# Key spaces are disjoint: the 1s in these four maps do not refer to the same object.
SLOTS = {'Task': 9, 'Logic': 10, 'Render': 7, 'Interface': 11}
BUILDERS = {'Logic': 0x5960D0, 'Render': 0x596020, 'Interface': COMMAND}
LIMITS = {'Logic': 2, 'Render': 1, 'Interface': 8}
PAIRS = {16: (3, 60), 128: (2, 52)}


class Request(NamedTuple):
    layer: str
    key: int | None

    @property
    def command(self):
        return 4 if self.key is None else 1

    def __str__(self):
        return self.layer[0] + (str(self.key) if self.key is not None else '×')


def plan(room_type, host):
    """Only for S+2136 == 0. Return submissions and the write (not final value) at S+160."""
    logic, ui = PAIRS.get(room_type, (1, 5))
    result = [Request('Interface', None)]
    if host:
        result.append(Request('Logic', 0))
    result.extend((Request('Render', 1), Request('Logic', logic), Request('Interface', ui)))
    return tuple(result), None if room_type == 16 else 1


def process(batch, logic=0, render=0, system=True):
    """One isolated zero batch in empty queues, successful allocations, no side effects from callbacks."""
    require(0 <= logic <= 2 and 0 <= render <= 1, 'existing layers')
    require(batch and batch[0] == ('Interface', None), 'initial interface clear')
    counts = {'Logic': logic, 'Render': render, 'Interface': 0}
    order, calls = [], []
    for layer in ('Logic', 'Render', 'Interface'):
        for r in batch:
            if r.layer != layer:
                continue
            order.append(r)
            if r.command == 4:
                counts[layer] = 0
            elif counts[layer] < LIMITS[layer]:
                counts[layer] += 1
                if system:
                    calls.append(r)
    return tuple(order), tuple(calls)


def resources(c, record):
    # registry() also checks both system vtables, factory assignment and the Interface map.
    screens = registry(c)
    for vt, slot, fn in (
        (0x10BA2D0, 8, 0xB1FE80),
        (0x10BA2D0, 9, 0xB1FF80),
        (0x10BA2D0, 7, 0xB1FF30),
        (0x10BA2D0, 10, 0xB1FFB0),
        (0x10BA114, 6, 0xB26030),
        (0x10BA114, 4, 0xB25ED0),
        (0x10BA114, 8, 0xB25F40),
        (0x10838F8, 1, 0x59B400),
        (0x10838F8, 3, 0x59B4D0),
        (0x10838F8, 5, 0x59B5A0),
    ):
        require(c.u32(vt + slot * 4) == fn, f'{vt:X} v{slot}')
    witnesses(
        c,
        {
            293911: '[8])(v302, 1)',
            293912: '[9])(v302, 1)',
            939959: 'sub_B20550(this + 14, &a2)',
            939960: '+ 24))(v4, a2)',
            939961: '*v2 = result;',
            939997: 'sub_B200C0(this + 2',
            940011: 'sub_B20550(this + 14',
            940018: 'sub_B20280(this + 6',
        },
    )
    instructions(
        c,
        {
            0x598865: 'push 1',
            0x598875: 'mov eax, dword ptr [edx + 0x20]',
            0x598878: 'call eax',
            0x59887A: 'push 1',
            0x59888A: 'mov eax, dword ptr [edx + 0x24]',
            0x59888D: 'call eax',
            0xB1FEA2: 'lea ecx, [ebp + 8]',
            0xB1FEA9: 'add ecx, 0x38',
            0xB1FEAC: 'call 0xb20550',
            0xB1FEB3: 'mov edx, dword ptr [ebp + 8]',
            0xB1FEB6: 'push edx',
            0xB1FEBF: 'mov eax, dword ptr [edx + 0x18]',
            0xB1FEC2: 'call eax',
            0xB1FEC4: 'mov dword ptr [esi], eax',
            0xB1FF90: 'add ecx, 0x38',
            0xB1FF93: 'call 0xb20550',
            0xB1FF98: 'mov eax, dword ptr [eax]',
            0xB1FF40: 'add ecx, 8',
            0xB1FF43: 'call 0xb200c0',
            0xB1FF48: 'mov eax, dword ptr [eax]',
            0xB1FFC0: 'add ecx, 0x18',
            0xB1FFC3: 'call 0xb20280',
            0xB1FFC8: 'mov eax, dword ptr [eax]',
            0xB20020: 'call 0xb20820',
            0xB200B3: 'add eax, 0x10',
            0xB200D0: 'call 0xb20820',
            0xB2015D: 'add eax, 0x10',
            0xB201E0: 'call 0xb20890',
            0xB20273: 'add eax, 0x10',
            0xB20290: 'call 0xb20890',
            0xB2031D: 'add eax, 0x10',
            0xB2603A: 'cmp dword ptr [eax + 8], 0',
            0xB26052: 'mov eax, dword ptr [edx + 4]',
            0xB26055: 'call eax',
            0xB25EDA: 'cmp dword ptr [eax + 8], 0',
            0xB25EF2: 'mov eax, dword ptr [edx + 0xc]',
            0xB25EF5: 'call eax',
            0xB25F4A: 'cmp dword ptr [eax + 8], 0',
            0xB25F62: 'mov eax, dword ptr [edx + 0x14]',
            0xB25F65: 'call eax',
            0x59B42E: 'cmp dword ptr [ebp - 0x1c], 1',
            0x59B432: 'je 0x59b436',
            0x59B434: 'jmp 0x59b479',
            0x59B4FE: 'cmp dword ptr [ebp - 0x1c], 1',
            0x59B502: 'je 0x59b508',
            0x59B504: 'jmp 0x59b548',
            0x59B5CE: 'cmp dword ptr [ebp - 0x3c], 4',
            0x59B5DB: 'jmp dword ptr [ecx*4 + 0x59b75c]',
        },
    )
    code = c.asm(0xB1D780)
    bound = {('Task', 1): (939959, 0xB1FEAC, 0xB1FEC2, 0xB1FEC4)}
    for layer, insert, off, slot, keys in (
        ('Render', 0xB20010, 2, 16, [1]),
        ('Logic', 0xB201D0, 6, 32, [1, 0, 2, 3, 4]),
    ):
        indices = [i for i, (_, op, arg) in enumerate(code) if (op, arg) == ('call', hex(insert))]
        for i, key in zip(indices, keys, strict=True):
            n, pc, create, store = registration(code, i, mapping=insert)
            line = 939492 + 4 * (len(bound) - 1)
            var = c.lines[line - 2].split(' = ')[0].strip()
            witnesses(
                c,
                {
                    line - 2: f' = {key};',
                    line: f'sub_{insert:X}(this + {off}, &{var})',
                    line + 1: f'+ {slot}))(v',
                },
            )
            require(n == key and c.lines[line + 1].endswith(f', {key});'), f'L{line}: {layer} ID')
            bound[layer, key] = line, pc, create, store

    lines = table('查找', '鍵', '實際類型', '登錄 C 行', '寫入', '工廠', '建構', '虛表', '入口')
    targets = {}

    def add(layer, key, name, refs, factory, case, call, ctor, set_vt, vt, slot):
        line, mapping, create, store = refs
        read = c.u32(0x10BA2D0 + SLOTS[layer] * 4)
        entry = c.u32(vt + slot * 4)
        targets[layer, key] = name, entry
        record(
            'room-layer-registry',
            layer,
            key,
            name,
            line,
            *(f'{p:X}' for p in (mapping, create, store, read, factory, case, call, ctor, set_vt, vt)),
            slot,
            f'{entry:X}',
        )
        lines.append(
            row(
                f'v{SLOTS[layer]} {layer}',
                key,
                name,
                line,
                f'{store:X}',
                f'{factory:X}',
                f'{ctor:X}',
                f'{vt:X}',
                f'v{slot} {entry:X}',
            )
        )

    for layer, key, name, line, start, call, ctor, set_vt, vt, slot in (
        ('Task', 1, 'CFrameTask', 291996, 0x59B436, 0x59B456, 0x594F00, 0x594F39, 0x1083450, 3),
        ('Render', 1, 'Game', 332361, 0x59B508, 0x59B525, 0x5E12C0, 0x5E12D5, 0x1086FF8, 2),
        ('Logic', 0, 'Host', 838329, 0x59B5E2, 0x59B602, 0xA44F60, 0xA44FAD, 0x10B0A20, 1),
        ('Logic', 1, 'Game', 813084, 0x59B675, 0x59B695, 0xA0A4D0, 0xA0A517, 0x10B00D4, 1),
        ('Logic', 2, 'GamePractice', 748730, 0x59B6C0, 0x59B6E0, 0x985040, 0x985086, 0x10AD484, 1),
        ('Logic', 3, 'GamePlayGround', 743851, 0x59B705, 0x59B725, 0x978A40, 0x978A7A, 0x10ACF9C, 1),
        ('Logic', 4, 'VSLobby', 848156, 0x59B62D, 0x59B64A, 0xA5CED0, 0xA5CF0B, 0x10B0D94, 1),
    ):
        factory = c.fn_at(start)
        if layer == 'Logic':
            require(c.u32(0x59B75C + 4 * key) == start, f'logic {key} switch')
        cls = name if layer == 'Task' else f'C{layer}Layer_{name}'
        witnesses(c, {line: f"&{cls}::`vftable'"})
        reg = 'ecx' if set_vt in (0x594F39, 0x5E12D5, 0xA0A517, 0xA5CF0B) else 'eax'
        instructions(c, {call: f'call {ctor:#x}', set_vt: f'mov dword ptr [{reg}], {vt:#x}'})
        require(c.fn_at(call) == factory and c.fn_at(set_vt) == c.fn(line) == ctor, cls)
        add(layer, key, name, bound[layer, key], factory, start, call, ctor, set_vt, vt, slot)
    for key in (4, 5, 52, 60):
        s = screens[key]
        add(
            'Interface',
            key,
            s.name,
            (s.line, s.mapping, s.create, s.store),
            0x59B7B0,
            s.case,
            s.call,
            s.ctor,
            s.set_vt,
            s.vt,
            41,
        )
    return targets, [
        '## 先辨認查的是哪一張表',
        '',
        '從系統 v11 取得[資源系統](../ui.md)後，**資源系統的** v7、9、10、11 各查不同的 map。下表追到建構時寫入的虛表，不靠 ID 的字面意義。入口是下一節用的槽。',
        *lines,
        '',
        '- `B1D780` 先登錄 Render 鍵 1，再以 **1、0、2、3、4** 登錄 Logic，才是 108 筆 [Interface](ui-calls.md)。Render 的 +8 使用 `B20010 / B200C0`，Logic 的 +24 使用 `B201D0 / B20280`，各自核對節點 +16 和建構引數。',
        '- Task 不在這批。`598878` 另呼 v8(1) 經 `B1FE80` 存到 +56，`59888D` 再呼 v9(1)，兩端都過 `B20550`。`594F00` 先寫 CTask、再寫 **CFrameTask**；跟著 C 的區域變數型別讀會看到另一個名稱。',
        '- **Logic 3 不是 Room，Logic 4 也不是 Loading**。Logic 0 的建構子有第二虛表，表中取偏移 0。查表存在不表示這些物件都被排入或執行。',
    ]


def queues(c, record):
    witnesses(
        c,
        {
            292480: '< 8',
            292521: '< 8',
            292601: '+ 104) < 1',
            292608: '+ 100) + 8)',
            292689: '+ 38) < 2',
            292693: '+ 36) + 4)',
        },
    )
    instructions(
        c,
        {
            0x5957F2: 'call 0x596580',
            0x5957FD: 'call 0x596250',
            0x595808: 'call 0x5969a0',
            0x596029: 'push 0xc',
            0x59604B: 'mov dword ptr [ecx + 4], edx',
            0x596054: 'mov dword ptr [eax + 8], ecx',
            0x596075: 'cmp dword ptr [edx + 0x60], 8',
            0x596079: 'jge 0x59609a',
            0x596087: 'mov dword ptr [edx + ecx*4 + 0x40], eax',
            0x596097: 'mov dword ptr [eax + 0x60], edx',
            0x5960D9: 'push 0xc',
            0x5960FB: 'mov dword ptr [ecx + 4], edx',
            0x596104: 'mov dword ptr [eax + 8], ecx',
            0x596125: 'cmp dword ptr [edx + 0x8c], 8',
            0x59612C: 'jge 0x596156',
            0x59613D: 'mov dword ptr [edx + ecx*4 + 0x6c], eax',
            0x596150: 'mov dword ptr [eax + 0x8c], edx',
            0x5961E5: 'cmp dword ptr [edx + 0xbc], 8',
            0x5961FD: 'mov dword ptr [edx + ecx*4 + 0x9c], eax',
            0x596272: 'cmp edx, dword ptr [ecx + 0x60]',
            0x596281: 'mov edx, dword ptr [ecx + eax*4 + 0x40]',
            0x596285: 'mov eax, dword ptr [edx + 4]',
            0x59628E: 'sub ecx, 1',
            0x596294: 'cmp dword ptr [ebp - 0x28], 3',
            0x5962A1: 'jmp dword ptr [edx*4 + 0x596568]',
            0x5962AB: 'cmp dword ptr [eax + 0x68], 1',
            0x5962AF: 'jge 0x596335',
            0x5962C8: 'mov eax, dword ptr [eax + 8]',
            0x5962CB: 'mov dword ptr [ecx + edx*4 + 0x64], eax',
            0x5962D2: 'cmp dword ptr [ecx + 0x3c], 0',
            0x5962D6: 'je 0x596326',
            0x5962EE: 'push 1',
            0x5962F8: 'mov eax, dword ptr [edx + 0x28]',
            0x5962FB: 'call eax',
            0x596321: 'mov edx, dword ptr [eax + 8]',
            0x596324: 'call edx',
            0x596332: 'mov dword ptr [edx + 0x68], ecx',
            0x596557: 'mov dword ptr [edx + 0x60], 0',
            0x5965A2: 'cmp edx, dword ptr [ecx + 0x8c]',
            0x5965B4: 'mov edx, dword ptr [ecx + eax*4 + 0x6c]',
            0x5965B8: 'mov eax, dword ptr [edx + 4]',
            0x5965C1: 'sub ecx, 1',
            0x5965C7: 'cmp dword ptr [ebp - 0x28], 3',
            0x5965D4: 'jmp dword ptr [edx*4 + 0x5968ac]',
            0x5965DE: 'cmp dword ptr [eax + 0x98], 2',
            0x5965E5: 'jge 0x59665b',
            0x5965FD: 'mov eax, dword ptr [eax + 8]',
            0x596600: 'mov dword ptr [ecx + edx*4 + 0x90], eax',
            0x59660A: 'cmp dword ptr [ecx + 0x3c], 0',
            0x59660E: 'je 0x596646',
            0x596641: 'mov eax, dword ptr [edx + 4]',
            0x596644: 'call eax',
            0x596655: 'mov dword ptr [eax + 0x98], edx',
            0x596899: 'mov dword ptr [edx + 0x8c], 0',
            0x596A13: 'cmp dword ptr [edx + 0xe0], 8',
            0x596B20: 'cmp dword ptr [eax + 0x3c], 0',
            0x596B4F: 'mov eax, dword ptr [edx + 0xa4]',
            0x596B55: 'call eax',
            0x596E62: 'call edx',
            0x596E7A: 'mov dword ptr [edx + 0xe0], 0',
        },
    )
    lines = table('處理次序', '提命令', '命令列／數量', '呼叫', '處理器', '命令 1', '現有層上限', '加層時虛呼')
    for layer, count, arr, cnt, pump, fn, jt, arm, active, size, slot, call in (
        ('Logic', 0x596125, 108, 140, 0x5957F2, 0x596580, 0x5968AC, 0x5965DB, 144, 152, 1, 0x596644),
        ('Render', 0x596075, 64, 96, 0x5957FD, 0x596250, 0x596568, 0x5962A8, 100, 104, 2, 0x596324),
        ('Interface', 0x5961E5, 156, 188, 0x595808, 0x5969A0, 0x596F88, 0x596A10, 192, 224, 41, 0x596B55),
    ):
        require(c.u32(jt) == arm and c.fn_at(count) == BUILDERS[layer] and c.fn_at(call) == fn, layer)
        task = f'{BUILDERS[layer]:X}'
        record(
            'room-layer-queues',
            layer,
            task,
            f'{count:X}',
            arr,
            cnt,
            f'{pump:X}',
            f'{fn:X}',
            f'{arm:X}',
            LIMITS[layer],
            active,
            size,
            60,
            slot,
            f'{call:X}',
        )
        lines.append(
            row(
                layer,
                task,
                f'+{arr}／+{cnt}',
                f'{pump:X}',
                f'{fn:X}',
                f'{arm:X}',
                LIMITS[layer],
                f'{call:X} v{slot}',
            )
        )
    return [
        '## 排命令的上限不是加層的上限',
        '',
        'Task v3 `5955F0`。三種提交都檢查自己的命令數 <8，各命令 +4 是操作、+8 是對象。再由三個不同函式處理，不能把寫下來的次序當作呼叫各層的次序。',
        *lines,
        '',
        'Logic、Render 的命令 1 在空間足夠才追加，Task+60 非空才有表中虛呼。Render 此處還會取 Logic 1。Interface 的命令 4 清的是**畫面**，不是 Logic 或 Render，細節見[進房時的命令列](room-entry.md)。',
    ]


def requests(c, targets, record):
    instructions(
        c,
        {
            0x818933: 'cmp dword ptr [ecx + 0x858], 0',
            0x81893A: 'jne 0x818d6d',
            0x818940: 'push 0',
            0x818942: 'push 4',
            0x818947: 'call 0x596190',
            0x818952: 'movzx eax, byte ptr [edx + 0x66c]',
            0x818959: 'test eax, eax',
            0x81895B: 'je 0x81896b',
            0x8189A4: 'cmp dword ptr [ecx + 0x1284], 0x10',
            0x8189AB: 'jne 0x8189cb',
            0x8189C9: 'jmp 0x818a49',
            0x8189F6: 'cmp dword ptr [ecx + 0x1284], 0x80',
            0x818A00: 'jne 0x818a20',
            0x818A1E: 'jmp 0x818a3c',
            0x818A42: 'mov byte ptr [eax + 0xa0], 1',
            0x818A49: 'push 0x109ffa8',
            0x818A53: 'call 0xb35720',
        },
    )
    witnesses(
        c,
        {
            581310: '(v107, 4, 0)',
            581311: '+ 1644) != 0',
            581315: '+ 4740) == 16',
            581323: '+ 4740) == 128',
            581333: '+ 160) = 1',
            581335: 'LogicLayer Start',
        },
    )
    task = resource(c, 0x8186F0, 1, SLOTS['Task'])
    resource(c, 0x818821, 4, SLOTS['Interface'])  # lookup predates the split; no such submit here
    lines = table('條件', '層', '命令', '鍵', '目標', '查找 push', '提交', 'C 行')
    for cond, layer, key, push, call, line in (
        ('共用', 'Interface', None, None, 0x818947, 581310),
        ('S+1644 非零', 'Logic', 0, 0x81872D, 0x818966, 581312),
        ('共用', 'Render', 1, 0x8187A7, 0x818974, 581313),
        ('16', 'Logic', 3, 0x81885E, 0x8189B6, 581317),
        ('16', 'Interface', 60, 0x81889B, 0x8189C4, 581318),
        ('128', 'Logic', 2, 0x818915, 0x818A0B, 581325),
        ('128', 'Interface', 52, 0x8188D8, 0x818A19, 581326),
        ('其他', 'Logic', 1, 0x81876A, 0x818A29, 581330),
        ('其他', 'Interface', 5, 0x8187E4, 0x818A37, 581331),
    ):
        code, j = at(c, call)
        req = Request(layer, key)
        require(
            code[j - 1][1:] == ('mov', f'ecx, {task}') and f'C{layer}LayerCommand::' in c.lines[line],
            f'L{line}: same Task',
        )
        name, local, ps = '清舊層', None, None
        if push is not None:
            name, _ = targets[req]
            local = lookup(c, push, key, call, 1, slot=SLOTS[layer], queue=BUILDERS[layer])
            ps = f'{push:X}'
        else:
            require(immediate(c, call, COMMAND, 2) == 0, 'no target')
        record('room-layer-requests', cond, layer, req.command, key, name, line, ps, local, f'{call:X}')
        lines.append(
            row(cond, layer, req.command, key if key is not None else '–', name, ps or '–', f'{call:X}', line)
        )
    return [
        '## 6025 和 8070 共用的零分支',
        '',
        '`818590` 先取 Task 1 與各層指標，**到 `818933` 才比 S+2136 是否為零**。以下只走零，數字條件指 I+4740，不是 M。取回的指標以 PE 暫存配對到提交的第二個引數。',
        *lines,
        '',
        'S+1644 在[另一支收件](room-transition.md)有寫點，不是 [chief](room-chief.md)。16 提完在 `8189C9` 跳過 S+160；128 和其餘會把這個 byte 設為 1。Loading 4 也先查了，但只有[非零臂](room-replies.md)在這裡對它提 v40(2)。',
    ]


def examples(targets, record):
    lines = table('I+4740', 'S+1644', '已有 L/R', '+60 非空', '提交', '寫 160', '分列處理', '加層虛呼')
    for kind, host, count, render, system in (
        (0, 0, 0, 0, 1),
        (0, 1, 0, 0, 1),
        (16, 1, 0, 0, 1),
        (128, 1, 0, 0, 1),
        (0, 1, 1, 1, 1),
        (16, 0, 2, 1, 1),
        (128, 0, 0, 0, 0),
    ):
        submit, write = plan(kind, host)
        order, calls = process(submit, count, render, system)
        entries = csv(f'{targets[r][1]:X}' for r in calls)
        record('room-layers', kind, host, count, render, system, csv(submit), write, csv(order), entries)
        lines.append(
            row(kind, host, f'{count}/{render}', system, csv(submit), write or '–', csv(order), entries or '–')
        )
    return [
        '## 同一批提交，兩個次序',
        '',
        'L、R、I 加**資源鍵**分別表示 Logic、Render、Interface 命令 1。I× 是 Interface 命令 4。假設三條命令列原為空、配置與查找成功、各讀值穩定、回呼不改佇列。只列加層虛呼，不列移除舊畫面的 v42。',
        *lines,
        '',
        '例第二列先提交 I×，處理卻先呼 Host、Game 的 v1，然後才可能輪到 Render 和畫面。第五列若已有一個 Logic、Render 已滿，第二個新 Logic 和 Render 都到不了加層虛呼。這是容量算例，不是測到的現場殘留。',
        '',
        '接續查 [Logic v1 到 6024](room-transition.md)；[載入畫面](room-loading.md)還有別的入口。',
    ]


def report(c, sc, record, check):
    targets, lines = resources(c, record)
    document(
        'layers',
        '開局切層｜四張表、三條命令列',
        [lines, queues(c, record), requests(c, targets, record), examples(targets, record)],
        check,
    )
