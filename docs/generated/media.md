# 附屬素材與散檔

[格式與限制](../assets.md) · [硬性路徑核對](references.md) · [原包](packs.md)

## 散檔

只掃下列六個目錄的普通檔案。可用 `--export` 產生 `loose.tsv`（路徑、bytes、SHA-256）。
未執行外部程式、腳本或著色器，未將任何連線或帳號設定用於執行。

| 目錄 | 副檔名 | 數量 | bytes |
| --- | --- | --- | --- |
| BroadCast | .txt | 1 | 0 |
| dreamAI | .lub | 32 | 3875030 |
| replay | .txt | 1 | 0 |
| shader | .bmp | 3 | 12072 |
| shader | .db | 1 | 7680 |
| shader | .ps | 1 | 1606 |
| shader | .vs | 39 | 28964 |
| sound | .asi | 2 | 364032 |
| sound | .flt | 1 | 111104 |
| sound | .m3d | 6 | 868864 |
| sound | .mp3 | 623 | 241490880 |
| sound | .wav | 1028 | 121723249 |
| work_dreamAI | .dll | 1 | 135168 |
| work_dreamAI | .exe | 1 | 84480 |
| work_dreamAI | .lua | 71 | 611268 |
| work_dreamAI | .txt | 1 | 323 |
| 合計 |  | 1812 | 369314720 |

### DreamAI

32 份 LUB 的前 12 bytes 符合 `1b4c75615001040404060809`。其中 19 份在 work_dreamAI 以相同相對路徑及 .lua 尾碼可對上。
只比對路徑，非原始碼與位元組碼等價性。C 行只採用字面完整路徑。

| 路徑（小寫） | 同路徑 .lua | C 行 |
| --- | --- | --- |
| dreamai/script/init.lub | ✓ | 749333, 749351, 1145409 |
| dreamai/script/minigame/2pointshoot.lub | – | 762255 |
| dreamai/script/minigame/3pointshoot.lub | – | 762249 |
| dreamai/script/minigame/block.lub | – | 762231 |
| dreamai/script/minigame/boxout.lub | – | 762243 |
| dreamai/script/minigame/divecatch.lub | – | 762251 |
| dreamai/script/minigame/doubleclutch.lub | – | 762245 |
| dreamai/script/minigame/faceup.lub | – | 762235 |
| dreamai/script/minigame/powerdrible.lub | – | 762241 |
| dreamai/script/minigame/rebound.lub | – | 762233 |
| dreamai/script/minigame/screen.lub | – | 762237 |
| dreamai/script/minigame/shootmark.lub | – | 762247 |
| dreamai/script/minigame/steal.lub | – | 762253 |
| dreamai/script/minigame/tipinshoot.lub | – | 762239 |
| dreamai/script/practice/ai_dunk.lub | ✓ | 748237 |
| dreamai/script/practice/ai_jumpshoot.lub | ✓ | 748218 |
| dreamai/script/practice/ai_jumpshoot_for_block.lub | ✓ | 748232 |
| dreamai/script/practice/ai_layup.lub | ✓ | 748228 |
| dreamai/script/practice/ai_pass.lub | ✓ | 748242 |
| dreamai/script/practice/null.lub | ✓ | 748214 |
| dreamai/script/tutorial/block.lub | ✓ | 757930 |
| dreamai/script/tutorial/break.lub | ✓ | 757833 |
| dreamai/script/tutorial/faceup.lub | ✓ | 757967 |
| dreamai/script/tutorial/interrupt.lub | ✓ | 757951 |
| dreamai/script/tutorial/null.lub | ✓ | 749385, 757755, 757970, 757993, 758016, 758023, 758031 |
| dreamai/script/tutorial/pass.lub | ✓ | 757797 |
| dreamai/script/tutorial/rebound.lub | ✓ | 757905 |
| dreamai/script/tutorial/screen.lub | ✓ | 757858 |
| dreamai/script/tutorial/screen_new.lub | ✓ | 758057 |
| dreamai/script/tutorial/shoot.lub | ✓ | 757819 |
| dreamai/script/tutorial/steal.lub | ✓ | 757881 |
| dreamai/script/tutorial/through.lub | ✓ | 756502 |

### Shader

| 路徑（小寫） | C 行 |
| --- | --- |
| shader/cartoonshader_0.vs | 973009 |
| shader/cartoonshader_1.vs | 973011 |
| shader/cartoonshader_2.vs | 973013 |
| shader/cartoonshader_3.vs | 973015 |
| shader/cartoonshader_4.vs | 973017 |
| shader/cartoonshader_5.vs | 973019 |
| shader/cartoonshader_6.vs | 973021 |
| shader/cartoonshader_9.vs | – |
| shader/lightshader_0.vs | 973068 |
| shader/lightshader_1.vs | 973071 |
| shader/lightshader_2.vs | 973074 |
| shader/lightshader_3.vs | 973077 |
| shader/lightshader_4.vs | 973080 |
| shader/lightshader_5.vs | 973083 |
| shader/lightshader_6.vs | 973086 |
| shader/lightshader_9.vs | – |
| shader/motionblur_0.vs | 973098 |
| shader/motionblur_1.vs | 973102 |
| shader/motionblur_2.vs | 973106 |
| shader/motionblur_3.vs | 973110 |
| shader/motionblur_4.vs | 973114 |
| shader/motionblur_5.vs | 973118 |
| shader/motionblur_6.vs | 973122 |
| shader/motionblur_9.vs | – |
| shader/shadowshader_0.vs | 973146 |
| shader/shadowshader_1.vs | 973149 |
| shader/shadowshader_2.vs | 973152 |
| shader/shadowshader_3.vs | 973155 |
| shader/shadowshader_4.vs | 973158 |
| shader/shadowshader_5.vs | 973161 |
| shader/shadowshader_6.vs | 973164 |
| shader/silhouetteshader_0.vs | 973045 |
| shader/silhouetteshader_1.vs | 973047 |
| shader/silhouetteshader_2.vs | 973049 |
| shader/silhouetteshader_3.vs | 973051 |
| shader/silhouetteshader_4.vs | 973053 |
| shader/silhouetteshader_5.vs | 973055 |
| shader/silhouetteshader_6.vs | 973057 |
| shader/silhouetteshader_9.vs | – |
| shader/toon.ps | 973234 |

## 粒子、環境與圖像

### 主線 6086 → 特效資源

GameLogic L826420–826425 的字面鍵 `call_straight_victory` 在 `effect/effectlist.bml` 的 36 個 effect 中恰好出現一次。
對應 `effect/call_straight_victory.xml`，按檔名轉換規則命中 `effect/call_straight_victory.bml`。其 texture 路徑均命中：effect/message.png=2、effect/message2.png=2。
這些是既有參照統計的一部分；未確認實際顯示，也不能反推出訊息長度。見[主線接收例外](receive-gaps.md)。

### 其他格式

- 16 份 PPS 宣告 key_count 均符合 key_info 筆數（finite 126、infinite 2）。每個鍵追加 `.ppi` 查同包。
- 21 份 PPI 均為 ParticleParent 1.2、各一個 dress_image。39 份 EV2 版本 1，採用引號中的檔名候選。
- 18 個包內 BMP 均為 64×1、24 bpp、54-byte 檔頭與資訊區、192-byte 圖像與 2 個 00；不含 shader 目錄的 BMP。

## 相機

518 個檔、523 個 data 區段、33,973 筆 sample。
每段都是 index 0，不能當主鍵。每筆核對 7 個有限數值；不推定座標系或實際選用鏡頭。

| 檔名 | 幀數 | 鏡頭 | sample |
| --- | --- | --- | --- |
| actionslot/10000001 | 126 | 1 | 126 |
| actionslot/10000002 | 126 | 1 | 126 |
| actionslot/10000011 | 106 | 1 | 106 |
| actionslot/10000012 | 106 | 1 | 106 |
| actionslot/10000021 | 61 | 1 | 61 |
| actionslot/10000022 | 61 | 1 | 61 |
| actionslot/10000031 | 61 | 1 | 61 |
| actionslot/10000032 | 61 | 1 | 61 |
| actionslot/10000041 | 61 | 1 | 61 |
| actionslot/10000042 | 61 | 1 | 61 |
| actionslot/10000051 | 136 | 1 | 136 |
| actionslot/10000052 | 73 | 1 | 73 |
| actionslot/10000061 | 456 | 1 | 456 |
| actionslot/10000062 | 456 | 1 | 456 |
| actionslot/10000071 | 121 | 1 | 121 |
| actionslot/10000072 | 121 | 1 | 121 |
| actionslot/10000081 | 159 | 1 | 159 |
| actionslot/10000082 | 159 | 1 | 159 |
| actionslot/10000091 | 88 | 1 | 88 |
| actionslot/10000092 | 88 | 1 | 88 |
| actionslot/10000101 | 273 | 1 | 273 |
| actionslot/10000102 | 273 | 1 | 273 |
| actionslot/10010001 | 106 | 1 | 106 |
| actionslot/10010002 | 161 | 1 | 161 |
| actionslot/10010003 | 116 | 1 | 116 |
| actionslot/10010004 | 143 | 1 | 143 |
| actionslot/10010005 | 106 | 1 | 106 |
| actionslot/10010006 | 85 | 1 | 85 |
| actionslot/10010007 | 80 | 1 | 80 |
| actionslot/10010008 | 161 | 1 | 161 |
| actionslot/10010009 | 133 | 1 | 133 |
| actionslot/10010010 | 125 | 1 | 125 |
| actionslot/10010011 | 131 | 1 | 131 |
| actionslot/10010012 | 104 | 1 | 104 |
| actionslot/10010013 | 123 | 1 | 123 |
| actionslot/10010014 | 141 | 1 | 141 |
| actionslot/10010015 | 61 | 1 | 61 |
| actionslot/10010016 | 82 | 1 | 82 |
| actionslot/10010017 | 101 | 1 | 101 |
| actionslot/10010018 | 57 | 1 | 57 |
| actionslot/10010019 | 106 | 1 | 106 |
| actionslot/10010020 | 96 | 1 | 96 |
| actionslot/10010021 | 181 | 1 | 181 |
| actionslot/10010022 | 230 | 1 | 230 |
| actionslot/10010023 | 291 | 1 | 291 |
| actionslot/10010024 | 94 | 1 | 94 |
| actionslot/10010025 | 76 | 1 | 76 |
| actionslot/10010026 | 101 | 1 | 101 |
| actionslot/10010027 | 106 | 1 | 106 |
| actionslot/10010028 | 126 | 1 | 126 |
| actionslot/10010029 | 171 | 1 | 171 |
| actionslot/20100001 | 61 | 1 | 61 |
| actionslot/20100002 | 61 | 1 | 61 |
| actionslot/20100011 | 61 | 1 | 61 |
| actionslot/20100012 | 61 | 1 | 61 |
| actionslot/20100021 | 61 | 1 | 61 |
| actionslot/20100022 | 61 | 1 | 61 |
| actionslot/20100031 | 61 | 1 | 61 |
| actionslot/20100032 | 61 | 1 | 61 |
| actionslot/20100041 | 61 | 1 | 61 |
| actionslot/20100042 | 61 | 1 | 61 |
| actionslot/20100051 | 61 | 1 | 61 |
| actionslot/20100052 | 61 | 1 | 61 |
| actionslot/20100061 | 61 | 1 | 61 |
| actionslot/20100062 | 61 | 1 | 61 |
| actionslot/20100071 | 61 | 1 | 61 |
| actionslot/20100072 | 61 | 1 | 61 |
| actionslot/20100081 | 61 | 1 | 61 |
| actionslot/20100082 | 61 | 1 | 61 |
| actionslot/20100091 | 61 | 1 | 61 |
| actionslot/20100092 | 61 | 1 | 61 |
| actionslot/20100101 | 61 | 1 | 61 |
| actionslot/20100102 | 61 | 1 | 61 |
| actionslot/20100111 | 71 | 1 | 71 |
| actionslot/20100112 | 71 | 1 | 71 |
| actionslot/20110001 | 61 | 1 | 61 |
| actionslot/20110002 | 61 | 1 | 61 |
| actionslot/20110003 | 61 | 1 | 61 |
| actionslot/20110004 | 61 | 1 | 61 |
| actionslot/20110005 | 61 | 1 | 61 |
| actionslot/20110006 | 61 | 1 | 61 |
| actionslot/20110007 | 61 | 1 | 61 |
| actionslot/20110008 | 61 | 1 | 61 |
| actionslot/20110009 | 61 | 1 | 61 |
| actionslot/20110010 | 61 | 1 | 61 |
| actionslot/20110011 | 61 | 1 | 61 |
| actionslot/20110012 | 61 | 1 | 61 |
| actionslot/20110013 | 61 | 1 | 61 |
| actionslot/20110014 | 61 | 1 | 61 |
| actionslot/20110015 | 61 | 1 | 61 |
| actionslot/20110016 | 61 | 1 | 61 |
| actionslot/20110017 | 61 | 1 | 61 |
| actionslot/20110018 | 61 | 1 | 61 |
| actionslot/20110019 | 61 | 1 | 61 |
| actionslot/20110020 | 61 | 1 | 61 |
| actionslot/20110021 | 61 | 1 | 61 |
| actionslot/20110022 | 61 | 1 | 61 |
| actionslot/20110023 | 61 | 1 | 61 |
| actionslot/20110024 | 61 | 1 | 61 |
| actionslot/20110025 | 61 | 1 | 61 |
| actionslot/20110026 | 61 | 1 | 61 |
| actionslot/20110027 | 61 | 1 | 61 |
| actionslot/20110029 | 61 | 1 | 61 |
| actionslot/20110030 | 61 | 1 | 61 |
| actionslot/20110031 | 61 | 1 | 61 |
| actionslot/20110032 | 61 | 1 | 61 |
| actionslot/20110033 | 61 | 1 | 61 |
| actionslot/20110034 | 61 | 1 | 61 |
| actionslot/20110035 | 61 | 1 | 61 |
| actionslot/20110036 | 61 | 1 | 61 |
| actionslot/20110037 | 61 | 1 | 61 |
| actionslot/20110038 | 61 | 1 | 61 |
| actionslot/20110039 | 61 | 1 | 61 |
| actionslot/20110040 | 61 | 1 | 61 |
| actionslot/20110041 | 61 | 1 | 61 |
| actionslot/20110042 | 61 | 1 | 61 |
| actionslot/20110043 | 61 | 1 | 61 |
| actionslot/20110044 | 61 | 1 | 61 |
| actionslot/20110045 | 61 | 1 | 61 |
| actionslot/20110046 | 61 | 1 | 61 |
| actionslot/20110047 | 61 | 1 | 61 |
| actionslot/20110048 | 61 | 1 | 61 |
| actionslot/20110049 | 61 | 1 | 61 |
| actionslot/20110050 | 61 | 1 | 61 |
| actionslot/20110051 | 61 | 1 | 61 |
| actionslot/20110052 | 61 | 1 | 61 |
| actionslot/20110053 | 61 | 1 | 61 |
| actionslot/20110054 | 61 | 1 | 61 |
| actionslot/20110055 | 61 | 1 | 61 |
| actionslot/20110056 | 61 | 1 | 61 |
| actionslot/20110057 | 61 | 1 | 61 |
| actionslot/20110058 | 61 | 1 | 61 |
| actionslot/20110059 | 61 | 1 | 61 |
| actionslot/20110060 | 61 | 1 | 61 |
| actionslot/20110061 | 61 | 1 | 61 |
| actionslot/20110062 | 61 | 1 | 61 |
| actionslot/20110063 | 61 | 1 | 61 |
| actionslot/20110064 | 61 | 1 | 61 |
| actionslot/20110065 | 61 | 1 | 61 |
| actionslot/20110066 | 61 | 1 | 61 |
| actionslot/20110067 | 61 | 1 | 61 |
| actionslot/20110068 | 61 | 1 | 61 |
| actionslot/20110069 | 61 | 1 | 61 |
| actionslot/20110070 | 61 | 1 | 61 |
| actionslot/20110071 | 61 | 1 | 61 |
| actionslot/20110072 | 61 | 1 | 61 |
| actionslot/20110073 | 61 | 1 | 61 |
| actionslot/20110074 | 61 | 1 | 61 |
| actionslot/20110075 | 61 | 1 | 61 |
| actionslot/20110076 | 61 | 1 | 61 |
| actionslot/20110077 | 61 | 1 | 61 |
| actionslot/20110081 | 61 | 1 | 61 |
| actionslot/20110082 | 61 | 1 | 61 |
| actionslot/20110083 | 61 | 1 | 61 |
| actionslot/20110084 | 61 | 1 | 61 |
| actionslot/20110085 | 61 | 1 | 61 |
| actionslot/20110086 | 61 | 1 | 61 |
| actionslot/20110087 | 61 | 1 | 61 |
| actionslot/20110088 | 61 | 1 | 61 |
| actionslot/20110089 | 61 | 1 | 61 |
| actionslot/20110090 | 61 | 1 | 61 |
| actionslot/20110091 | 61 | 1 | 61 |
| actionslot/20110092 | 61 | 1 | 61 |
| actionslot/20110093 | 61 | 1 | 61 |
| actionslot/20110094 | 61 | 1 | 61 |
| actionslot/20110095 | 62 | 1 | 62 |
| actionslot/20110096 | 61 | 1 | 61 |
| actionslot/20110097 | 61 | 1 | 61 |
| actionslot/20110098 | 61 | 1 | 61 |
| actionslot/20110099 | 61 | 1 | 61 |
| actionslot/20110100 | 61 | 1 | 61 |
| actionslot/20110101 | 61 | 1 | 61 |
| actionslot/20110102 | 61 | 1 | 61 |
| actionslot/20110103 | 61 | 1 | 61 |
| actionslot/20110104 | 61 | 1 | 61 |
| actionslot/20110105 | 61 | 1 | 61 |
| actionslot/20110106 | 61 | 1 | 61 |
| actionslot/20200011 | 61 | 1 | 61 |
| actionslot/20200012 | 61 | 1 | 61 |
| actionslot/20200013 | 61 | 1 | 61 |
| actionslot/20200014 | 61 | 1 | 61 |
| actionslot/20200015 | 61 | 1 | 61 |
| actionslot/20200016 | 61 | 1 | 61 |
| actionslot/20210001 | 61 | 1 | 61 |
| actionslot/20210002 | 61 | 1 | 61 |
| actionslot/20210003 | 61 | 1 | 61 |
| actionslot/20210004 | 61 | 1 | 61 |
| camera/event_camera_01.cam | 61 | 1 | 61 |
| camera/event_camera_02.cam | 61 | 1 | 61 |
| camera/event_camera_03.cam | 61 | 1 | 61 |
| camera/movie_center_blocked_1.cam | 41 | 1 | 41 |
| camera/movie_center_blocked_2.cam | 41 | 1 | 41 |
| camera/movie_center_dunk.cam | 64 | 1 | 64 |
| camera/movie_center_rebound.cam | 33 | 1 | 33 |
| camera/movie_dunk_center_1.cam | 66 | 1 | 66 |
| camera/movie_dunk_pf_1.cam | 46 | 2 | 92 |
| camera/movie_dunk_pf_2.cam | 53 | 1 | 53 |
| camera/movie_dunk_pf_3.cam | 60 | 1 | 60 |
| camera/movie_dunk_pf_4.cam | 41 | 1 | 41 |
| camera/movie_pg_hookup.cam | 131 | 2 | 262 |
| camera/movie_sf_clutch_1.cam | 59 | 2 | 118 |
| camera/movie_sf_clutch_2.cam | 66 | 1 | 66 |
| camera/movie_sf_fadeaway_1.cam | 54 | 2 | 108 |
| camera/scene_ending_lose1.cam | 61 | 1 | 61 |
| camera/scene_ending_lose2.cam | 61 | 1 | 61 |
| camera/scene_ending_lose4.cam | 61 | 1 | 61 |
| camera/scene_ending_lose5.cam | 61 | 1 | 61 |
| camera/scene_ending_lose_1.cam | 61 | 1 | 61 |
| camera/scene_ending_losewin1.cam | 61 | 1 | 61 |
| camera/scene_ending_result1.cam | 391 | 1 | 391 |
| camera/scene_ending_result_1.cam | 391 | 1 | 391 |
| camera/scene_ending_win1.cam | 61 | 1 | 61 |
| camera/scene_ending_win4.cam | 61 | 1 | 61 |
| camera/scene_ending_win_1.cam | 83 | 1 | 83 |
| camera/scene_ending_win_lose.cam | 121 | 1 | 121 |
| camera/scene_ending_winlose1.cam | 121 | 1 | 121 |
| camera/scene_ending_winlose4.cam | 121 | 1 | 121 |
| camera/scene_opening_away1.cam | 61 | 1 | 61 |
| camera/scene_opening_away3.cam | 61 | 1 | 61 |
| camera/scene_opening_away4.cam | 61 | 1 | 61 |
| camera/scene_opening_away_1.cam | 61 | 1 | 61 |
| camera/scene_opening_home1.cam | 61 | 1 | 61 |
| camera/scene_opening_home3.cam | 61 | 1 | 61 |
| camera/scene_opening_home4.cam | 61 | 1 | 61 |
| camera/scene_opening_home_1.cam | 31 | 1 | 31 |
| camera/scene_opening_homeaway1.cam | 121 | 1 | 121 |
| camera/scene_overtime_1.cam | 61 | 1 | 61 |
| camera/st_djburning_cam.cam | 91 | 1 | 91 |
| camera/st_end_all_3.cam | 61 | 1 | 61 |
| camera/st_end_all_3_cam.cam | 61 | 1 | 61 |
| camera/st_end_intro_1_cam.cam | 61 | 1 | 61 |
| camera/st_end_intro_2_cam.cam | 61 | 1 | 61 |
| camera/st_end_lose_1_1.cam | 61 | 1 | 61 |
| camera/st_end_lose_1_cam.cam | 61 | 1 | 61 |
| camera/st_end_lose_2_1.cam | 91 | 1 | 91 |
| camera/st_end_lose_2_cam.cam | 91 | 1 | 91 |
| camera/st_end_lose_3_1.cam | 61 | 1 | 61 |
| camera/st_end_lose_3_cam.cam | 61 | 1 | 61 |
| camera/st_end_win_1_1.cam | 61 | 1 | 61 |
| camera/st_end_win_1_cam.cam | 61 | 1 | 61 |
| camera/st_end_win_2_1.cam | 61 | 1 | 61 |
| camera/st_end_win_2_cam.cam | 61 | 1 | 61 |
| camera/st_end_win_3_1.cam | 121 | 1 | 121 |
| camera/st_end_win_3_cam.cam | 61 | 2 | 122 |
| camera/st_ent_away_1_3_cam.cam | 61 | 1 | 61 |
| camera/st_ent_dj_3_1_cam.cam | 61 | 1 | 61 |
| camera/st_ent_home_1_2_cam.cam | 61 | 1 | 61 |
| camera/st_ent_homeaway_2_1_cam.cam | 181 | 1 | 181 |
| camera/st_ent_homeaway_3_2_cam.cam | 121 | 1 | 121 |
| camera/st_ent_intro_1_1_cam.cam | 91 | 1 | 91 |
| camera/st_scene_ending_result1.cam | 391 | 1 | 391 |
| skill/b_block_1_1_catch | 71 | 1 | 71 |
| skill/b_block_1_1_catch_w | 71 | 1 | 71 |
| skill/b_closeup_shot_3 | 38 | 1 | 38 |
| skill/b_closeup_shot_3_w | 38 | 1 | 38 |
| skill/b_drivein_dribble_back_1 | 74 | 1 | 74 |
| skill/b_drivein_dribble_back_1_w | 74 | 1 | 74 |
| skill/b_drivein_dribble_back_2 | 25 | 1 | 25 |
| skill/b_drivein_dribble_back_2_w | 25 | 1 | 25 |
| skill/b_drivein_dribble_left_2 | 51 | 1 | 51 |
| skill/b_drivein_dribble_left_2_w | 51 | 1 | 51 |
| skill/b_drivein_dribble_left_3 | 77 | 1 | 77 |
| skill/b_drivein_dribble_left_3_w | 77 | 1 | 77 |
| skill/b_drivein_dribble_left_4 | 46 | 1 | 46 |
| skill/b_drivein_dribble_left_4_w | 46 | 1 | 46 |
| skill/b_drivein_dribble_left_5 | 48 | 1 | 48 |
| skill/b_drivein_dribble_left_5_w | 48 | 1 | 48 |
| skill/b_drivein_dribble_left_7 | 43 | 1 | 43 |
| skill/b_drivein_dribble_left_7_w | 43 | 1 | 43 |
| skill/b_drivein_dribble_left_8 | 19 | 1 | 19 |
| skill/b_drivein_dribble_left_8_w | 19 | 1 | 19 |
| skill/b_drivein_dribble_left_9 | 27 | 1 | 27 |
| skill/b_drivein_dribble_left_9_w | 27 | 1 | 27 |
| skill/b_drivein_dribble_o_crossover_right_2 | 37 | 1 | 37 |
| skill/b_drivein_dribble_o_crossover_right_2_w | 37 | 1 | 37 |
| skill/b_drivein_dribble_right_6 | 48 | 1 | 48 |
| skill/b_drivein_dribble_right_6_w | 48 | 1 | 48 |
| skill/b_drivein_fake_right_1 | 63 | 1 | 63 |
| skill/b_drivein_fake_right_1_w | 63 | 1 | 63 |
| skill/b_ds_left_p_shoot_1 | 70 | 1 | 70 |
| skill/b_ds_left_p_shoot_1_w | 70 | 1 | 70 |
| skill/b_post_drivein_dribble_right_2 | 34 | 1 | 34 |
| skill/b_post_drivein_dribble_right_2_w | 34 | 1 | 34 |
| skill/b_powerdribble_fake_left_right_1 | 44 | 1 | 44 |
| skill/b_powerdribble_fake_left_right_1_w | 44 | 1 | 44 |
| skill/b_powerdribble_hold_right_left_1 | 31 | 1 | 31 |
| skill/b_powerdribble_hold_right_left_1_w | 31 | 1 | 31 |
| skill/b_right_2step_drivein_1 | 23 | 1 | 23 |
| skill/b_right_2step_drivein_1_w | 23 | 1 | 23 |
| skill/b_right_drivein_shot_1 | 53 | 1 | 53 |
| skill/b_right_drivein_shot_1_ | 55 | 1 | 55 |
| skill/b_right_drivein_shot_1_w | 53 | 1 | 53 |
| skill/b_right_spinmove_shot_1 | 77 | 1 | 77 |
| skill/b_right_spinmove_shot_1_w | 77 | 1 | 77 |
| skill/b_run_alleyoop_dunk_long_2 | 59 | 1 | 59 |
| skill/b_run_alleyoop_dunk_long_2_w | 59 | 1 | 59 |
| skill/b_run_alleyoop_pass_1 | 36 | 1 | 36 |
| skill/b_run_alleyoop_pass_1_w | 36 | 1 | 36 |
| skill/b_run_dribble_pass_back_1 | 64 | 1 | 64 |
| skill/b_run_dribble_pass_back_1_w | 64 | 1 | 64 |
| skill/b_run_drivein_dunk_right_12 | 71 | 1 | 71 |
| skill/b_run_drivein_dunk_right_12_w | 71 | 1 | 71 |
| skill/b_run_drivein_dunk_right_13 | 71 | 1 | 71 |
| skill/b_run_drivein_dunk_right_13_w | 71 | 1 | 71 |
| skill/b_run_drivein_dunk_right_17 | 46 | 1 | 46 |
| skill/b_run_drivein_dunk_right_17_w | 46 | 1 | 46 |
| skill/b_run_drivein_dunk_right_18 | 44 | 1 | 44 |
| skill/b_run_drivein_dunk_right_18_w | 44 | 1 | 44 |
| skill/b_run_drivein_dunk_right_19 | 60 | 1 | 60 |
| skill/b_run_drivein_dunk_right_19_w | 60 | 1 | 60 |
| skill/b_run_drivein_dunk_right_20 | 65 | 1 | 65 |
| skill/b_run_drivein_dunk_right_20_w | 65 | 1 | 65 |
| skill/b_run_drivein_dunk_right_21 | 61 | 1 | 61 |
| skill/b_run_drivein_dunk_right_21_w | 61 | 1 | 61 |
| skill/b_run_drivein_dunk_right_22 | 71 | 1 | 71 |
| skill/b_run_drivein_dunk_right_22_w | 71 | 1 | 71 |
| skill/b_run_drivein_dunk_right_3 | 61 | 1 | 61 |
| skill/b_run_drivein_dunk_right_3_clutch_2 | 71 | 1 | 71 |
| skill/b_run_drivein_dunk_right_3_clutch_2_w | 71 | 1 | 71 |
| skill/b_run_drivein_dunk_right_3_w | 61 | 1 | 61 |
| skill/b_run_drivein_dunk_right_9 | 56 | 1 | 56 |
| skill/b_run_drivein_dunk_right_9_w | 56 | 1 | 56 |
| skill/b_run_drivein_hookup_right_1 | 43 | 1 | 43 |
| skill/b_run_drivein_hookup_right_1_w | 43 | 1 | 43 |
| skill/b_run_drivein_layup_right_3 | 53 | 1 | 53 |
| skill/b_run_drivein_layup_right_3_w | 53 | 1 | 53 |
| skill/b_run_drivein_layup_right_4 | 44 | 1 | 44 |
| skill/b_run_drivein_layup_right_4_w | 44 | 1 | 44 |
| skill/b_run_drivein_pass_right_1 | 66 | 1 | 66 |
| skill/b_run_drivein_pass_right_1_w | 66 | 1 | 66 |
| skill/b_stand_dunk_two_10 | 53 | 1 | 53 |
| skill/b_stand_dunk_two_10_w | 53 | 1 | 53 |
| skill/b_stand_dunk_two_11 | 52 | 1 | 52 |
| skill/b_stand_dunk_two_11_w | 52 | 1 | 52 |
| skill/b_stand_dunk_two_12 | 53 | 1 | 53 |
| skill/b_stand_dunk_two_12_w | 53 | 1 | 53 |
| skill/b_stand_dunk_two_13 | 53 | 1 | 53 |
| skill/b_stand_dunk_two_13_w | 53 | 1 | 53 |
| skill/b_stand_dunk_two_16 | 68 | 1 | 68 |
| skill/b_stand_dunk_two_16_w | 68 | 1 | 68 |
| skill/b_stand_dunk_two_17 | 57 | 1 | 57 |
| skill/b_stand_dunk_two_17_w | 57 | 1 | 57 |
| skill/b_stand_dunk_two_2 | 57 | 1 | 57 |
| skill/b_stand_dunk_two_2_w | 57 | 1 | 57 |
| skill/b_stand_dunk_two_4 | 56 | 1 | 56 |
| skill/b_stand_dunk_two_4_w | 56 | 1 | 56 |
| skill/b_stand_dunk_two_5 | 51 | 1 | 51 |
| skill/b_stand_dunk_two_5_w | 51 | 1 | 51 |
| skill/b_stand_dunk_two_6 | 61 | 1 | 61 |
| skill/b_stand_dunk_two_6_w | 61 | 1 | 61 |
| skill/b_stand_dunk_two_7 | 57 | 1 | 57 |
| skill/b_stand_dunk_two_7_w | 57 | 1 | 57 |
| skill/b_stand_dunk_two_8 | 51 | 1 | 51 |
| skill/b_stand_dunk_two_8_w | 51 | 1 | 51 |
| skill/b_stand_fadeaway_left_1 | 96 | 1 | 96 |
| skill/b_stand_fadeaway_left_1_w | 96 | 1 | 96 |
| skill/b_stand_fadeaway_left_2 | 80 | 1 | 80 |
| skill/b_stand_fadeaway_left_2_w | 80 | 1 | 80 |
| skill/b_stand_hookshot_1 | 71 | 1 | 71 |
| skill/b_stand_hookshot_1_w | 71 | 1 | 71 |
| skill/b_stand_jumpshot_short_10 | 41 | 1 | 41 |
| skill/b_stand_jumpshot_short_10_w | 41 | 1 | 41 |
| skill/b_stand_jumpshot_short_11 | 34 | 1 | 34 |
| skill/b_stand_jumpshot_short_11_w | 34 | 1 | 34 |
| skill/b_stand_jumpshot_short_12 | 31 | 1 | 31 |
| skill/b_stand_jumpshot_short_12_w | 31 | 1 | 31 |
| skill/b_stand_jumpshot_short_13 | 39 | 1 | 39 |
| skill/b_stand_jumpshot_short_13_w | 39 | 1 | 39 |
| skill/b_stand_jumpshot_short_14 | 61 | 1 | 61 |
| skill/b_stand_jumpshot_short_14_w | 61 | 1 | 61 |
| skill/b_stand_jumpshot_short_2 | 46 | 1 | 46 |
| skill/b_stand_jumpshot_short_2_w | 46 | 1 | 46 |
| skill/b_stand_jumpshot_short_3 | 33 | 1 | 33 |
| skill/b_stand_jumpshot_short_3_w | 33 | 1 | 33 |
| skill/b_stand_jumpshot_short_4 | 41 | 1 | 41 |
| skill/b_stand_jumpshot_short_4_w | 41 | 1 | 41 |
| skill/b_stand_jumpshot_short_5 | 41 | 1 | 41 |
| skill/b_stand_jumpshot_short_5_w | 41 | 1 | 41 |
| skill/b_stand_jumpshot_short_6 | 41 | 1 | 41 |
| skill/b_stand_jumpshot_short_6_w | 41 | 1 | 41 |
| skill/b_stand_jumpshot_short_7 | 35 | 1 | 35 |
| skill/b_stand_jumpshot_short_7_w | 35 | 1 | 35 |
| skill/b_stand_jumpshot_short_8 | 35 | 1 | 35 |
| skill/b_stand_jumpshot_short_8_w | 35 | 1 | 35 |
| skill/b_stand_layup_3 | 43 | 1 | 43 |
| skill/b_stand_layup_3_w | 43 | 1 | 43 |
| skill/b_stand_layup_4 | 43 | 1 | 43 |
| skill/b_stand_layup_4_w | 43 | 1 | 43 |
| skill/b_stand_layup_6 | 43 | 1 | 43 |
| skill/b_stand_layup_6_w | 43 | 1 | 43 |
| skill/b_stand_layup_7 | 46 | 1 | 46 |
| skill/b_stand_layup_7_w | 46 | 1 | 46 |
| skill/b_stand_pass_overhead_right_2 | 61 | 1 | 61 |
| skill/b_stand_pass_overhead_right_2_w | 61 | 1 | 61 |
| skill/b_stand_right_hookshot_1 | 59 | 1 | 59 |
| skill/b_stand_right_hookshot_1_w | 60 | 1 | 60 |
| skill/b_stand_setshoot_2 | 46 | 1 | 46 |
| skill/b_stand_setshoot_2_w | 46 | 1 | 46 |
| skill/b_stand_setshoot_3 | 28 | 1 | 28 |
| skill/b_stand_setshoot_3_w | 28 | 1 | 28 |
| skill/b_tipin_front_1 | 33 | 1 | 33 |
| skill/b_tipin_front_1_w | 33 | 1 | 33 |
| skill/n_block_2_j | 33 | 1 | 33 |
| skill/n_block_2_j_w | 33 | 1 | 33 |
| skill/n_boxout_1 | 48 | 1 | 48 |
| skill/n_boxout_1_w | 48 | 1 | 48 |
| skill/n_collision_d_slip_2 | 57 | 1 | 57 |
| skill/n_collision_d_slip_2_w | 57 | 1 | 57 |
| skill/n_collision_d_slip_3 | 61 | 1 | 61 |
| skill/n_collision_d_slip_3_w | 61 | 1 | 61 |
| skill/n_divecatch_dive_2 | 40 | 1 | 40 |
| skill/n_divecatch_dive_2_w | 40 | 1 | 40 |
| skill/n_divecatch_dive_3 | 43 | 1 | 43 |
| skill/n_divecatch_dive_3_w | 43 | 1 | 43 |
| skill/n_divecatch_standup_1 | 46 | 1 | 46 |
| skill/n_divecatch_standup_1_w | 46 | 1 | 46 |
| skill/n_rebound_left_high_2 | 30 | 1 | 30 |
| skill/n_rebound_left_high_2_w | 30 | 1 | 30 |
| skill/n_run_loseball_3 | 66 | 1 | 66 |
| skill/n_run_loseball_3_w | 66 | 1 | 66 |
| skill/n_run_pass_left_high_1 | 31 | 1 | 31 |
| skill/n_run_pass_left_high_1_w | 31 | 1 | 31 |
| skill/n_stand_check_1 | 29 | 1 | 29 |
| skill/n_stand_check_1_w | 29 | 1 | 29 |
| skill/n_stand_de_3 | 57 | 1 | 57 |
| skill/n_stand_de_3_w | 57 | 1 | 57 |
| skill/n_stand_de_6 | 29 | 1 | 29 |
| skill/n_stand_de_6_w | 29 | 1 | 29 |
| skill/n_stand_faceup_stand_1 | 48 | 1 | 48 |
| skill/n_stand_faceup_stand_1_w | 48 | 1 | 48 |
| skill/n_stand_screen_1 | 21 | 1 | 21 |
| skill/n_stand_screen_1_w | 21 | 1 | 21 |
| skill/n_stand_tapdunk_1 | 81 | 1 | 81 |
| skill/n_stand_tapdunk_1_w | 81 | 1 | 81 |
| skill/n_stand_tapdunk_2 | 63 | 1 | 63 |
| skill/n_stand_tapdunk_2_w | 65 | 1 | 65 |
| skill/n_stand_tipout_front_1 | 61 | 1 | 61 |
| skill/n_stand_tipout_front_1_w | 61 | 1 | 61 |
| skill/n_steal_left_1 | 14 | 1 | 14 |
| skill/n_steal_left_1_w | 14 | 1 | 14 |
| skill/stop | 116 | 1 | 116 |
| skill/stop_w | 116 | 1 | 116 |
| skill2/b_backdown_pass_front_1 | 41 | 1 | 41 |
| skill2/b_backdown_pass_front_1_w | 41 | 1 | 41 |
| skill2/b_blocked_jumpshot_short_1 | 31 | 1 | 31 |
| skill2/b_blocked_jumpshot_short_1_w | 31 | 1 | 31 |
| skill2/b_drivein_dribble_back_3 | 28 | 1 | 28 |
| skill2/b_drivein_dribble_back_3_w | 28 | 1 | 28 |
| skill2/b_drivein_slip_stop_right_1 | 27 | 1 | 27 |
| skill2/b_drivein_slip_stop_right_1_w | 27 | 1 | 27 |
| skill2/b_ds_left_p_clutch_1 | 57 | 1 | 57 |
| skill2/b_ds_left_p_clutch_1_w | 57 | 1 | 57 |
| skill2/b_powerdribble_shoot_right_1 | 69 | 1 | 69 |
| skill2/b_powerdribble_shoot_right_1_w | 69 | 1 | 69 |
| skill2/b_run_behinddunk_right_1 | 51 | 1 | 51 |
| skill2/b_run_behinddunk_right_1_w | 51 | 1 | 51 |
| skill2/b_run_dribble_pass_left_2 | 25 | 1 | 25 |
| skill2/b_run_dribble_pass_left_2_w | 25 | 1 | 25 |
| skill2/b_run_drivein_dunk_right_23 | 53 | 1 | 53 |
| skill2/b_run_drivein_dunk_right_23_w | 53 | 1 | 53 |
| skill2/b_run_drivein_dunk_right_24 | 61 | 1 | 61 |
| skill2/b_run_drivein_dunk_right_24_w | 61 | 1 | 61 |
| skill2/b_run_drivein_dunk_right_25 | 51 | 1 | 51 |
| skill2/b_run_drivein_dunk_right_25_w | 51 | 1 | 51 |
| skill2/b_run_drivein_dunk_right_2_tripleclutch_1 | 60 | 1 | 60 |
| skill2/b_run_drivein_dunk_right_2_tripleclutch_1_w | 60 | 1 | 60 |
| skill2/b_run_drivein_layup_right_5 | 58 | 1 | 58 |
| skill2/b_run_drivein_layup_right_5_w | 58 | 1 | 58 |
| skill2/b_run_drivein_layup_right_6 | 56 | 1 | 56 |
| skill2/b_run_drivein_layup_right_6_w | 56 | 1 | 56 |
| skill2/b_stand_3palleyoop_pass_1 | 13 | 1 | 13 |
| skill2/b_stand_3palleyoop_pass_1_w | 13 | 1 | 13 |
| skill2/b_stand_dunk_right_3_clutch_1 | 51 | 1 | 51 |
| skill2/b_stand_dunk_right_3_clutch_1_w | 51 | 1 | 51 |
| skill2/b_stand_jumppass_left_1 | 31 | 1 | 31 |
| skill2/b_stand_jumppass_left_1_w | 31 | 1 | 31 |
| skill2/b_stand_jumpshot_pass_left | 36 | 1 | 36 |
| skill2/b_stand_jumpshot_pass_left_w | 36 | 1 | 36 |
| skill2/b_stand_pass_chest_3 | 31 | 1 | 31 |
| skill2/b_stand_pass_chest_3_w | 31 | 1 | 31 |
| skill2/b_stand_pivotpass_right_1 | 30 | 1 | 30 |
| skill2/b_stand_pivotpass_right_1_w | 30 | 1 | 30 |
| skill2/n_backdown_steal_left_2 | 21 | 1 | 21 |
| skill2/n_backdown_steal_left_2_w | 21 | 1 | 21 |
| skill2/n_block_4 | 25 | 1 | 25 |
| skill2/n_block_4_w | 25 | 1 | 25 |
| skill2/n_run_faceup_left_2 | 17 | 1 | 17 |
| skill2/n_run_faceup_left_2_w | 17 | 1 | 17 |
| skill3/b_block_1_1_catch_2 | 33 | 1 | 33 |
| skill3/b_block_1_1_catch_2_w | 33 | 1 | 33 |
| skill3/b_drivein_dribble_left_11 | 37 | 1 | 37 |
| skill3/b_drivein_dribble_left_11_w | 37 | 1 | 37 |
| skill3/b_ds_left_p_clutch_1 | 57 | 1 | 57 |
| skill3/b_ds_left_p_clutch_1_w | 57 | 1 | 57 |
| skill3/b_run_drivein_dunk_right_16_ | 49 | 1 | 49 |
| skill3/b_run_drivein_dunk_right_16__w | 49 | 1 | 49 |
| skill3/b_run_drivein_dunk_right_27 | 58 | 1 | 58 |
| skill3/b_run_drivein_dunk_right_27_w | 58 | 1 | 58 |
| skill3/b_run_drivein_dunk_right_2_clutch_4 | 60 | 1 | 60 |
| skill3/b_run_drivein_dunk_right_2_clutch_4_w | 60 | 1 | 60 |
| skill3/b_stand_jumpshot_pass_left | 36 | 1 | 36 |
| skill3/b_stand_jumpshot_pass_left_w | 36 | 1 | 36 |
| skill3/b_stand_jumpshot_short_15 | 33 | 1 | 33 |
| skill3/b_stand_jumpshot_short_15_w | 33 | 1 | 33 |
| skill3/b_stand_tshot_short_4 | 81 | 1 | 81 |
| skill3/b_stand_tshot_short_4_w | 81 | 1 | 81 |
| skill3/b_stand_tshot_short_right_2 | 71 | 1 | 71 |
| skill3/b_stand_tshot_short_right_2_w | 71 | 1 | 71 |
| skill3/n_block_7 | 41 | 1 | 41 |
| skill3/n_block_7_w | 41 | 1 | 41 |
| skill3/n_blocked_3_d | 66 | 1 | 66 |
| skill3/n_blocked_3_d_w | 66 | 1 | 66 |
| skill3/n_divecatch_dive_pass_front_2 | 56 | 1 | 56 |
| skill3/n_divecatch_dive_pass_front_2_w | 56 | 1 | 56 |
| skill3/n_pullingchair_d_left_1 | 36 | 1 | 36 |
| skill3/n_pullingchair_d_left_1_w | 36 | 1 | 36 |
| skill3/n_run_fake_1 | 38 | 1 | 38 |
| skill3/n_run_fake_1_w | 38 | 1 | 38 |
