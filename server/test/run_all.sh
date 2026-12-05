#!/usr/bin/env bash
# 全套測試。用法：bash server/test/run_all.sh
set -e
cd "$(dirname "$0")/../.."
echo "== 位元層（Unicorn vs Python）"
python3 tools/coder_difftest.py
echo "== 欄位抽取定點核對"
python3 tools/check_fields.py
echo "== 組語交叉驗證（獨立第二來源）"
python3 tools/check_sizes.py
echo "== 三方一致性（Python 抽取 ↔ TS 欄位表 ↔ 組語）"
python3 tools/check_consistency.py
echo "== 對戰動作座標結構（2D pin 驗證）"
python3 tools/check_battle_ops.py
echo "== 迴圈型變長（抽取器最容易誤判成固定長度）"
python3 tools/check_varlen.py
echo "== C2S 覆蓋率（客戶端會送的都要有 handler）"
python3 tools/check_c2s_coverage.py
echo "== S2C 覆蓋率（有讀取端的都要有 schema）"
python3 tools/check_s2c_coverage.py
echo "== 金鑰推導"
node --experimental-strip-types tools/coder_ts_check.ts
for t in half schemas motion rooms varlen battle6707 battle6708 lobby_room login handshake coder_vectors gap_ops e2e_tcp e2e_login e2e_room e2e_lobby; do
  echo "== server/test/$t.ts"
  node --experimental-strip-types "server/test/$t.ts"
done
echo
echo "全部通過。"
