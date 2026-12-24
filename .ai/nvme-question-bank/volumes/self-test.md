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
--- answer
由 NSID 決定。填 0 只測 controller；填某個 namespace，就多測那一個；填廣播值，會測開始那一刻這個 controller 上所有附加的 namespace。

能選的是範圍，測什麼則由廠商設計，不同裝置的測試內容不能直接比較。支不支援這個命令，先看 Identify 的 DSTS 位元。
--- figures
B §5.2.6 F176 199-200 | 三種 NSID | 各測到哪裡
B §5.2.14.2.1 F338 353 | DSTS 位元 | 支不支援自我測試
B §8.1.8 614 | 第一段 | 測試內容由廠商決定
--- explain
懷疑某個 namespace 有問題，跑了自我測試，結果是通過，讀取卻還是出錯。先確認那次測試有沒有測到它。自我測試像健康檢查，NSID 就是勾選要檢查的項目：

```draw 760 170 | 三種範圍。NSID 為 0 只測 controller；NSID 為 1 測 controller 和 namespace 1；NSID 為廣播值，測 controller 和所有附加的 namespace。
text 125 24 "① NSID=0" middle
box a 20 40 210 50 "controller" accent
box a1 20 100 100 46 "NS 1" dash
box a2 130 100 100 46 "NS 2" dash
text 375 24 "② NSID=1" middle
box b 270 40 210 50 "controller" accent
box b1 270 100 100 46 "NS 1" accent
box b2 380 100 100 46 "NS 2" dash
text 625 24 "③ 廣播值" middle
box c 520 40 210 50 "controller" accent
box c1 520 100 100 46 "NS 1" accent
box c2 630 100 100 46 "NS 2" accent
caption 粗框是會測到的部分。依 Base 2.4 Figure 176 繪製。
```

① 填 0，只檢查 controller 自己，媒體上的資料可能完全沒碰到。② 填某個 namespace，就會加上那一個。③ 廣播值把附加在這個 controller 上的 namespace 全部加進來。

controller 一定在內，不能只測 namespace。③ 看的是開始那一刻的狀態，測試途中才附加的 namespace 不會補測；接在別的 controller 上的，也不在範圍裡。

開頭的例子如果填的是 0，結果通過也不能說明那個 namespace 沒有問題，要指定它再測一次。
--- confuse
填 0 就是全部都測 | 0 只測 controller，廣播值才包含所有 namespace
每一家的自我測試做一樣的事 | 內容由廠商決定，規格只附一份參考範例
廣播值會測到整個 subsystem 的 namespace | 只包含附加在這個 controller 上的
測試通過，媒體就一定沒有問題 | 只說明測過的範圍和項目沒有發現錯誤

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
--- answer
想很快知道有沒有明顯問題，選短測試，建議在兩分鐘內做完。想檢查得更仔細，選完整測試，一般要多久看 EDSTT。

兩者最實際的差別在重設和斷電。短測試會中止，完整測試會在恢復之後接著做。Format 和 Sanitize 則可能讓兩種都中止。
--- figures
B §8.1.8 615-616 | 兩種測試各自的說明 | 多久、遇到重設會怎樣
B §5.2.14.2.1 F338 358 | EDSTT 欄位 | 完整測試一般要幾分鐘
B §8.1.8 F700 615 | 標示 Extended only 的那一段 | 完整測試可能多做哪些事
--- explain
自動化測試每隔幾分鐘就重設一次裝置，自我測試的結果永遠是「中止」。選的是短測試，它本來就撐不過重設：

```draw 760 230 | 兩種測試遇到重設的差別。短測試在重設時中止；完整測試在重設之後接著做，直到完成。
text 10 52 "① 短測試" start strong
line 140 46 360 46 accent
text 250 36 "進行中" middle
text 386 52 "中止，留下一筆紀錄" start muted
text 10 142 "② 完整測試" start strong
line 140 136 360 136 accent
text 250 126 "進行中" middle
line 390 136 660 136 accent
text 525 126 "接著做" middle
text 672 142 "完成" start
line 375 20 375 180 dash
text 375 204 "重設或斷電" middle muted
caption 依 Base 2.4 §8.1.8 整理，長度不代表實際時間。
```

① 中止之後不會自己重來，要再送一次命令。② 會記得做到哪裡，重設或恢復供電後繼續。

所以在會頻繁重設的環境裡，短測試常常做不完，不是裝置有問題。要嘛換成 ②，要嘛安排一段不會重設的時間。

| | 短測試 | 完整測試 |
|---|---|---|
| 大約多久 | 兩分鐘以內 | 看 EDSTT |
| 遇到 Controller Level Reset | 中止 | 重設後接著做 |
| 遇到斷電 | 中止 | 恢復供電後接著做 |
| 遇到 Sanitize | 中止 | 中止 |

時間只能當參考。EDSTT 是在最耗電的 power state 下的一般時間，裝置忙碌或省電時會更久。測試在背景進行，遇到需要暫停它的命令，也會先讓出來。
--- confuse
超過兩分鐘還沒做完，短測試就失敗了 | 兩分鐘是建議，要看 log 裡的狀態
完整測試能跨過重設，所以什麼都不會中止它 | Sanitize、特定的 Format 和中止命令都會
完整測試一定包含短測試的所有項目 | 測試內容由廠商決定，規格只附參考範例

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
--- answer
要開始新的測試，會被拒絕，得到 Device Self-test in Progress，原來的測試不受影響。想換另一種，要先用中止的選項停掉，再重新開始。

「同時只能有一個」的範圍不一定是這個 controller。SDSO 是 1 時，整個 subsystem 只能有一個，所以擋住你的可能是別的 controller。
--- figures
B §5.2.6 F179 200-201 | 整張表 | 每一種要求在有測試、沒測試時的結果
B §5.2.6 F179 200-201 | 表格下面的 Note 1 | 範圍是 controller 還是整個 subsystem
B §5.2.14.2.1 F338 359 | SDSO 位元 | 這個裝置屬於哪一種
--- explain
第一次跑自我測試就被拒絕，Status 是 Device Self-test in Progress，可是明明沒有人開始過。先想想測試可能是誰啟動的：

```draw 760 250 | SDSO 的兩種範圍。SDSO 為 0，每個 controller 可以各做一個測試。SDSO 為 1，整個 subsystem 只能有一個，controller A 在測試時，controller B 的要求會被拒絕。
text 185 26 "① SDSO=0：各做各的" middle strong
box s1 10 40 350 180 ""
box a1 30 70 145 110 "controller A\n測試中" soft
box b1 195 70 145 110 "controller B\n也可以開始" soft
text 575 26 "② SDSO=1：整個 subsystem 一個" middle strong
box s2 400 40 350 180 ""
box a2 420 70 145 110 "controller A\n測試中" soft
box b2 585 70 145 110 "controller B\n會被拒絕" dash
caption 依 Base 2.4 Figure 179 的附註和 Figure 338 繪製。
```

① 的裝置，每個 controller 互不影響。② 的裝置，controller A 正在測試，B 的要求就會被拒絕。所以看到拒絕、自己卻沒有開始過，先查 SDSO，再去看其他 controller 的 log。

送出要求時，結果只有下面幾種：

| 送出的要求 | 已經有測試在跑 | 沒有測試 |
|---|---|---|
| 開始短測試或完整測試 | 拒絕新的要求 | 開始測試 |
| 中止 | 停掉它，並在 log 記一筆 | 成功，但什麼都不做 |
--- confuse
新的測試會取代舊的 | 會拒絕新的，舊的繼續
沒有測試時送中止，會得到錯誤 | 會成功完成，log 也不會改變
被拒絕表示這個 controller 正在測試 | SDSO 為 1 時，可能是別的 controller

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
--- answer
讀 Device Self-test log 的開頭。DSTOS 說明正在做哪一種測試，DSTCS 說明做了百分之幾。要先看 DSTOS，它是 0 就表示沒有測試在進行，這時的百分比沒有意義。

命令的 CQE 很早就回來了，它只代表測試已經開始。
--- figures
B §5.2.13.1.7 F218 230 | DSTOS 和 DSTCS 欄位 | 在做什麼、做到哪裡，什麼時候百分比沒有意義
B §5.2.6 F179 200-201 | 沒有測試在進行時的四個步驟 | CQE 在測試開始後就回覆
--- explain
監控畫面上的進度停在 40%，半小時沒有動。是測試卡住了嗎？先弄清楚這個數字什麼時候有意義：

```draw 760 210 | 時間軸。命令送出後 CQE 很快回來；測試在背景進行，期間 DSTOS 不是 0，百分比有意義；中間可能暫停；結束後先寫結果，DSTOS 才回到 0。
line 20 90 740 90 arrow
box a 30 60 120 56 "① 命令的\nCQE" soft
box b 180 60 170 56 "② 測試中"
box c 360 60 110 56 "③ 暫停" dash
box d 480 60 100 56 "② 測試中"
box e 600 60 120 56 "④ 結束" accent
line 180 146 580 146 accent
line 180 140 180 152 accent
line 580 140 580 152 accent
text 380 172 "DSTOS 不是 0，百分比才有意義" middle accent
text 660 146 "先寫結果，\nDSTOS 再回到 0" middle muted
caption 依 Base 2.4 §5.2.6 和 Figure 218 整理。
```

① 很快就回來，只表示開始了。② 的期間，DSTOS 說明是哪一種測試，DSTCS 才是進度。③ controller 為了處理別的命令，可以暫停測試，處理完再繼續，暫停時百分比不會前進。所以停在 40% 先不要當成卡住，看裝置是不是一直很忙。

④ 結束時，controller 會先寫好結果，再把 DSTOS 改回 0。看到 0 之後就去讀結果清單，見 [[Q153]]。這裡沒有完成的事件可以等，要自己定期查（[[Q89]]）。
--- confuse
CQE 成功，表示測試通過 | 只表示測試開始了
讀到 100% 就是完成 | 完成要看 DSTOS 回到 0，結果另外在清單裡
百分比不動，就是測試當掉了 | 可能只是暫停，讓別的命令先處理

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
--- answer
看結果清單第一筆的 DSTR。0 表示做完而且沒有錯誤；6 和 7 表示做完了，但有段落失敗；5 表示途中發生嚴重錯誤，沒有做完。其他大多是沒做完，也就是中止。

中止不等於失敗。重設、Format、Sanitize、移除 namespace 或有人要求停止，都會中止測試，各有自己的代碼。
--- figures
B §5.2.13.1.7 F219 231 | DSTR 欄位的每一個值 | 通過、失敗，還是因為什麼中止
B §5.2.13.1.7 229 | 第一段後面的說明 | 最新的結果永遠排在第一筆
--- explain
產線把「結果不是 0」全部當成不良品，一天退了幾十顆，送回來重測卻都通過。大部分只是測試沒有做完。先把所有結果分成三堆，再決定要做什麼：

```draw 760 150 | 三類結果。通過，不用處理。失敗，代碼 6、7，以及途中嚴重錯誤的 5，要查原因。中止，其他代碼，排除原因後重做。
box a 20 30 220 90 "① 通過\n做完，沒有錯誤" soft
box b 270 30 220 90 "② 有問題\n段落失敗，或途中\n發生嚴重錯誤" accent
box c 520 30 220 90 "③ 中止\n重設、Format、Sanitize\n或有人要求停止" dash
caption 依 Base 2.4 Figure 219 的 DSTR 整理。
```

① 是唯一可以放行的。② 才要懷疑裝置：代碼 6、7 是段落失敗，5 是途中發生嚴重錯誤，接著去看失敗的位置（[[Q155]]）。③ 只說明為什麼沒做完，排除原因之後再測一次就好。

最常見的 ③ 是重設造成的。短測試撐不過重設，所以測試流程裡如果會重設裝置，就要換成完整測試，或把順序調開（[[Q150]]）。

看結果之前，先確認第一筆真的是這次的，見 [[Q156]]。
--- confuse
結果不是 0 就是裝置壞了 | 大部分代碼只說明為什麼沒做完
中止的測試不會留下紀錄 | 會留下一筆，說明中止的原因
代碼 5 也只是中止 | 它表示途中發生嚴重錯誤，要當成問題處理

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
--- answer
先看 VDINFO。它用四個位元說明哪些診斷欄位可以相信，包括 namespace、出錯的 LBA 和錯誤代碼。沒有標示有效的欄位也可能有數字，不能採用。

SEGN 說明第一個失敗的段落，只有 DSTR 是 7 的時候才有意義。段落的內容由廠商決定，要知道第幾段在測什麼，得問廠商。
--- figures
B §5.2.13.1.7 F219 231 | VDINFO 和 SEGN 欄位 | 哪些欄位有效，第幾段失敗
B §5.2.13.1.7 F219 232 | NSID、FLBA、STCT、STC 欄位 | 出錯的位置和錯誤的種類
B §8.1.8 F700 615 | 整張範例表 | 一段可能在測什麼
--- explain
失敗的紀錄寫著出錯的 LBA 是 0，於是有人開始檢查第 0 個 LBA，怎麼讀都正常。問題在於那個 0 只是沒有填：

```draw 760 250 | 一筆失敗紀錄。先看 VDINFO，它的四個位元各自說明 NSID、FLBA、SCT、SC 是否有效；FLBA 標示無效時，裡面的 0 沒有意義。
box v 10 90 170 70 "① VDINFO\n哪些欄位有效？" accent
line 180 125 246 125 arrow accent
box a 250 20 230 44 "NSID" soft
box b 250 74 230 44 "FLBA：0" dash
box c 250 128 230 44 "STCT" soft
box d 250 182 230 44 "STC" soft
text 500 47 "有效：是這個 namespace" start
text 500 101 "② 無效：這個 0 沒有意義" start accent
text 500 155 "③ 有效：對照 Status 的表，" start
text 500 209 "就知道是哪一種錯誤" start
caption 依 Base 2.4 Figure 219 舉例。
```

① 先看 VDINFO。controller 不一定查得到位置，所以用四個位元分開標示「有查到」和「沒查到」。② 沒標示有效，裡面的數字就不要用。③ 標示有效的 STCT 和 STC，讀法和命令的 Status 相同（[[Q35]]），通常最能說明問題。

DSTR 是 7 時，SEGN 會說明第幾段最先失敗。規格附的段落表只是範例，每一家的第三段可能在測不同的東西。送修時把 DSTR、SEGN 和 ③ 的代碼一起附上，廠商才有辦法判斷。
--- confuse
FLBA 有值，就是那個 LBA 壞了 | VDINFO 標示有效才算
SEGN 是 3，每家裝置都代表同一項測試 | 段落的內容由廠商決定
查不到出錯的 LBA，表示測試不可靠 | 有些錯誤本來就不屬於某個 LBA，例如內部元件的問題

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
--- answer
先確認它真的開始過。規格要求 controller 先寫好結果，才能把 DSTOS 改回 0，所以真的做過就一定有紀錄，而且排在第一筆。清單只留最近 20 次，舊的往後推，超過就消失。

常見的誤會是拿第一筆當成這次的結果，其實那是上一次的，因為這次根本沒有開始。用 POH 可以分辨。
--- figures
B §5.2.13.1.7 F218 230 | DSTOS 說明的括號，和結果清單 | 先建立結果才能回到 0，最多 20 筆
B §5.2.13.1.7 229 | 第一段後面的說明 | 排列的順序，沒用到的格子長什麼樣子
B §5.2.13.1.7 F219 232 | POH 欄位 | 這筆結果是什麼時候留下的
--- explain
送出自我測試之後去讀清單，第一筆寫著通過，於是在報告上填了「合格」。後來才發現，那一筆是三個月前留下的：

```draw 760 250 | 結果清單最多 20 筆，新的排最前面。測試真的開始過，結束時會放進第一筆；命令被拒絕時，第一筆仍然是上一次的結果。
text 180 26 "① 真的做過" middle strong
box a0 40 40 280 40 "這次的結果" accent
box a1 40 84 280 40 "上一次"
box a2 40 128 280 40 "再上一次"
text 180 194 "舊的往後推，最多留 20 筆" middle muted
text 570 26 "② 命令被拒絕" middle strong
box b0 430 40 280 40 "上一次" dash
box b1 430 84 280 40 "再上一次"
box b2 430 128 280 40 "更早的"
text 570 194 "第一筆不是這次的" middle accent
caption 依 Base 2.4 §5.2.13.1.7 整理。
```

① 只要真的開始過，就算中途被中止，也會留下一筆，而且一定在最前面。② 命令沒有成功時，清單完全不變，第一筆就是上一次的。

分辨的方法是看 POH。它記著測試結束時裝置總共通電幾小時，和現在的 SMART 比一比，就知道是剛剛還是很久以前。

沒有開始的原因通常很單純：命令被拒絕、另一個測試正在進行（[[Q151]]），或者送到了另一個 controller。測試由收到命令的 controller 執行；SDSO 是 0 的裝置，要讀同一個 controller 的 log。
--- confuse
清單第一筆一定是這次的測試 | 它是最近一次結束的，這次如果沒開始，就是上一次的
還沒做滿 20 次時，空的格子表示測試失敗 | 那些格子標示為空的，不用理會
從任何一個 controller 都能讀到結果 | 要看 SDSO。是 0，要讀執行測試的那一個；是 1，整個 subsystem（或 domain）看的是同一份

=== 356
zh: Host-Initiated Refresh 是測試嗎？什麼時候用？
en: Is a Host-Initiated Refresh a test, and when is it useful?
--- zh
它借用自我測試的命令，但目的是保養。controller 會檢查媒體，把容易出錯的資料重新寫好，不會改變使用者的資料。

適合放了很久沒通電，或經歷過高溫低溫的裝置。

它一定處理整個 subsystem 的媒體，不管 NSID 填什麼。遇到重設會中止，要重新開始。
--- en
It uses the self-test command, but its purpose is maintenance. The controller checks the media and rewrites data that has become error-prone, without changing what the user stored.

It suits a device that has been without power for a long time or has been through extreme temperatures.

It always covers all media in the subsystem, whatever NSID is given. A reset aborts it, and it has to be started again.
--- answer
它借用自我測試的命令，但目的是保養。controller 會檢查媒體是否完整，並可能把容易出錯的資料重新寫好，讓之後讀得出來，不會改變使用者存的資料。適合長期沒有通電，或經歷過極端環境的裝置。

它是選配的，支援時 DSTO 的 HIRS 位元是 1。不管 NSID 填什麼，都會處理整個 subsystem 的媒體。
--- figures
B §8.1.13 652 | 第一段 | 目的、適合的情況，以及會做哪些事
B §8.1.13 652-653 | 最後的清單 | 哪些情況會讓它中止
B §5.2.14.2.1 F338 359 | DSTO 的 HIRS 位元 | 支不支援
--- explain
一批備品 SSD 在倉庫放了兩年，裡面存著還原用的映像檔。要用之前，能不能先確定資料還讀得出來？儲存媒體放久了，資料會慢慢變得難讀，Refresh 就是在變成真正的錯誤之前先整理一遍：

```draw 760 190 | Refresh 的過程。檢查每一塊媒體；狀況良好的不動；可以修正但錯誤偏多的重新寫好；使用者的資料內容不變。
box a 10 50 180 70 "① 檢查媒體\n全部讀一遍"
line 190 70 266 46 arrow accent
line 190 100 266 130 arrow accent
box b 270 20 220 52 "狀況良好" soft
box c 270 104 220 52 "② 還修得好，\n但錯誤偏多" accent
line 490 46 556 46 arrow
line 490 130 556 130 arrow accent
text 566 51 "不動它" start
text 566 124 "③ 重新寫一次" start strong
text 566 146 "內容不變" start muted
caption 依 Base 2.4 §8.1.13 舉的例子繪製，實際做法由廠商決定。
```

① 和自我測試有點像，但自我測試只回報結果。② 的資料目前還讀得出來，再放下去就不一定了，所以 ③ 趁現在重寫。規格只舉例說明可能做哪些事，實際做法由廠商決定。

查進度的方法和自我測試相同，看同一份 log（[[Q152]]）。執行它的 controller 發生重設，或任何 controller 處理 Format、開始 Sanitize，都會讓它中止，而且不會自己接著做。

已經壞掉的資料，它救不回來。要知道哪些位置可能讀不出來，見 [[Q355]]。
--- confuse
它只檢查指定的 namespace | 會忽略 NSID，整個 subsystem 的媒體都處理
它會改變使用者的資料 | 內容不會變，只是可能重新寫到媒體上
和完整測試一樣，重設後會接著做 | 遇到重設就中止，要重新開始
定期執行可以取代備份 | 它只能降低出錯的機會，救不回已經壞掉的資料
