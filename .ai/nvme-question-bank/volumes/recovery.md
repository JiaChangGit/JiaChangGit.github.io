slug: recovery
zh: 恢復：命令沒有回應時怎麼辦
en: Recovery: what to do when a command does not answer
intro-zh: 命令遲遲沒有完成，有可能只是比較慢，也可能是哪裡壞了。這一冊先教怎麼看出卡在哪一段、該等多久，再講 Abort 命令能做到什麼、不能保證什麼，最後是恢復的方法有哪些，以及重設之後哪些命令可以重送。
intro-en: A command that does not finish may only be slow, or something may be broken. This volume first shows how to see where a command is stuck and how long to wait. It then covers what the Abort command can do and what it cannot promise, and ends with the ways to recover and which commands may be sent again after a reset.

=== 117
zh: 命令一直沒有完成，怎麼看出卡在哪一段？
en: A command does not finish. How do you see where it is stuck?
--- zh
沿著命令走的路，一段一段找證據：Doorbell 寫了沒有、SQHD 有沒有越過它、CQ 裡有沒有它的新 CQE、Host 有沒有去處理。

Host 看不到 controller 內部，只能從這幾個交接的地方判斷。

SQHD 越過了某筆命令，只表示 controller 已經取走它，不表示做完了。沒有收到中斷，也不表示沒有 CQE。
--- en
Follow the path of the command and look for evidence at each step: was the doorbell written, has SQHD passed it, is there a new CQE for it in the CQ, and did the host process that entry?

The host cannot see inside the controller. These handover points are all it has to judge by.

SQHD moving past a command says only that the controller has taken it, not that it is done. Likewise, a missing interrupt does not mean a missing CQE.
--- figures
P §3.4.1 F8 12-13 | 圖和前面的八個步驟 | 一筆命令從送出到處理完，要經過哪些地方
B §3.3.1.2 89-90 | submitted、consumed、posted 的說明 | 怎樣才算送出、取走、寫回結果
B §4.2.1 F98 144 | SQHD 欄位 | 這個數字代表什麼，為什麼可能已經過時
B §3.3.1.2.1 90 | 整節 | CQ 滿了，controller 就不能寫結果
B §3.1.4 F42 64-65 | PP、CFS、RDY | controller 暫停、嚴重錯誤或還沒準備好
--- explain
一筆命令會依序經過五個地方。每經過一處，會留下不同的痕跡：

```draw 760 250 | 五個階段由左到右：Host 放好命令並寫 Doorbell，controller 取走命令，執行，寫回 CQE，Host 處理。每個階段下方是能看到的證據，執行階段看不到。
box a 10 40 130 64 "Host 送出"
line 140 72 162 72 arrow accent
box b 166 40 130 64 "controller\n取走"
line 296 72 318 72 arrow accent
box c 322 40 130 64 "執行" dash
line 452 72 474 72 arrow accent
box d 478 40 130 64 "寫回 CQE"
line 608 72 630 72 arrow accent
box e 634 40 116 64 "Host 處理" soft
text 75 136 "SQ Tail Doorbell" middle accent
text 75 158 "寫過才算送出" middle muted
text 231 136 "SQHD" middle accent
text 231 158 "越過它就是取走了" middle muted
text 387 136 "看不到" middle accent
text 387 158 "只能間接推測" middle muted
text 543 136 "Phase Tag" middle accent
text 543 158 "反轉就是新的 CQE" middle muted
text 692 136 "CQ Head" middle accent
text 692 158 "往前才算處理完" middle muted
text 380 214 "從右往左查最快：先看 CQ 裡是不是已經有結果" middle strong
caption 依 PCIe Transport 1.4 Figure 8 的步驟簡化。
```

建議從右邊開始查。如果 CQE 早就寫好了，問題就在 Host 這邊，例如漏看或中斷沒有送到，不必懷疑命令的執行。

| 看到什麼 | 卡在哪裡 | 可能的原因 |
|---|---|---|
| CQ 裡已經有它的新 CQE | Host 還沒處理 | 沒有收到中斷，或 Host 沒有去看 |
| 命令已經取走，CQ 是滿的 | 結果寫不進去 | Host 太久沒有更新 CQ Head |
| 命令已經取走，CQ 有空位，沒有 CQE | 還在執行 | 比較慢、內部錯誤，或正在暫停處理 |
| SQHD 沒有越過它 | controller 還沒取走 | 排隊中、暫停，或 controller 沒有準備好 |
| Doorbell 沒有更新 | 根本沒有送出 | Host 放好命令卻沒有通知 |

**SQHD 有一個限制**：它是寫在 CQE 裡帶回來的。如果這個 SQ 很久沒有任何命令完成，Host 手上的 SQHD 就是舊的。這時看到「還沒取走」，只能說不知道，不能說 controller 沒有動作。

**controller 的狀態也要一起看。** CSTS.PP 是 1，表示它為了某件事（例如啟用韌體）暫時停止處理，這是正常的等待。CFS 是 1，表示已經嚴重錯誤（[[Q6]]）。RDY 是 0，命令本來就不會處理。

最後和其他命令比較也很有用。同一個 SQ 的其他命令都正常，問題多半在這一筆；整個 SQ 都沒動，看 queue；連 Admin 命令都不回，就是 controller 的問題。
--- confuse
SQHD 已經越過它，所以命令做完了 | 只表示被取走，完成要看它自己的 CQE
寫了 Doorbell，controller 就已經拿到命令 | 只表示通知了，什麼時候取走由 controller 決定
沒有中斷就是沒有 CQE | 中斷只是提醒，還可能被合併或延後，要看 Phase Tag
比較晚送的先完成了，所以前面那筆遺失了 | 完成的順序本來就不固定

=== 116
zh: 該等多久才算逾時？規格有沒有規定？
en: How long is too long? Does the specification say?
--- zh
規格沒有替一般命令訂統一的期限，要等多久由 Host 決定。

規格給的時間都有特定用途。例如 CAP.TO 和 CRTO，只用在等 controller 啟用或停用完成，不能拿來當讀寫命令的期限。

欄位的性質也不同：有的是最壞情況，有的只是預估。超過預估時間，不代表出錯。
--- en
The specification sets no general limit for ordinary commands. How long to wait is the host's decision.

The times it does give each serve one purpose. CAP.TO and CRTO, for example, apply only to waiting until the controller is enabled or disabled, and are not limits for reads or writes.

The fields also differ in kind. Some are worst cases and some only estimates, and passing an estimate does not mean something is wrong.
--- figures
B §3.1.4 F36 57 | CAP.TO | 只說 RDY 改變最多要等多久
B §3.5.4 111-112 | 整節 | 啟用時，三個時間欄位怎麼分工
B §3.6.1 114 | 提到 RTD3 Entry Latency 的那一段 | 關機建議至少等多久
B §5.2.14.2.1 F338 357-358 | MTFA、EDSTT | 啟用韌體最長要停多久、完整自我檢測大約多久
B §5.2.13.1.38 F312 317 | 三個 Estimated Time 欄位 | 清除大約要多久
B §5.2.2 183 | 說明用途的第二段 | 為什麼 AER 不要設逾時
N §4.1.3.3 F97 66 | TLER 欄位 | 讀寫出錯時，重試可以花多少時間
--- explain
規格不訂統一的期限，是因為命令之間差太多。讀一小塊資料可能不到一毫秒，Format 可能要很久，非同步事件的命令則本來就要一直等。所以先問「我在等什麼」，再找對應的欄位：

| 在等什麼 | 看哪個欄位 | 這個時間的性質 |
|---|---|---|
| controller 啟用完成 | CRTO；沒有支援時看 CAP.TO | 最壞情況，超過就不正常 |
| controller 停用完成 | CAP.TO | 最壞情況，超過就不正常 |
| 不重設就啟用韌體時的暫停 | MTFA | 最長時間，0 表示沒有說明 |
| 關機完成 | RTD3E | 通常的時間，建議至少等這麼久 |
| 完整的自我檢測 | EDSTT | 大約的時間，以 power state 0 為準 |
| 清除完成 | Sanitize Status log 的預估欄位 | 預估 |
| 讀寫出錯時的重試 | TLER | Host 自己設定的上限 |
| 一般讀寫命令 | 沒有 | Host 自己決定 |
| 非同步事件 | 沒有 | 不應該設逾時 |

「最壞情況」和「預估」的用法不同。超過最壞情況還沒好，可以當成異常來處理。超過預估時間，只能提醒 Host 去看看進度還有沒有在動，不能直接判定失敗。

另一個常見的誤會，是把「命令完成」和「工作完成」當成同一件事：

```draw 760 190 | 上排：一般命令，命令完成就是工作完成。下排：清除這類背景工作，命令很快完成，工作在背景繼續，之後才真正做完。
text 10 46 "一般命令" start strong
line 120 40 420 40 accent
text 270 30 "執行" middle
text 430 46 "命令完成，工作也完成" start
text 10 126 "背景工作" start strong
line 120 120 200 120 accent
text 160 110 "檢查" middle
line 200 120 560 120 dash
text 380 110 "命令已經完成，背景還在做" middle
text 570 126 "工作完成" start
text 200 162 "這裡收到 CQE" middle muted
line 200 144 200 124 arrow muted
text 560 162 "要看 Log 或通知" middle muted
line 560 144 560 124 arrow muted
caption 以 Sanitize 為例的示意圖，長度不代表實際時間。
```

清除和自我檢測都屬於下面這一種。命令的期限只用來等 CQE，背景工作要用各自的 Log 查進度（[[Q128]]）。

**TLER 和逾時不同。** 它限制的是 controller 發現讀寫出錯後，可以花多少時間重試，而且只用在有要求「限制重試」的命令。它不包括排隊和正常執行的時間，所以不能當成整筆命令的期限。
--- confuse
CAP.TO 就是命令的逾時時間 | 它只管 RDY 改變
超過預估時間還沒做完，就是不合規格 | 預估不是上限，先看進度有沒有在動
所有 Admin 命令可以用同一個期限 | Format 可能很久，AER 根本不設期限
Host 逾時之後，controller 會回一個逾時的 Status | 逾時是 Host 自己的計時，controller 並不知道

=== 107 109
zh: Abort 怎麼指定要中止的命令？一次可以送幾筆？
en: How does Abort name its target, and how many may be sent at once?
--- zh
用目標命令的 SQID 加 CID 指定。同時等待的 Abort 數量有上限，寫在 Identify 的 ACL 欄位，超過的可能得到 Abort Command Limit Exceeded。

Abort 本身也是一筆命令，有自己的 CID 和 CQE，要和目標分開記。

它是「請求」中止，不保證一定成功。要中止一大批命令，規格建議改用 Cancel，或刪除再重建 SQ。
--- en
By the SQID and CID of the target command. The number of Aborts waiting at once is limited by the ACL field in Identify, and an extra one may get Abort Command Limit Exceeded.

Abort is a command too, with its own CID and CQE. Keep it apart from its target.

It requests an abort and does not promise one. To stop a large number of commands, the specification suggests Cancel, or deleting and recreating the SQ.
--- figures
B §5.2.1 181 | 整頁 | Abort 的用途、數量限制，以及大量中止的建議
B §5.2.1 F147 182 | CID、SQID | 怎麼指定目標
B §5.2.1 F149 182 | 唯一的代碼 | 同時送太多時的 Status
B §5.2.14.2.1 F338 353 | ACL 欄位 | 同時可以有幾筆，建議至少支援幾筆
B §7.1 F647 566 | 兩種 Action | Cancel 可以中止一筆或一整個 queue
--- explain
Abort 是 Admin 命令，從 Admin Queue 送出，去中止另一個 queue 裡的命令。所以這裡有兩組編號，最容易弄混：

```draw 760 220 | Admin SQ 裡的 Abort 有自己的 CID；它的內容寫著目標的 SQID 和 CID，指向 I/O SQ 3 裡的一筆命令。
text 150 30 "Admin SQ" middle strong
box a 20 46 260 120 "" soft
text 150 74 "Abort 命令" middle strong
text 150 102 "自己的 CID：12" middle
text 150 136 "目標：SQID 3、CID 87" middle accent
line 280 132 486 110 arrow accent
text 610 30 "I/O SQ 3" middle strong
box b 490 46 240 32 "CID 86"
box c 490 86 240 32 "CID 87" accent
box d 490 126 240 32 "CID 88"
text 380 200 "Abort 的 CQE 用 CID 12，目標的 CQE 用 CID 87" middle muted
caption 編號是自行假設的例子。欄位依 Base 2.4 Figure 147。
```

CID 只在同一個 SQ 裡不重複，所以一定要連 SQID 一起給。目標也可以是 Admin Queue 的命令，例如收回一筆非同步事件的請求（[[Q91]]）。

**數量限制**算的是「同時還沒完成的 Abort」，不是累計送過幾筆。有一筆完成了，就可以再送下一筆。這個限制和 queue 的深度無關，Admin Queue 還有空位，也不代表可以一直送 Abort。超過時，規格說 controller「可以」回 Abort Command Limit Exceeded，並沒有要求一定要回。

要中止的命令很多時，有兩個更合適的方法：

| 方法 | 從哪裡送 | 一次能中止多少 |
|---|---|---|
| Abort | Admin Queue | 一筆 |
| Cancel | 目標所在的 I/O SQ | 一筆，或這個 SQ 裡的全部（可以只限某個 namespace） |
| 刪除 I/O SQ 再重建 | Admin Queue | 這個 SQ 裡的全部 |

Cancel 是選配的命令。它一定會處理的，只有 controller 在它之前已經取走的命令；還沒取走的，規格沒有要求處理。它自己也在同一個 SQ 裡排隊，所以 SQ 卡住時，可能也輪不到它。
--- confuse
只要給 CID 就能中止 | 不同 SQ 可能有相同的 CID，要加上 SQID
送出 Abort，目標就會停 | 只是請求，目標可能已經完成，或來不及停
ACL 是可以中止的命令總數 | 是同時可以等待的 Abort 數量
Cancel 可以中止 Admin 命令 | 不行，Admin 命令要用 Abort

=== 110 108 111
zh: Abort 成功完成，目標命令就一定停了嗎？
en: Once Abort completes successfully, has the target really stopped?
--- zh
不一定，要看 Abort 的 CQE 裡的 IANP。0 表示目標已經停下，之後不會再有任何作用。1 表示當下沒有中止，可能稍後才中止，也可能正常做完，甚至根本找不到。

IANP 是 1 時，最後的結果要看目標自己的 CQE。

停下來不等於沒做過。中止之前已經寫進去的資料，不會恢復原狀。
--- en
Not necessarily. Look at IANP in the CQE of the Abort. 0 means the target has stopped and will have no further effect. 1 means it was not aborted at that moment: it may be aborted later, may finish normally, or may not have been found at all.

When IANP is 1, the final result is in the target's own CQE.

Stopped does not mean never started. Data written before the abort is not put back.
--- figures
B §5.2.1 F148 182 | IANP 位元 | 當下有沒有中止，哪些情況算沒有
B §5.2.1.1 182 | 整節 | 立即中止必須保證什麼，什麼時候不能這樣做
B §5.2.1 181 | immediate 和 deferred abort 的說明 | 兩種中止的差別
B §5.2.1.2 182 | Figure 148 後面那一段 | 延後中止時，目標的 Status 是什麼
--- explain
Abort 送到的時候，目標可能在任何階段：還在排隊、正在執行，或已經做完。所以 Abort 的「成功」只表示這個請求處理完了，目標的情況要另外看：

```draw 760 330 | Abort 成功後看 IANP。0：目標已停止，之後不再有作用，目標的 Status 是 Command Abort Requested。1：看目標的 CQE，可能是 Command Abort Requested、正常的結果，或者早就完成了。
box a 10 20 220 64 "Abort 成功完成\nIANP 是多少？" soft
line 230 52 296 52 arrow accent
text 263 42 "0" middle
box b 300 20 450 64 "目標已經停下，之後不再有作用\nStatus 是 Command Abort Requested" accent
line 120 84 120 136 arrow accent
text 132 114 "1" start
box c 10 140 220 64 "當下沒有中止\n看目標自己的 CQE"
line 230 160 296 160 arrow accent
text 306 157 "Command Abort Requested" start strong
text 306 179 "稍後中止了" start muted
line 120 204 120 234 accent
line 120 234 296 234 arrow accent
text 306 231 "正常的結果" start strong
text 306 253 "來不及中止，命令做完了" start muted
line 120 234 120 298 accent
line 120 298 296 298 arrow accent
text 306 295 "之前就收過它的 CQE" start strong
text 306 317 "Abort 到達時，命令已經不在了" start muted
caption 依 Base 2.4 §5.2.1 整理。
```

**為什麼要分立即和延後？** 差別在 Host 能不能放心重用記憶體。立即中止有嚴格的條件：Abort 的 CQE 寫出來之後，目標不能再碰 Host 的記憶體，也不能再改變儲存媒體或任何狀態。做不到的時候，controller 就不可以回報立即中止。例如資料傳到一半、停不下來，就只能回 IANP 為 1。

所以 IANP 為 0，Host 就知道這筆命令不會再動它的資料。IANP 為 1，目標還可能繼續讀寫那塊記憶體，要等到目標的 CQE 才能重用。

**「找不到目標」不是錯誤。** Host 決定中止的同時，命令可能剛好完成。這種交錯很常見，規格用 IANP 為 1 表示，Abort 本身仍然是成功。

**中止不是復原。** 一筆寫入命令被中止時，可能一部分已經寫進去了。規格只保證「之後」不再有作用，沒有說會把做過的部分還原。要知道資料現在是什麼，只能重新讀取或重新寫入。
--- confuse
Abort 成功，表示目標已經中止 | 先看 IANP。1 表示當下沒有中止
IANP 是 1，表示目標永遠不會中止 | 可能稍後才中止，也可能正常完成
目標早就完成了，Abort 應該回錯誤 | 仍然可以成功，IANP 會是 1
中止的寫入命令，資料和寫之前一樣 | 可能已經寫了一部分

=== 112 312
zh: 送出 Abort 之後，會收到幾筆 CQE？順序是什麼？
en: How many CQEs follow an Abort, and in what order?
--- zh
正常是兩筆：Abort 一筆，目標一筆。SQID 加 CID 的組合不同，所以不是重複。

先後順序沒有規定。即使是立即中止，目標的 CQE 也可能比 Abort 的晚到。

同一筆命令只會完成一次。看到兩筆 CID 相同的 CQE，先確認是不是同一個 SQ，以及 CID 是否已經分給新的命令。
--- en
Normally two: one for the Abort and one for the target. The pair of SQID and CID differs, so they are not duplicates.

No order is fixed between them. Even with an immediate abort the target's CQE may arrive after that of the Abort.

A command completes only once. If two CQEs show the same CID, first check whether they belong to the same SQ and whether that CID has already gone to a newer command.
--- figures
B §5.2.1 181 | If an immediate abort is performed 那一段 | 兩筆 CQE 的順序可以任意
B §4.2.1 F99 145 | CID 欄位 | 用什麼組合認出是哪一筆命令
B §3.4.5 105 | 不再 outstanding 的條件 | 哪些情況可以確定命令已經結束
--- explain
Abort 走 Admin Queue，目標多半在某個 I/O queue。兩個 queue 的 CQE 寫在不同的地方，Host 也可能用不同的程序處理，所以先看到哪一筆都有可能：

```draw 760 250 | 兩種都合法的時間順序。上排：目標的 CQE 先到，Abort 的後到。下排：Abort 的 CQE 先到且 IANP 為 0，目標的 CQE 後到。
text 10 34 "順序一" start strong
line 90 70 740 70 muted arrow
box a 130 50 150 40 "送出 Abort"
box b 330 50 170 40 "目標的 CQE" accent
box c 550 50 170 40 "Abort 的 CQE" soft
text 10 144 "順序二" start strong
line 90 180 740 180 muted arrow
box d 130 160 150 40 "送出 Abort"
box e 330 160 170 40 "Abort 的 CQE" soft
box f 550 160 170 40 "目標的 CQE" accent
text 415 226 "IANP 為 0 時，目標在這之後不能再有其他作用" middle muted
caption 依 Base 2.4 §5.2.1 整理。
```

順序二看起來奇怪：Abort 都說中止了，目標才回報。其實不矛盾。規格要求的是目標在 Abort 完成之後不再有任何作用，唯一的例外就是寫它自己的 CQE。

這會影響 Host 怎麼管理 CID。收到 Abort 成功而且 IANP 為 0，規格就把目標當成已經結束，它不會再做任何事。但是它自己的 CQE 可能還沒寫到 CQ。如果這時馬上把同一個 CID 給新的命令，稍後到的 CQE 就會被當成新命令的結果。比較安全的做法，是等目標自己的 CQE 到了，才重新使用那個 CID。

看到疑似重複的完成時，這樣分辨：

| 看到的情況 | 判斷 |
|---|---|
| 一筆是 Abort 的 CID，一筆是目標的 | 正常，是兩筆不同的命令 |
| CID 相同，SQID 不同 | 正常，不同 SQ 可以用相同的 CID |
| SQID 和 CID 都相同，中間這個 CID 分配過新的命令 | 第二筆可能是新命令的，也可能是舊命令晚到 |
| SQID 和 CID 都相同，中間沒有重新分配 | 先確認 Phase Tag 判斷正確，不是把舊的內容又讀了一次 |

前三種都不是 controller 的問題。最後一種排除 Host 重複讀取之後，才值得懷疑 controller 寫了兩次。
--- confuse
Abort 的 CQE 一定最後才到 | 兩種順序都可以
收到兩筆 CQE，就是目標完成了兩次 | 一筆是 Abort 自己的
目標中止了，就不會有 CQE | 中止的命令也會有 CQE，Status 是 Command Abort Requested
IANP 為 0，就可以馬上重用那個 CID | 目標的 CQE 可能還沒到，等它到了比較安全

=== 113 114
zh: 命令逾時之後，有哪些恢復方法？要照順序做嗎？
en: After a timeout, what can be done to recover, and is there a fixed order?
--- zh
由小到大有：Abort 一筆命令、刪除並重建 queue、Controller Reset、NVM Subsystem Reset。規格沒有規定一定要從第一個做起。

選擇的原則是：用還能運作的部分，處理壞掉的部分。一筆命令太慢，用 Abort；queue 不動，重建 queue；Admin Queue 也沒有回應，前兩種都送不出去，就要重設。

Abort 自己也逾時，不要一直重送，要改用重設。
--- en
From small to large: Abort one command, delete and recreate the queue, Controller Reset, and NVM Subsystem Reset. The specification does not require starting with the first.

The principle is to use what still works on what is broken. For one slow command use Abort, and for a stuck queue recreate it. If the Admin Queue does not answer either, neither of those can be sent and a reset is needed.

If Abort itself times out, do not keep sending more. Move on to a reset.
--- figures
B §9.1 825 | 第一、二段 | 什麼時候重建 queue，什麼時候重設 controller
B §3.3.1.3 90 | 整節 | 怎麼中止一整個 SQ 的命令
B §3.7.3 124 | 整節 | 重建 queue 的正確順序
B §9.5 826 | 第二段以後 | 逾時後先看 CFS，Controller Reset 沒用再擴大
B §3.7.2 122 | 列出的動作 | Controller Reset 會清掉哪些東西
--- explain
每種方法都需要某個部分還能運作，這也決定了什麼時候不能用它：

| 方法 | 影響誰 | 要靠什麼 | 怎麼知道做完了 |
|---|---|---|---|
| Abort | 一筆命令 | Admin Queue | Abort 的 CQE 和目標的 CQE |
| 刪除並重建 SQ | 這個 SQ 的所有命令 | Admin Queue | 刪除命令的 CQE |
| Controller Reset | 這個 controller 的所有命令和 queue | 能讀寫 Register | CSTS.RDY 變成 0 |
| NVM Subsystem Reset | 整個 subsystem 或 domain | 能寫 Register，而且有支援 | 每個 controller 重新初始化 |

前兩種都要從 Admin Queue 送命令。所以先判斷 Admin Queue 還有沒有回應，就能省下很多無效的嘗試：

```draw 760 310 | 先讀 CFS。CFS 為 1 或 Admin Queue 沒有回應，直接 Controller Reset，沒用再考慮 NVM Subsystem Reset。Admin Queue 有回應時，只有一筆慢就 Abort，整個 queue 不動就刪除重建。
box a 10 20 230 64 "CFS 是 1？\nAdmin Queue 沒有回應？" soft
line 240 52 306 52 arrow accent
text 273 42 "是" middle
box b 310 20 190 64 "Controller Reset" accent
line 500 52 556 52 arrow accent
text 528 42 "沒用" middle
box c 560 20 190 64 "NVM Subsystem Reset\n（要有支援）"
line 125 84 125 146 arrow accent
text 137 120 "都不是" start
box d 10 150 230 64 "只有一筆命令太慢？"
line 240 182 306 182 arrow accent
text 273 172 "是" middle
box e 310 150 190 64 "Abort"
line 125 214 125 236 arrow accent
box f 10 240 230 64 "整個 queue 都不動？"
line 240 272 306 272 arrow accent
text 273 262 "是" middle
box g 310 240 190 64 "刪除並重建 queue"
line 500 182 560 182
line 500 272 560 272
line 560 272 560 118
line 560 118 405 118
line 405 118 405 88 arrow
text 572 188 "送了也沒有回應，" start muted
text 572 210 "就改用重設" start muted
caption 依 Base 2.4 §9.1、§9.5 和 §3.7.3 整理的選擇方式，規格沒有規定這個順序。
```

**Abort 也逾時代表什麼？** 這時知道的事變多了：不只那筆命令有問題，Admin Queue 可能也不通了。再送更多 Abort，會超過同時等待的上限，也得不到新的資訊。規格對類似的情況說得很清楚：刪除 queue 的命令沒有回覆，就應該重設整個 controller。

**刪除 queue 有順序。** 要先刪 SQ 再刪 CQ，重建時相反，先建 CQ 再建 SQ。因為 SQ 的結果要寫到 CQ，不能讓 SQ 找不到對應的 CQ。

**重設的代價。** Controller Reset 會刪掉所有 I/O queue，其他正常的命令也一起中斷，之後要重新初始化。但是它不會停掉已經在背景進行的清除（[[Q130]]）。重設之後，哪些命令可以重送，見 [[Q115]]。
--- confuse
一定要先 Abort，再重建 queue，最後才重設 | 規格沒有規定順序，看哪一部分還能運作
Abort 沒有回應，就再送一次 | Admin Queue 可能不通了，改用重設
只要逾時就重設 controller | 範圍太大，會中斷其他正常的命令
重設之後，背景的清除也會停 | 清除會繼續進行

=== 115
zh: 重設之後，還沒完成的命令怎麼辦？可以直接重送嗎？
en: After a reset, what becomes of unfinished commands, and may they be sent again?
--- zh
CSTS.RDY 變成 0 之後，舊的命令不會再處理，也不用再等它們的 CQE。但 Host 不知道它們做了多少，重設也不會把做過的部分還原。

能不能重送看命令的性質。讀取可以。寫入要先確定舊的那筆不會再有作用。建立 namespace 這類命令，重送可能多做一次，要先查清楚。

背景的清除不受影響，要另外查進度。
--- en
Once CSTS.RDY is 0, old commands are no longer processed, and no CQE for them need be awaited. The host does not know how far they got, though, and a reset does not undo what was done.

Whether to resend depends on the command. A read may be repeated. A write may be repeated once the old one can have no further effect. A command such as creating a namespace may act twice, so check first.

A sanitize in the background is not affected. Look up its progress separately.
--- figures
B §3.7.2 122-123 | 列出的動作，以及 To continue 之後 | 重設做了什麼，之後要重新做什麼
B §3.4.5 105 | 不再 outstanding 的條件 | 為什麼讀到 RDY 為 0 就能確定命令結束
B §9.6.3 829-831 | 三種重試分類 | 哪些命令可以馬上重送，哪些要先等
B §B.6.1 F891 838-839 | 整張圖 | 太早重送寫入，舊資料怎麼蓋掉新資料
--- explain
重設像一條分界線。之前送出的命令都結束了，不管有沒有收到 CQE；之後用的都是新的 queue、新的命令。舊 CQ 的記憶體裡可能還看得到以前的內容，但那些已經不代表任何結果。

「結束」不等於「沒做」。一筆寫入可能完全沒開始、做了一半，或全部做完只差回報，Host 分不出來。所以規格用「重送會不會造成傷害」把命令分成三類：

| 類別 | 特點 | 例子 | 什麼時候可以重送 |
|---|---|---|---|
| Unrestricted Retry | 重做結果一樣，而且不改變資料和狀態（統計數字不算） | 讀取 | 馬上可以 |
| Delayed Retry | 重做結果一樣，但會改變資料或狀態 | 寫入 | 確定舊的那筆不會再有作用之後 |
| State-Dependent Retry | 重做的結果可能不同，或會影響其他 Host | 建立 namespace | 先查清楚原本做到哪裡，再決定 |

**寫入為什麼要等？** 下面是規格舉的例子。Host 和第一個 controller 失去聯繫，就馬上改由第二個 controller 重送：

```draw 760 250 | 時間由左到右。寫入 A 送給 controller 1 後失聯；Host 馬上向 controller 2 重送寫入 A，成功；接著寫入 B，成功；最後 controller 1 裡的舊寫入 A 才生效，資料變回 A。
text 10 54 "controller 1" start strong
text 10 154 "controller 2" start strong
line 120 50 740 50 muted arrow
line 120 150 740 150 muted arrow
box a 130 30 110 40 "寫入 A" dash
text 250 44 "沒有回覆" start muted
box b 280 130 110 40 "重送 A"
box c 430 130 110 40 "寫入 B" soft
box d 600 30 130 40 "舊的 A 生效" accent
line 665 70 665 190 arrow accent
text 665 214 "資料變回 A，B 不見了" middle accent
caption 依 Base 2.4 Figure 891 改畫。
```

同樣的內容寫兩次本來沒有關係，問題出在舊的那一筆還活著，在新資料之後才生效。所以重點是先確定舊的不會再動。

在 PCIe 上，讀到 CSTS.RDY 為 0 就能確定這件事，因為 controller 要先停下所有命令，才會把 RDY 變成 0。如果連 Register 都讀不到，例如 link 斷了，就不能用這個方法，規格在 §9.6 另外說明要等多久。

**背景工作不算在內。** Sanitize 的命令很早就完成了，真正的清除在背景進行，會跨過重設繼續做（[[Q130]]）。非同步事件的請求則相反：重設時全部取消，而且不會有 CQE，要重新送。
--- confuse
重設後，舊命令都會收到失敗的 CQE | 可能完全沒有 CQE
重設之後，沒完成的寫入等於沒寫 | 可能已經寫了一部分或全部
寫入同樣的資料，什麼時候重送都安全 | 舊的那筆可能還沒停，會蓋掉之後的新資料
命令沒有 CQE，就當作失敗再做一次 | 建立 namespace 這類命令，重做會多出一個
