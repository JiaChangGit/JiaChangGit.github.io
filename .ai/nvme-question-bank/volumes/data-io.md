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
--- confuse
MDTS 是 0，表示不能傳資料 | 表示沒有上限
Write Zeroes 也受 MDTS 限制 | 它不傳資料，另外有自己的大小限制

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
--- confuse
NAWUN 夠大，斷電也安全 | 斷電要看 NAWUPF，它可能比較小
分成兩筆小的寫入，合起來也有保證 | 保證只在單一命令之內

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
text 10 70 "Read" start
box r 420 46 280 40 "讀出資料"
line 416 66 216 66 arrow accent
text 210 71 "自己判斷對不對" end
text 10 140 "Verify" start
box v 420 116 280 40 "讀出並檢查，資料不傳" soft
line 416 136 336 136 arrow muted
text 300 141 "只收到結果" end muted
text 10 210 "Compare" start
text 230 211 "送來一份" end
line 236 206 416 206 arrow accent
box c 420 186 280 40 "在裡面比較" accent
caption 依 NVM Command Set 1.3 §3.3.1、§3.3.4 和 §3.3.5 繪製。
```

Verify 通過，只說明資料和寫入時保存的檢查資訊一致。如果 Host 一開始就寫錯內容，Verify 看不出來。

Compare 不一致時，命令以 Compare Failure 結束，這不是媒體故障，而是兩邊內容真的不同。
--- confuse
Verify 成功，表示內容是 Host 想要的 | 它不知道 Host 想要什麼，只檢查一致性
Compare Failure 表示碟壞了 | 表示內容和 Host 提供的不一樣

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
--- figures
N §3.3.8 57 | After successful completion 開頭的那段 | Write Zeroes 之後讀到什麼
N §3.3.3 F46 44-45 | AD 位元 | Deallocate 用的是 may，可以不做
N §3.3.3.2.1 47-48 | 三種讀取結果和 DULBE 的說明 | 收回之後讀到什麼，怎麼改成回報錯誤
--- explain
虛擬機的磁碟刪掉後重新分配，新的使用者卻讀到前一個人的資料。問題常常出在以為 Deallocate 就等於清空：

```draw 760 250 | 兩條路徑。Write Zeroes 成功後讀到 0。Deallocate 之後分兩種：controller 沒有收回，讀到舊資料；真的收回，依 DLFEAT 讀到全 0 或全 1。開啟 DULBE 時，讀取會失敗。
box a 10 30 190 50 "Write Zeroes" accent
line 200 55 456 55 arrow accent
box a2 460 30 290 50 "讀到 0" accent
box b 10 130 190 50 "Deallocate"
line 200 145 246 145
line 246 145 246 115
line 246 115 456 115 arrow
text 350 106 "controller 沒有收回" middle
box b2 460 92 290 44 "讀到原來的資料" dash
line 200 165 246 165
line 246 165 246 191
line 246 191 456 191 arrow
text 350 182 "真的收回" middle
box b3 460 160 290 64 "依 DLFEAT，全 0 或全 1\n開啟 DULBE 時，讀取失敗" soft
caption 依 NVM Command Set 1.3 §3.3.3、§3.3.3.2.1 和 §3.3.8 整理。
```

兩個命令的目的不同。Write Zeroes 要的是內容變成 0，controller 為了省事，可以順便收回空間，前提是讀出來仍然是 0。Deallocate 要的是告訴 controller「這些我不用了」，內容是什麼不重要。

所以要避免別人讀到舊資料，用 Write Zeroes。要徹底清除，讓資料無法用任何方法找回來，那是 Sanitize 的工作（[[Q119]]）。
--- confuse
Deallocate 成功，空間就一定收回了 | 規格用的是 may，controller 可以不做
收回的區塊每次讀到的值可能不同 | 在重新寫入之前，規格要求每次都一樣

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
text 10 128 "Host 貼標籤" start
box e 210 108 540 34 "這一段都受保護" accent
text 10 188 "controller 貼標籤" start
box f 410 168 340 34 "只保護這一段" soft
text 300 190 "壞了也看不出來" middle
text 380 240 "PRACT=0 由 Host 提供，PRACT=1 由 controller 產生" middle muted
caption 依 NVM Command Set 1.3 §5.3 和 §5.3.2.1 繪製，以 Type 1 的寫入為例。
```

標籤裡的三個部分各抓一種錯。Guard 抓內容改變；Reference Tag 抓放錯位置，例如 A 的資料寫到 B；Application Tag 由 Host 自己定義用途，controller 不解釋它的意思。

所以測試要對準目標。改了內容卻只開 Reference Tag 檢查，當然抓不到。Type 3 也要注意，它不應該比對 Reference Tag，位置錯了不會發現。
--- confuse
namespace 有 PI，每次讀取就一定會檢查 | 要看命令的 PRCHK，也要看 Application Tag 是不是全 1
PRACT 設成 1 最安全，因為 controller 會處理 | 它只保護 controller 之後的路徑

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
text 195 146 "Host 可以確定" middle
line 380 124 730 124 muted
text 555 146 "Host 不能確定，從 3 開始重做" middle
caption 依 NVM Command Set 1.3 §3.3.2.5 的例子繪製。
```

第 5 段其實成功了，但 CQE 沒有說。Host 從 3 開始重做，會把 5 再複製一次，來源沒有改變的話，結果相同。

重做之前要先確認來源和目的還是原來的樣子。有些失敗重試也沒有用，例如格式不相容，或超過一次可以複製的數量，要先改命令。
--- confuse
Dword 0 是 3，表示只有第 3 段失敗 | 它是最小的那個，後面可能還有
失敗之後，目的地會恢復成原來的內容 | 不會，可能已經寫入一部分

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
--- figures
N §3.3.7 56 | 第一段 | 標記之後讀取會怎樣，怎麼解除
B §5.2.13.1.3 F213 223 | MDIE 欄位 | 這種標記造成的錯誤，可能算也可能不算
--- explain
同一個 LBA 每次讀都失敗，其他位置完全正常。在換碟之前，先想想是不是被標記過：

```draw 760 200 | 兩種原因得到同樣的錯誤。左邊是媒體故障，右邊是 Write Uncorrectable 的標記。兩者讀取都得到 Unrecovered Read Error。
box a 20 30 300 46 "媒體真的讀不出來"
box b 440 30 300 46 "有人用 Write Uncorrectable 標記" soft
line 170 76 300 108 arrow
line 590 76 460 108 arrow
box c 230 112 300 46 "讀取得到 Unrecovered Read Error" accent
text 380 186 "只看這個 Status，分不出來" middle muted
caption 依 NVM Command Set 1.3 §3.3.7 整理。
```

SMART 的 MDIE 也幫不上忙，因為規格允許把標記造成的錯誤算進去，也允許不算。要查的是 Host 這一邊，看管理這顆碟的軟體有沒有送過 Write Uncorrectable、有沒有留下紀錄。

Write Uncorrectable 不寫入任何內容，只改變這個位置的狀態，所以原來的資料也不能用讀取的方式拿回來。
--- confuse
同一個位置一直讀取失敗，一定要換碟 | 可能只是標記，重新寫入就恢復
Write Uncorrectable 會弄壞媒體 | 它只做標記，寫入之後就能正常使用
