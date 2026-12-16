# 聲音：路徑、播放鍵、曲目順序與實體格式

[載入證據與限制](../asset-loading.md) · [原參照](references.md) · [散檔](media.md) · [場景](stage-models.md)

## 檔案對照

原標記 2,935 次；另找 C 完整字面路徑 61 次、57 種，**不合併**進原統計。命中按斜線、小寫及去頭尾空白；異尾碼與未見都不是命中。
sound 目錄的 1,651 份 WAV/MP3 中，77 份不在這兩組路徑；不能據此認定沒有其他使用者。

| 來源 | 次數 | 命中 | 僅異尾碼 | 其他未見 | 原值有頭尾空白 |
| --- | --- | --- | --- | --- | --- |
| AIL_quick_load | 53 | 48 | 0 | 5 | – |
| C 字串 | 8 | 8 | 0 | 0 | – |
| config.bml | 8 | 8 | 0 | 0 | 7 |
| config.xml | 3 | 3 | 0 | 0 | 0 |
| env.bml | 25 | 25 | 0 | 0 | 24 |
| env.xml | 18 | 18 | 0 | 0 | 14 |
| sound/bgm.bml | 222 | 152 | 0 | 70 | – |
| sound/sound.bml | 2659 | 1697 | 22 | 940 | – |

### 內容結構，不以副檔名選解碼器

PCM=855、MPEG-1 III=795、MS ADPCM=1。RIFF 的 size + 8 有 124 份比實長多 8，其餘等於實長；每個子 chunk 仍逐一核對到 EOF。
MPEG 有 629 份同時含 ID3v2.3 頭和 ID3v1 尾。略過可辨的 ID3 標籤後按每幀位元率、取樣率與 padding 走到結尾，共 365,789 幀。只查結構，沒有解碼聲音或驗證播放。

| 尾碼 | 內容 | Hz | 聲道 | WAVE bits | 檔數 |
| --- | --- | --- | --- | --- | --- |
| .mp3 | MPEG-1 III | 44100 | 1 | – | 513 |
| .mp3 | MPEG-1 III | 44100 | 2 | – | 72 |
| .mp3 | MPEG-1 III | 48000 | 1 | – | 36 |
| .mp3 | MPEG-1 III | 48000 | 2 | – | 2 |
| .wav | MPEG-1 III | 44100 | 1 | – | 74 |
| .wav | MPEG-1 III | 44100 | 2 | – | 46 |
| .wav | MPEG-1 III | 48000 | 1 | – | 52 |
| .wav | MS ADPCM | 44100 | 1 | 4 | 1 |
| .wav | PCM | 22050 | 1 | 16 | 1 |
| .wav | PCM | 44100 | 1 | 8 | 22 |
| .wav | PCM | 44100 | 1 | 16 | 768 |
| .wav | PCM | 44100 | 2 | 16 | 37 |
| .wav | PCM | 48000 | 1 | 16 | 27 |

### 僅換尾碼能找到檔案的標記引用

候選的容器按檔內資料判定；不假設客戶端會代換。

| album | 節點 | 指定路徑 | 另有 | 候選內容 |
| --- | --- | --- | --- | --- |
| `usb_backcourt` | 604 | sound/usb_backcourt_01.mp3 | sound/usb_backcourt_01.wav | PCM |
| `usb_boxout` | 605 | sound/usb_boxout_01.mp3 | sound/usb_boxout_01.wav | PCM |
| `usb_goodjob` | 606 | sound/usb_goodjob_01.mp3 | sound/usb_goodjob_01.wav | PCM |
| `usb_groaning` | 607 | sound/usb_groaning_01.mp3 | sound/usb_groaning_01.wav | PCM |
| `usb_niceassist` | 608 | sound/usb_niceassist_01.mp3 | sound/usb_niceassist_01.wav | PCM |
| `usb_passme` | 609 | sound/usb_passme_01.mp3 | sound/usb_passme_01.wav | PCM |
| `usb_sorry` | 610 | sound/usb_sorry_01.mp3 | sound/usb_sorry_01.wav | PCM |
| `usb_yell` | 611 | sound/usb_yell_01.mp3 | sound/usb_yell_01.wav | PCM |
| `usb_screen` | 612 | sound/usb_screen_01.mp3 | sound/usb_screen_01.wav | PCM |
| `relax_time` | 613 | sound/time_02.mp3 | sound/time_02.wav | PCM |
| `minigame_ox_start` | 614 | sound/minigame_ox_start.mp3 | sound/minigame_ox_start.wav | MPEG-1 III |
| `minigame_ox_go` | 615 | sound/minigame_ox_go.mp3 | sound/minigame_ox_go.wav | MPEG-1 III |
| `minigame_ox_count_normal` | 616 | sound/minigame_ox_count_normal.mp3 | sound/minigame_ox_count_normal.wav | MPEG-1 III |
| `minigame_ox_count_ex` | 617 | sound/minigame_ox_count_ex.mp3 | sound/minigame_ox_count_ex.wav | MPEG-1 III |
| `minigame_ox_answer_wait` | 618 | sound/minigame_ox_answer_wait.mp3 | sound/minigame_ox_answer_wait.wav | MPEG-1 III |
| `minigame_ox_correct` | 619 | sound/minigame_ox_correct.mp3 | sound/minigame_ox_correct.wav | MPEG-1 III |
| `minigame_ox_wrong` | 620 | sound/minigame_ox_wrong.mp3 | sound/minigame_ox_wrong.wav | MPEG-1 III |
| `minigame_ox_winner` | 621 | sound/minigame_ox_winner.mp3 | sound/minigame_ox_winner.wav | MPEG-1 III |
| `minigame_runaway_touch_succeed` | 622 | sound/minigame_runaway_touch_succeed.mp3 | sound/minigame_runaway_touch_succeed.wav | PCM |
| `minigame_runaway_touch_fail` | 623 | sound/minigame_runaway_touch_fail.mp3 | sound/minigame_runaway_touch_fail.wav | MPEG-1 III |
| `TournamentWin` | 625 | sound/cheer_02.mp3 | sound/cheer_02.wav | PCM |
| `TournamentLose` | 626 | sound/sigh_01.mp3 | sound/sigh_01.wav | PCM |

### C 完整路徑未命中

| C 行 | 位置 | 路徑 |
| --- | --- | --- |
| 261824 | AIL_quick_load | sound/specialshop_progress.mp3 |
| 261827 | AIL_quick_load | sound/kuruponopen_1.mp3 |
| 261830 | AIL_quick_load | sound/kuruponbounce_1.mp3 |
| 261833 | AIL_quick_load | sound/kuruponselection.mp3 |
| 261836 | AIL_quick_load | sound/kuruponmachine_1.mp3 |

## sound.bml：以節點和以鍵計數是兩件事

932 個 sound 節點、903 個逐字 album 鍵，channel：無屬性=856、1=76。含前置空白的鍵保留原樣：` qri_backcourt`、` soyeon_backcourt`、` boram_backcourt`。
以每節點的 file 順序對照，101 組 track 屬性不是 1 到 n，含 92 組屬性值重複。節點與檔案序號由 0 起。

全中／部分／全缺指該清單中指定檔名存在的情形。兩種重鍵選法只是對照，後者較符合 561930；兩者都不刪原列。

| 口徑 | 清單 | 全中 | 部分 | 全缺 | 檔名次數 | 命中次數 |
| --- | --- | --- | --- | --- | --- | --- |
| 全部 | 932 | 604 | 3 | 325 | 2659 | 1697 |
| 首筆 | 903 | 595 | 3 | 305 | 2603 | 1661 |
| 末筆 | 903 | 575 | 3 | 325 | 2603 | 1641 |

### 部分命中

| 節點 | album | 檔名次數 | 未命中的檔案序號及路徑 |
| --- | --- | --- | --- |
| 1 | sigh | 2 | 1: sound/sigh_02.wav |
| 27 | cv_alleyoop | 5 | 0: sound/cv_goodpoint_07.wav |
| 840 | st_cv_alleyoop | 7 | 4: sound/st_cv_goodpoint_7.mp3, 5: sound/st_cv_goodpoint_10.mp3 |

### 29 個重鍵

「欄位相同」比較 channel、依序的 track 與檔名。C 行為下方模式找到的播放呼叫。

| album | 前節點 | 後節點 | 前檔數 | 後檔數 | 對照 | C 行 |
| --- | --- | --- | --- | --- | --- | --- |
| `usb_backcourt` | 285 | 604 | 1 | 1 | 全中 → 全缺 | 415685, 717342 |
| `usb_boxout` | 286 | 605 | 1 | 1 | 全中 → 全缺 | 415492, 717093 |
| `usb_goodjob` | 287 | 606 | 1 | 1 | 全中 → 全缺 | 414678, 716007 |
| `usb_groaning` | 288 | 607 | 1 | 1 | 全中 → 全缺 | 700244 |
| `usb_niceassist` | 289 | 608 | 1 | 1 | 全中 → 全缺 | 414892, 716301 |
| `usb_passme` | 290 | 609 | 1 | 1 | 全中 → 全缺 | 415878, 717591, 718111 |
| `usb_sorry` | 291 | 610 | 1 | 1 | 全中 → 全缺 | 415106, 716595 |
| `usb_yell` | 292 | 611 | 1 | 1 | 全中 → 全缺 | 699793 |
| `usb_screen` | 293 | 612 | 1 | 1 | 全中 → 全缺 | 415299, 716844 |
| `relax_time` | 294 | 613 | 1 | 1 | 全中 → 全缺 | 334031 |
| `minigame_ox_start` | 376 | 614 | 1 | 1 | 全中 → 全缺 | 913311 |
| `minigame_ox_go` | 377 | 615 | 1 | 1 | 全中 → 全缺 | 913322 |
| `minigame_ox_count_normal` | 378 | 616 | 1 | 1 | 全中 → 全缺 | 913410 |
| `minigame_ox_count_ex` | 379 | 617 | 1 | 1 | 全中 → 全缺 | 913399 |
| `minigame_ox_answer_wait` | 380 | 618 | 1 | 1 | 全中 → 全缺 | 913333 |
| `minigame_ox_correct` | 381 | 619 | 1 | 1 | 全中 → 全缺 | 913355 |
| `minigame_ox_wrong` | 382 | 620 | 1 | 1 | 全中 → 全缺 | 913366 |
| `minigame_ox_winner` | 383 | 621 | 1 | 1 | 全中 → 全缺 | 913388 |
| `minigame_runaway_touch_succeed` | 384 | 622 | 1 | 1 | 全中 → 全缺 | 851090 |
| `minigame_runaway_touch_fail` | 385 | 623 | 1 | 1 | 全中 → 全缺 | 851101 |
| `bigslam_backcourt` | 869 | 878 | 4 | 4 | 欄位相同 | – |
| `bigslam_boxout` | 870 | 879 | 4 | 4 | 欄位相同 | – |
| `bigslam_goodjob` | 871 | 880 | 4 | 4 | 欄位相同 | – |
| `bigslam_groaning` | 872 | 881 | 4 | 4 | 欄位相同 | – |
| `bigslam_niceassist` | 873 | 882 | 4 | 4 | 欄位相同 | – |
| `bigslam_passme` | 874 | 883 | 4 | 4 | 欄位相同 | – |
| `bigslam_sorry` | 875 | 884 | 4 | 4 | 欄位相同 | – |
| `bigslam_yell` | 876 | 885 | 4 | 4 | 欄位相同 | – |
| `bigslam_screen` | 877 | 886 | 4 | 4 | 欄位相同 | – |

### C → 560270 → album

310 個呼叫中，269 處能在前 6 行以同變數配到 42FF80 的直接字串。共 173 種，末筆口徑：全中=95、無同鍵=41、全缺=35、部分=2。只作局部關聯，不追動態拼名。
下表只列沒有同鍵、全缺或部分命中的鍵。大小寫及空白只作提示，不改查找結果。

| C 字串 | C 呼叫行 | 末筆 | 僅調整大小寫或空白可見 |
| --- | --- | --- | --- |
| `NIN_gv1_Backcourt` | 415565, 717206 | 無同鍵 | – |
| `NIN_gv1_Boxout` | 415372, 716957 | 無同鍵 | – |
| `NIN_gv1_Groaning` | 700290, 700343 | 無同鍵 | – |
| `NIN_gv1_Niceassist` | 414772, 716165 | 無同鍵 | – |
| `NIN_gv1_Passme` | 415758, 717455 | 無同鍵 | – |
| `NIN_gv1_Screen` | 415179, 716708 | 無同鍵 | – |
| `NIN_gv1_Sorry` | 414986, 716459 | 無同鍵 | – |
| `NIN_gv1_goodjob` | 414558, 715871 | 無同鍵 | – |
| `NIN_gv1_yell` | 699837, 699890 | 無同鍵 | – |
| `NIN_mv1_Backcourt` | 415696, 717363 | 無同鍵 | – |
| `NIN_mv1_Boxout` | 415503, 717114 | 無同鍵 | – |
| `NIN_mv1_Groaning` | 700267, 700317 | 無同鍵 | – |
| `NIN_mv1_Niceassist` | 414903, 716322 | 無同鍵 | – |
| `NIN_mv1_Passme` | 415889, 717612 | 無同鍵 | – |
| `NIN_mv1_Screen` | 415310, 716865 | 無同鍵 | – |
| `NIN_mv1_Sorry` | 415117, 716616 | 無同鍵 | – |
| `NIN_mv1_goodjob` | 414689, 716028 | 無同鍵 | – |
| `NIN_mv1_yell` | 699815, 699864 | 無同鍵 | – |
| `RoomIn` | 464440, 593478, 647555, 877444, 884262 | 全缺 | – |
| `TournamentLose` | 648675 | 全缺 | – |
| `TournamentWin` | 648644 | 全缺 | – |
| `aya_event_xmas` | 334042 | 全缺 | – |
| `cv_airball` | 334396 | 無同鍵 | – |
| `cv_alleyoop` | 334385 | 部分 | – |
| `geko_Backcourt` | 415576, 717227 | 無同鍵 | – |
| `geko_Boxout` | 415383, 716978 | 無同鍵 | – |
| `geko_Groaning` | 700368, 700391 | 無同鍵 | – |
| `geko_Niceassist` | 414783, 716186 | 無同鍵 | – |
| `geko_Passme` | 415769, 717476 | 無同鍵 | – |
| `geko_Screen` | 415190, 716729 | 無同鍵 | – |
| `geko_Sorry` | 414997, 716480 | 無同鍵 | – |
| `geko_goodjob` | 414569, 715892 | 無同鍵 | – |
| `geko_yell` | 699914, 699936 | 無同鍵 | – |
| `minigame_ox_ann_cor` | 913344 | 無同鍵 | – |
| `minigame_ox_answer_wait` | 913333 | 全缺 | – |
| `minigame_ox_correct` | 913355 | 全缺 | – |
| `minigame_ox_count_ex` | 913399 | 全缺 | – |
| `minigame_ox_count_normal` | 913410 | 全缺 | – |
| `minigame_ox_go` | 913322 | 全缺 | – |
| `minigame_ox_out` | 913377 | 無同鍵 | – |
| `minigame_ox_start` | 913311 | 全缺 | – |
| `minigame_ox_winner` | 913388 | 全缺 | – |
| `minigame_ox_wrong` | 913366 | 全缺 | – |
| `minigame_runaway_touch_fail` | 851101 | 全缺 | – |
| `minigame_runaway_touch_succeed` | 851090 | 全缺 | – |
| `nyan_Backcourt` | 415554, 717185 | 全缺 | – |
| `nyan_Boxout` | 415361, 716936 | 全缺 | – |
| `nyan_Groaning` | 700437 | 全缺 | – |
| `nyan_Niceassist` | 414761, 716144 | 全缺 | – |
| `nyan_Passme` | 415747, 717434 | 全缺 | – |
| `nyan_Screen` | 415168, 716687 | 全缺 | – |
| `nyan_Sorry` | 414975, 716438 | 全缺 | – |
| `nyan_goodjob` | 414547, 715850 | 全缺 | – |
| `nyan_yell` | 699980 | 全缺 | – |
| `relax_time` | 334031 | 全缺 | – |
| `specialshop_success` | 155523 | 無同鍵 | – |
| `st_cv_Gameset` | 333680, 335160 | 無同鍵 | `st_cv_gameset` |
| `st_cv_alleyoop` | 334995 | 部分 | – |
| `st_cv_chipout` | 334760 | 全缺 | – |
| `st_cv_dribble` | 334804 | 全缺 | – |
| `usb_backcourt` | 415685, 717342 | 全缺 | – |
| `usb_boxout` | 415492, 717093 | 全缺 | – |
| `usb_goodjob` | 414678, 716007 | 全缺 | – |
| `usb_groaning` | 700244 | 全缺 | – |
| `usb_niceassist` | 414892, 716301 | 全缺 | – |
| `usb_passme` | 415878, 717591, 718111 | 全缺 | – |
| `usb_screen` | 415299, 716844 | 全缺 | – |
| `usb_sorry` | 415106, 716595 | 全缺 | – |
| `usb_yell` | 699793 | 全缺 | – |
| `wan_Backcourt` | 415538, 717159 | 無同鍵 | – |
| `wan_Boxout` | 415345, 716910 | 無同鍵 | – |
| `wan_Groaning` | 700414 | 無同鍵 | – |
| `wan_Niceassist` | 414745, 716118 | 無同鍵 | – |
| `wan_Passme` | 415731, 717408 | 無同鍵 | – |
| `wan_Screen` | 415152, 716661 | 無同鍵 | – |
| `wan_Sorry` | 414959, 716412 | 無同鍵 | – |
| `wan_goodjob` | 414531, 715824 | 無同鍵 | – |
| `wan_yell` | 699958 | 無同鍵 | – |

## bgm.bml：標籤、選擇器與缺口

14 組，70 次未命中、16 個不同目標。`bgm`、`lobbybgm`、`clubbgm`、`gamebgm` 的 file 文字及順序逐一相同。
直接＝5597A0 內 XPath 行；case＝55CD20 的選擇器與 XPath 行。初始化還傳了 9、10，該 switch 未見對應 case。序號在各標籤內從 0 起。

| 標籤 | 直接 | case / 行 | 總次 | 命中 | 缺口序號 |
| --- | --- | --- | --- | --- | --- |
| bgm | 260971 | – | 48 | 36 | 22, 23, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47 |
| channelbgm | – | 0 / 262263 | 10 | 1 | 1, 2, 3, 4, 5, 6, 7, 8, 9 |
| classicbgm | – | 14 / 262383 | 9 | 0 | 0, 1, 2, 3, 4, 5, 6, 7, 8 |
| clubbgm | – | 2 / 262293 | 48 | 36 | 22, 23, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47 |
| endingbgm | 261028 | – | 1 | 1 | – |
| fxbgm | 261270 | 8 / 262338 | 1 | 0 | 0 |
| gamebgm | – | 3 / 262308 | 48 | 36 | 22, 23, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47 |
| karabgm | 261152 | 7 / 262323 | 2 | 1 | 1 |
| lobbybgm | – | 1 / 262278 | 48 | 36 | 22, 23, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47 |
| minigamebgm | 261385 | – | 1 | 1 | – |
| mudobgm | 261443 | 12 / 262353 | 1 | 0 | 0 |
| showtimebgm | – | 15 / 262399 | 2 | 2 | – |
| tarabgm | 261506 | 13 / 262368 | 1 | 0 | 0 |
| vslobbybgm | 261327 | – | 2 | 2 | – |
| wondergirlsbgm | 261210 | – | 0 | 0 | – |

### BGM 未命中路徑

| 路徑 | 次數 |
| --- | --- |
| sound/fx_01.mp3 | 1 |
| sound/lupin.mp3 | 1 |
| sound/md_01.mp3 | 1 |
| sound/music_27.mp3 | 4 |
| sound/music_28.mp3 | 4 |
| sound/music_45.mp3 | 6 |
| sound/music_46.mp3 | 6 |
| sound/music_47.mp3 | 6 |
| sound/music_48.mp3 | 6 |
| sound/music_49.mp3 | 6 |
| sound/music_50.mp3 | 6 |
| sound/music_51.mp3 | 6 |
| sound/music_52.mp3 | 6 |
| sound/music_53.mp3 | 6 |
| sound/the dream team - neva lose 2010.mp3 | 4 |
| sound/yayaya_cut.mp3 | 1 |

### episode_bgm.bml（獨立的序號表）

從 5E13B0、942570 的節點序號取用與旗標分支，只能確認 stagebgm 文字可能以兩種方式傳下去。**不當成 Music_XX.mp3 的 XX**，不另計入檔案參照。

| episode 序號 | num 屬性 | stagebgm 文字（依序） |
| --- | --- | --- |
| 0 | 0 | 22, 21, 18, 19, 20, 23 |
| 1 | 1 | 22, 21, 18, 19, 20, 23 |
| 2 | 2 | 22, 21, 18, 19, 20, 23 |
| 3 | 3 | 22, 21, 18, 19, 20, 23 |
| 4 | 4 | 22, 21, 18, 19, 20, 23 |
| 5 | 5 | 22, 21, 18, 19, 20, 23 |
| 6 | 6 | 22, 21, 18, 19, 20, 23 |
| 7 | 7 | 22, 21, 18, 19, 20, 23 |
| 8 | 8 | 22, 21, 18, 19, 20, 23 |
