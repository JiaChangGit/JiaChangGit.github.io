slug: dma-and-order
number: 5
old: 6 36
title: SSD 自己搬資料：DMA 與順序
title-en: The SSD moves the data itself: DMA and ordering

--- before
第 4 章是處理器問、SSD 答。這一章反過來：SSD 自己讀寫主機的記憶體，處理器只負責交代工作和收結果。

先記得兩件事：寫入記憶體的要求送出去就不等回覆；不同的讀取，誰先回來都有可能（第 4 章）。

--- story
要把一個大檔案讀進記憶體。如果每一小塊都由處理器從 SSD 讀出來，再寫進記憶體，它就一直在等，做不了別的事。

所以改成讓 SSD 自己搬：處理器只說「放在這裡」，SSD 搬完再通知。這種做法叫 DMA（Direct Memory Access）。

省下來的時間很多，但是多了一個新問題。資料是 SSD 寫的，處理器沒有看著。它看到「搬完了」的記號時，前面的資料真的都到了嗎？

```draw 760 340 | 處理器交代位址，SSD 先寫資料再寫完成記號，處理器看到記號才讀資料
box c 10 110 150 64 "處理器"
box m 290 20 190 230 ""
text 385 44 "主機的記憶體" middle strong
box d 310 64 150 64 "資料" over
box f 310 170 150 56 "完成記號" soft over
box s 600 110 150 64 "SSD" accent
line 85 176 85 300
line 85 300 675 300
line 675 300 675 176 arrow
text 380 290 "1 資料放在這個位址" middle
line 598 128 462 98 arrow accent
text 534 104 "2" middle strong accent
line 598 156 462 196 arrow accent
text 534 194 "3" middle strong accent
line 308 196 162 156 arrow
text 232 194 "4" middle strong
line 308 98 162 128 arrow
text 232 104 "5" middle strong
caption 圖 1：2 SSD 寫資料，3 再寫完成記號；4 處理器看到記號，5 才讀資料。這個做法能成立，是因為在一般情況下，PCIe 保證 3 不會跑到 2 的前面。
```

=== 誰搬，差在哪裡

| | 處理器搬 | SSD 自己搬（DMA） |
|---|---|---|
| 誰送出要求 | 處理器 | SSD |
| 處理器在做什麼 | 一直等每次讀取的答案 | 做別的事 |
| 適合 | 少量，例如讀寫暫存器 | 大量資料 |

SSD 要能自己搬，得先具備三件事：

- 開關：設定空間的 Bus Master Enable 要打開（第 3 章）。沒打開，SSD 就不能送出讀寫記憶體的要求，MSI-X 通知也送不出去。
- 位址：給 SSD 的必須是它能用的位址。中間有做位址轉換時，和程式看到的位址不同（第 19 章）。
- 記憶體不能搬走：SSD 還在用的時候，作業系統不能把那塊記憶體拿去做別的事。

方向的說法容易讓人弄反。你從 SSD 讀檔案，對 SSD 來說是「寫入主機的記憶體」；你存檔案，對 SSD 來說是「從主機的記憶體讀出來」。所以前者用的是不等回覆的寫入，後者用的是要等回覆的讀取。

@ B §7.5.1.1.3 T7-4 918-919 | Bus Master Enable 管什麼
@ B §1.3.2 104 | 裝置可以自己送要求，也可以回答

=== 規則：都不能超過前面的寫入
同一個方向上的封包，有的可以互相超過，有的不行。最重要的一條是：沒有特別標記時，後面來的不能超過前面的記憶體寫入。

| 後面來的是 | 能超過前面的寫入嗎 | 所以可以這樣用 |
|---|---|---|
| 另一筆寫入 | 不能 | 先寫資料，再寫記號。看到記號，資料就到了 |
| 讀取的要求 | 不能 | 寫完暫存器，再讀一次同一個裝置。答案回來，表示前面的寫入到了 |
| 讀取的回覆 | 不能 | 處理器讀 SSD 的暫存器，答案到的時候，SSD 之前寫的資料也到主機了 |

```draw 760 230 | 同一個方向上，後來的寫入、讀取和回覆都排在前面的寫入後面
line 20 104 740 104 arrow muted
text 20 26 "往主機的方向" strong
box w 540 66 150 76 "寫資料\n（最早送出）" accent
box a 380 66 140 76 "寫完成記號"
box b 220 66 140 76 "讀取的要求"
box c 60 66 140 76 "讀取的回覆"
line 130 164 530 164 dash
line 530 156 530 172
text 330 190 "這三種都不能超過「寫資料」" middle
text 20 216 "這三種彼此之間的規則不同，不能一概而論" muted
caption 圖 2：封包往右走，越右邊越早送出。
```

反方向的規則也要知道一條：後來的寫入，必須能超過前面塞住的讀取。不這樣的話，兩邊互相等，全部都會卡死。所以「先送讀取，再送寫入」不保證讀取先到。需要先後時，要等讀取的答案回來，再送寫入。

這些保證只在同一個優先等級（Traffic Class）裡有效。等級不同的封包，彼此沒有順序。

@ B §2.4.1 T2-42 222 | 不能超過的規則，以及為什麼
@ B §2.4.1 223 | 寫入不能超過寫入
@ B §2.4.1 223 | 讀取不能超過寫入
@ B §2.4.1 223 | 寫入必須能超過讀取
@ B §7.2.2 908 | 用讀取確認寫入到了

=== 例外：可以自己說「不用排隊」
嚴格排隊很安全，但是前面一筆塞住，後面全部要等。有些資料的先後根本不重要，裝置可以在封包上做記號，放鬆規則：

| 記號 | 意思 | 適合 | 用錯會看到什麼 |
|---|---|---|---|
| Relaxed Ordering | 這一筆寫入可以超過前面的寫入 | 資料本身：一大塊裡面誰先到都可以 | 用在完成記號上：記號先到，處理器讀到舊資料 |
| ID-Based Ordering | 不同裝置送的，不用互相等 | 很多裝置共用一條路 | 兩個裝置靠先後順序合作時，會看到順序顛倒 |
| No Snoop | 不改變順序。說明這塊資料不在任何快取裡，不用檢查 | 確定處理器沒有快取的記憶體 | 處理器或裝置看到舊資料 |

常見的組合是：資料用 Relaxed Ordering，完成記號不用。記號會等前面所有的寫入，資料自己可以走得快一點。

設定空間裡有對應的開關，意思是「准許使用」。每一筆要不要標，還是由裝置決定。看到開關是打開的，不代表裝置真的用了。

NVMe 有一個具體的例子：命令直接寫進 SSD 的記憶體時（第 7 章），通知有新命令的那筆寫入，不可以標 Relaxed Ordering。不然通知可能比命令先到。

@ B §2.4.1 223 | 標了就可以超過
@ B §2.2.6.5 161 | No Snoop 不改變順序
@ B §7.5.3.4 961 | 開關只是准許
@ V §8.2.1 744 | 通知不可以標 Relaxed Ordering

=== 沒有保證的事：一次讀一大塊，可能一半新一半舊
順序規則管的是封包，不管記憶體裡的內容什麼時候改變。假設處理器先改 A，再改 B，SSD 用一次讀取把兩個一起讀走：

```draw 760 236 | 處理器先改 A 再改 B，SSD 一次讀走，可能拿到舊的 A 和新的 B
text 10 24 "處理器" strong
box w1 100 10 200 46 "先寫 A：舊變成新"
box w2 340 10 200 46 "再寫 B：舊變成新"
line 302 33 338 33 arrow
text 10 104 "SSD 一次讀走" strong
box r 160 80 200 50 "A：舊的" soft
box r2 364 80 200 50 "B：新的" accent
text 586 110 "可能發生"
text 10 184 "SSD 分兩次讀" strong
box s1 160 160 200 50 "先讀 B，等答案"
box s2 404 160 200 50 "B 是新的，再讀 A" accent
line 362 185 402 185 arrow
text 620 190 "A 一定是新的"
caption 圖 3：一次讀走時，主機可以用任何順序去拿裡面的各段。要靠 B 判斷 A 好了沒有，就要分兩次讀。
```

所以不要把「寫好了」的記號和資料放在同一塊，指望裝置一次讀走。NVMe 用 Doorbell 避開這個問題：命令全部放好，主機才按門鈴，SSD 收到門鈴才來讀（第 7 章）。

@ B §2.4.2 228 | 一次讀取沒有保證先後
@ B §2.4.2 228 | 要分兩次讀
@ B §2.4.2 229 | 主機可以同時去拿好幾段

=== 收工：怎麼確定 SSD 不會再寫
驅動程式要結束了，準備把記憶體還給作業系統。這時如果 SSD 還有寫入在路上，就會寫進別人的記憶體。這種錯誤很難查，因為壞掉的是完全無關的程式。

安全的做法：

1. 叫 SSD 停下手上的工作。NVMe 的做法是停用控制器，等它說停好了（第 13 章）。
2. 關掉 Bus Master Enable。SSD 不能再送出新的讀寫。
3. 讀 Transactions Pending，等它變成 0。這表示 SSD 送出的讀取都有了結果。
4. 才把記憶體還回去。

第 3 步的讀取還有一個作用。它的答案和 SSD 之前的寫入走同一個方向，不能超過它們。所以答案到的時候，同一個優先等級的寫入也都到了。

只做第 2 步不夠：關開關只擋住新的要求，已經在路上的還在路上。這個順序是整理規格的規則得到的，不是規格寫好的步驟。

@ B §7.5.1.1.3 T7-4 918-919 | 第 2 步的開關
@ B §7.5.3.5 966 | Transactions Pending 的意思
@ B §2.4.1 223 | 回覆不能超過前面的寫入
@ V §3.7.2 122 | 停用控制器之後

--- confuse
SSD 寫資料，處理器一定會知道 | 不會。要靠完成記號或中斷通知
先送出的，一定先到 | 只有「不能超過前面的寫入」有保證。先讀再寫就沒有
打開 Relaxed Ordering 的開關，順序就全亂了 | 開關只是准許，每一筆由裝置決定要不要標
No Snoop 會改變順序 | 它說的是快取，不影響順序
關掉 Bus Master Enable，SSD 就停了 | 只擋住新的要求，已經送出的還在路上

--- check
SSD 先寫資料，再寫完成記號，兩筆都沒有特別的標記，優先等級也相同。處理器看到記號，可以馬上讀資料嗎？ | 可以。後面的寫入不能超過前面的寫入。
處理器寫了 SSD 的暫存器，想確定寫入已經到了。最簡單的做法是什麼？ | 讀一次同一個 SSD 的暫存器。讀取不能超過前面的寫入，所以答案回來就表示到了。
資料偶爾是舊的，而且只在很忙的時候發生。可以先懷疑哪些設定？ | 完成記號是不是標了 Relaxed Ordering；資料是不是標了 No Snoop，但是處理器其實有快取。

--- next
處理器不會一直盯著完成記號。SSD 搬完之後，要怎麼叫它？第 6 章接著看中斷。

--- zh
大量資料由 SSD 自己搬：處理器交代位址，SSD 讀寫主機的記憶體，搬完再留下記號。要先打開 Bus Master Enable，給它能用的位址，而且那塊記憶體不能被拿走。

- 規則：在同一個優先等級裡，後來的寫入、讀取和回覆，都不能超過前面的寫入。所以看到完成記號，資料就到了；寫完再讀一次，可以確定寫入到了。
- 反過來沒有保證：後來的寫入可以超過前面的讀取。
- Relaxed Ordering 放鬆順序，用在資料，不要用在記號。No Snoop 說的是快取，不是順序。
- 一次讀一大塊，可能一半新一半舊。要靠記號判斷，就先讀記號，再讀資料。

收回記憶體之前：先讓 SSD 停下，關掉 Bus Master Enable，等 Transactions Pending 變成 0。

--- en
For large amounts of data the SSD does the moving. The processor gives it an address, the SSD reads or writes host memory, and then leaves a mark that it is done. Bus Master Enable must be on, the address must be one the device can use, and the memory must stay in place.

- The rule: within one traffic class, a later write, read or completion must not pass an earlier memory write. So when you see the mark, the data has arrived; and a read after a write confirms that the write has arrived.
- There is no such promise the other way: a later write may pass an earlier read.
- Relaxed Ordering loosens the order. Use it for the data, not for the mark. No Snoop is about caches, not about order.
- One large read may return some new and some old content. If a mark tells you that the data is ready, read the mark first and the data afterwards.

Before you take the memory back: stop the SSD, turn off Bus Master Enable, and wait until Transactions Pending is 0.
