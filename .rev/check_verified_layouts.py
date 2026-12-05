#!/usr/bin/env python3
"""核對人工修正表的來源指紋；不需 idx.pkl 或第三方套件。
執行：python3 .rev/check_verified_layouts.py
這只能偵測來源變更，不等於自動證明修正表正確；另跑 verified_layout_test.ts。
"""
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def source_digest(source, address):
    marker = f"//----- ({address})"
    start = source.index(marker)
    end = source.find("//----- (", start + len(marker))
    body = source[start:end if end != -1 else len(source)]
    # Ignore formatting only; changes to expressions still invalidate the fingerprint.
    return hashlib.sha256("".join(body.split()).encode()).hexdigest()


def main():
    source = (HERE.parent / "FreeStyleU_DEVM.exe.c").read_text(encoding="utf-8")
    data = json.loads((HERE / "verified_layouts.json").read_text())
    for entry in data["entries"]:
        actual = source_digest(source, entry["function"])
        if actual != entry["source_sha256"]:
            raise SystemExit(f"來源已變更，必須重新人工核對：{entry['function']}")
        for supporting in entry.get("supporting_sources", []):
            if source_digest(source, supporting["function"]) != supporting["source_sha256"]:
                raise SystemExit(f"支援來源已變更：{supporting['function']}，必須重新人工核對")
        print(f"來源指紋一致：{entry['class']} {entry['slot']} {entry['opcode']}")
    print("OK（僅為來源一致性檢查，不是實機互通驗證）")


if __name__ == "__main__":
    main()
