#!/usr/bin/env python3
"""Server 開工前可重跑稽核（Python 3 + Node 22；不需 idx.pkl、Bun 或 pefile）。
不重建大型提取表、不改動已追蹤檔案；報告以 --report 指定。
成功只表示基準一致且測試通過，不表示所有已知協定警示已消除。
"""
import argparse
import ast
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def run(*args):
    result = subprocess.run(args, cwd=ROOT, text=True, capture_output=True)
    if result.returncode:
        raise RuntimeError(f"{' '.join(args)}\n{result.stdout}\n{result.stderr}")
    return result.stdout.strip()


def require(condition, message):
    if not condition:
        raise RuntimeError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = ["# Server 開工前稽核結果", "", "此報告是靜態與合成資料基準，不是實機互通認證。", ""]
    report += [f"- Python：{sys.version.split()[0]}", f"- Node：{run('node', '--version')}"]
    for p in [HERE / 'make_doc.py', HERE / 'sem.py', HERE / 'c2h.py', HERE / 'c2h_merge2.py', HERE / 'check_verified_layouts.py']:
        ast.parse(p.read_text())
    report.append("- Python 相關工具語法：通過")
    ts = run('node', '--experimental-strip-types', str(HERE / 'ref/codec_test.ts'))
    py = run(sys.executable, str(HERE / 'ref/codec_ref_check.py'))
    require(ts == py, 'TypeScript / Python codec 輸出不一致')
    report.append("- TypeScript／Python codec 逐 byte 對照：通過")
    for test in ['codec_contract_test.ts', 'layout_test.ts', 'verified_layout_test.ts']:
        result = run('node', '--experimental-strip-types', str(HERE / 'ref' / test))
        report.append(f"- {test}：{result.splitlines()[-1]}")
    run(sys.executable, str(HERE / 'check_verified_layouts.py'))
    report.append("- 人工修正表來源指紋：一致")
    report.append("- 登入送／收鏈證據：" + run(sys.executable, str(HERE / "check_login_send_evidence.py")))
    audit = run('node', '--experimental-strip-types', str(HERE / 'ref/layout_audit.ts'))
    require(audit == (HERE / 'ref/layout_audit.txt').read_text().strip(), 'layout 稽核結果與已存報告不同')
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        run('node', '--experimental-strip-types', str(HERE / 'ref/sem_struct_check.ts'),
            str(HERE / 'c2h_field_sem.json'), str(tmp / 'sem.txt'), str(tmp / 'sem.json'))
        require((tmp / 'sem.txt').read_text() == (HERE / 'ref/sem_struct.txt').read_text(), '語意稽核文字報告不一致')
        require(json.loads((tmp / 'sem.json').read_text()) == json.loads((HERE / 'ref/sem_struct.json').read_text()), '語意稽核異常清單不一致')
        # Execute generator with its real __file__, but intercept only the final output path.
        generator = HERE / 'make_doc.py'
        tree = ast.parse(generator.read_text())
        replaced = 0
        for node in tree.body:
            if isinstance(node, ast.Assign) and any(isinstance(t, ast.Name) and t.id == 'OUT' for t in node.targets):
                node.value = ast.Constant(str(tmp / 'PROTOCOL.md'))
                replaced += 1
        require(replaced == 1, '找不到唯一的文件輸出設定')
        ast.fix_missing_locations(tree)
        exec(compile(tree, str(generator), 'exec'), {'__file__': str(generator), '__name__': '__audit__'})
        require((tmp / 'PROTOCOL.md').read_bytes() == (ROOT / 'PROTOCOL.md').read_bytes(), 'PROTOCOL.md 與產生器／來源不一致')
    report += ['- 全表 layout 與語意稽核：與已存基準一致（仍含已知警示）', '- PROTOCOL.md 重建：逐 byte 一致']
    ops = json.loads((HERE / 'c2h_opcodes.json').read_text())
    sem = json.loads((HERE / 'c2h_field_sem.json').read_text())
    key = lambda e: (e['cls'], e['slot'], str(e['op']))
    require(len({key(e) for e in ops}) == len(ops), '主表有重複鍵')
    require(len({key(e) for e in sem}) == len(sem), '語意表有重複鍵')
    require({key(e) for e in ops if e['layout'].strip()} == {key(e) for e in sem}, '主表／語意表的項目鍵不一致')
    require(not any(e.get('error') for e in sem), '語意表包含分析錯誤')
    report += ['', '## 保留的缺口', '',
               f"- 主表 {len(ops)} 項；有 layout／語意表 {len(sem)} 項；欄位 {sum(len(e['fields']) for e in sem)} 列。",
               f"- 未對應讀取事件 {sum(e.get('n_unmapped', 0) for e in sem)} 個；不是零疑慮。",
               '- 完整異常見 `.rev/ref/sem_struct.txt`／`.json`，開工門檻見 `SERVER_HANDOFF.md`。',
               '- 此研究稽核不執行 Server 測試；Bun／TCP 實作驗證見 server/README.md。登入、實機互通與文字編碼仍未驗證。',
               '', '## 基準檔 SHA-256', '']
    for p in ['SERVER_HANDOFF.md', 'PROTOCOL.md', '.rev/c2h_opcodes.json', '.rev/c2h_field_sem.json', '.rev/verified_layouts.json', '.rev/login_send_evidence.json', '.rev/ref/codec.ts']:
        report.append(f"- `{p}`：`{hashlib.sha256((ROOT / p).read_bytes()).hexdigest()}`")
    text = '\n'.join(report) + '\n'
    if args.report:
        args.report.parent.mkdir(parents=True, exist_ok=True)
        args.report.write_text(text)
    print(text)


if __name__ == '__main__':
    main()
