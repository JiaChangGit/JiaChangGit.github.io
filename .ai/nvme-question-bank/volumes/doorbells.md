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
--- answer
放好新命令之後，寫 SQ Tail Doorbell；處理完結果之後，寫 CQ Head Doorbell。前者告訴 controller 有新命令，後者告訴它哪些格子可以再用。

Doorbell 寫的是新的位置，不是增加了幾筆，所以寫一次可以涵蓋好幾筆。寫之前，命令要已經完整放好，舊結果也要已經讀完。
--- figures
B §3.3.1 89-90 | Queue Usage 那一段 | 命令和結果什麼時候算提交、什麼時候算處理完
P §3.1.2 F5 10 | SQT 欄位 | SQ Doorbell 填的是新的 Tail 位置
P §3.1.2 F6 10-11 | CQH 欄位 | CQ Doorbell 填的是新的 Head 位置
B §4.2.1 F98 144 | SQHD 欄位 | controller 怎麼回報 SQ 的進度
--- explain
命令明明放進 SQ 了，controller 卻沒有動作；結果也處理完了，controller 卻一直沒有再放新的。兩種情況的原因相同：對方看不到你走到哪裡。一筆命令來回，Host 要通知兩次：

```draw 760 210 | Host 放好命令後寫 SQ Tail Doorbell，controller 取走命令處理，把結果放進 CQ，Host 處理完結果後寫 CQ Head Doorbell。
box a 10 50 160 70 "① 放好命令\n在 SQ 裡"
line 170 85 196 85 arrow accent
box b 200 50 160 70 "② 寫 SQ Tail\nDoorbell" accent
line 360 85 386 85 arrow accent
box c 390 50 160 70 "③ controller 處理\n把結果放進 CQ" soft
line 550 85 576 85 arrow accent
box d 580 50 170 70 "④ Host 處理結果後\n寫 CQ Head Doorbell" accent
text 280 150 "有新命令了" middle muted
text 665 150 "這些格子可以再用了" middle muted
caption 依 Base 2.4 §3.3.1 和 PCIe Transport 1.4 Figure 5、Figure 6 整理。
```

① 命令先完整放好。② 一寫 SQ Tail Doorbell，controller 就可能立刻來取，所以順序不能顛倒。③ controller 把結果放進 CQ。④ Host 讀完結果才寫 CQ Head Doorbell，因為 controller 可能馬上把新結果寫進那些格子。

一共有四個位置需要互相知道：

| 位置 | 誰在移動 | 另一方怎麼知道 |
|---|---|---|
| SQ Tail | Host 放入命令 | Host 寫 SQ Tail Doorbell |
| SQ Head | controller 取走命令 | 看 CQE 裡的 SQHD |
| CQ Tail | controller 放入結果 | 看 CQE 裡的 Phase Tag |
| CQ Head | Host 處理完結果 | Host 寫 CQ Head Doorbell |

規律很簡單：Host 移動的位置，用 Doorbell 通知；controller 移動的位置，寫在 CQE 裡。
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
--- answer
Doorbell 從固定的起點開始排列：同一個編號的 SQ 在前、CQ 在後，再接下一個編號。編號 0 是 Admin Queue，排在最前面。相鄰兩個的間隔由 CAP.DSTRD 決定。

每個 queue 有自己的 Doorbell，所以寫入的位置就已經說明是哪個 queue，內容只需要放新的位置。
--- figures
P §3.1.2 F4 9-10 | 各個 Doorbell 的 Start 欄 | 排列順序和位置的規律
B §3.1.4 F36 57 | DSTRD 欄位 | 相鄰 Doorbell 的間隔
B §8.2.3 744 | 整節 | 為什麼需要可以調整的間隔
--- explain
分析匯流排記錄時，看到 Host 寫了一個 Doorbell，要判斷它屬於哪個 queue。把 Figure 4 的前幾列畫出來，就能看出規律：

```draw 760 190 | Doorbell 依序排列：SQ 0 Tail、CQ 0 Head、SQ 1 Tail、CQ 1 Head、SQ 2 Tail、CQ 2 Head，相鄰兩個的間隔都相同，由 CAP.DSTRD 決定。
box a 10 40 112 60 "SQ 0\nTail" soft
box b 136 40 112 60 "CQ 0\nHead"
box c 262 40 112 60 "SQ 1\nTail" soft
box d 388 40 112 60 "CQ 1\nHead"
box e 514 40 112 60 "SQ 2\nTail" soft
box f 640 40 112 60 "CQ 2\nHead"
text 129 24 "① Admin Queue 在最前面" middle muted
text 444 24 "② I/O queue，依編號往後排" middle muted
line 10 125 136 125 accent
line 10 117 10 133 accent
line 136 117 136 133 accent
text 73 156 "③ 間隔由 CAP.DSTRD 決定" start accent
caption 依 PCIe Transport 1.4 Figure 4 繪製。
```

① Admin Queue 的編號固定是 0，所以它的兩個 Doorbell 永遠在最前面。② 接著是 I/O queue，每個編號都先 SQ、後 CQ。③ 相鄰兩個的間隔都一樣。

所以要找出某個 Doorbell 屬於誰，只需要三件事：它離起點多遠、間隔多大、算出來的順序是偶數還是奇數。偶數是 SQ，奇數是 CQ。

間隔為什麼可以調整？§8.2.3 說明這是為了用軟體模擬的 controller。模擬程式要隨時留意有沒有人寫 Doorbell，把它們分散到不同的 cache line，監看起來比較有效率。真正的硬體，規格預期的是最緊密的排列。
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
--- answer
看 CQE 的 Phase Tag。controller 每繞一圈就把它反過來，第一圈放 1、第二圈放 0，所以 Host 要記得這一圈該看到哪個值。「新的結果」不是固定等於 1。

這個方法有兩個前提：使用之前，每一格的 Phase Tag 都要先清成 0；CQE 如果分幾次寫，controller 要在最後一次寫入才更新 Phase Tag，Host 才不會讀到半筆結果。
--- figures
B §4.2.4 155-156 | Phase Tag 的規則 | 一開始要清成 0，之後每繞一圈反過來
B §4.2.4 F109 156-157 | 各個時間點的 P 值 | 同一格在不同圈的變化
B §3.3.1 89 | Tail 和 Head 的 roll to zero | 走到最後一格之後回到第一格
B §4.2.1 F99 145 | P 欄位 | Phase Tag 放在 CQE 的哪裡
B §4.2.1 144 | 開頭的說明文字 | CQE 分幾次寫入時，Phase Tag 什麼時候更新
--- explain
Host 把一筆早就完成的命令又處理了一次，因為它讀到的是上一圈留下的結果。CQ 的格子會重複使用，裡面永遠有東西，不會自己變成空白。Phase Tag 就是用來分辨新舊的記號，以四格的 CQ 為例：

```draw 760 300 | 四格 CQ 的 Phase Tag 變化。開始時全部是 0。第一圈放入三個結果，前三格變成 1。第二圈再放一個，第一格變成 0，其餘保持上一圈的 1。
text 10 56 "① 開始" start strong
box a0 170 25 110 50 "0" dash
box a1 290 25 110 50 "0" dash
box a2 410 25 110 50 "0" dash
box a3 530 25 110 50 "0" dash
text 10 146 "② 第一圈" start strong
box b0 170 115 110 50 "1" soft
box b1 290 115 110 50 "1" soft
box b2 410 115 110 50 "1" soft
box b3 530 115 110 50 "0" dash
text 655 146 "1 是新的" start accent
text 10 236 "③ 第二圈" start strong
box c0 170 205 110 50 "0" soft
box c1 290 205 110 50 "1"
box c2 410 205 110 50 "1"
box c3 530 205 110 50 "1"
text 655 236 "0 是新的" start accent
caption 依 Base 2.4 Figure 109 的規則，改用四格繪製。第二圈的後三格是上一圈留下的舊結果。
```

① 開始時全部是 0。如果記憶體裡剛好有個 1，Host 就會把它當成新結果，所以建立 I/O CQ 之前、啟用 controller 之前，都要先清成 0。重設之後也一樣，見 [[Q9]]。

② 第一圈放的是 1。Host 看到 1 就處理，看到 0 就停下來等。

③ 第二圈反過來，0 才是新的，留在後面的 1 都是上一圈的。Host 走到最後一格再回頭時，把自己期待的值也反過來，就能一直跟上。

CQE 有好幾個欄位，controller 可能分幾次寫完。規格要求 Phase Tag 在最後一次寫入時才更新，所以 Host 一看到新的值，其他欄位也已經寫好了。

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
--- answer
controller 不能再放結果，也可以暫停處理用到這個 CQ 的 SQ。用其他 CQ 的 SQ 不受影響，必須繼續處理。Host 讀走一些結果並寫 CQ Head Doorbell 之後，controller 就能繼續。

CQ 滿了不是錯誤。命令可能已經做完，結果只是晚一點才出現，不會因此消失。
--- figures
B §3.3.1 90 | Completion Queue Flow Control 那一段 | CQ 沒有空位時，controller 可以做什麼、不可以做什麼
B §3.3.1 F74 91 | Head 和 Tail 的位置 | 怎樣算滿
P §3.1.2 F6 10-11 | CQH 欄位 | Host 怎麼告訴 controller 有空位了
B §5.2.14.2.1 F338 370 | MAXCMD 欄位 | 一個 queue 同時處理的命令上限
--- explain
測試中，某個 queue 的命令突然全部沒有回應，看起來像 controller 當掉了。讀 CSTS 卻一切正常，最後發現是 Host 沒有把結果讀走。CQ 滿了就會這樣，而且只要 Host 動作就能恢復：

```draw 760 240 | CQ 滿了以後，controller 停止放入結果，也可能暫停相關的 SQ。Host 讀取結果並寫 CQ Head Doorbell，空出格子，controller 就繼續放入結果。
box a 10 40 210 70 "① CQ 沒有空位\ncontroller 不能放結果"
line 220 75 270 75 arrow accent
box b 274 40 210 70 "② Host 讀取並處理\n已有的結果"
line 484 75 534 75 arrow accent
box c 538 40 210 70 "③ 寫 CQ Head Doorbell\n空出格子" accent
line 643 110 643 180 accent
line 643 180 115 180 accent
line 115 180 115 114 arrow accent
text 379 170 "controller 可以繼續放結果" middle
caption 依 Base 2.4 §3.3.1 的 Completion Queue Flow Control 整理。
```

① 通常是 Host 讀得比 controller 放得慢，或是幾個 SQ 一起用一個比較短的 CQ。規格在這裡有兩種強度：不能把結果放進滿的 CQ，用的是 shall；暫停處理相關的 SQ，用的是 may，由 controller 決定。

② 光是讀取還不夠，controller 看不到 Host 讀了沒有。③ 寫了 CQ Head Doorbell，格子才算空出來。之後 controller 會接著放先前沒放進去的結果，不需要特別的命令。

Host 也可以事先避免。Identify Controller 的 MAXCMD 說明 controller 對一個 queue 最多同時處理幾筆命令，可以參考它來決定 CQ 的長度。這個欄位在 PCIe 上是選配，值為 0 表示沒有提供。

所以看到一個 CQ 上的命令全部沒有回應時，先確認 Host 有沒有讀結果、有沒有寫 Doorbell，再懷疑 controller。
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

寫 Doorbell 沒有自己的 CQE，controller 只能用非同步事件回報，前提是當時有 Asynchronous Event Request 在等。

沒收到事件，不代表寫對了。PCIe 規格說，寫不存在的 Doorbell，結果是 undefined。
--- en
The specification separates two cases. An unreasonable value for an existing queue is Invalid Doorbell Write Value. A write for a queue that was never created is Write to Invalid Doorbell Register.

A doorbell write has no CQE of its own, so the controller can only report it as an asynchronous event, and only if the host has an Asynchronous Event Request waiting.

Receiving no event does not prove the write was right. The PCIe specification calls writing a doorbell that does not exist undefined.
--- answer
規格分成兩種：queue 存在但值不合理，是 Invalid Doorbell Write Value；寫到沒有建立的 queue，是 Write to Invalid Doorbell Register。前者發生後，Host 應該刪除並重建這個 queue。

寫 Doorbell 沒有自己的 CQE，controller 只能用非同步事件回報，前提是當時有 AER 在等。所以沒收到事件，不代表寫對了。
--- figures
B §5.2.2 F153 185 | 前兩個事件的說明 | 兩種錯誤各包括哪些情況
B §3.3.1 89 | 寫入無效值的那一段 | 怎麼回報，之後 queue 要怎麼處理
P §3.1.2 10 | 兩種 Doorbell 的說明文字 | 寫到不存在的 Doorbell，結果是 undefined
--- explain
韌體收到一個 Doorbell 值，比上次的還小。這是 Host 寫錯，還是正常？要看兩件事：

```draw 760 170 | 判斷流程：queue 沒有建立，屬於 Write to Invalid Doorbell Register；queue 存在但值不合理，屬於 Invalid Doorbell Write Value；都沒問題才是正常更新。
box a 10 40 220 76 "① 這個 queue 建立了嗎？"
line 230 78 266 78 arrow accent
text 248 66 "有" middle
box b 270 40 220 76 "② 新位置合理嗎？\n（要考慮繞圈）"
line 490 78 526 78 arrow accent
text 508 66 "合理" middle
box c 530 40 220 76 "正常更新位置" soft
text 120 146 "沒有：Invalid Doorbell Register" middle muted
text 380 146 "不合理：Invalid Doorbell Write Value" middle muted
caption 依 Base 2.4 Figure 153 整理。
```

① 先看 queue 在不在。queue 刪除之後、controller 停用之後，I/O queue 都已經不存在，這時寫它的 Doorbell 就屬於左邊這種。PCIe 規格說，寫不存在的 Doorbell，結果是 undefined。

② 再看位置合不合理。值比上次小不一定有錯，因為 queue 會繞回開頭，controller 要把繞圈算進去，再判斷增加了幾筆。真正不合理的是下面這幾種：

| 寫了什麼 | 為什麼不合理 |
|---|---|
| 超出 queue 範圍的位置 | 那一格根本不存在 |
| 和上一次相同的值 | 沒有任何東西增加或減少 |
| 一次增加的命令比空位還多 | 會蓋掉還沒取走的命令 |
| SQ 已經滿了還往前 | 沒有空位可以放新命令 |
| CQ 是空的還往前 | 沒有結果可以處理 |

發生 Invalid Doorbell Write Value 之後，雙方對位置的認知已經對不上，這個 queue 不能再照常使用，要由 Host 刪除再重新建立。如果出錯的是 SQ，controller 可以把之前取走的命令做完，但不會再取新的命令。
--- confuse
寫錯了會得到錯誤 Status | 寫 Doorbell 不是命令，沒有自己的 CQE。能收到的是非同步事件
值比上次小，一定是錯的 | 繞回開頭時，值本來就會變小
重寫一次相同的值可以當作提醒 | 不行。相同的值也列在無效的原因裡
沒有事件，就表示寫入正常 | 沒有等待中的 AER 就不會有事件。寫到不存在的 queue，結果也是 undefined

=== 336
zh: 虛擬機裡的 Doorbell 很慢，shadow doorbell 怎麼幫忙？
en: Doorbells are slow in a virtual machine. How does a shadow doorbell help?
--- zh
Host 改把新位置寫在一塊普通的記憶體裡，controller 自己來看，大部分時候就不必寫原本的 Doorbell。

在虛擬機裡寫 Doorbell，常常要先停下來交給外面的軟體處理，寫記憶體則沒有這個代價。controller 用另一塊記憶體告訴 Host，什麼時候還是需要通知。

這是給軟體模擬的 controller 用的，實體的 SSD 通常不支援。
--- en
The host writes the new position to ordinary memory and the controller looks there by itself, so most writes to the real doorbell are no longer needed.

In a virtual machine a doorbell write often has to stop and be handled by software outside, while a write to memory does not. A second piece of memory lets the controller say when it still needs a notice.

It is meant for controllers emulated in software. A physical SSD usually does not support it.
--- answer
支援 Doorbell Buffer Config 命令的 controller，可以讓 Host 把新位置寫在一塊普通的記憶體（Shadow Doorbell）裡，再由 controller 自己來看。另一塊記憶體（EventIdx）由 controller 填寫，告訴 Host 走到哪裡之後才需要寫原本的 Doorbell。

這個功能是給軟體模擬的 controller 用的，實體的 SSD 通常不支援。設定在 Controller Level Reset 之後不會保留，要重新設定。
--- figures
B §5.3.5 532-533 | 第一段 | 兩塊記憶體的用途，以及適用的對象
B §5.3.5 F584 532 | 兩塊記憶體的排列 | 每個 queue 的位置放在哪裡，排法和原本的 Doorbell 相同
B §B.5.1 838 | Overview | Host 什麼時候還是要寫原本的 Doorbell
--- explain
同一套驅動程式，在實體機上很快，放進虛擬機之後，小筆讀寫就慢了很多。虛擬機裡的「controller」常常是軟體模擬的，每寫一次 Doorbell，虛擬機都可能要暫停，讓外面的軟體接手。寫記憶體沒有這個代價，所以把通知搬到記憶體裡：

```draw 760 290 | Host 先把新位置寫進 Shadow Doorbell，再和 EventIdx 比較。超過 EventIdx 才寫原本的 Doorbell。controller 自己讀 Shadow Doorbell，並用 EventIdx 說明下次什麼時候需要通知。
box h 10 30 150 230 "" soft
text 85 150 "Host\n（虛擬機裡）" middle
box m1 290 30 190 60 "Shadow Doorbell\n（記憶體）"
box m2 290 115 190 60 "EventIdx\n（記憶體）"
box d 290 200 190 60 "原本的 Doorbell" dash
box c 600 30 150 230 "" soft
text 675 150 "模擬的\ncontroller" middle
line 164 60 286 60 arrow accent
text 225 50 "① 寫新位置" middle
line 286 145 164 145 arrow
text 225 135 "② 比較" middle
line 164 230 286 230 arrow dash
text 225 220 "③ 超過才寫" middle
line 596 60 484 60 arrow accent
text 540 50 "自己來看" middle
line 596 145 484 145 arrow
text 540 135 "④ 更新" middle
line 484 230 596 230 arrow dash
caption 依 Base 2.4 §5.3.5 和附錄 B.5 繪製。
```

① Host 每次都更新 Shadow Doorbell。② 接著看 EventIdx，controller 在那裡寫著「走過這個位置再叫我」。③ 新位置超過了，才寫原本的 Doorbell；沒有超過，表示 controller 正忙著處理，會自己看到新位置。④ controller 隨時可以更新 EventIdx。

忙的時候，命令一筆接一筆，大部分的 Doorbell 都可以省下來。閒下來之後，controller 才需要有人叫它。

Shadow Doorbell 和 EventIdx 的排列方式，和原本的 Doorbell 相同，每個 queue 都有自己的位置，見 [[Q24]]。
--- confuse
用了 Shadow Doorbell，就不必再寫原本的 Doorbell | 超過 EventIdx 的時候還是要寫，不然 controller 可能沒有在看
實體的 SSD 也可以用它加速 | 規格說明它是給模擬的 controller 用的，實體 controller 通常不支援
設定一次就一直有效 | Controller Level Reset 之後不會保留，要重新設定
兩塊記憶體都由 Host 寫 | Shadow Doorbell 由 Host 寫，EventIdx 由 controller 寫
