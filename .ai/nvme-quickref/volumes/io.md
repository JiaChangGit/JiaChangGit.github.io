slug: io
zh: I/O 命令與資料完整性
en: I/O Commands and Data Integrity
intro-zh: 寫入成功、不怕斷電、不會寫一半、資料沒有壞，是四件不同的事，也寫在不同的圖裡。這一冊練習把問題對到正確的那一張。
intro-en: A successful write, one that survives a power loss, one that is never half done and one that is not corrupted are four different things, described in different figures. This volume practises matching each question to its figure.

=== io-01
zh: AWUN 看起來夠大，斷電時也不會只寫一半嗎？
en: AWUN looks large enough. Is a write also safe from being torn by a power loss?
--- zh
不能這樣推。AWUN 是正常運作時的保證，斷電時的保證是另一個欄位 AWUPF，通常比較小。

兩個欄位的意思看 NVM Command Set 的 Figure 4。先看 namespace 有沒有自己的值（Figure 123），沒有才用 controller 的。

寫入超過 AWUPF，不代表一定會寫一半，只是沒有保證。
--- en
That does not follow. AWUN is the promise in normal operation. The promise for a power loss is another field, AWUPF, which is usually smaller.

Figure 4 of the NVM Command Set explains both. Look for the namespace's own values in Figure 123 first and use the controller's only without them.

Exceeding AWUPF does not mean that the write will be torn. It means that nothing is promised.
--- figures
N4 | AWUN、AWUPF | 正常時和斷電時，各保證多大不會被拆開
B338 374 | AWUN、AWUPF | 這個 controller 回報的值
N123 85 | NSFEAT 的 NSABP | namespace 有沒有自己的值
N71 | NLB | 這筆寫入有多長
--- explain
資料庫想把頁的大小設成和 AWUN 一樣，省掉自己的兩次寫入。斷電測試卻發現，有一頁是一半新、一半舊：

```draw 760 230 | 三條橫條比較大小。這筆寫入的長度小於 AWUN，大於 AWUPF。正常運作時不會被拆開，斷電時沒有保證。
text 150 49 "這筆寫入" end strong
box a 162 26 320 36 "NLB 說明有多長" accent
text 150 103 "① AWUN" end strong
box b 162 80 420 36 "正常運作時的保證" soft
text 150 157 "② AWUPF" end strong
box c 162 134 180 36 "斷電時的保證" soft
line 482 20 482 176 dash
text 594 104 "寫入比它短：不會拆開" start muted
text 494 157 "寫入比它長：斷電時沒有保證" start accent
caption 依 NVM Command Set 1.3 Figure 4 整理，長度只是示意。
```

把寫入的長度畫進來，就看得出來：它沒有超過 ①，但超過了 ②。平常測不出問題，只有斷電才會碰到。

所以問題問的是斷電，就要看 ②。同時要確認值從哪裡來：NSABP 有設定，表示 namespace 有自己的一組值，Figure 4 會說明怎麼選，見 [[io-02]]。

想在斷電時也不被拆開，寫入要縮到 ② 以內，或由軟體自己保護。**FUA 管的是有沒有寫進媒體，和會不會拆開無關**，見 [[io-04]]。觀念見 [[Q323]]。
--- confuse
AWUN 夠大，就什麼情況都不會拆開 | 斷電要看 AWUPF
超過 AWUPF，就一定會寫一半 | 只是沒有保證
設定 FUA，就不會寫一半 | 那是另一件事
看 controller 的值就夠 | namespace 可能有自己的值

=== io-02
zh: NAWUPF 是 0，表示斷電時完全沒有保證嗎？
en: NAWUPF is 0. Does it mean no promise at all for a power loss?
--- zh
不是。namespace 的這個欄位是 0，表示「沒有另外規定，沿用 controller 的 AWUPF」。

先看 Figure 123 的 NSABP，確定 namespace 的欄位有效；再看 NAWUPF 是不是 0；是 0 就回到 Identify Controller 的 AWUPF。

controller 的 AWUPF 是 0 時，意思又不一樣：它從 0 開始算，0 就是一個 LBA。
--- en
No. A 0 in this namespace field means that nothing special is set and the controller's AWUPF applies.

See NSABP in Figure 123 to learn whether the namespace fields are valid, then NAWUPF. If it is 0, go back to AWUPF of Identify Controller.

A 0 in the controller's AWUPF means something else. It counts from 0, so 0 is one LBA.
--- figures
N123 85 | NSFEAT 的 NSABP | namespace 的這幾個欄位有沒有意義
N123 88 | NAWUN、NAWUPF | namespace 自己的值；0 表示沿用
B338 374 | AWUN、AWUPF | controller 的值；從 0 開始算
N4 | 整張表 | 兩邊的值怎麼配合
--- explain
解碼工具把所有「原子性」的欄位都加一顯示。NAWUPF 是 0，畫面上就變成「一個 LBA」，比實際的保證小很多：

```draw 760 250 | 決定用哪個值的流程。NSABP 為 0，用 controller 的值。NSABP 為 1，再看 namespace 的欄位：是 0 就沿用 controller，不是 0 就用 namespace 自己的值。
box a 10 90 160 70 "① NSABP" accent
line 170 108 236 62 arrow
line 170 142 236 190 arrow
box b 240 30 180 64 "是 0：欄位沒有意義"
box c 240 158 180 64 "② 是 1：\n看 NAWUPF"
line 420 178 486 130 arrow
line 420 202 486 206 arrow
line 420 62 486 84 arrow
box d 490 70 260 70 "③ 用 controller 的 AWUPF\n從 0 開始算" soft
box e 490 172 260 66 "④ 用 namespace 自己的值\n也從 0 開始算" soft
text 446 146 "是 0" middle muted
text 452 224 "不是 0" middle muted
caption 依 NVM Command Set 1.3 §2.1.4 和 Figure 123 整理。
```

同樣是 0，在 ② 是「去看別的地方」，在 ③ 是「一個 LBA」。**所以不能寫一個共用的規則，把所有欄位都加一。**

① 也不能跳過。NSABP 是 0 的時候，namespace 那幾個欄位的內容沒有意義，就算看起來像正常的數字，也不能用。

同一區還有邊界的欄位（NABSN、NABSPF）。它們的 0 是第三種意思：沒有邊界。邊界怎麼影響結果，見 [[io-03]]。
--- confuse
0 就是沒有保證 | 是沿用 controller 的值
所有欄位都要加一 | 先看那個欄位的 0 是什麼意思
namespace 的欄位一定有效 | 要先看 NSABP

=== io-03
zh: 長度一樣的兩筆寫入，為什麼只有一筆有原子性的保證？
en: Two writes have the same length. Why is only one promised to be atomic?
--- zh
因為另一筆跨過了邊界。有些 namespace 每隔固定的距離有一條線，一筆寫入跨過它，就不保證是一個整體。

邊界的大小和起點看 Figure 123 的 NABSN、NABSPF 和 NABO，Figure 8 用圖說明哪些寫入會跨過。

所以長度要比，起點也要比。
--- en
The other one crosses a boundary. Some namespaces have a line at fixed distances, and a write that crosses it is not promised to be one unit.

Its size and start are in NABSN, NABSPF and NABO of Figure 123, and Figure 8 shows which writes cross it.

Compare the start as well as the length.
--- figures
N123 88-89 | NABSN、NABSPF、NABO | 正常和斷電時，邊界多遠一條、從哪裡開始
N8 | 整張圖 | 哪些寫入跨過邊界
N123 85 | NSFEAT 的 MAM | 跨過之後，是全部沒有保證，還是每一段各自保證
N4 | 長度的保證 | 還是要先符合長度
--- explain
兩筆寫入都是四個 LBA，長度也都在保證之內。一筆沒事，另一筆在斷電後變成一半新、一半舊：

```draw 760 230 | 一排 LBA，每八個有一條邊界。寫入 A 從邊界開始，四個都在同一段。寫入 B 從邊界前兩個開始，跨過邊界，兩個在前段，兩個在後段。
line 40 60 740 60 muted
line 110 30 110 190 dash accent
line 390 30 390 190 dash accent
line 670 30 670 190 dash accent
text 110 22 "邊界" middle accent
text 390 22 "邊界" middle accent
text 670 22 "邊界" middle accent
box a 392 76 140 40 "① 寫入 A" soft
text 546 101 "在同一段裡" start muted
box b 320 136 140 40 "② 寫入 B" accent
text 476 161 "跨過邊界，前後各一半" start accent
text 250 48 "一段" middle muted
text 530 48 "一段" middle muted
caption 依 NVM Command Set 1.3 Figure 8 的說明舉例。
```

把 ① 和 ② 畫在邊界上，答案就很清楚。只比長度的檢查，會讓 ② 通過。

跨過以後會怎樣，要看 MAM。沒有設定時，② 整筆都沒有保證；設定時，每一段各自有保證，但兩段合起來仍然不是一個整體。

對軟體來說，最簡單的做法是讓寫入的起點和大小都對齊邊界。寫入要對齊的大小還有好幾種，見 [[Q359]]。
--- confuse
長度沒有超過就有保證 | 還不能跨過邊界
邊界一定從 LBA 0 開始 | 要看 NABO
設定了 MAM，跨過邊界也是一個整體 | 是每一段各自保證

=== io-04
zh: 寫入成功了，要怎麼確認斷電後還在？
en: A write succeeded. How can one confirm that it survives a power loss?
--- zh
先看有沒有開啟會揮發的寫入快取。有，就要看這筆寫入有沒有設 FUA，或之後有沒有成功的 Flush。

能力看 Identify 的 VWC，現在有沒有開看 Figure 471 的 WCE，FUA 看 Figure 71。

成功的 CQE 沒有說資料在快取還是媒體。兩種都有可能，不能只挑一種說。
--- en
See whether a volatile write cache is enabled. If so, look for FUA on the write itself or for a later Flush that succeeded.

Capability is VWC in Identify, the present setting is WCE in Figure 471, and FUA is in Figure 71.

A successful CQE does not say whether the data is in the cache or on the media. Either is possible.
--- figures
B338 374 | VWC | 有沒有會揮發的寫入快取
B471 465 | WCE | 快取現在有沒有開啟
N71 | FUA | 這筆寫入完成之前，要不要先寫進媒體
B346 391 | VWCNP | 這個 namespace 是不是沒有用到快取
B §7.2 567 | Flush 的說明 | 一次 Flush 會涵蓋哪些寫入
--- explain
客戶說斷電後少了最後幾筆資料，紀錄裡每一筆都是成功。要判斷有沒有問題，一筆一筆問下面的問題：

```draw 760 250 | 判斷順序。沒有開啟揮發快取，完成就代表已保存。有開啟時，看 FUA；有設 FUA，完成時已保存。沒有 FUA，看之後有沒有成功的 Flush；有就已保存，沒有就無法確定。
box a 10 40 170 76 "① 有開啟\n揮發快取嗎？" accent
line 180 78 216 78 arrow
text 198 66 "有" middle muted
box b 220 40 160 76 "② 這筆有\nFUA 嗎？" accent
line 380 78 416 78 arrow
text 398 66 "沒有" middle muted
box c 420 40 160 76 "③ 之後有成功\n的 Flush 嗎？" accent
line 580 78 616 78 arrow
text 598 66 "沒有" middle muted
box d 620 40 130 76 "不能確定" dash
line 95 116 95 170 arrow
line 300 116 300 170 arrow
line 500 116 500 170 arrow
box e 10 174 570 46 "已經保存" soft
text 108 148 "沒有" start muted
text 313 148 "有" start muted
text 513 148 "有" start muted
caption 依 Base 2.4 Figure 471、§7.2 和 NVM Command Set 1.3 Figure 71 整理。
```

① 用兩張圖回答：VWC 說有沒有這個東西，WCE 說現在開了沒有。只看 VWC 不夠。

③ 的順序很重要。Flush 只涵蓋它送出之前已經完成的寫入。和寫入同時送出的 Flush，不能保證包含那一筆。

走到最右邊，答案是「不能確定」，**不是「一定沒有保存」**。報告要寫清楚這個差別。觀念見 [[Q322]]。
--- confuse
CQE 成功，就是寫進媒體了 | 可能還在快取
有快取，資料就一定會不見 | 不一定，只是沒有保證
Flush 會包含同時送出的寫入 | 只包含送出之前已經完成的
VWC 有設定，就表示快取開著 | 現在的狀態看 WCE

=== io-05
zh: 兩筆寫入都設了 FUA，為什麼還要自己排順序？
en: Both writes use FUA. Why must the host still order them?
--- zh
FUA 只管自己這一筆：完成之前要寫進媒體。兩筆誰先完成，FUA 沒有規定，同一個 SQ 的先後也沒有。

FUA 的意思看 Figure 71，順序的規則看 NVM Command Set 的 §2.1.2。

要讓資料比索引先保存，就先送資料，等它成功，再送索引。
--- en
FUA concerns one command only: it must reach the media before it completes. It sets no order between two commands, and neither does their place in the SQ.

The meaning of FUA is in Figure 71, and the ordering rule in §2.1.2 of the NVM Command Set.

To have data saved before its index, submit the data, wait for success and then submit the index.
--- figures
N71 | FUA | 只規定這一筆完成之前要做到什麼
N §2.1.2 14 | 整節 | 兩筆命令之間，沒有先後的保證
N4 | 長度的保證 | 兩筆寫入也不會合成一個整體
--- explain
程式先寫資料，再寫一筆指到它的索引，兩筆都設 FUA，一起送出去。斷電後，索引在，資料不在：

```draw 760 260 | 兩種送法。上面兩筆一起送，索引可能先保存，資料還沒有，這時斷電就出問題。下面先送資料，等到成功再送索引，索引保存時資料一定已經在了。
text 10 30 "① 一起送" start strong
box a1 130 12 110 40 "送出兩筆"
box a2 260 12 150 40 "索引先保存" accent
line 440 6 440 100 dash
text 450 28 "這時斷電" start accent
box a3 260 58 310 40 "資料還在寫" dash
text 584 82 "索引指到不存在的資料" start muted
text 10 170 "② 等成功再送" start strong
box b1 130 152 110 40 "送資料" soft
box b2 250 152 130 40 "資料成功" accent
box b3 390 152 110 40 "送索引" soft
box b4 510 152 130 40 "索引成功" accent
text 130 224 "索引保存的時候，資料一定已經在了" start muted
caption 依 NVM Command Set 1.3 §2.1.2 和 Figure 71 舉例。
```

① 的兩筆都遵守了 FUA。問題不在 FUA，而在沒有人規定順序。Figure 71 裡找不到任何「等前一筆」的說明，因為那不是它的工作。

② 把順序交給 Host：等到資料的 CQE 成功，才送索引。這時中間斷電，最多是少了索引，不會指到空的地方。

但 ② 也沒有讓兩筆變成一個整體。要兩筆一起成功或一起失敗，需要日誌或其他設計。命令的順序見 [[Q38]]。
--- confuse
放在同一個 SQ，就會照順序完成 | 沒有這個保證
FUA 會讓後面的命令等前面的 | 它只管自己這一筆
照順序送，兩筆就是一個整體 | 只保證先後，不保證一起成功

=== io-06
zh: PRACT 設成 1，Host 還要準備 metadata 嗎？
en: With PRACT set, does the host still supply metadata?
--- zh
看 metadata 有多大。剛好等於保護資訊的大小時，controller 會自己產生，Host 不用傳；比它大時，Host 還是要傳整份 metadata。

metadata 多大看 Figure 125 的 MS，寫入時的處理看 Figure 174，讀取看 Figure 175。

PRACT 決定誰處理保護資訊，不是「metadata 少傳一點」的開關。
--- en
It depends on the size of the metadata. If it equals the protection information, the controller creates it and the host sends none. If it is larger, the host still sends all of it.

The size is MS in Figure 125. Writing is drawn in Figure 174 and reading in Figure 175.

PRACT says who handles the protection information. It is not a switch for sending a little less metadata.
--- figures
N125 | MS | 每個 LBA 的 metadata 多大
N128 102 | PIF | 保護資訊用哪一種格式，決定它有多大
N174 | PRACT=1 的兩種情況 | 寫入時，Host 傳什麼、媒體上存什麼
N175 | 兩種讀取情況 | 讀取時，Host 收到什麼
N154 | 整張圖 | metadata 另外放時，buffer 怎麼排
--- explain
移植驅動時，看到 PRACT 設成 1，就把 metadata 的 buffer 拿掉。一種碟正常，另一種碟出錯：

```draw 760 260 | PRACT 為 1 的兩種寫入。metadata 和保護資訊一樣大時，Host 只傳資料，controller 產生保護資訊。metadata 比較大時，Host 傳資料和整份 metadata，controller 把其中保護資訊的部分換掉。
text 10 34 "① metadata 剛好等於保護資訊" start strong
box a 10 48 220 46 "Host：只傳資料" soft
line 230 71 296 71 arrow
box b 300 48 200 46 "資料"
box b2 500 48 110 46 "保護資訊" accent
text 624 76 "由 controller 產生" start muted
text 10 144 "② metadata 比較大" start strong
box c 10 158 160 46 "Host：資料" soft
box c2 170 158 110 46 "metadata" soft
line 280 181 326 181 arrow
box d 330 158 170 46 "資料"
box d2 500 158 70 46 "其他"
box d3 570 158 100 46 "保護資訊" accent
text 500 230 "整份都要傳，controller 只換掉保護資訊的部分" middle muted
caption 依 NVM Command Set 1.3 Figure 174 整理。
```

先看 MS 和保護資訊的大小，才知道要看圖的哪一半。保護資訊多大，由 Figure 128 的格式決定，不是每種都一樣。

② 容易被忽略，因為 ① 是比較常見的格式。**在 ② 少給 buffer，controller 會去讀或寫到不屬於它的記憶體。**

讀取時同樣分成兩種，看 Figure 175。metadata 怎麼放是另一個問題：和資料接在一起，還是另外一塊，見 [[Q354]]。保護資訊能檢查什麼，見 [[Q326]]。
--- confuse
PRACT=1，就都不用傳 metadata | 只有剛好一樣大時才不用
保護資訊的大小都一樣 | 要看格式
寫入和讀取看同一張圖 | 寫入看 Figure 174，讀取看 Figure 175

=== io-07
zh: Deallocate 之後讀到的不是 0，是不是失敗了？
en: After a deallocate the data is not 0. Did it fail?
--- zh
不一定。讀出來是什麼，由裝置回報。可能全部是 0，可能全部是 1，也可能沒有固定的值。

看 Figure 123 的 DLFEAT。另外看 Error Recovery 的 DULBE，它開啟時，讀取這種區塊會得到錯誤，而不是資料。

讀到什麼，都不能證明舊資料已經安全清除。
--- en
Not necessarily. The device reports what such a block returns. It may be all zeros, all ones or no fixed value.

See DLFEAT in Figure 123. Also see DULBE in Error Recovery: when it is enabled, reading such a block gives an error instead of data.

Whatever is returned does not prove that the old data has been erased securely.
--- figures
N123 88 | DLFEAT | deallocate 之後，讀出來會是什麼
N47 | LBA 和長度 | 哪些範圍被 deallocate
B198 210 | FID、SEL | 怎麼讀出 Error Recovery 現在的設定
N §4.1.3.3 66 | DULBE | 開啟時，讀取會得到錯誤
--- explain
驗證程式 deallocate 一段範圍，再讀回來檢查是不是 0。換一個型號就全部不通過，但命令都成功：

```draw 760 240 | 兩個條件決定結果。DULBE 開啟時，讀取得到錯誤。關閉時，看 DLFEAT：可能是全部 0，可能是全部 1，也可能沒有回報固定的值。
box a 10 80 190 70 "① DULBE\n有沒有開啟？" accent
line 200 98 266 60 arrow
line 200 132 266 172 arrow
text 226 66 "有" middle muted
text 222 172 "沒有" middle muted
box b 270 30 220 56 "讀取得到錯誤"
box c 270 146 220 56 "② DLFEAT 說是什麼？" accent
line 490 162 546 124 arrow
line 490 174 546 174 arrow
line 490 186 546 222 arrow
text 556 120 "全部是 0" start
text 556 179 "全部是 1" start
text 556 228 "沒有固定的值" start
caption 依 NVM Command Set 1.3 Figure 123 和 §4.1.3.3 整理。
```

驗證程式的預期值，應該從 ② 讀出來，不要寫死。① 也要一起記錄，否則兩台設定不同的碟，會得到完全不同的結果。

DULBE 是一個 Feature，所以用 Get Features 讀，命令的欄位在 Figure 198。能不能設定，還要看 namespace 有沒有支援。

**deallocate 只是告訴 controller 這些資料不要了**，不是清除。需要保證清除時，要用 Sanitize 這類命令。觀念見 [[Q325]] 和 [[Q119]]。
--- confuse
deallocate 之後一定讀到 0 | 由 DLFEAT 決定
讀取得到錯誤，就是媒體壞了 | 可能是 DULBE 開著
讀到 0，就是已經安全清除 | 只是讀取的結果

=== figures
N22 | I/O 命令的編號表。先確認是哪個 command set，同一個編號在別的 command set 是另一種命令。 | The opcodes of the I/O commands. Settle the command set first, since the same number means something else in another one.
N53 | Read 從哪個 LBA 開始，分成兩個 Dword。 | The starting LBA of Read, split over two Dwords.
N54 | Read 的選項：NLB 是讀幾個 LBA（從 0 開始算），還有 FUA 和保護資訊的檢查。 | The options of Read: NLB is the number of LBAs, counted from 0, followed by FUA and the protection checks.
N70 | Write 從哪個 LBA 開始。它是 LBA，不是記憶體位址。 | The starting LBA of Write. It is an LBA, not a memory address.
N39 | Copy 的來源描述有好幾種格式。看能不能指定別的 namespace，以及保護資訊用哪一種。 | Copy has several source formats. They differ in whether another namespace can be named and in the protection format.
N83 | Write Zeroes 的選項：多長、要不要同時 deallocate、要不要整個 namespace。 | The options of Write Zeroes: the length, whether to deallocate as well, and whether to cover the whole namespace.
N153 | metadata 接在每個 LBA 的資料後面時，buffer 裡怎麼排。 | How the buffer is laid out when metadata follows the data of each LBA.
N155 | 最小的一種保護資訊：Guard、Application Tag 和 Reference Tag 各在哪裡。 | The smallest protection information: where the Guard, Application Tag and Reference Tag lie.
N157 | Guard 比較長的格式。後面一塊由 Storage Tag 和 Reference Tag 分著用。 | A format with a longer Guard. The last part is shared by the Storage Tag and the Reference Tag.
N159 | Guard 最長的格式。一樣要看 Storage Tag 占多少，才知道 Reference Tag 剩多少。 | The format with the longest Guard. The size of the Storage Tag again decides what is left for the Reference Tag.
