slug: read-write-trip
number: 4
old: 5 14 15
title: 一次讀寫的完整路程：要求、回覆與配對
title-en: The full trip of a read: request, completion and matching

--- before
第 3 章結束時，處理器已經能讀寫 SSD 的暫存器。這一章把一次讀取放慢，看它在路上變成什麼、怎麼找到路、怎麼認出答案是給誰的。

先記得兩件事：處理器平常用位址讀寫東西（第 3 章）；連線上傳的是封包，分成要求和回覆（第 1 章）。

--- story
驅動程式讀 SSD 的一個暫存器。對軟體來說只是一行程式：讀這個位址，拿到一個數字。

同一時間，SSD 自己也在讀主機的記憶體，一口氣送出了幾十個要求。答案陸續回來，有的先問後到，有的一個問題分成好幾段回答。沒有人把線路保留給某一次讀取，所有封包都混在一起。

那麼，每一個答案怎麼找到問它的人？

```draw 760 420 | 一次讀取的往返：要求照位址往下送，回覆照編號往回送，最後配成一對
text 90 22 "處理器" middle strong
text 300 22 "Root Complex" middle strong
text 500 22 "Switch" middle strong
text 680 22 "SSD" middle strong
line 90 34 90 400 muted
line 300 34 300 400 muted
line 500 34 500 400 muted
line 680 34 680 400 muted
line 90 60 298 76 arrow
text 195 56 "1 讀這個位址" middle
line 300 104 498 120 arrow
text 400 100 "2 要求" middle
line 500 134 678 150 arrow
text 590 130 "3 看位址往下送" middle
text 666 190 "4 位址是我的，拿出資料" end
line 680 222 502 238 arrow accent
text 590 218 "5 回覆" middle accent
line 500 252 302 268 arrow accent
text 400 248 "6 看編號往回送" middle accent
text 314 308 "7 號碼對得上，配成一對"
line 300 336 92 352 arrow
text 195 332 "8 資料" middle
caption 圖 1：黑色是去，藍色是回。去的時候看位址，回來的時候看編號。第 2 到第 7 步之間，連線可以先送別人的封包。
```

=== 去的時候看位址，回來的時候看編號
第 1 步，處理器只給了一個位址。Root Complex 把它變成一個要求，封包前面的標頭寫著：

| 標頭裡有什麼 | 用在哪裡 |
|---|---|
| 要做什麼、要多長 | 讓對方知道是讀還是寫 |
| 目的地的位址 | 每座橋看它，決定往哪邊送（第 3 章的視窗） |
| 誰問的：Requester ID | 回覆要送去的地方。就是 Bus、Device、Function 編號 |
| 第幾個問題：Tag | 分清楚同一個人問的不同問題 |

SSD 回答的時候，把「誰問的」和「第幾個問題」原樣抄在回覆上。回覆沒有位址，Switch 看的是那個編號，把它送回問的人那裡。所以來回兩趟，找路的方法不同。

標頭有兩種排法：用 Flit 傳輸時一種，不用 Flit 時另一種，要表達的事差不多。看抓下來的封包時，先確認是哪一種，再去對欄位，不然每一格都會讀錯。

@ B §2.2.4.1 145 | 記憶體的要求照位址走
@ B §2.3 206 | 回覆照 Requester ID 走
@ B §2.2.9.1 198 | 回覆要抄回原來的號碼
@ B §2.2 119 | 標頭有兩種格式

=== 配對：誰問的，加上第幾個問題
SSD 送出要求時，自己記一張表：幾號問題，問的是什麼，答案要放哪裡。回覆到了，就用號碼查表。

```draw 760 236 | SSD 記著三個還沒有答案的要求，回覆的順序不同，靠 Tag 配對
text 130 22 "SSD 記著的問題" middle strong
text 630 22 "回來的順序" middle strong
box q1 10 40 240 48 "Tag 1：讀命令" accent
box q2 10 104 240 48 "Tag 2：讀位址清單"
box q3 10 168 240 48 "Tag 3：讀要寫入的資料" soft
box a1 510 40 240 48 "第一個到：Tag 3" soft
box a2 510 104 240 48 "第二個到：Tag 1" accent
box a3 510 168 240 48 "第三個到：Tag 2"
line 508 64 252 192 arrow
line 508 128 252 64 arrow accent
line 508 192 252 128 arrow
caption 圖 2：三個不同的要求，回覆可以用任何順序回來。
```

號碼有兩條規則：

- 同一個人還沒有得到答案的問題，號碼不能重複。答案到齊了，號碼才能再用。
- 不同的人可以用一樣的號碼。因為配對看的是「編號加 Tag」，網路卡的 1 號和 SSD 的 1 號不會混在一起。

所以 Tag 的數量，決定一個裝置同時可以有幾個問題在路上。路越長、連線越快，需要的號碼越多：號碼用完，就算連線空著也只能等。這就是規格後來把 Tag 加長的原因之一。能用多長，要看問的人、回答的人和路上的 Switch 是不是都支援。

收到號碼對不上的回覆，規格叫 Unexpected Completion，會當成錯誤回報。常見的情況是等太久已經放棄，答案才到。

@ B §2.2.6.2 153 | 號碼不能重複
@ B §2.2.6.2 156 | 編號加 Tag 才是完整的號碼
@ B §2.2.6.2 T2-11 155-156 | 能用多長要看整條路
@ B §2.3.2 219 | 對不上的回覆

=== 問一次，可以分好幾次回答
一個讀取的要求可以要很多資料，但是一個封包能帶的有限。所以回答的人可以分成好幾段。

```draw 760 216 | 一個 1 KiB 的讀取，分成四個 256 bytes 的回覆，照位址順序到達
box q 10 20 740 50 "一個要求：從這裡開始，讀 1 KiB" accent
box c1 10 106 182 56 "回覆 1\n還剩 1024"
box c2 196 106 182 56 "回覆 2\n還剩 768"
box c3 382 106 182 56 "回覆 3\n還剩 512"
box c4 568 106 182 56 "回覆 4\n還剩 256"
line 100 72 100 104 arrow
line 287 72 287 104 arrow
line 473 72 473 104 arrow
line 659 72 659 104 arrow
text 10 196 "四個回覆用同一個 Tag，一定照位址從低到高到達"
caption 圖 3：假設一個封包最多帶 256 bytes。「還剩」包括這一個封包帶來的部分，等到它和收到的一樣多，就知道結束了。切成幾段由回答的人決定，這裡只是一種切法。
```

有兩個設定常被搞混：

| 設定 | 管什麼 | 管誰 |
|---|---|---|
| Max_Read_Request_Size | 一次最多可以要多少 | 問問題的人 |
| Max_Payload_Size | 一個封包最多可以帶多少資料 | 送資料的人，不管送的是寫入還是回覆 |

要求本身沒有帶資料，所以要的長度可以比一個封包帶得動的還大，圖 3 就是這樣。

Max_Payload_Size 設錯會出事。收的人碰到超過自己上限的封包，會當成格式錯誤丟掉，並且回報錯誤。所以軟體要替整條路選一個大家都收得下的值，由最小的那一個決定。這也是「換一張卡之後，別的裝置跟著變慢」的可能原因之一。

順序的保證只到同一個要求為止。同一個要求的幾段一定照位址順序到；兩個不同的要求，誰先回來都有可能。

@ B §2.3.1.1 214-215 | 可以分段回答，合起來要剛好
@ B §2.3.1.1 215 | 照位址順序
@ B §2.4.1 228 | 不同的要求沒有順序
@ B §2.2.2 142 | 收到太大的封包
@ B §7.5.3.4 961-962 | 一次最多要多少

=== 三種要求：送出去之後，要不要等

| 種類 | 有哪些 | 送的人怎麼知道結果 |
|---|---|---|
| 不等回覆（Posted） | 寫入記憶體、訊息 | 不會知道 |
| 等資料（Non-Posted 讀取） | 讀記憶體、讀設定空間 | 回覆帶著資料 |
| 等確認（Non-Posted 寫入） | 寫設定空間，以及下面的 AtomicOp | 回覆說做完了 |

寫入記憶體不等，所以可以一筆接一筆，很快。代價是出錯時沒有回覆會告訴送的人，要到錯誤記錄裡找（第 12 章）。

**寫完暫存器，不表示 SSD 已經收到。** 例如驅動程式寫了一個暫存器，馬上開始計時，計的時間可能包括那筆寫入還在路上的部分。想確定它到了，可以接著讀同一個裝置的暫存器。為什麼這樣有用，第 5 章再談。

@ B §2.4.1 222-223 | 哪些要求不等回覆
@ B §2.2.9 195 | 哪些一定要有回覆

=== 得不到答案，有幾種可能
回覆上有一個欄位說明結果。看到失敗時，先分清楚是哪一種，因為要找的地方不一樣：

| 結果 | 意思 | 先看哪裡 |
|---|---|---|
| Successful Completion | 成功 | |
| Unsupported Request | 收到了，但是沒有人認領，或是裝置不支援這種要求 | 位址是不是在範圍裡、裝置的開關有沒有打開（第 3 章） |
| Completer Abort | 認得這個要求，但是裝置沒辦法照做 | 裝置有沒有出錯，或是存取的方式它不接受 |
| Request Retry Status | 現在不行，稍後再試 | 裝置是不是還在初始化。只用在設定要求和下面的 DMWr |
| 一直沒有回覆 | 問的人自己計時，時間到就放棄 | 裝置有沒有當掉、連線有沒有斷 |

最後一種叫 Completion Timeout。計時的是問的人，因為只有它知道自己在等什麼。這個時間是最後的手段，正常情況不應該發生，也不能拿來估計一次讀取要多久。

處理器讀暫存器失敗時，軟體通常不會看到這些名字，只會讀到每個位元都是 1（第 3 章）。真正的原因要到錯誤記錄裡找。

@ B §2.2.9.1 T2-37 197 | 四種結果
@ B §2.3.1 208-209 | 沒有人認領
@ B §2.3.1 210 | 裝置沒辦法照做
@ B §2.8 259 | 一直沒有回覆

=== 讀、改、寫一次做完：AtomicOp
兩個裝置要替同一個計數器加 1。甲讀到 5，乙也讀到 5，兩個都寫回 6，少算了一次。問題出在讀和寫是兩個要求，中間可以插進別人。

AtomicOp 把它變成一個要求：「替這個位置加 1，把原來的值告訴我。」收到的人一口氣做完，中間不會插進別人。除了相加，還有直接交換，以及「和我想的一樣才換」。

這是選用的功能。問的人、回答的人和路上每一個 Switch 都要支援，少一個就不能用。

另一個比較新的選用功能是 Deferrable Memory Write（DMWr）。它是有回覆的寫入，收的人忙不過來時可以說「稍後再試」，適合很多人共用同一個工作佇列。

@ B §6.15 772-773 | AtomicOp 做什麼
@ B §6.15 773 | 整條路都要支援
@ B §6.32 857 | DMWr 的用途

--- confuse
答案會照問的順序回來 | 不同的要求沒有順序，靠編號加 Tag 配對
兩個裝置不能用同一個 Tag | 可以。配對還要看是誰問的
一個讀取只有一個回覆 | 可以分成好幾個，合起來剛好是要的長度
Max_Payload_Size 是一次最多能讀多少 | 它管一個封包帶多少。一次能要多少，看 Max_Read_Request_Size
寫入暫存器之後，下一行程式執行時就生效了 | 寫入可能還在路上

--- check
SSD 送出 Tag 5 的讀取，還沒收到答案。它可以再用 Tag 5 問別的問題嗎？ | 不行。同一個人還在等的號碼不能重複，不然答案會配錯。
讀暫存器得到全部是 1。錯誤記錄寫著 Unsupported Request。先查什麼？ | 查位址有沒有落在這個裝置的範圍，還有 Memory Space Enable 有沒有打開。
要求一次讀 4 KiB，Max_Payload_Size 是 256 bytes。這個要求合法嗎？ | 只要沒有超過 Max_Read_Request_Size 就合法。回覆會分成很多個封包。

--- next
這一章的主角是處理器，SSD 只負責回答。平常搬大量資料的時候，角色是反過來的：SSD 自己去讀寫主機的記憶體。第 5 章看它怎麼搬，以及軟體怎麼確定資料真的到了。

--- zh
一次讀取是兩個封包的事：要求照位址送過去，回覆照編號送回來。

- 配對靠「誰問的」加上 Tag。還在等的號碼不能重複；號碼的數量決定同時能問幾個問題。
- 一個讀取可以分成好幾個回覆，同一個要求的幾段照位址順序到，不同的要求沒有順序。Max_Read_Request_Size 管一次能要多少，Max_Payload_Size 管一個封包能帶多少。
- 寫入記憶體沒有回覆，所以快，但是送的人不知道結果，也不知道什麼時候到。
- 失敗時先分清楚：沒有人認領、裝置做不到，還是一直沒有回覆。

要把讀、改、寫當成一件事做完，用 AtomicOp，但是整條路都要支援。

--- en
One read takes two kinds of packets: the request travels by address, and the completion travels back by the number of the one who asked.

- Matching uses the sender's number plus a Tag. A Tag that is still waiting must not be used again, so the number of Tags limits how many questions can be open at once.
- One read may come back in several completions. Pieces of the same request arrive in address order; different requests may finish in any order. Max_Read_Request_Size limits how much you may ask for, Max_Payload_Size how much one packet may carry.
- A memory write has no completion. It is fast, but the sender does not learn whether or when it arrived.
- When a read fails, find out which case it is: nobody claimed the request, the device could not do it, or no answer ever came.

AtomicOps read, change and write in one step, but every part of the path must support them.
