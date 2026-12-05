# FreeStyleU 台灣版逆向與 Server 重寫準備

此 repository 包含 2013-04-16 版客戶端資產、反編譯來源與協定研究工具。
**目前已有 Bun 1.4.5 + SQLite 的 TCP／session MVP 與獨立帳號驗證 backend**，尚未啟用網路登入與遊戲功能。
執行方式、TypeScript 7.1 工具鏈阻擋與測試範圍見 **[server/README.md](server/README.md)**；
模組邊界與維護規則見 [Server 架構](server/docs/architecture.md)。

## 從哪裡開始

1. **[Server 開工交接](SERVER_HANDOFF.md)**：已核對範圍、已知疑慮、下一輪工作順序與驗收門檻。
2. **[協定索引](PROTOCOL.md)**：幀／交握／codec、客戶端路由、layout 與欄位語意。
3. **[最近一次交接稽核](.rev/ref/handoff_audit.md)**：測試結果、未解缺口與基準指紋。

## 驗證研究基準

使用 Python 3 與 Node 22：

```sh
python3 .rev/audit_handoff.py --report .rev/ref/handoff_audit.md
```

測試通過代表目前基準可重現，**不代表協定完整、正式服務可上線或已與原版客戶端互通**。
Bun 1.4.5 已實測；TypeScript 7.1.x 尚無可安裝版本，正式型別驗收仍未完成。

## 維護文件

- `PROTOCOL.md` 由 `.rev/make_doc.py` 產生，請修改產生器或其輸入來源後重建。
- §12.8 的人工核對說明來自 `.rev/verified_layout_notes.md`。
- `SERVER_HANDOFF.md` 是手動維護的開發清單，應隨 Server 里程碑更新。
- `.rev/verified_layouts.json` 是獨立人工修正參考，沒有自動覆寫原始提取表。
- 不要將執行期 DB、封包擷取、敏感資料或大型產物加入版控。
