# Server 開工前稽核結果

此報告是靜態與合成資料基準，不是實機互通認證。

- Python：3.11.2
- Node：v22.22.3
- Python 相關工具語法：通過
- TypeScript／Python codec 逐 byte 對照：通過
- codec_contract_test.ts：OK: 40004 synthetic directional frames; keyRequest is a full frame; repeated peek is non-mutating
- layout_test.ts：ALL OK
- verified_layout_test.ts：OK: 26 synthetic payloads; all truncated prefixes rejected; trailing bytes reported; unknown rename selectors not matched
- 人工修正表來源指紋：一致
- 登入送／收鏈證據：OK: 60 source fingerprints (send/receive/transition), 4 PE vtable slots; 9 direct 1003/1023 sender functions, 1 direct 15001 sender, 1 direct 6099 sender; not wire proof
- 全表 layout 與語意稽核：與已存基準一致（仍含已知警示）
- PROTOCOL.md 重建：逐 byte 一致

## 保留的缺口

- 主表 4295 項；有 layout／語意表 3096 項；欄位 13042 列。
- 未對應讀取事件 392 個；不是零疑慮。
- 完整異常見 `.rev/ref/sem_struct.txt`／`.json`，開工門檻見 `SERVER_HANDOFF.md`。
- 此研究稽核不執行 Server 測試；Bun／TCP 實作驗證見 server/README.md。登入、實機互通與文字編碼仍未驗證。

## 基準檔 SHA-256

- `SERVER_HANDOFF.md`：`02d569785f3582fed8e34ab89060c47414b9c8e631f36ab0b290584f011e1257`
- `PROTOCOL.md`：`b2a7cbc46b3029b284668a2417095101dd49453788aac64c961bd557ee925f67`
- `.rev/c2h_opcodes.json`：`5d9aaa506f78a1b2cc3a1c97a7054fd9e27ee0ff958dd8f221435a8a92dedcc2`
- `.rev/c2h_field_sem.json`：`3b7792c82d9ae7df6da6fa82bbdeeb3d4970418874d3902547005f18f6c94fb4`
- `.rev/verified_layouts.json`：`fae3fa0758478e186b3fbd5c2c7e345a59e29961e03335b3a221f41199a1ef23`
- `.rev/login_send_evidence.json`：`bb72e2ed615daf2c29dbcf0560bcb7ab9a5159a5a6d258c3cc7e263ea6589a63`
- `.rev/ref/codec.ts`：`45ef109ccd33070b8841c1af9e90ef00471c22b9efb466deefd744e0896d3c41`
