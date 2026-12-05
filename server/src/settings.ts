/**
 * 伺服器端的全域設定（原版 `dword_11B6A68` / `dword_11B696C`）。
 *
 * 原版這兩個全域沒有找到賦值點（推測由 `Option.ini` 之類的設定載入），
 * 但實測與座標有效範圍都顯示：**客戶端與伺服器必須一致**，否則 half-float
 * 與 f32 會互換而整包錯位。因此這裡獨立成一個模組，讓 handlers / rooms
 * 都能讀到同一份值，也方便測試時覆寫。
 */
export const settings = {
  /** 對戰模式的座標壓縮（原版 `dword_11B6A68`） */
  compressBattle: false,
  /** 練習模式的座標壓縮（原版 `dword_11B696C`） */
  compressPractice: false,
};
