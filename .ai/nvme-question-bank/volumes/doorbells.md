slug: doorbells
zh: Doorbell、Phase Tag 與 CQ 滿載
en: Doorbells, the Phase Tag and a full CQ
intro-zh: queue 放在 Host 的記憶體裡，Host 和 controller 各自往前走，誰也看不到對方走到哪裡。這一冊講雙方怎麼互相通知：Host 用 Doorbell，controller 用 CQE 裡的欄位。接著看 queue 繞回開頭時怎麼分辨新舊，CQ 滿了會怎樣，以及寫錯 Doorbell 的後果。
intro-en: Queues live in host memory. The host and the controller each move along them, and neither can see where the other is. This volume covers how they tell each other, the host through doorbells and the controller through fields in the CQE. It then covers telling new entries from old after a wrap, what a full CQ does, and what a wrong doorbell write leads to.

=== 22
zh: SQ 和 CQ 的 Doorbell 各在什麼時候寫？
en: When does the host write the SQ doorbell and the CQ doorbell?
--- zh
放好新命令之後，寫 SQ Tail Doorbell；處理完結果之後，寫 CQ Head Doorbell。

controller 看不到 Host 走到哪裡。SQ Tail 告訴它有新命令，CQ Head 告訴它哪些格子可以再用。

Doorbell 寫的是新的位置，不是增加了幾筆。寫一次可以涵蓋好幾筆命令或結果。
--- en
After placing new commands, the host writes the SQ Tail Doorbell. After handling results, it writes the CQ Head Doorbell.

The controller cannot see how far the host has got. SQ Tail tells it that new commands exist, and CQ Head tells it which slots are free again.

A doorbell takes the new position, not the number added. One write can cover several commands or results.
--- figures
B §3.3.1 89-90 | Queue Usage 那一段 | 命令和結果什麼時候算提交、什麼時候算處理完
P §3.1.2 F5 10 | SQT 欄位 | SQ Doorbell 填的是新的 Tail 位置
P §3.1.2 F6 10-11 | CQH 欄位 | CQ Doorbell 填的是新的 Head 位置
B §4.2.1 F98 144 | SQHD 欄位 | controller 怎麼回報 SQ 的進度
--- explain
每個 queue 都有兩個位置：Tail 是放的人走到哪裡，Head 是取的人走到哪裡。SQ 由 Host 放、controller 取；CQ 剛好相反。所以一共有四個位置，各由一方移動，另一方需要有辦法知道：

| 位置 | 誰在移動 | 另一方怎麼知道 |
|---|---|---|
| SQ Tail | Host 放入命令 | Host 寫 SQ Tail Doorbell |
| SQ Head | controller 取走命令 | 看 CQE 裡的 SQHD |
| CQ Tail | controller 放入結果 | 看 CQE 裡的 Phase Tag |
| CQ Head | Host 處理完結果 | Host 寫 CQ Head Doorbell |

從表中可以看出規律：Host 移動的位置，用 Doorbell 通知；controller 移動的位置，用 CQE 通知。

```draw 760 210 | Host 放好命令後寫 SQ Tail Doorbell，controller 取走命令處理，把結果放進 CQ，Host 處理完結果後寫 CQ Head Doorbell。
box a 10 50 160 70 "放好命令\n在 SQ 裡"
line 170 85 196 85 arrow accent
box b 200 50 160 70 "寫 SQ Tail\nDoorbell" accent
line 360 85 386 85 arrow accent
box c 390 50 160 70 "controller 處理\n把結果放進 CQ" soft
line 550 85 576 85 arrow accent
box d 580 50 170 70 "Host 處理結果後\n寫 CQ Head Doorbell" accent
text 280 150 "有新命令了" middle muted
text 665 150 "這些格子可以再用了" middle muted
caption 依 Base 2.4 §3.3.1 和 PCIe Transport 1.4 Figure 5、Figure 6 整理。
```

順序不能顛倒。SQ Doorbell 一寫，controller 就可能立刻來取，所以命令要先完整放好。CQ Doorbell 一寫，controller 就可能把新結果寫進那些格子，所以舊結果要先讀完。
--- confuse
Doorbell 填的是新增了幾筆 | 填的是新的位置。controller 用新舊兩個位置的差，算出增加了幾筆
每放一筆命令就要寫一次 | 可以放好幾筆再寫一次，新的位置會涵蓋它們
讀 Doorbell 可以知道目前的位置 | 規格說 Host 不應該讀，讀到什麼由廠商決定
寫 CQ Doorbell 是在告訴 controller「命令成功了」 | 它只表示這些格子可以重新使用，和命令成敗無關

=== 24
zh: 每個 queue 的 Doorbell 放在哪裡？
en: Where is each queue's doorbell?
--- zh
Doorbell 從固定的起點開始排列，同一個編號的 SQ 在前、CQ 在後，再接下一個編號。相鄰兩個的間隔由 CAP.DSTRD 決定。

每個 queue 有自己的 Doorbell，所以寫入的位置就已經說明是哪個 queue，內容只需要放新的位置。

DSTRD 只改變間隔，不改變每個 Doorbell 的大小。
--- en
Doorbells start at a fixed point. For each number the SQ's comes first and the CQ's second, followed by the next number. CAP.DSTRD sets the spacing between neighbours.

Every queue has its own doorbell, so the place written already says which queue is meant and the value only carries the new position.

DSTRD changes the spacing, not the size of a doorbell.
--- figures
P §3.1.2 F4 9-10 | 各個 Doorbell 的 Start 欄 | 排列順序和位置的規律
B §3.1.4 F36 57 | DSTRD 欄位 | 相鄰 Doorbell 的間隔
B §8.2.3 744 | 整節 | 為什麼需要可以調整的間隔
--- explain
把 Figure 4 的前幾列畫出來，規律就很清楚：

```draw 760 190 | Doorbell 依序排列：SQ 0 Tail、CQ 0 Head、SQ 1 Tail、CQ 1 Head、SQ 2 Tail、CQ 2 Head，相鄰兩個的間隔都相同，由 CAP.DSTRD 決定。
box a 10 40 112 60 "SQ 0\nTail" soft
box b 136 40 112 60 "CQ 0\nHead"
box c 262 40 112 60 "SQ 1\nTail" soft
box d 388 40 112 60 "CQ 1\nHead"
box e 514 40 112 60 "SQ 2\nTail" soft
box f 640 40 112 60 "CQ 2\nHead"
text 129 24 "Admin Queue" middle muted
text 444 24 "I/O queue，依編號往後排" middle muted
line 10 125 136 125 accent
line 10 117 10 133 accent
line 136 117 136 133 accent
text 73 156 "間隔由 CAP.DSTRD 決定" start accent
caption 依 PCIe Transport 1.4 Figure 4 繪製。
```

要找某個 queue 的 Doorbell，只需要三件事：queue 的編號、是 SQ 還是 CQ、間隔多大。編號 0 固定是 Admin Queue，所以它的 Doorbell 永遠在最前面。

間隔為什麼可以調整？§8.2.3 說明這是為了用軟體模擬的 controller。模擬程式要隨時留意有沒有人寫 Doorbell，把它們分散到不同的 cache line，監看起來比較有效率。真正的硬體通常不需要，規格預期的值是最緊密的排列。
--- confuse
SQ 和 CQ 的 Doorbell 各排成一區 | 它們交錯排列：SQ 0、CQ 0、SQ 1、CQ 1
DSTRD 越大，Doorbell 就越大 | 每個 Doorbell 的大小固定，變的是中間的空隙
DSTRD=0 表示沒有間隔資訊 | 0 代表一個接一個緊密排列，也是規格預期硬體使用的值
SQ 配的 CQ 編號不同時，要寫在一起 | 各寫各的。SQ 用自己的編號，CQ 也用自己的編號

=== 26 27
zh: queue 繞回開頭之後，Host 怎麼分辨新舊結果？
en: After a queue wraps, how does the host tell new results from old?
--- zh
看 CQE 的 Phase Tag。controller 每繞一圈就把它反過來，第一圈放 1、第二圈放 0，Host 只要知道這一圈該看到哪個值。

CQ 的格子會重複使用，舊結果還留在記憶體裡。沒有這個標記，Host 分不出那是剛放進來的，還是上一圈留下的。CQE 如果分幾次寫，Phase Tag 一定在最後一次寫入才更新，所以看到新的值，整筆結果就已經寫好。

「新的結果」不是固定等於 1，要看目前是第幾圈。
--- en
It looks at the Phase Tag in the CQE. The controller flips it on every lap, 1 on the first and 0 on the second, and the host only needs to know which value this lap uses.

CQ slots are reused and old results stay in memory. Without the mark, the host could not tell a fresh result from one left by the previous lap. If a CQE is built in several writes, the Phase Tag is updated in the final write, so a new value means the whole result is there.

A new result is not always marked 1. It depends on the lap.
--- figures
B §4.2.4 155-156 | Phase Tag 的規則 | 一開始要清成 0，之後每繞一圈反過來
B §4.2.4 F109 156-157 | 各個時間點的 P 值 | 同一格在不同圈的變化
B §3.3.1 89 | Tail 和 Head 的 roll to zero | 走到最後一格之後回到第一格
B §4.2.1 F99 145 | P 欄位 | Phase Tag 放在 CQE 的哪裡
B §4.2.1 144 | 開頭的說明文字 | CQE 分幾次寫入時，Phase Tag 什麼時候更新
--- explain
Host 不知道 controller 放到哪一格，因為 CQ Tail 只有 controller 自己知道。它能做的，是看下一格的內容有沒有更新。難處在於格子會重複使用，裡面永遠有東西，空白不會自己出現。

Phase Tag 解決的就是這件事。以四格的 CQ 為例：

```draw 760 300 | 四格 CQ 的 Phase Tag 變化。開始時全部是 0。第一圈放入三個結果，前三格變成 1。第二圈再放一個，第一格變成 0，其餘保持上一圈的 1。
text 10 56 "開始" start strong
box a0 170 25 110 50 "0" dash
box a1 290 25 110 50 "0" dash
box a2 410 25 110 50 "0" dash
box a3 530 25 110 50 "0" dash
text 10 146 "第一圈" start strong
box b0 170 115 110 50 "1" soft
box b1 290 115 110 50 "1" soft
box b2 410 115 110 50 "1" soft
box b3 530 115 110 50 "0" dash
text 655 146 "1 是新的" start accent
text 10 236 "第二圈" start strong
box c0 170 205 110 50 "0" soft
box c1 290 205 110 50 "1"
box c2 410 205 110 50 "1"
box c3 530 205 110 50 "1"
text 655 236 "0 是新的" start accent
caption 依 Base 2.4 Figure 109 的規則，改用四格繪製。第二圈的後三格是上一圈留下的舊結果。
```

第一圈時，Host 看到 1 就知道是新的，看到 0 就停下來等。繞回第一格後規則反過來，0 才是新的，留在後面的 1 都是舊的。Host 走到最後一格再回頭時，把自己期待的值也反過來，就能一直跟上。

這套方法有一個前提：一開始每一格都要是 0。否則記憶體裡剛好有個 1，Host 就會把它當成第一圈的新結果。所以建立 I/O CQ 之前、啟用 controller 之前，都要先把 Phase Tag 清成 0。重設之後也一樣，見 [[Q9]]。

還有一個細節：CQE 有好幾個欄位，controller 可能分幾次寫完。規格要求 Phase Tag 在最後一次寫入時才更新。這樣 Host 一看到新的值，就能確定其他欄位也已經寫好，不會讀到半筆結果。

SQ 不需要這種標記，因為 Host 會用 Doorbell 直接告訴 controller 走到哪裡。
--- confuse
Phase Tag 是 1 就是新的結果 | 只有第一圈是這樣。每繞一圈，代表「新」的值就反過來
Host 讀完結果後，要把 Phase Tag 清掉 | 不用。下一圈 controller 寫入時會自己反過來
寫 CQ Head Doorbell 會改變 Phase Tag | 兩者無關。Doorbell 只告訴 controller 哪些格子可以再用
Phase Tag 表示命令成功 | 它只表示這一格是新的，成敗要看同一個 CQE 的 Status

=== 28 29 40
zh: CQ 滿了會怎樣？之後怎麼恢復？
en: What happens when a CQ is full, and how does it recover?
--- zh
controller 不能再放結果，也可以暫停處理用到這個 CQ 的 SQ。Host 處理掉一些結果並寫 CQ Head Doorbell 之後，它就能繼續。

結果一定要有地方放。格子還沒空出來就寫進去，會蓋掉 Host 還沒讀的結果。

CQ 滿了不是錯誤，結果只是晚一點才出現，不會因此消失。用其他 CQ 的 SQ 不受影響。
--- en
The controller may not post further results and may pause the SQs that use this CQ. It can continue once the host has handled some results and written the CQ Head Doorbell.

Every result needs a place. Writing before a slot is free would overwrite results the host has not read.

A full CQ is not an error. Results appear later but are not lost. SQs that use other CQs are unaffected.
--- figures
B §3.3.1 90 | Completion Queue Flow Control 那一段 | CQ 沒有空位時，controller 可以做什麼、不可以做什麼
B §3.3.1 F74 91 | Head 和 Tail 的位置 | 怎樣算滿
P §3.1.2 F6 10-11 | CQH 欄位 | Host 怎麼告訴 controller 有空位了
B §5.2.14.2.1 F338 370 | MAXCMD 欄位 | 一個 queue 同時處理的命令上限
--- explain
CQ 會滿，通常是 Host 讀得比 controller 放得慢，或是幾個 SQ 一起用一個比較短的 CQ。這時 controller 手上可能已經有做完的命令，卻沒有地方回報。

```draw 760 240 | CQ 滿了以後，controller 停止放入結果，也可能暫停相關的 SQ。Host 讀取結果並寫 CQ Head Doorbell，空出格子，controller 就繼續放入結果。
box a 10 40 210 70 "CQ 沒有空位\ncontroller 不能放結果"
line 220 75 270 75 arrow accent
box b 274 40 210 70 "Host 讀取並處理\n已有的結果"
line 484 75 534 75 arrow accent
box c 538 40 210 70 "寫 CQ Head Doorbell\n空出格子" accent
line 643 110 643 180 accent
line 643 180 115 180 accent
line 115 180 115 114 arrow accent
text 379 170 "controller 可以繼續放結果" middle
caption 依 Base 2.4 §3.3.1 的 Completion Queue Flow Control 整理。
```

規格對兩件事的要求不一樣。不能把結果放進滿的 CQ，用的是 shall，一定要遵守；暫停處理相關的 SQ，用的是 may，由 controller 自己決定。另外，用其他 CQ 的 SQ 必須繼續處理，不能因為一個 CQ 滿了就全部停下來。

恢復不需要特別的命令。Host 只要照平常的方式讀取結果、更新 CQ Head Doorbell，controller 看到有空格就會接著做。之前沒放進去的結果也會在這時出現。

Host 也可以事先避免這種情況。Identify Controller 的 MAXCMD 說明 controller 對一個 queue 最多同時處理幾筆命令，規格建議 Host 參考它來決定 CQ 的長度。這個欄位在 PCIe 上是選配，值為 0 表示沒有提供。

從 Host 的角度看，CQ 滿了很像命令逾時：送出去的命令遲遲沒有結果。所以看到一個 CQ 上的命令全部沒有回應時，也要想到是不是 Host 自己沒有把結果讀走。
--- confuse
CQ 滿了，命令會失敗 | 不會。命令可能已經做完，只是結果還沒地方放
CQ 滿了，整個 controller 都會停 | 只有用到這個 CQ 的 SQ 可能暫停
把結果讀出來，CQ 就有空位了 | 還要寫 CQ Head Doorbell。controller 看不到 Host 讀了沒有
SQ 滿和 CQ 滿是同一種情況 | SQ 滿要由 Host 自己停下，不能再放命令；CQ 滿是 controller 要停下

=== 23 25
zh: Doorbell 寫錯值或寫錯 queue，會怎樣？
en: What happens when a doorbell gets a wrong value or the wrong queue?
--- zh
規格分成兩種：queue 存在但值不合理，是 Invalid Doorbell Write Value；寫到沒有建立的 queue，是 Write to Invalid Doorbell Register。

寫 Doorbell 沒有自己的 CQE，controller 只能用非同步事件回報，前提是 Host 先送過 Asynchronous Event Request。

沒收到事件，不代表寫對了。PCIe 規格說，寫不存在的 Doorbell，結果是 undefined。
--- en
The specification separates two cases. An unreasonable value for an existing queue is Invalid Doorbell Write Value. A write for a queue that was never created is Write to Invalid Doorbell Register.

A doorbell write has no CQE of its own, so the controller can only report it as an asynchronous event, and only if the host has an Asynchronous Event Request waiting.

Receiving no event does not prove the write was right. The PCIe specification calls writing a doorbell that does not exist undefined.
--- figures
B §5.2.2 F153 185 | 前兩個事件的說明 | 兩種錯誤各包括哪些情況
B §3.3.1 89 | 寫入無效值的那一段 | 怎麼回報，之後 queue 要怎麼處理
P §3.1.2 10 | 兩種 Doorbell 的說明文字 | 寫到不存在的 Doorbell，結果是 undefined
--- explain
controller 收到一個 Doorbell 值，會拿它和上一次的位置比較。Figure 153 列出幾種明顯不合理的情況：

| 寫了什麼 | 為什麼不合理 |
|---|---|
| 超出 queue 範圍的位置 | 那一格根本不存在 |
| 和上一次相同的值 | 沒有任何東西增加或減少 |
| 一次增加的命令比空位還多 | 會蓋掉還沒取走的命令 |
| SQ 已經滿了還往前 | 沒有空位可以放新命令 |
| CQ 是空的還往前 | 沒有結果可以處理 |

看起來「倒退」的值不一定有錯。queue 會繞回開頭，位置從最後一格回到第一格，數字變小是正常的。controller 要把繞圈算進去，再判斷增加了幾筆。

```draw 760 170 | 判斷流程：queue 沒有建立，屬於 Write to Invalid Doorbell Register；queue 存在但值不合理，屬於 Invalid Doorbell Write Value；都沒問題才是正常更新。
box a 10 40 220 76 "這個 queue 建立了嗎？"
line 230 78 266 78 arrow accent
text 248 66 "有" middle
box b 270 40 220 76 "新位置合理嗎？\n（要考慮繞圈）"
line 490 78 526 78 arrow accent
text 508 66 "合理" middle
box c 530 40 220 76 "正常更新位置" soft
text 120 146 "沒有：Invalid Doorbell Register" middle muted
text 380 146 "不合理：Invalid Doorbell Write Value" middle muted
caption 依 Base 2.4 Figure 153 整理。
```

發生 Invalid Doorbell Write Value 之後，雙方對位置的認知已經對不上，這個 queue 不能再照常使用。規格的處理方式是由 Host 刪除再重新建立。如果出錯的是 SQ，controller 可以把之前取走的命令做完，但不會再取新的命令。

還有兩種時機也不該寫 I/O queue 的 Doorbell：queue 刪除之後，以及 controller 停用之後。這兩種情況下 I/O queue 都已經不存在，等於寫到沒有建立的 queue。
--- confuse
寫錯了會得到錯誤 Status | 寫 Doorbell 不是命令，沒有自己的 CQE。能收到的是非同步事件
值比上次小，一定是錯的 | 繞回開頭時，值本來就會變小
重寫一次相同的值可以當作提醒 | 不行。相同的值也列在無效的原因裡
沒有事件，就表示寫入正常 | 沒有等待中的 AER 就不會有事件。寫到不存在的 queue，結果也是 undefined
