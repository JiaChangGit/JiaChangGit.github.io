slug: self-test
zh: 自我測試：讓裝置檢查自己
en: Self-test: letting the device check itself
intro-zh: Device Self-test 讓 controller 在背景檢查自己和儲存媒體。命令只負責開始，結果要另外去 log 裡看。這一冊每題只講一件事。
intro-en: Device Self-test lets the controller examine itself and its media in the background. The command only starts the test, and the result is read from a log. Each question here covers one thing.

=== 149
zh: 自我測試會測到哪些東西？
en: What does a self-test cover?
--- zh
由 NSID 決定。填 0 只測 controller；填某個 namespace 就多測那一個；填廣播值，會測這個 controller 看得到的所有 namespace。

測試的內容由廠商設計，規格只規定能選哪些範圍。

先看 Identify 的 DSTS 位元，它說明支不支援這個命令。
--- en
NSID decides. With 0 only the controller is tested, a given namespace adds that one, and the broadcast value covers every namespace this controller can reach.

The vendor designs what is tested. The specification sets only the choices of scope.

Check the DSTS bit in Identify first, which tells whether the command is supported.
--- figures
B §5.2.6 F176 199-200 | 三種 NSID | 各測到哪裡
B §5.2.14.2.1 F338 353 | DSTS 位元 | 支不支援自我測試
B §8.1.8 614 | 第一段 | 測試內容由廠商決定
--- explain
自我測試可以想成健康檢查，NSID 就是勾選要檢查的項目：

```draw 760 170 | 三種範圍。NSID 為 0 只測 controller；NSID 為 1 測 controller 和 namespace 1；NSID 為廣播值，測 controller 和所有附加的 namespace。
text 125 24 "NSID=0" middle
box a 20 40 210 50 "controller" accent
box a1 20 100 100 46 "NS 1" dash
box a2 130 100 100 46 "NS 2" dash
text 375 24 "NSID=1" middle
box b 270 40 210 50 "controller" accent
box b1 270 100 100 46 "NS 1" accent
box b2 380 100 100 46 "NS 2" dash
text 625 24 "廣播值" middle
box c 520 40 210 50 "controller" accent
box c1 520 100 100 46 "NS 1" accent
box c2 630 100 100 46 "NS 2" accent
caption 粗框是會測到的部分。依 Base 2.4 Figure 176 繪製。
```

controller 一定在內。廣播值看的是開始那一刻已經附加的 namespace，之後才附加的不會補測。
--- confuse
填 0 就是全部都測 | 0 只測 controller，廣播值才包含所有 namespace
每一家的自我測試做一樣的事 | 內容由廠商決定，規格只附一份參考範例

=== 150
zh: 短測試和完整測試，該選哪一種？
en: A short test or an extended one?
--- zh
想很快知道有沒有明顯問題，選短測試，建議在兩分鐘內做完。想檢查得更仔細，選完整測試，時間看 EDSTT。

兩者最實際的差別在重設。短測試遇到重設就中止，完整測試會接著做。

時間都是建議值。測試在背景進行，遇到需要暫停它的命令，會先讓出來。
--- en
For a quick look at obvious faults choose the short test, which should finish within two minutes. For a closer look choose the extended one, whose time is in EDSTT.

The most practical difference is a reset. A short test is aborted by it, while an extended test carries on.

Both times are recommendations. The test runs in the background and steps aside for commands that need it suspended.
--- figures
B §8.1.8 615-616 | 兩種測試各自的說明 | 多久、遇到重設會怎樣
B §5.2.14.2.1 F338 358 | EDSTT 欄位 | 完整測試一般要幾分鐘
B §8.1.8 F700 615 | 標示 Extended only 的那一段 | 完整測試可能多做哪些事
--- explain
| | 短測試 | 完整測試 |
|---|---|---|
| 大約多久 | 兩分鐘以內 | 看 EDSTT |
| 遇到 Controller Level Reset | 中止 | 重設後接著做 |
| 遇到斷電 | 中止 | 恢復供電後接著做 |
| 遇到 Sanitize | 中止 | 中止 |

所以在會頻繁重設的測試環境裡，短測試常常做不完，不是裝置有問題。EDSTT 是在最耗電的 power state 下的一般時間，裝置忙碌或省電時會更久。
--- confuse
超過兩分鐘還沒做完，短測試就失敗了 | 兩分鐘是建議，要看 log 裡的狀態
完整測試能跨過重設，所以什麼都不會中止它 | Sanitize、特定的 Format 和中止命令都會

=== 151
zh: 測試還在進行，又送一次會怎樣？
en: What happens if another self-test is sent while one is running?
--- zh
要開始新的測試，會被拒絕，得到 Device Self-test in Progress，原來的測試不受影響。

同一時間只能有一個測試。想換另一種，要先用中止的選項停掉，再重新開始。

「同一時間」的範圍不一定是這個 controller。SDSO 是 1 時，整個 subsystem 只能有一個。
--- en
A request for a new test is refused with Device Self-test in Progress, and the running test goes on.

Only one test may run at a time. To switch to another kind, stop the current one with the abort option and start again.

"At a time" is not always counted per controller. When SDSO is 1, the whole subsystem may run only one.
--- figures
B §5.2.6 F179 200-201 | 整張表 | 每一種要求在有測試、沒測試時的結果
B §5.2.6 F179 200-201 | 表格下面的 Note 1 | 範圍是 controller 還是整個 subsystem
B §5.2.14.2.1 F338 359 | SDSO 位元 | 這個裝置屬於哪一種
--- explain
| 送出的要求 | 已經有測試在跑 | 沒有測試 |
|---|---|---|
| 開始短測試或完整測試 | 拒絕新的要求 | 開始測試 |
| 中止 | 停掉它，並在 log 記一筆 | 成功，但什麼都不做 |

被拒絕、自己卻沒有開始過測試，可以想想是不是別的 controller 開始的。這時看 SDSO 就知道合不合理。
--- confuse
新的測試會取代舊的 | 會拒絕新的，舊的繼續
沒有測試時送中止，會得到錯誤 | 會成功完成，log 也不會改變

=== 152
zh: 怎麼知道測試做到哪裡了？
en: How do you see how far the test has come?
--- zh
讀 Device Self-test log 的開頭。DSTOS 說明正在做哪一種測試，DSTCS 說明做了百分之幾。

要先看 DSTOS。它是 0 就表示沒有測試在進行，這時的百分比沒有意義。

命令的 CQE 很早就回來了，它只代表測試已經開始。
--- en
Read the start of the Device Self-test log. DSTOS tells which test is running and DSTCS how many percent are done.

Look at DSTOS first. At 0 no test is running, and the percentage then means nothing.

The CQE of the command comes back early. It says only that the test has started.
--- figures
B §5.2.13.1.7 F218 230 | DSTOS 和 DSTCS 欄位 | 在做什麼、做到哪裡，什麼時候百分比沒有意義
B §5.2.6 F179 200-201 | 沒有測試在進行時的四個步驟 | CQE 在測試開始後就回覆
--- explain
這一題只要記住順序。先問「有沒有在做」，再問「做到多少」。

如果百分比停在某個數字很久，先別當成卡住。controller 會為了處理別的命令暫停測試，處理完再繼續，百分比在暫停期間不會前進。
--- confuse
CQE 成功，表示測試通過 | 只表示測試開始了
讀到 100% 就是完成 | 完成要看 DSTOS 回到 0，結果另外在清單裡

=== 153
zh: 測試結束了，怎麼分辨通過、失敗和中止？
en: A test has ended. How do you tell passed, failed and aborted apart?
--- zh
看結果清單第一筆的 DSTR。0 表示做完而且沒有錯誤。6 和 7 表示做完了，但有段落失敗。其他大多是沒做完，也就是中止。

中止不等於失敗。重設、Format、Sanitize、移除 namespace 或使用者要求，都會中止測試，各有自己的代碼。

代碼是 5 時要特別注意，表示測試途中發生嚴重錯誤，所以沒有做完。
--- en
Look at DSTR in the first entry of the result list. 0 means that it finished without error. 6 and 7 mean that it finished with a failed segment. Most others mean that it was aborted.

Aborted is not failed. A reset, a Format, a sanitize, a removed namespace or a request may all abort a test, and each has its own code.

Take note of 5, which means that a serious error during the test kept it from finishing.
--- figures
B §5.2.13.1.7 F219 231 | DSTR 欄位的每一個值 | 通過、失敗，還是因為什麼中止
B §5.2.13.1.7 229 | 第一段後面的說明 | 最新的結果永遠排在第一筆
--- explain
先把所有結果分成三堆，再決定要做什麼：

```draw 760 150 | 三類結果。通過，不用處理。失敗，代碼 6、7，以及途中嚴重錯誤的 5，要查原因。中止，其他代碼，排除原因後重做。
box a 20 30 220 90 "通過\n做完，沒有錯誤" soft
box b 270 30 220 90 "有問題\n段落失敗，或途中\n發生嚴重錯誤" accent
box c 520 30 220 90 "中止\n重設、Format、Sanitize\n或有人要求停止" dash
caption 依 Base 2.4 Figure 219 的 DSTR 整理。
```

只有中間那一堆要懷疑裝置。右邊那一堆，排除原因之後再測一次就好。
--- confuse
結果不是 0 就是裝置壞了 | 大部分代碼只說明為什麼沒做完
中止的測試不會留下紀錄 | 會留下一筆，說明中止的原因

=== 155
zh: 測試失敗了，怎麼知道壞在哪裡？
en: The test failed. How do you find where?
--- zh
先看 VDINFO。它用四個位元說明哪些診斷欄位可以相信，包括 namespace、出錯的 LBA 和錯誤代碼。

controller 不一定查得到位置，所以用這種方式分開標示「有查到」和「沒查到」。

SEGN 說明第一個失敗的段落，但只有 DSTR 是 7 的時候才有意義。
--- en
Start with VDINFO. Its four bits tell which diagnostic fields can be trusted, among them the namespace, the failing LBA and the status code.

The controller cannot always find the place, so each field is marked as found or not found.

SEGN names the first failed segment, but it has a meaning only when DSTR is 7.
--- figures
B §5.2.13.1.7 F219 231 | VDINFO 和 SEGN 欄位 | 哪些欄位有效，第幾段失敗
B §5.2.13.1.7 F219 232 | NSID、FLBA、STCT、STC 欄位 | 出錯的位置和錯誤的種類
B §8.1.8 F700 615 | 整張範例表 | 一段可能在測什麼
--- explain
失敗的紀錄裡，沒有標示有效的欄位也可能有數字。看到出錯的 LBA 是 0，不代表第 0 個 LBA 壞了，先看 VDINFO 有沒有說它有效。

段落的編號也一樣，每一段測什麼由廠商決定。規格附的表只是範例，要知道第幾段代表什麼，得問廠商。
--- confuse
FLBA 有值，就是那個 LBA 壞了 | VDINFO 標示有效才算
SEGN 是 3，每家裝置都代表同一項測試 | 段落的內容由廠商決定

=== 156 307
zh: 測試做完了，清單裡卻找不到這次的結果，為什麼？
en: The test is over, but its result is not in the list. Why?
--- zh
先確認它真的開始過。規格要求 controller 先寫好結果，才能把 DSTOS 改回 0，所以真的做過就一定有紀錄，而且排在第一筆。

清單只留最近 20 次，新的排最前面，舊的往後推，超過就消失。

常見的誤會是拿第一筆當成這次的結果，其實那是上一次的，因為這次根本沒有開始。
--- en
First make sure that it really began. The controller must write the result before it sets DSTOS back to 0, so a test that ran always has an entry, and it is the first one.

The list keeps the last 20. New results go to the front and push the old ones back until they drop out.

A common mistake is to take the first entry for the present test when it belongs to the previous one, because this one never started.
--- figures
B §5.2.13.1.7 F218 230 | DSTOS 說明的括號，和結果清單 | 先建立結果才能回到 0，最多 20 筆
B §5.2.13.1.7 229 | 第一段後面的說明 | 排列的順序，沒用到的格子長什麼樣子
B §5.2.13.1.7 F219 232 | POH 欄位 | 這筆結果是什麼時候留下的
--- explain
要分辨第一筆是不是這次的，看 POH。它記著測試結束時裝置總共通電幾小時，和現在的 SMART 比一比，就知道是剛剛還是很久以前。

沒有開始的原因通常很單純，例如命令被拒絕、另一個測試正在進行，或者送到了另一個 controller。測試由收到命令的 controller 執行，要讀同一個 controller 的 log。
--- confuse
清單第一筆一定是這次的測試 | 它是最近一次結束的，這次如果沒開始，就是上一次的
還沒做滿 20 次時，空的格子表示測試失敗 | 那些格子標示為空的，不用理會
