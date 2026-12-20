slug: data-io
zh: 讀寫資料：成功到底保證了什麼
en: Reading and writing data: what success guarantees
intro-zh: 一筆讀寫成功，代表的事比想像中少。資料可能還在快取、可能和別人的寫入混在一起，也可能根本沒有檢查過內容。這一冊從實際碰到的疑問出發，說明每一種命令保證了什麼、沒有保證什麼。
intro-en: A successful read or write promises less than one may think. The data may still sit in a cache, may be mixed with another write, or may never have been checked. This volume starts from doubts met in practice and shows what each command guarantees and what it does not.

=== 321
zh: 讀寫長度要符合哪些限制？超過會怎樣？
en: Which limits apply to the length of a read or write, and what if it is exceeded?
--- zh
要同時符合兩種限制。一筆命令傳輸的資料不能超過 MDTS，讀寫的範圍也不能超出 namespace 的結尾。

兩者的 Status 不同。超過 MDTS 是 Invalid Field in Command，超出結尾是 LBA Out of Range。

MDTS 是 0 表示沒有上限。不傳資料的命令，例如 Verify 和 Write Zeroes，不受 MDTS 管，另外有自己的限制。
--- en
Two limits apply together. The data moved by one command may not exceed MDTS, and the range may not go past the end of the namespace.

Their status values differ. Beyond MDTS it is Invalid Field in Command, and beyond the end it is LBA Out of Range.

MDTS of 0 means no limit. Commands that move no data, such as Verify and Write Zeroes, are not covered by MDTS and have limits of their own.
--- answer
要同時符合兩種限制。一筆命令傳輸的資料不能超過 MDTS，超過會得到 Invalid Field in Command；讀寫的範圍也不能超出 namespace 的結尾，超出會得到 LBA Out of Range。

MDTS 是 0 表示沒有上限。不傳資料的命令，例如 Verify 和 Write Zeroes，不受 MDTS 管，另外有自己的限制。
--- figures
B §5.2.14.2.1 F338 342 | MDTS 欄位 | 一筆命令最多傳多少，哪些命令不適用
N §3.1.2 25 | LBA Out of Range | 超出 namespace 結尾時的 Status
N §4.1.5.1 F123 85 | NSZE 欄位 | namespace 到哪裡結束
--- explain
驅動程式在新碟上偶爾出現 Invalid Field in Command，只發生在大檔案。長度這件事要過兩道關，錯在哪一道，Status 就不同：

```draw 760 230 | 兩道檢查。第一道看一筆命令傳輸的資料量是否超過 MDTS，超過是 Invalid Field in Command。第二道看範圍是否超出 namespace 結尾，超過是 LBA Out of Range。
box a 20 40 220 80 "① 一次搬太多？\n和 MDTS 比" soft
line 240 80 286 80 arrow accent
box b 290 40 220 80 "② 超出結尾？\n和 NSZE 比" soft
line 510 80 556 80 arrow accent
box c 560 40 180 80 "長度沒有問題" accent
line 130 120 130 156 arrow
text 130 178 "Invalid Field in Command" middle
text 130 200 "切成幾筆再送" middle muted
line 400 120 400 156 arrow
text 400 178 "LBA Out of Range" middle
text 400 200 "檢查起點和長度" middle muted
caption 依 Base 2.4 Figure 338 和 NVM Command Set 1.3 §3.1.2 整理。圖上的先後只是方便說明。
```

① MDTS 看的是傳輸的資料量，不是 LBA 數。metadata 和資料放在一起傳的時候，算不算進去要看 controller 的宣告，所以換了格式，同樣的 LBA 數可能變成超過。

② 範圍要從起點算起。長度合法、起點太後面，一樣會超出結尾。

規格用 should not 要求 Host 不要超過 MDTS，真的超過時，命令會被中止。

所以拆命令時要算兩次。先照 MDTS 決定每一筆最多多長，再確認最後一筆沒有超出 namespace 的結尾。想要效能好，每一段的大小還要配合裝置建議的單位，見 [[Q359]]。
--- confuse
MDTS 是 0，表示不能傳資料 | 表示沒有上限
Write Zeroes 也受 MDTS 限制 | 它不傳資料，另外有自己的大小限制
超過 MDTS 時，controller 會自己分成幾次傳 | 命令會被中止，要由 Host 拆開

=== 359
zh: 寫入要對齊哪些大小，效能才會好？
en: Which sizes should a write align to for good performance?
--- zh
看 Identify Namespace 的建議值。長度用 NPWG 的倍數，起點對齊 NPWA，並且不要跨過 NOIOB 的邊界。

裝置內部一次處理一整塊。只寫其中一部分，它就要先把其他部分讀出來，合併之後再寫，因此變慢。

這些都是建議。沒有照做，資料還是正確的，只是比較慢。
--- en
Look at the recommendations in Identify Namespace. Use a length that is a multiple of NPWG, start on an NPWA boundary, and do not cross a NOIOB boundary.

The device works on whole units internally. Writing only part of one makes it read the rest, merge and write again, which is slower.

These are recommendations. Ignoring them keeps the data correct and only costs speed.
--- answer
看 Identify Namespace 的建議值。長度用 NPWG 的倍數，起點對齊 NPWA，而且一筆命令不要跨過 NOIOB 的邊界。讀取、收回空間也各有自己的建議值。OPTPERF 說明裝置有沒有提供這些欄位。

都是建議，不照做也不會出錯，只是效能可能下降。它們和原子性的邊界是兩回事，要分開檢查。
--- figures
N §5.2.2 122-123 | 寫入、收回和讀取的建議 | 長度和起點各要配合哪個欄位
N §4.1.5.1 F123 90-91 | NPWG、NPWA、NOWS | 裝置建議的單位是多少
N §5.2.2.1 F145 124 | 跨過和沒有跨過邊界的例子 | NOIOB 怎麼影響效能
N §4.1.5.1 F123 85 | OPTPERF | 哪些欄位有提供
--- explain
同一顆 SSD，換了分割區的起點之後，寫入速度只剩一半。檔案大小、程式都沒有變，變的只是對不對齊：

```draw 760 260 | 裝置內部以一塊為單位。對齊的寫入剛好填滿兩塊。沒有對齊的寫入跨過三塊，頭尾兩塊只寫一部分，要先讀出再合併。虛線是單位的邊界。
text 10 60 "① 有對齊" start
text 10 160 "② 沒對齊" start
line 120 30 120 210 dash muted
line 270 30 270 210 dash muted
line 420 30 420 210 dash muted
line 570 30 570 210 dash muted
box a 120 38 300 40 "剛好兩塊，直接寫" accent
text 590 64 "快" start
box b1 200 138 70 40 "" dash
box b2 270 138 150 40 "完整的一塊" soft
box b3 420 138 80 40 "" dash
text 590 150 "頭尾要先讀出來，" start
text 590 172 "合併再寫，比較慢" start
text 345 238 "虛線的間隔是裝置建議的單位（NPWG）" middle muted
caption 示意圖，依 NVM Command Set 1.3 §5.2.2 繪製。先讀再合併是常見的實作，規格只說效能可能受限。
```

① 的起點和長度都剛好。② 的資料量一樣多，卻碰到三塊，頭尾兩塊各只寫了一部分。開頭的例子就是分割區的起點沒有對齊，讓每一筆寫入都變成 ②。

| 做什麼 | 長度的單位 | 起點的對齊 |
|---|---|---|
| 寫入 | NPWG | NPWA |
| 讀取 | NPRG | NPRA |
| 收回空間 | NPDG 或 NPDGL | NPDA 或 NPDAL |

NOIOB 是另一種邊界，建議每一筆讀寫都不要跨過它，長的命令就在邊界切開。使用 Streams 時，還有自己的建議大小，要一起考慮。
--- confuse
沒有對齊會寫入失敗 | 仍然正確，只是效能可能下降
對齊 LBA 就夠了 | 裝置建議的單位可能是很多個 LBA
對齊之後，斷電也不會寫一半 | 那要看原子性的大小和邊界（[[Q323]]）
每顆 SSD 的建議值都一樣 | 由裝置回報，換裝置或換格式之後要重新讀

=== 322
zh: 寫入已經成功，斷電後資料一定還在嗎？
en: The write succeeded. Will the data survive a power loss?
--- zh
不一定。controller 如果開著會因斷電消失的快取，資料可能還在裡面就回報成功了。

要確定留下來，有三種做法。寫入時設定 FUA，這一筆會先寫進媒體再回報；事後送 Flush，把之前完成的寫入都存好；或走完關機流程再斷電。

Flush 只管送出它之前已經完成的命令，還在路上的不算。
--- en
Not necessarily. When the controller uses a cache that loses its contents without power, it may report success while the data is still there.

Three ways make sure. With FUA on the write, the data reaches the media before success is reported. A later Flush saves every write completed before it. Or the host completes a shutdown before power goes.

Flush covers only commands that had completed before it was submitted. Those still on the way are not included.
--- answer
不一定。controller 如果開著會因斷電消失的快取，資料可能還在裡面就回報成功了。沒有這種快取，或快取已經關閉，回報完成時才算安全。

要確定留下來，有三種做法：寫入時設定 FUA，這一筆會先寫進媒體再回報；事後送 Flush，把送出 Flush 之前已經完成的寫入都存好；或走完關機流程再斷電。
--- figures
N §2.1.4.3.2 18 | a 到 e 五個條件 | 什麼情況下，讀到的可能是舊資料
B §7.2 567 | 第二段 | Flush 保證哪些命令
N §3.3.6 F71 54 | FUA 位元 | 這一筆什麼時候才能回報完成
B §5.2.14.2.1 F338 374 | VWC 欄位 | 有沒有這種快取
--- explain
資料庫說交易已經寫入，停電後卻少了最後幾筆。寫入確實成功過，只是當時還停在快取裡：

```draw 760 260 | 資料從 Host 到快取，再到媒體。一般寫入到快取就回報成功；FUA 要到媒體才回報；Flush 把先前完成的寫入從快取送到媒體。斷電會清掉快取。
box h 10 70 130 70 "Host"
box c 300 70 170 70 "快取\n斷電就消失" dash
box m 610 70 140 70 "媒體\n斷電還在" accent
line 140 90 296 90 arrow
text 218 78 "寫入" middle
line 470 105 606 105 arrow muted
text 538 94 "之後再搬" middle muted
line 385 140 385 172
line 385 172 75 172
line 75 172 75 144 arrow
text 230 192 "① 一般寫入，到這裡就回報成功" middle
line 680 140 680 222 accent
line 680 222 45 222 accent
line 45 222 45 144 arrow accent
text 360 244 "② 設定 FUA，或送出 Flush，到媒體才回報" middle accent
caption 依 Base 2.4 §7.2 和 NVM Command Set 1.3 §2.1.4.3.2 繪製。
```

① 這樣設計是為了快。大部分資料晚一點存也沒關係，由 Host 挑出重要的時刻去確認。

② FUA 管的是自己這一筆。Flush 則是一次處理同一個 namespace 之前完成的所有寫入，所以常用在一批寫入的最後。

沒有這種快取，或快取已經關閉時，Flush 會成功但沒有任何作用，每一筆寫入回報完成時就已經安全。怎麼關閉快取，見 [[Q60]]。
--- confuse
送出 Flush，就能保護所有的寫入 | 只保護送出 Flush 之前已經完成的
FUA 會讓前面的寫入也存好 | 它只管自己這一筆，也不保證順序
有備援電源的碟，這件事就不用管 | 看 controller 怎麼回報 VWC，不要靠猜測
每一筆寫入都加上 FUA 最好 | 資料最安全，但效能會下降，通常只用在關鍵的寫入

=== 323
zh: 兩個程式同時寫同一個地方，會不會各留一半？
en: Two programs write the same place at once. Can half of each remain?
--- zh
看寫入的大小。不超過 AWUN 或 NAWUN，而且沒有跨過原子邊界，結果一定是其中一筆完整的內容。超過了，就不保證整筆完整。

斷電是另一個數字。AWUPF 或 NAWUPF 以內的寫入，斷電後不是全舊就是全新。

大小足夠卻跨過邊界，保證一樣會失效，這是最容易漏掉的條件。
--- en
It depends on the size. Up to AWUN or NAWUN, and without crossing an atomic boundary, the result is always one write in full. Beyond that the write as a whole has no guarantee.

Power loss has another number. A write within AWUPF or NAWUPF is afterwards either all old or all new.

A write that is small enough but crosses a boundary loses the guarantee as well. This is the condition most often missed.
--- answer
看寫入的大小。不超過 AWUN 或 NAWUN，而且沒有跨過原子邊界，結果一定是其中一筆完整的內容。超過或跨過邊界，就不保證整筆完整。

斷電是另一個數字：AWUPF 或 NAWUPF 以內、沒有跨過邊界的寫入，斷電後不是全舊就是全新。它可能比 NAWUN 小，兩個要分開檢查。
--- figures
N §2.1.4.2.1 F5 17 | Valid 和 Invalid 的結果 | 兩筆重疊的寫入，哪些結果合法
N §2.1.4.3 17-18 | 第三段和後面兩項 | 斷電時保證什麼
N §2.1.4.4 F8 19 | 整張圖和前面的說明 | 邊界在哪裡，跨過會怎樣
N §2.1.4.1 F4 15-16 | 整張表 | 整個 controller 的值和單一 namespace 的值，哪個比較大
--- explain
檔案系統的檢查碼不對，內容看起來一半新、一半舊。先算這筆寫入有沒有資格得到保護：

```draw 760 270 | 三個例子。寫入 A 夠小，也沒有跨過邊界，有保證。寫入 B 夠小，但跨過邊界，沒有保證。寫入 C 太大，沒有保證。虛線是原子邊界。
text 10 64 "A" start
text 10 134 "B" start
text 10 204 "C" start
line 60 30 60 230 dash muted
line 260 30 260 230 dash muted
line 460 30 460 230 dash muted
line 660 30 660 230 dash muted
box a 80 42 120 36 "夠小" accent
text 480 66 "有保證，一定是完整的一筆" start accent
box b 200 112 120 36 "夠小" dash
text 480 136 "跨過邊界，沒有保證" start
box c 80 182 340 36 "超過 NAWUN" dash
text 480 206 "太大，沒有保證" start
text 360 256 "虛線是原子邊界" middle muted
caption 示意圖，依 NVM Command Set 1.3 §2.1.4 繪製，適用 Single Atomicity Mode。
```

A 和 B 一樣大，差別只在起點。所以對齊邊界和控制大小一樣重要。

C 在支援 Multiple Atomicity Mode 的裝置上會好一點。controller 依邊界把它切成幾段，每一段各自完整，但段和段之間仍然可能一新一舊。

還要分清楚兩組數字管的事。AWUN 管的是「別的命令」，AWUPF 管的是「斷電」。Host 用 Write Atomicity Normal 放棄前者時，後者不受影響。

實際要用時，先讀 namespace 自己的值（NAWUN、NAWUPF 和邊界），沒有提供才用整個 controller 的值。寫入需要比這更大的保護，就要靠上層自己的記錄，例如先寫日誌再寫資料。
--- confuse
NAWUN 夠大，斷電也安全 | 斷電要看 NAWUPF，它可能比較小
分成兩筆小的寫入，合起來也有保證 | 保證只在單一命令之內
兩筆寫入依序送出，就不會混在一起 | 沒有等第一筆完成就送第二筆，仍然可能重疊

=== 324
zh: Read、Compare、Verify 都成功了，各能證明什麼？
en: Read, Compare and Verify all succeed. What does each prove?
--- zh
Read 證明資料讀得出來，內容對不對要 Host 自己看。Verify 證明 controller 讀得到，也通過它的檢查，但資料沒有傳給 Host。Compare 證明內容和 Host 提供的完全一樣。

想定期巡檢又不想佔頻寬，用 Verify。想確認寫進去的就是那一份，用 Compare。

Compare 預設不一定比對媒體上的那一份，要加上 FUA 才會先寫進媒體再比。
--- en
Read proves that the data can be read; whether it is right is for the host to judge. Verify proves that the controller can read it and that its checks pass, with nothing sent to the host. Compare proves that the contents equal what the host supplied.

For a regular check without using bandwidth choose Verify. To confirm that exactly this copy was written choose Compare.

Compare does not always look at the copy on the media. FUA makes it commit the data there first.
--- answer
Read 證明資料讀得出來，內容對不對要 Host 自己看。Verify 證明 controller 讀得到，也通過它的檢查，但資料沒有傳給 Host。Compare 證明內容和 Host 提供的完全一樣。

想定期巡檢又不想佔頻寬，用 Verify；想確認寫進去的就是那一份，用 Compare，而且要加上 FUA，才會先寫進媒體再比。
--- figures
N §3.3.5 51 | 前三段 | Verify 做了什麼、不做什麼
N §3.3.1 27-28 | 前兩段 | Compare 和誰比，不一樣時怎麼回報
N §3.3.1 F27 28 | FUA 位元 | Compare 怎麼確保比的是媒體上的內容
--- explain
備份完成後要驗證，有人建議把資料全部讀回來再比一次。這樣最直接，也最花時間。三個命令看的地方其實不一樣：

```draw 760 250 | 三個命令的範圍。Read 把資料從裝置送到 Host，由 Host 判斷。Verify 只在裝置裡檢查，不傳資料。Compare 由 Host 送來一份，在裝置裡比較。
text 120 24 "Host" middle
text 560 24 "裝置" middle
line 330 34 330 226 dash muted
text 10 70 "① Read" start
box r 420 46 280 40 "讀出資料"
line 416 66 216 66 arrow accent
text 210 71 "自己判斷對不對" end
text 10 140 "② Verify" start
box v 420 116 280 40 "讀出並檢查，資料不傳" soft
line 416 136 336 136 arrow muted
text 300 141 "只收到結果" end muted
text 10 210 "③ Compare" start
text 230 211 "送來一份" end
line 236 206 416 206 arrow accent
box c 420 186 280 40 "在裡面比較" accent
caption 依 NVM Command Set 1.3 §3.3.1、§3.3.4 和 §3.3.5 繪製。
```

① 要把資料整份搬回來，最花頻寬。② 只在裝置裡讀，適合大範圍的巡檢。③ 也要傳一次資料，只是方向相反，換來的是確切的答案。

Verify 通過，只說明資料和寫入時保存的檢查資訊一致。如果 Host 一開始就寫錯內容，Verify 看不出來。

Compare 不一致時，命令以 Compare Failure 結束，這不是媒體故障，而是兩邊內容真的不同。
--- confuse
Verify 成功，表示內容是 Host 想要的 | 它不知道 Host 想要什麼，只檢查一致性
Compare Failure 表示碟壞了 | 表示內容和 Host 提供的不一樣
三個命令都成功，資料就一定正確 | Read 和 Verify 都不知道「正確」的內容是什麼，只有 Compare 有東西可以比

=== 325
zh: 刪除過的資料，讀出來一定是 0 嗎？
en: Does deleted data always read back as zeros?
--- zh
看用哪一個命令。Write Zeroes 成功後讀成功，一定是 0。Deallocate 只是建議 controller 收回空間，可以不做，所以沒有這種保證。

真的收回之後，讀到什麼由 DLFEAT 說明，可能是全 0、全 1，或沒有說明是哪一種。

Host 也可以要求讀到這種區塊時直接失敗，這時會得到 Deallocated or Unwritten Logical Block。
--- en
It depends on the command. After a successful Write Zeroes, a successful read is always zeros. Deallocate only suggests that the controller take the space back, which it may decline, so there is no such promise.

What a deallocated block reads as is described by DLFEAT: all zeros, all ones, or not stated which of the two.

The host may also ask for such reads to fail. They then end with Deallocated or Unwritten Logical Block.
--- answer
看用哪一個命令。Write Zeroes 成功後讀取，一定是 0。Deallocate 只是建議 controller 收回空間，可以不做，所以沒有這種保證。真的收回之後，讀到什麼由 DLFEAT 說明，可能是全 0、全 1，或沒有說明。

Host 也可以開啟 DULBE，要求讀到這種區塊時直接失敗，這時會得到 Deallocated or Unwritten Logical Block。
--- figures
N §3.3.8 57 | After successful completion 開頭的那段 | Write Zeroes 之後讀到什麼
N §3.3.3 F46 44-45 | AD 位元 | Deallocate 用的是 may，可以不做
N §3.3.3.2.1 47-48 | 三種讀取結果和 DULBE 的說明 | 收回之後讀到什麼，怎麼改成回報錯誤
--- explain
虛擬機的磁碟刪掉後重新分配，新的使用者卻讀到前一個人的資料。問題常常出在以為 Deallocate 就等於清空：

```draw 760 250 | 兩條路徑。Write Zeroes 成功後讀到 0。Deallocate 之後分兩種：controller 沒有收回，讀到舊資料；真的收回，依 DLFEAT 讀到全 0 或全 1。開啟 DULBE 時，讀取會失敗。
box a 10 30 190 50 "① Write Zeroes" accent
line 200 55 456 55 arrow accent
box a2 460 30 290 50 "讀到 0" accent
box b 10 130 190 50 "② Deallocate"
line 200 145 246 145
line 246 145 246 115
line 246 115 456 115 arrow
text 350 106 "controller 沒有收回" middle
box b2 460 92 290 44 "③ 讀到原來的資料" dash
line 200 165 246 165
line 246 165 246 191
line 246 191 456 191 arrow
text 350 182 "真的收回" middle
box b3 460 160 290 64 "④ 依 DLFEAT，全 0 或全 1\n開啟 DULBE 時，讀取失敗" soft
caption 依 NVM Command Set 1.3 §3.3.3、§3.3.3.2.1 和 §3.3.8 整理。
```

① 的結果最明確。② 有兩種可能，Host 事先不知道是哪一種，開頭的例子就是讀到了 ③ 舊資料。④ 才是空間真的收回的情況。

兩個命令的目的不同。Write Zeroes 要的是內容變成 0，controller 為了省事，可以順便收回空間，前提是讀出來仍然是 0。Deallocate 要的是告訴 controller「這些我不用了」，內容是什麼不重要。

所以要避免別人讀到舊資料，用 Write Zeroes。要徹底清除，讓資料無法用任何方法找回來，那是 Sanitize 的工作（[[Q119]]）。
--- confuse
Deallocate 成功，空間就一定收回了 | 規格用的是 may，controller 可以不做
收回的區塊每次讀到的值可能不同 | 在重新寫入之前，規格要求每次都一樣
Write Zeroes 會真的把 0 寫到媒體上 | controller 可以只收回空間，只要讀出來是 0 就符合

=== 326
zh: 資料已經壞了，PI 檢查為什麼沒有發現？
en: The data was corrupt, so why did the PI check miss it?
--- zh
先看有沒有真的檢查。PRCHK 用三個位元決定要比哪幾項，沒有打開的就不比。另外，儲存的 Application Tag 如果是全 1，Type 1 和 Type 2 的檢查會整個關閉。

PI 是跟著每個區塊的小標籤，裡面有內容的檢查碼，以及它應該在哪個位置。

還有一種漏網。Host 寫入時讓 controller 自動產生 PI，壞掉的內容也會得到正確的檢查碼。
--- en
See first whether anything was checked. Three bits in PRCHK choose what to compare, and what is off is not compared. Also, a stored Application Tag of all ones switches off every check for Type 1 and Type 2.

PI is a small label on each block, holding a check code of the contents and the place where the block belongs.

One more case slips through. If the host lets the controller generate PI on a write, corrupt contents receive a correct check code too.
--- answer
先看有沒有真的檢查。PRCHK 用三個位元決定要比哪幾項，沒有打開的就不比。另外，儲存的 Application Tag 如果是全 1，Type 1 和 Type 2 的檢查會整個關閉。

還有一種漏網：寫入時讓 controller 自動產生 PI（PRACT=1），在那之前就壞掉的內容，也會得到正確的檢查碼。想保護整段路徑，要由 Host 產生。
--- figures
N §5.3.3 151-152 | 三種檢查，和 Protection checking may be disabled 開頭的那段 | 各比對什麼，什麼時候全部關閉
N §2.1.5 F11 21-22 | PRACT 和 PRCHK 欄位 | 誰產生標籤，檢查哪幾項
N §5.3.2.1 141-142 | 第三段和第四段 | 寫入時，controller 是檢查還是覆蓋
N §5.3.1.1 F155 131 | 整張圖 | 標籤裡有哪三個部分
--- explain
端到端保護的測試裡，工程師故意弄壞資料，命令卻照樣成功。先確認標籤是誰貼的、貼在什麼時候：

```draw 760 260 | 資料路徑由應用程式、Host 記憶體、controller 到媒體。Host 自己產生 PI 時，從 Host 到媒體都受保護。由 controller 產生時，只保護 controller 到媒體，前面壞掉的內容會被貼上正確的標籤。
box a 10 30 150 50 "應用程式"
line 160 55 206 55 arrow muted
box b 210 30 150 50 "Host 記憶體"
line 360 55 406 55 arrow muted
box c 410 30 150 50 "controller"
line 560 55 606 55 arrow muted
box d 610 30 140 50 "媒體"
text 10 128 "① Host 貼標籤" start
box e 210 108 540 34 "這一段都受保護" accent
text 10 188 "② controller 貼標籤" start
box f 410 168 340 34 "只保護這一段" soft
text 300 190 "壞了也看不出來" middle
text 380 240 "PRACT=0 由 Host 提供，PRACT=1 由 controller 產生" middle muted
caption 依 NVM Command Set 1.3 §5.3 和 §5.3.2.1 繪製，以 Type 1 的寫入為例。
```

① 的標籤從 Host 就貼上，中間任何一段改壞都看得出來。② 的標籤到 controller 才貼，前面的錯誤會被當成正確的內容保存下來。

標籤裡的三個部分各抓一種錯。Guard 抓內容改變；Reference Tag 抓放錯位置，例如 A 的資料寫到 B；Application Tag 由 Host 自己定義用途，controller 不解釋它的意思。

所以測試要對準目標。改了內容卻只開 Reference Tag 檢查，當然抓不到。Type 3 也要注意，它不應該比對 Reference Tag，位置錯了不會發現。
--- confuse
namespace 有 PI，每次讀取就一定會檢查 | 要看命令的 PRCHK，也要看 Application Tag 是不是全 1
PRACT 設成 1 最安全，因為 controller 會處理 | 它只保護 controller 之後的路徑
PI 檢查失敗，資料就救不回來 | 它只負責發現。能不能恢復，要看有沒有別的備份

=== 327
zh: Copy 做到一半失敗，怎麼知道哪些已經複製了？
en: A Copy failed partway. How do you know what was copied?
--- zh
看 CQE 的 Dword 0，它是編號最小、沒有成功的那一段。在它前面的都成功了，從它開始，後面的都不能確定。

Copy 可以一次指定好幾段來源，controller 不一定照順序做，所以後面的可能已經完成，也可能只做了一部分。

Dword 0 是 0 有兩種可能，什麼都沒寫，或第一段就沒有成功。
--- en
Read Dword 0 of the CQE. It is the lowest numbered range that did not succeed. Everything before it was copied, and from it onward nothing is certain.

One Copy may name several source ranges, and the controller need not process them in order, so later ones may be complete or only partly done.

Dword 0 of 0 leaves two possibilities: nothing was written, or the first range already failed.
--- answer
看 CQE 的 Dword 0，它是編號最小、沒有成功的那一段。在它前面的都成功了，從它開始，後面的都不能確定，因為 controller 不一定照順序做。

Dword 0 是 0，表示第一段就沒有成功，可能什麼都沒寫。失敗之後，目的地不會恢復成原來的內容。
--- figures
N §3.3.2.5 43 | If the command completes with failure 開頭的清單 | Dword 0 的意思，哪些不能確定
N §3.3.2.5 F43 43-44 | 整張表 | Copy 常見的失敗原因
--- explain
搬移虛擬磁碟時 Copy 失敗了，程式想從中斷的地方接著做。規格舉的例子很清楚，六段裡面 3 和 4 沒有成功：

```draw 760 190 | 六段來源，編號 0 到 5。0、1、2 和 5 成功，3 和 4 失敗。Dword 0 是 3。Host 只能確定 0 到 2 成功，3 以後都要重做。
box r0 20 50 110 50 "0 成功" soft
box r1 140 50 110 50 "1 成功" soft
box r2 260 50 110 50 "2 成功" soft
box r3 380 50 110 50 "3 失敗" accent
box r4 500 50 110 50 "4 失敗" dash
box r5 620 50 110 50 "5 成功" dash
line 435 24 435 46 arrow accent
text 435 16 "Dword 0 = 3" middle accent
line 20 124 370 124 muted
text 195 146 "① Host 可以確定" middle
line 380 124 730 124 muted
text 555 146 "② Host 不能確定，從 3 開始重做" middle
caption 依 NVM Command Set 1.3 §3.3.2.5 的例子繪製。
```

① 以前的都不用重做。② 開始就要當成未知，包括其實已經成功的第 5 段。

第 5 段其實成功了，但 CQE 沒有說。Host 從 3 開始重做，會把 5 再複製一次，來源沒有改變的話，結果相同。

重做之前要先確認來源和目的還是原來的樣子。有些失敗重試也沒有用，例如格式不相容，或超過一次可以複製的數量，要先改命令。
--- confuse
Dword 0 是 3，表示只有第 3 段失敗 | 它是最小的那個，後面可能還有
失敗之後，目的地會恢復成原來的內容 | 不會，可能已經寫入一部分
重送整筆 Copy 一定安全 | 來源和目的有重疊，或來源已經改變時，重做的結果會不同

=== 360
zh: Copy 和「讀出來再寫回去」差在哪裡？有什麼限制？
en: How does Copy differ from reading and writing back, and what are its limits?
--- zh
Copy 讓資料留在裝置裡搬，不用傳到 Host 再傳回去，省下頻寬和 CPU。一筆命令可以指定好幾段來源，合併寫到一段連續的目的地。

限制有三個：一段最長多少、總共多少、最多幾段，分別看 MSSRL、MCL 和 MSRC。

Host 完全看不到內容，所以中間不能修改資料。
--- en
With Copy the data moves inside the device and never travels to the host and back, which saves bandwidth and CPU time. One command can name several source ranges and write them to one continuous destination.

Three limits apply: the length of one range, the total, and the number of ranges, given by MSSRL, MCL and MSRC.

The host never sees the content, so it cannot change anything on the way.
--- answer
Copy 讓資料留在裝置裡搬，不用傳到 Host 再傳回去。一筆命令可以指定好幾段來源，寫到一段連續的目的地；較新的格式還可以跨 namespace。支不支援看 ONCS，限制看 MSSRL（一段多長）、MCL（總共多長）和 MSRC（幾段）。

它不保證一定比較快。想確定裝置用的是快速的做法，可以設定 FCO，做不到時會得到 Fast Copy Not Possible。
--- figures
N §3.3.2 30 | 第一段 | 好幾段來源，一段目的地
N §4.1.5.1 F123 91 | MSSRL、MCL、MSRC | 一次最多複製多少
N §3.3.2.1 38-39 | Fast copy operations | 什麼叫做快速的複製，怎麼要求
--- explain
整理虛擬磁碟時，要把散在各處的幾百 GB 資料搬到一起。用讀取加寫入，網路和 CPU 都滿載，其他服務跟著變慢。換成 Copy，資料根本不用離開 SSD：

```draw 760 280 | 兩種搬法。讀出再寫回：資料從裝置到 Host，再從 Host 回到裝置。Copy：Host 只送命令，資料在裝置內部搬移，三段來源合併成一段目的地。
text 10 30 "① 讀出來再寫回去" start strong
box h1 10 46 150 60 "Host\n經過這裡"
box d1 560 46 190 60 "SSD" soft
line 556 62 164 62 arrow
line 164 92 556 92 arrow
text 360 54 "資料過來" middle muted
text 360 112 "資料再回去" middle muted
text 10 156 "② Copy" start strong
box h2 10 172 150 60 "Host\n只送命令"
line 160 202 246 202 arrow accent
box s1 260 166 90 32 "來源 1" soft
box s2 260 204 90 32 "來源 2" soft
box s3 260 242 90 32 "來源 3" soft
line 354 220 516 220 arrow accent
text 435 210 "在裝置裡搬" middle
box t 520 196 230 50 "連續的目的地" accent
caption 依 NVM Command Set 1.3 §3.3.2 繪製。
```

① 的資料要走兩趟，好處是 Host 可以順便檢查或修改。② 只傳一張來源清單，適合單純搬移、備份快照和整理碎片。

超過限制時，命令會被拒絕，所以要先讀 MSSRL、MCL 和 MSRC，把工作切成合適的大小。來源和目的的格式不相容，也會失敗，例如 LBA 大小不同。

「在裝置裡搬」不等於一定比較快。有的裝置只是在內部做讀取和寫入。在意速度的話，用 FCO 要求只接受快速的做法，被拒絕時再改用 ①。

Copy 可能做到一半失敗，怎麼判斷哪些已經完成，見 [[Q327]]。
--- confuse
Copy 一定比讀出來再寫快 | 沒有保證，可以用 FCO 要求快速的做法
可以複製到好幾個地方 | 來源可以很多段，目的地只有一段連續的範圍
Copy 之後來源會被清掉 | 來源不變，要收回空間得另外送命令
目的地會沿用來源的保護資訊 | 兩邊的檢查和產生可以分開設定，要看命令的欄位

=== 361
zh: Streams 和 FDP 都是分類寫入，差在哪裡？
en: Streams and FDP both sort writes. How do they differ?
--- zh
Streams 只說「這些資料是一組」，怎麼放完全由 controller 決定。FDP 讓 Host 指定寫到哪一堆，還能知道每一堆多大、還剩多少。

兩種都是為了讓壽命相近的資料放在一起，減少內部搬移。FDP 多了回報，Host 才知道分類有沒有效果。

寫入命令裡用同一個欄位說明類型，所以一筆命令只能選一種。
--- en
Streams only says that some data belongs together and leaves the placement to the controller. FDP lets the host say which pile to write to, and tells it how large a pile is and how much is left.

Both aim to keep data of similar lifetime together and reduce internal moves. FDP adds feedback, so the host can see whether its sorting works.

A write names the kind in one field, so a single command uses only one of them.
--- answer
Streams 只說「這些資料是一組」，controller 用它當參考，怎麼放由自己決定。FDP 讓 Host 指定寫到哪一個 Reclaim Group 和 RU Handle，並提供大小、剩餘量、統計和事件，Host 可以確認分類有沒有效果。

兩種都是 Directive，寫入命令用 DTYPE 說明是哪一種，所以一筆命令只能用其中一種。使用前都要先確認支援並啟用。
--- figures
B §8.1.9 F702 617 | Directive 的類型 | 兩種各是哪一種 Directive
B §8.1.9.3 620 | 第一段到第三段 | Streams 說明什麼，controller 怎麼使用
B §8.1.12.1 647-648 | FDP 的說明 | Host 可以指定到什麼程度
--- explain
團隊要替資料庫選一種分類寫入的功能，規格表上兩種都有支援。先看 Host 能控制多少，又能看到多少：

```draw 760 260 | 左邊 Streams：Host 說這些是同一組，controller 自己決定放哪裡，沒有回報。右邊 FDP：Host 指定放到哪一堆，controller 回報剩餘量和統計。
text 180 26 "① Streams" middle strong
box a1 20 44 320 50 "Host：「這些是第 5 組」" soft
line 180 94 180 126 arrow accent
box a2 20 130 320 50 "controller 自己決定放哪裡"
text 180 212 "分得好不好，Host 看不到" middle muted
text 570 26 "② FDP" middle strong
box b1 410 44 320 50 "Host：「放進第 2 堆」" soft
line 520 94 520 126 arrow accent
line 620 126 620 98 arrow
box b2 410 130 320 50 "controller 放進那一堆，並回報" accent
text 570 212 "看得到剩餘量、統計和事件" middle accent
caption 依 Base 2.4 §8.1.9.3 和 §8.1.12 整理。
```

① 比較簡單，Host 只要給每組一個編號。② 要先了解裝置的配置，換來的是可以驗證：內部多寫了多少、哪一堆快滿了，都查得到。

| | Streams | FDP |
|---|---|---|
| Host 指定的是 | 第幾組 | 放到哪一堆 |
| 放在哪裡 | controller 決定 | 在指定的 RU Handle 裡 |
| 建議的大小 | SWS、SGS | Reclaim Unit 的大小 |
| 怎麼確認效果 | 規格沒有提供專用的回報 | 統計資料和 FDP 事件 |

要選哪一種，取決於軟體能配合到什麼程度。分類做得不好，兩種都沒有幫助。FDP 的細節見 [[Q270]] 和 [[Q271]]。
--- confuse
Streams 的編號代表媒體上固定的位置 | 它只是分組的編號，放哪裡由 controller 決定
同一筆寫入可以同時用兩種 | DTYPE 只能選一種
FDP 是 Streams 的新名稱 | 是不同的 Directive，控制的程度和回報都不同
支援就會自動生效 | 兩種都要先啟用，寫入命令也要標明

=== 362
zh: 有人一直佔滿頻寬，可以限制速度嗎？
en: One user keeps taking all the bandwidth. Can the rate be limited?
--- zh
可以，支援 Rate Limiting 的裝置能替每個 controller 設定頻寬和每秒命令數的上限。

有兩種模式。Hard Limit 無論如何都不超過；Soft Limit 在其他人沒有用到時，可以多用一點。

限制的對象是 controller，不是 namespace 或程式。想分開限制，要先讓它們使用不同的 controller。
--- en
Yes. A device with Rate Limiting can set a ceiling on bandwidth and on commands per second for each controller.

There are two modes. Hard Limit is never exceeded. Soft Limit allows more while others leave capacity unused.

The limit applies to a controller, not to a namespace or a program. To limit them separately, give them separate controllers.
--- answer
可以。支援 Rate Limiting 的裝置能替每個目標（例如 controller）設定頻寬和 IOPS 的上限，可以分開設定總量和寫入。支不支援看 I/O Command Set 專用的 Identify Controller 裡的 RLA。

Hard Limit 是硬性上限；Soft Limit 在整個 subsystem 還有剩餘能力時，允許多用一點。規格建議替所有目標都設定，沒有設定的，速度由廠商決定。
--- figures
N §5.10 165-166 | 前幾段 | 限制誰、限制什麼、怎麼開啟
N §5.10.1 166-167 | Hard Limit Mode | 加起來超過裝置能力時，怎麼分配
N §5.10.2 168 | Soft Limit Mode | 什麼時候可以多用
N §4.1.3.9 F106 73 | Rate Limiting 的資料結構 | 可以設定哪些數字
--- explain
一顆 SSD 透過三個 controller 分給三台虛擬機。其中一台半夜跑備份，另外兩台的資料庫就變得很慢。仲裁的權重幫助有限，因為它只管命令的先後（[[Q41]]）。直接設定上限比較有效：

```draw 760 270 | 兩種模式。Hard Limit：每台上限固定，即使其他人閒置也不能多用。Soft Limit：其他人閒置時，可以使用剩下的頻寬。
text 10 30 "① Hard Limit" start strong
box a1 130 14 180 40 "備份：到上限為止" accent
box a2 314 14 130 40 "資料庫 1" soft
box a3 448 14 130 40 "資料庫 2" soft
text 600 39 "有人閒置也不多給" start muted
text 10 130 "② Soft Limit" start strong
box b1 130 114 180 40 "備份的上限" accent
box b2 314 114 130 40 "借用閒置的" dash
box b3 448 114 130 40 "資料庫 2" soft
text 600 139 "沒人用的可以先用" start muted
text 380 206 "寬度代表分到的頻寬，② 的資料庫 1 正在閒置" middle muted
caption 依 NVM Command Set 1.3 §5.10 舉例。
```

① 的速度最穩定，適合按照付費等級提供固定的服務。② 不浪費，適合自己公司內部使用；資料庫 1 一忙起來，借出去的部分就要還。

設定時要注意加總。三個上限加起來超過 SSD 的實際能力，或裝置正在做內部整理，就不可能每個都達到，這時會依照設定的比例分配。所以上限是「最多」，不是保證「至少」。

裝置能力有多少，可以讀 Rate Limiting log，或在自己的工作型態下量一次。
--- confuse
設定上限，就保證有那麼快 | 它只限制最多，不保證最少
可以限制某個 namespace 的速度 | 對象是 controller 這類目標，不是 namespace
沒有設定的 controller 就沒有限制 | 由廠商決定，所以規格建議全部都設定
Soft Limit 等於沒有限制 | 只有在有剩餘時才能多用，其他人忙的時候仍然受限

=== 363
zh: 想要讀取延遲穩定，Predictable Latency Mode 怎麼運作？
en: How does Predictable Latency Mode keep read latency steady?
--- zh
把時間分成兩種。一種時段延遲穩定，適合服務使用者；另一種時段讓裝置整理內部，延遲不保證。Host 可以安排兩種時段輪流。

延遲不穩，多半是裝置在背景整理資料。集中在特定時段做，其他時間就安靜了。

穩定時段有額度。讀寫超過額度或時間用完，裝置可能自己切換。
--- en
Time is split into two kinds of window. In one, latency is steady and suits serving users. In the other, the device tidies up and promises nothing. The host can let them alternate.

Latency mostly varies because of internal housekeeping. Moving it into its own window leaves the rest of the time quiet.

The steady window has an allowance. When the reads, writes or time run out, the device may switch by itself.
--- answer
每個 NVM Set 的時間分成兩種：Deterministic Window 延遲穩定，Non-Deterministic Window 讓裝置做內部整理，不保證延遲。Host 可以決定什麼時候切換，也可以設定定期輪流。

要一直待在穩定時段，就得遵守額度：讀取、寫入的數量和時間都不能超過 log 裡回報的值，超過時裝置可能自己切換。極少數情況下，裝置也會因為緊急狀況提早離開。
--- figures
B §8.1.21 682 | 前幾段和兩種時段的定義 | 兩種時段各適合做什麼
B §8.1.21 F751 682 | 兩種時段輪流的圖 | 時間怎麼切換
B §8.1.21.1 683-684 | Host 的操作規則 | 哪些額度用完會離開穩定時段
B §5.2.14.2.1 F338 346 | CTRATT 的 PLM 位元 | 支不支援
--- explain
線上查詢平常一毫秒就回來，偶爾卻要五十毫秒，而且找不到規律。SSD 內部要搬移資料、回收空間，剛好碰上的讀取就得等。Predictable Latency Mode 把這些工作集中到約好的時段：

```draw 760 270 | 兩個 NVM Set 輪流。Set 1 在穩定時段時，Set 2 在整理；之後交換。Host 把查詢送到目前穩定的那一個。
text 10 62 "NVM Set 1" start strong
box a1 120 40 190 44 "① 穩定" accent
box a2 314 40 190 44 "② 整理" dash
box a3 508 40 190 44 "① 穩定" accent
text 10 152 "NVM Set 2" start strong
box b1 120 130 190 44 "② 整理" dash
box b2 314 130 190 44 "① 穩定" accent
box b3 508 130 190 44 "② 整理" dash
line 120 206 730 206 arrow
text 730 230 "時間" end muted
text 400 236 "③ 查詢永遠送到正在穩定的那一個" middle accent
caption 示意圖，依 Base 2.4 §8.1.21 繪製。兩個 Set 交替是常見的用法，資料要在兩邊各有一份。
```

① 的時段裡，讀寫的延遲可以預期。② 的時段做內部整理，為下一次 ① 做準備。③ 是常見的搭配：兩個 NVM Set 各放一份資料，輪流休息，使用者感覺不到。

① 不是無限的。Predictable Latency Per NVM Set log 會說明這個時段可以讀多少、寫多少、待多久，以及還剩多少。Host 應該在額度用完之前主動切換，可以設定事件在快用完時提醒，否則裝置會自己切換，時間點就不受控制。

這個模式以 NVM Set 為單位，所以要把不同的工作放在不同的 Set。一個 Set 的讀寫，不應該影響另一個 Set 的服務品質。把 SQ 和 Set 綁定還可以再改善，見 [[Q335]]。
--- confuse
開啟之後，所有讀取的延遲都一樣 | 只有在穩定時段，而且沒有超過額度時才可預期
穩定時段裡不能寫入 | 可以，只是有額度，而且會消耗得比較快
延遲包含 PCIe 和 Host 的時間 | 規格說的只是 NVM subsystem 內部
只有一個 NVM Set 也能完全避開整理時段 | 總要有時間整理，常見的做法是兩個 Set 輪流

=== 328
zh: 讀取出現 Unrecovered Read Error，一定是媒體壞了嗎？
en: Does Unrecovered Read Error always mean bad media?
--- zh
不一定。有人對那個位置用過 Write Uncorrectable，之後讀取就會得到同樣的錯誤，這是故意標記的。

RAID 這類軟體會用它，把「這塊資料已經遺失」明白標示出來，不讓錯的內容被當成正確的讀走。

想解除很簡單，重新寫入那個位置就好。如果是媒體真的壞掉，重寫能不能恢復，要看 controller 怎麼處理。
--- en
No. If someone used Write Uncorrectable on that place, later reads give the same error. The mark was made on purpose.

Software such as RAID uses it to state openly that a piece of data is lost, so that wrong contents are not read as if they were right.

Clearing it is simple: write that place again. If the media is really bad, whether a rewrite helps depends on the controller.
--- answer
不一定。有人對那個位置用過 Write Uncorrectable，之後讀取就會得到同樣的錯誤，這是故意標記的。RAID 這類軟體會用它，把「這塊資料已經遺失」明白標示出來，不讓錯的內容被當成正確的讀走。

想解除很簡單，重新寫入那個位置就好。如果是媒體真的壞掉，重寫能不能恢復，要看 controller 怎麼處理。
--- figures
N §3.3.7 56 | 第一段 | 標記之後讀取會怎樣，怎麼解除
B §5.2.13.1.3 F213 223 | MDIE 欄位 | 這種標記造成的錯誤，可能算也可能不算
--- explain
同一個 LBA 每次讀都失敗，其他位置完全正常。在換碟之前，先想想是不是被標記過：

```draw 760 200 | 兩種原因得到同樣的錯誤。左邊是媒體故障，右邊是 Write Uncorrectable 的標記。兩者讀取都得到 Unrecovered Read Error。
box a 20 30 300 46 "① 媒體真的讀不出來"
box b 440 30 300 46 "② 有人用 Write Uncorrectable 標記" soft
line 170 76 300 108 arrow
line 590 76 460 108 arrow
box c 230 112 300 46 "讀取得到 Unrecovered Read Error" accent
text 380 186 "只看這個 Status，分不出來" middle muted
caption 依 NVM Command Set 1.3 §3.3.7 整理。
```

① 和 ② 的原因完全不同，Host 看到的卻是同一個 Status。

SMART 的 MDIE 也幫不上忙，因為規格允許把標記造成的錯誤算進去，也允許不算。要查的是 Host 這一邊，看管理這顆碟的軟體有沒有送過 Write Uncorrectable、有沒有留下紀錄。

Write Uncorrectable 不寫入任何內容，只改變這個位置的狀態，所以原來的資料也不能用讀取的方式拿回來。

先試著從備份重新寫入，再讀一次。寫完就讀得到，可能是 ②，也可能是 controller 已經換到好的位置；寫入也失敗，就比較像 ①。這只是排查的線索，不能單靠它斷定原因。想在出事之前先找出可疑的位置，見 [[Q355]]。
--- confuse
同一個位置一直讀取失敗，一定要換碟 | 可能只是標記，重新寫入就恢復
Write Uncorrectable 會弄壞媒體 | 它只做標記，寫入之後就能正常使用
MDIE 增加，就一定是媒體的問題 | 標記造成的錯誤可能也算進去
