"""Finite schedules, always the same first candidate. Sweep real press slots, not all pairs of synthetic times."""

from collections import Counter

from block_notices import event
from block_prior import text
from client import require, row, table
from creation_ui import csv
from deny_game import Case, play, verdict, when
from deny_probe import document
from passing_probe import hx

TABLES = {
    'deny-race': 'case order press pop fn code reply marker ifKept clear current replace out due dueB due1360 decision last1272 backup',
    'deny-arrive': 'case order press fn code expectedOut expectedDue earliest latest cancel resume launchThenClear both firstDue',
    'deny-range': 'case order first last popFirst clearFirst out due attempts cancel resume launchThenClear both firstDue',
}
CLASSES = ('換段先', '再出', '清再套', '出後清', '雙排', '期先')


def before(mark, bound, first):
    """Same-step ties at a C update (not at v14 or B)."""
    return mark < bound or mark == bound and first == 7


def slot(i, s, m, first):
    """Independent of the per-tick replay. Which C2 is visible, and can the old release still run?"""
    if i > s.due:
        return '期先'
    if i < s.start:
        return '清再套'
    if not before(i, s.due, first):
        return '雙排'
    if before(i, s.out, first):
        e = event((19, m.code), 'BlockOut' if m.code == 8 else 'BlockIn', 1 if m.code == 8 else 2, tail=0)
        return '換段先' if e.plays else '再出'
    return '出後清'


def bucket(counts):
    return (
        counts['換段先'],
        counts['再出'] + counts['清再套'],
        counts['出後清'],
        counts['雙排'],
        counts['期先'],
    )


def sweep(s, d, starts, key, order, j, record):
    m = starts[d.sent.code, 'M']
    require((m.code, d.value) in ((8, 1), (10, 2)), 'default front only')
    mark = 'BlockIn' if d.value == 2 else 'BlockOut'
    steps = {k: [] for k in CLASSES}
    for pop in range(j + 1, s.due + 1):
        i = m.at(pop, mark)
        r = play(s, d, starts, Case(key, order, j, pop))
        reason = verdict(s, r)
        require(reason == slot(i, s, m, order), 'whole schedule and independent cut')
        steps[reason].append(pop)
        cut, actual, due = r.cut, r.fire, r.due
        pair = (cut.before if order == 7 else cut.steps[0]).pair if cut else None
        b = due.steps[0 if order == 2 else 1].ball.keys.state if due else None
        record(
            'deny-race',
            key,
            order,
            j,
            pop,
            hx(d.fn),
            m.code,
            r.reply,
            mark,
            i,
            when(cut),
            text(pair) if pair else '',
            csv(map(text, cut.cut.plays)) if cut else '',
            when(actual),
            when(due),
            b,
            due.fields.token if due else None,
            reason,
            r.end.state,
            r.end.backup,
        )
    record(
        'deny-arrive',
        key,
        order,
        j,
        hx(d.fn),
        m.code,
        s.out,
        s.due,
        j + 1,
        s.due,
        csv(steps['換段先']),
        csv(sorted(steps['清再套'] + steps['再出'])),
        csv(steps['出後清']),
        csv(steps['雙排']),
        csv(steps['期先']),
    )
    return m.at(j + 1, mark), Counter({k: len(x) for k, x in steps.items()})


def report(c, scenes, trials, starts, record, check):
    view = []
    all_counts = Counter()
    for (key, order), items in trials.items():
        s = scenes[key]
        # Only touches with a shot fixture, and not the M 24 gap in the axis comparison.
        if not s.out or s.goal == (18, 24):
            continue
        positives = [j for j, d in items.items() if d.value]
        require(
            positives and all(j < s.out or j == s.out and order == 7 for j in positives),
            'only positive presses',
        )
        earliest = []
        counts = Counter()
        for j in positives:
            k, r = sweep(s, items[j], starts, key, order, j, record)
            earliest.append(k)
            counts.update(r)
        lo, hi = positives[0], positives[-1]
        n = counts.total()
        require(n == sum(s.due - j for j in positives) and n == sum(bucket(counts)), 'one result per arrival')
        record('deny-range', key, order, lo, hi, lo + 1, min(earliest), s.out, s.due, n, *bucket(counts))
        all_counts.update(counts)
        if key in ('續55', '續142', '補22', '補23', '補25', '補28', '補31'):
            view.append(
                row(key, order, csv(positives), lo + 1, min(earliest), f'{s.out}/{s.due}', n, *bucket(counts))
            )
    require(all_counts.keys() == set(CLASSES), 'six timings')
    document(
        'race',
        '最快的 BlockIn 也可能趕不上',
        [
            [
                '## 逐個按鍵步，試每一個取回覆步',
                '',
                '只用[有正提案](deny-steps.md)、給定成功解、M 有軌的 13 路；不算 18:24、未交下一筆的組 7 和 1016 回零。`deny-race` 用原第一候選 10/2 或 8/1，給 Host 保留，取 1008 的步從按下後一步列到基線到期步（含）。同次 v14 先套 1007。沒有連按、換候選、其他干預，其他人保持相同順序。',
                '套用首推從 1 算，這兩個候選分別在第 9 推 In、Out 清鐘。**最早取＋8 是名義最早清**，不意味著那時已換段或還沒到期。`deny-arrive` 依每個 D 步列各類取回覆步，`deny-range` 彙回路與先後。',
                *table(
                    '路',
                    '先',
                    'D 步',
                    '最早取',
                    '最早清',
                    '原出/期',
                    '組數',
                    '先換',
                    '再出',
                    '出後清',
                    '雙排',
                    '期先',
                ),
                *view,
                '',
                f'全表 {all_counts.total():,} 組。以下三個界依序與[逐步結果](deny-game.md)對比；組數是給定範圍，不是機率。',
                f'1. 名義清早於 1007 的 {all_counts["清再套"]} 組打掉舊段；另給 1007 仍可啟動。跟套用同一步則一定已換段，不因 7 先而變。',
                f'2. 之後比離手，同步看先後。早則改走反應（{all_counts["換段先"]}）；8/1 沒改 18 可再出（{all_counts["再出"]}）。表內「再出」也合併第 1 類。',
                f'3. 若已離手，到期前清掉（{all_counts["出後清"]}），或同一步到期先排、再排（{all_counts["雙排"]}）。原到期步已過的 {all_counts["期先"]} 組不追後來的通知。',
                '',
                '補 22：2 先，步 16 能判中，17 最早取，25 先發生離手與到期才有 In。改成 7 先，16 讀到 t=0，不能從這一列借 D，17 按最快也是 26 才能 In。補 25 的離手移到 28，就真的有提前換段的情況。',
            ]
        ],
        check,
    )
