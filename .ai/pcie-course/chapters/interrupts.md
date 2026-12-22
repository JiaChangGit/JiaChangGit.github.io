slug: interrupts
number: 6
old: 7
title: 中斷：SSD 怎麼通知處理器
title-en: Interrupts: how an SSD tells the processor

--- before
第 5 章的 SSD 已經會自己把資料搬進主記憶體。搬完之後還有一個問題：處理器正忙著別的事，它怎麼知道資料到了？

讀完之後，你可以說出一次中斷從 SSD 到驅動程式的每一步，也能解釋為什麼通知有時會少、會晚，或全部擠到同一個核心。

--- story
你在一台四核心的伺服器上，對 NVMe SSD 做大量的隨機讀取。速度上不去，SSD 也沒有滿載。打開監看程式一看：一個核心已經用到 100%，另外三個幾乎沒事做。

SSD 每讀完一批資料，就要通知處理器來收。這台機器把所有通知都送給同一個核心，它光是收通知就忙不過來，其他核心想幫忙也沒有機會。

要看懂這件事，先看一次通知是怎麼送的。

```draw 760 330 | SSD 寫資料、寫完成項目、再寫一筆通知，驅動程式醒來後讀完成項目並回報
box s 10 60 170 220 "SSD" soft
box m 400 30 200 130 "" soft
text 500 24 "主記憶體" middle strong
box d 420 46 160 44 "讀出來的資料"
box q 420 102 160 44 "完成佇列"
line 180 68 418 68 arrow
text 290 60 "1 寫入資料" middle
line 180 124 418 124 arrow
text 290 116 "2 寫入完成項目" middle
box r 400 190 200 48 "中斷接收端" soft
line 180 214 398 214 accent arrow
text 290 206 "3 寫入通知" middle accent
box c 670 66 80 172 "處理器" soft
line 600 214 668 214 arrow
text 634 204 "4" middle strong
line 668 124 582 124 arrow
text 634 114 "5" middle strong
line 710 238 710 304 182 304
line 182 304 96 304 96 282 arrow
text 430 296 "6 告訴 SSD：這些項目我收完了" middle
caption 圖 1：一次讀取完成後的通知。1 到 3 都是 SSD 發出的記憶體寫入，差別只在寫到哪裡。4 是接收端打斷處理器，5 是驅動程式去看完成佇列，6 是它寫 SSD 的 Doorbell。
```

=== 中斷就是一次記憶體寫入
早期的電腦替中斷拉一條專用的線，裝置把線拉起來，處理器就知道有事。PCIe 沒有這條線。

SSD 要通知處理器時，做的事和搬資料一樣：發出一筆記憶體寫入。**差別只在位址。**系統事先給它一個特別的位址和一小份資料，寫到那裡的東西不會存進主記憶體，而是由平台的中斷接收端收下，再去打斷處理器。位址和資料的內容代表什麼，由平台決定，SSD 只負責照著寫。

這種做法叫 Message Signaled Interrupt。PCIe 上會看到三種中斷：

| 名稱 | 怎麼通知 | 可以分成幾種通知 |
|---|---|---|
| INTx | 用一對訊息，模擬舊的中斷線被拉起和放下 | NVMe 只用一種 |
| MSI | 寫入記憶體，位址和資料放在設定空間 | 最多 32 種 |
| MSI-X | 寫入記憶體，位址和資料放在一張表裡 | 最多 2048 種 |

會發中斷的 PCIe 裝置，MSI 和 MSI-X 至少要支援一種，INTx 可以不支援。三種同一時間只能用一種。NVMe 建議能用 MSI-X 就用 MSI-X，這一章接下來都講它。

因為中斷是記憶體寫入，它也受同一個開關管：Bus Master Enable 沒有打開，SSD 不能搬資料，也送不出 MSI-X。

@ B §6.1.4 660-661 | 中斷是一次記憶體寫入
@ B §6.1.4 661 | 哪一種一定要支援
@ B §6.1.4.3 663 | 同一時間只能用一種
@ P §3.5 13-15 | NVMe 建議用 MSI-X
@ B §7.5.1.1.3 T7-4 918-919 | Bus Master Enable 也管中斷

=== MSI-X 表：每一種通知寫到哪裡
MSI-X 把通知的設定放在一張表裡。表在 SSD 自己的記憶體區域，也就是第 3 章講過的 BAR 指到的那一塊。表的每一列叫一個 entry，寫著三件事：通知要寫到哪個位址、寫什麼資料、現在能不能送。

```draw 760 290 | 完成佇列指到表的一列，那一列寫著要通知哪裡
text 90 24 "SSD 的完成佇列" middle strong
text 380 24 "SSD 裡的 MSI-X 表" middle strong
text 670 24 "平台" middle strong
box a 10 40 160 44 "管理用的佇列"
box b 10 110 160 44 "讀寫佇列 1"
box c 10 180 160 44 "讀寫佇列 2"
box t0 260 40 240 44 "第 0 列：位址、資料" soft
box t1 260 110 240 44 "第 1 列：位址、資料" soft
box t2 260 180 240 44 "第 2 列：位址、資料" soft
line 170 62 258 62 arrow
line 170 132 258 132 arrow
line 170 202 258 202 arrow
box k0 590 40 160 44 "通知核心甲"
box k1 590 110 160 44 "通知核心甲"
box k2 590 180 160 44 "通知核心乙"
line 500 62 588 62 accent arrow
line 500 132 588 132 accent arrow
line 500 202 588 202 accent arrow
text 380 262 "左邊的對應由 NVMe 驅動程式指定，右邊的由作業系統填" middle muted
caption 圖 2：佇列、表的列和核心，是兩段分開的對應。哪一列通知哪個核心只是例子，由平台和作業系統決定。
```

NVMe 的部分只管左邊那一段。驅動程式建立讀寫用的完成佇列時，會寫明這個佇列要不要中斷，要的話用第幾列。這個列號叫 Interrupt Vector。管理用的完成佇列固定用第 0 列。

右邊那一段是平台的事。SSD 不知道、也不需要知道那個位址會叫醒哪個核心。

SSD 只能照能力提供列數。設定空間裡的 MSI-X 能力結構寫著這張表有多大、放在哪一個 BAR 的哪個位置。軟體找到表、填好要用的列、打開 MSI-X，SSD 才能送。一開始每一列都是「不准送」的狀態，沒有填的列就讓它維持這樣。

@ B §7.7.2 F7-56 1018 | 能力結構指出表在哪裡
@ B §6.1.4.2 662-663 | 軟體怎麼設定這張表
@ P §3.2 F7 11 | 完成佇列指定用第幾列
@ V §3.1.4.10 67 | 管理用的佇列用第 0 列

=== 為什麼會擠到同一個核心
回到開頭的伺服器。只有一個核心在忙，表示所有通知最後都指向同一個核心。照圖 2 看，問題可能在兩段的任何一段：

- 左邊：讀寫佇列只有一個，或好幾個佇列共用同一列。
- 右邊：表有好幾列，可是填的位址和資料都通知同一個核心。

NVMe 建議每個完成佇列各用一列。常見的做法是每個核心有自己的佇列，通知也送回自己的核心，誰發的命令就由誰來收。這是作業系統常用的安排，不是規格的要求。

```draw 760 270 | 全部共用一列時，只有核心 0 收得到；各用一列時，每個核心收自己的
text 180 24 "全部共用一列" middle strong
box a0 10 40 70 40 "佇列 1"
box a1 100 40 70 40 "佇列 2"
box a2 190 40 70 40 "佇列 3"
box a3 280 40 70 40 "佇列 4"
box v 100 120 160 40 "第 1 列" soft
line 45 80 45 100 180 100
line 135 80 135 100
line 225 80 225 100
line 315 80 315 100 180 100
line 180 100 180 118 arrow
box c0 10 200 70 40 "核心 0" accent
box c1 100 200 70 40 "核心 1"
box c2 190 200 70 40 "核心 2"
box c3 280 200 70 40 "核心 3"
line 180 160 180 180 45 180 45 198 accent arrow
text 580 24 "各用一列" middle strong
box e0 410 40 70 40 "佇列 1"
box e1 500 40 70 40 "佇列 2"
box e2 590 40 70 40 "佇列 3"
box e3 680 40 70 40 "佇列 4"
box w0 410 120 70 40 "第 1 列" soft
box w1 500 120 70 40 "第 2 列" soft
box w2 590 120 70 40 "第 3 列" soft
box w3 680 120 70 40 "第 4 列" soft
line 445 80 445 118 arrow
line 535 80 535 118 arrow
line 625 80 625 118 arrow
line 715 80 715 118 arrow
box g0 410 200 70 40 "核心 0" accent
box g1 500 200 70 40 "核心 1" accent
box g2 590 200 70 40 "核心 2" accent
box g3 680 200 70 40 "核心 3" accent
line 445 160 445 198 accent arrow
line 535 160 535 198 accent arrow
line 625 160 625 198 accent arrow
line 715 160 715 198 accent arrow
caption 圖 3：左邊每個佇列都會打斷核心 0，而且它醒來還要自己找是哪個佇列有新項目。右邊各收各的。
```

列數不夠分時，共用是合法的。SSD 必須能接受拿到的比要求的少。共用一列的代價是：被叫醒的程式只知道「這幾個佇列之中有新項目」，要一個一個去看。

@ P §3.8.4 24 | NVMe 建議每個佇列各用一列
@ P §3.5 15 | 每個佇列可以送自己的通知
@ B §6.1.4.2 663 | 不夠分時可以共用
@ B §6.1.4.4 664 | 拿到的比要求的少，也要能工作

=== 收到通知時，資料一定已經到了
驅動程式醒來就去讀主記憶體。它怎麼確定資料已經寫好，不是還在路上？

靠的是 PCIe 的順序規則。圖 1 的第 1、2、3 步都是記憶體寫入，而且由同一個裝置依序送出。在一般情況下，後面的寫入不能超過前面的寫入，所以通知到的時候，前面的資料和完成項目也已經到了。系統也必須保證，被這筆通知叫醒的程式看得到先到的寫入。

所以驅動程式不需要先去讀一次 SSD，確認資料到了沒有。

這個保證有前提：資料和通知要用同一個 Traffic Class，也就是同一個優先等級。等級不同，順序就不受這條規則保護，裝置要自己想辦法。有一種叫 Relaxed Ordering 的標記，允許一筆寫入超過前面的寫入；MSI 和 MSI-X 的通知不能帶這個標記，所以一定排在後面。

只有「資料先、通知後」受到保證。兩筆不同的通知先後到達，處理器不一定照同樣的順序處理。

@ B §6.1.4.6 667 | 通知不會超過前面的寫入
@ B §2.4.1 T2-42 222-223 | 寫入之間的順序和例外
@ B §6.1.4 661 | Traffic Class 不同時要自己同步
@ B §6.1.4.7 667 | 處理的順序沒有保證

=== 遮住通知，但不會忘記
驅動程式正在收完成項目時，不想一直被同一種通知打斷。它可以先把那一列遮住。

```draw 760 250 | 遮住期間完成的項目只留下待送記號，打開之後才送出通知
line 20 70 740 70 arrow muted
text 90 40 "1 收到通知" middle
line 90 50 90 68 arrow
text 240 40 "2 遮住這一列" middle
line 240 50 240 68 arrow
text 440 40 "3 又完成一個命令" middle accent
line 440 50 440 68 accent arrow
text 650 40 "5 打開這一列" middle
line 650 50 650 68 arrow
box p 240 96 410 44 "這段時間 SSD 不送通知，驅動程式一直收項目" soft
box k 370 166 280 44 "4 SSD 記下：有一筆待送" accent
line 440 142 440 164 accent arrow
text 730 196 "6 補送" end strong
line 710 176 710 72 arrow
caption 圖 4：遮住的時候，通知不送，但會留下待送記號。打開之後，SSD 才把它補送出去。
```

遮住期間，SSD 不能送這一列的通知。本來該送的時候，它改在 Pending Bit Array 裡對應的位元記一筆。等軟體打開這一列，待送的就要送出去。如果那些項目在遮住期間已經被收完，SSD 要把記號清掉，免得打開之後多送一次。

**待送記號只有一個位元，記得「有」，記不得「幾次」。**就算沒有遮住，同一種通知連續送兩次，軟體還沒處理第一次，也只保證會被處理一次。所以驅動程式醒來之後，不能只收一個項目。它要一直往下收，直到遇到舊的項目為止。NVMe 的完成項目裡有一個 Phase Tag，用來分辨新的和舊的。

NVMe 建議處理佇列時先遮住它用的那一列，避免多餘或漏掉的中斷。除了每一列各自的開關，還有一個 Function Mask，可以一次遮住整個 Function 的所有列。

@ B §6.1.4.5 664 | 遮住和待送的規則
@ B §6.1.4.6 665 | 同一種通知只保證處理一次
@ P §3.4 12 | 醒來之後收到哪裡為止
@ P §3.5 16 | NVMe 建議處理時先遮住

=== 少送幾次：把通知合起來
每完成一個命令就打斷處理器一次，忙的時候很浪費。NVMe 讓主機提出兩個建議值：累積到幾個項目再通知，以及最多等多久。這叫 Interrupt Coalescing。

合起來的好處是處理器少被打斷，代價是單一個命令可能晚一點才被知道。所以只在意每個命令多快回來的工作，不一定適合打開。

這兩個值只是建議。SSD 可以提早送、可以晚點送，也可以完全不理會，做法由產品決定。它只用在讀寫佇列，不用在管理用的佇列。每一列可以單獨關掉。

所以看到「完成了一百個命令，中斷只有二十次」，不代表有通知掉了。先看有沒有合併，再看驅動程式是不是一次收了好幾個。

@ P §3.5 13-14 | 合併的好處、代價，以及只是建議
@ V §5.2.30.2.1 514-515 | 兩個條件，只用在讀寫佇列
@ V §5.2.30.2.2 F544 515 | 單獨關掉某一列

--- confuse
中斷要靠一條專用的線 | MSI 和 MSI-X 都是記憶體寫入，和搬資料走同一條路
SSD 決定要叫醒哪個核心 | SSD 只照表上的位址和資料寫。叫醒誰，由平台和作業系統決定
一次中斷對應一個完成的命令 | 一次中斷可以對應很多個。驅動程式要一直收到沒有新項目為止
遮住的時候發生的事會不見 | 會留下待送記號，打開之後補送。但只記得有，不記得幾次
設了合併的條件，SSD 就會照做 | 那是建議值，SSD 可以不理會

--- check
主機讀寫 SSD 的暫存器都正常，但是 SSD 搬不了資料，也沒有送出任何中斷。先查哪一個設定？ | Bus Master Enable。搬資料和 MSI-X 都是 SSD 自己發出的記憶體寫入，這個開關關著，兩件事都做不到。
驅動程式收到中斷，只處理了一個完成項目就回去等。會發生什麼事？ | 其他已經完成的項目可能沒有人收。同一種通知連續發生時，只保證被處理一次，不會每個項目都再叫醒它一次。
四個佇列只拿到兩列可以用，怎麼辦？ | 讓佇列共用。代價是被叫醒時要檢查共用的每一個佇列，也比較難分散到不同的核心。

--- next
到這裡，位址、搬資料和通知都講過了。第 7 章把它們接起來，跟著一個 NVMe 命令從主機出發，走完全程再回來。

--- zh
PCIe 的中斷沒有專用的線。SSD 要通知處理器時，會往系統給的位址寫一小份資料，這就是 MSI 和 MSI-X。

1. MSI-X 把每一種通知的位址和資料放在一張表裡。表在 SSD 的記憶體區域，位置由 BAR 指出，內容由軟體填。
2. NVMe 的每個完成佇列指定用表的哪一列。建議各用一列，才能把工作分給不同的核心。
3. 在同一個 Traffic Class 裡，通知不會超過前面送出的資料。驅動程式被叫醒時，資料已經到了。
4. 遮住的列不送通知，只留下一個待送記號，打開後補送。記號不記次數，所以驅動程式每次都要收到沒有新項目為止。
5. 合併通知可以少打斷處理器，代價是單一命令可能晚一點被知道。條件只是建議，SSD 可以不照做。

中斷和搬資料都是 SSD 發出的記憶體寫入。Bus Master Enable 沒開，兩樣都不會動。

--- en
PCIe has no dedicated interrupt wire. To notify the processor, an SSD writes a small value to an address the system gave it. This is what MSI and MSI-X do.

1. MSI-X keeps the address and data of each kind of notice in a table. The table sits behind a BAR of the SSD and is filled in by software.
2. Each NVMe completion queue names the table entry it uses. One entry per queue is recommended, so that the work can be spread over several cores.
3. Within one traffic class, the notice cannot pass data written before it. When the driver wakes up, the data has arrived.
4. A masked entry sends nothing and leaves one pending bit; the notice is sent after unmasking. The bit does not count, so the driver must go on until it finds no new entries.
5. Coalescing interrupts the processor less often, but a single command may be noticed later. The settings are only a recommendation, and the SSD may ignore them.

Interrupts and data transfers are both memory writes issued by the SSD. With Bus Master Enable off, neither works.
