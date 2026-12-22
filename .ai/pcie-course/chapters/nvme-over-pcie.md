slug: nvme-over-pcie
number: 7
old: transport-1.4
title: NVMe over PCIe：一個命令從頭到尾
title-en: NVMe over PCIe: one command from start to finish

--- before
前面幾章分開講了位址（第 3 章）、讀寫的往返（第 4 章）、SSD 自己搬資料（第 5 章）和中斷（第 6 章）。這一章把它們接成一件完整的事：讀 4 KiB 的資料。

讀完之後，你可以指著 PCIe 上的每一筆封包，說出是誰發的、為了什麼。命令沒有回來時，也知道它停在哪一步。

--- story
你借到一台 PCIe 分析儀，可以錄下連線上的每一筆封包。你只讓電腦從 SSD 讀 4 KiB，然後打開紀錄。

你以為會看到主機去 SSD 把資料讀回來。結果主機主動送出的只有兩筆，每一筆寫入 4 bytes。其他的都是 SSD 發出來的，或是主機在回答 SSD 的要求。

這是 NVMe 的基本分工：主機把要做的事放在自己的記憶體，然後按一下門鈴；拿命令、搬資料、回報結果，都由 SSD 動手。

```draw 760 432 | 一個讀取命令的九個步驟：主機放命令、按門鈴，SSD 拿命令、執行、寫資料、寫結果、通知，主機處理後再按門鈴
box h 10 30 170 392 "" soft
box s 580 30 170 392 "" soft
text 95 22 "主機" middle strong
text 665 22 "SSD" middle strong
box a 20 42 150 48 "1 把命令放進\n提交佇列"
line 180 112 578 112 arrow
text 380 104 "2 寫 Doorbell：有新命令" middle
line 580 146 182 146 accent arrow
text 380 138 "3 讀命令" middle accent
line 180 170 578 170 dash muted arrow
text 380 188 "命令的內容" middle muted
box b 590 182 150 44 "4 執行命令"
line 580 250 182 250 accent arrow
text 380 242 "5 寫入資料" middle accent
line 580 286 182 286 accent arrow
text 380 278 "6 寫入完成項目" middle accent
line 580 322 182 322 accent arrow
text 380 314 "7 寫入通知（MSI-X）" middle accent
box c 20 336 150 44 "8 處理結果"
line 180 404 578 404 arrow
text 380 396 "9 寫 Doorbell：收完了" middle
caption 圖 1：讀取一次的全程。藍色是 SSD 發起的，黑色是主機發起的，虛線是主機的回覆。命令、資料和完成項目都在主機的記憶體裡。
```

=== 兩塊記憶體，各放什麼
看懂圖 1 的關鍵，是分清楚東西放在哪一邊。

| 放在哪裡 | 有什麼 | 誰來讀寫 |
|---|---|---|
| 主機的記憶體 | 提交佇列、完成佇列、要讀寫的資料 | 主機直接用；SSD 要經過 PCIe |
| SSD 裡，用 BAR 給的位址存取 | 控制器的暫存器和 Doorbell | 主機要經過 PCIe；SSD 直接用 |

佇列是一段固定大小的格子，用完最後一格就回到第一格。提交佇列放命令，每個 64 bytes；完成佇列放結果，每個至少 16 bytes。佇列怎麼建立，題庫的 [[Q12]] 有完整步驟。

**經過 PCIe 的讀取很慢，因為要等對方回答。**圖 1 的安排讓主機一次都不用讀 SSD：命令放在自己的記憶體，結果也在自己的記憶體等著。

主機碰 SSD 的暫存器時有幾條規則：這塊位址要讓處理器照順序存取，通常設成不經過快取；寬度要用暫存器原本的寬度，或對齊的 32 位元；不能使用鎖定的存取。Doorbell 只寫不讀，讀出來的值沒有意義。

有些 SSD 提供 Controller Memory Buffer，讓佇列或資料放在 SSD 自己的記憶體。這時主機直接把命令寫過去，圖 1 的第 3 步就省掉了。這一章講的是最常見的情況：佇列都在主機。

@ P §3.2 11 | 佇列放在哪裡
@ P §3.1 9 | 主機存取暫存器的規則
@ P §3.1.2.1 10 | Doorbell 不要讀
@ V §8.2.1 742-743 | 放在 SSD 記憶體裡的佇列

=== 送出命令：先寫好，再按門鈴
Doorbell 裡沒有命令。主機寫進去的只是一個位置：「提交佇列現在排到第幾格」。SSD 拿它和上一次的值比，就知道多了幾個命令。所以一次放好幾個命令，只要按一次門鈴。

按下去的那一刻，命令就算交出去了。順序反過來會出事：

```draw 760 220 | 先按門鈴後寫命令時，SSD 讀到的是還沒寫好的格子
box m 10 60 190 100 "提交佇列\n這一格還沒寫好" soft
box s 560 60 190 100 "SSD"
line 200 80 558 80 arrow
text 380 72 "1 主機先按了門鈴" middle
line 560 116 202 116 accent arrow
text 380 108 "2 SSD 馬上來讀命令" middle accent
line 200 144 558 144 dash muted arrow
text 380 162 "3 拿到舊的內容" middle muted
text 10 200 "4 主機這時才把命令寫進去，已經來不及了" strong
caption 圖 2：錯誤的順序。SSD 會照讀到的內容去做，它不知道那是舊的。
```

處理器為了效能，可能會調整寫入記憶體的先後。確保「命令先寫好、門鈴後按」是驅動程式的責任，做法看處理器，NVMe 規格沒有規定。命令交出去之後、被 SSD 拿走之前，主機也不能再改它。

@ P §3.1.2.1 F5 10 | Doorbell 寫的是位置
@ P §3.4 12 | 先放命令，再更新 Doorbell
@ V §3.3.1.2 90 | 交出去之後不能改

=== SSD 拿命令、搬資料
SSD 收到門鈴後，發出記憶體讀取，把命令從主機拿回來。命令裡寫著要讀哪裡、讀多少，還有資料要放到主機的哪些位址。主機的資料可能散在好幾頁記憶體，所以命令給的是一份位址清單，最常見的格式叫 PRP。

接下來搬資料。讀取和寫入在 PCIe 上走的方向相反：

```draw 760 300 | 讀取時 SSD 直接寫進主機；寫入時 SSD 先發讀取要求，主機分幾筆回覆
text 10 22 "讀取：資料從 SSD 到主機" strong
box a 10 36 180 70 "主機的記憶體" soft
box b 570 36 180 70 "SSD"
line 570 72 192 72 accent arrow
text 380 62 "寫入資料，送出去就好" middle accent
text 10 148 "寫入：資料從主機到 SSD" strong
box c 10 162 180 100 "主機的記憶體" soft
box d 570 162 180 100 "SSD"
line 570 190 192 190 accent arrow
text 380 180 "請給我這一段資料" middle accent
line 190 224 568 224 arrow
line 190 246 568 246 arrow
text 380 216 "資料分成幾筆回覆" middle
text 380 288 "要等主機回答，等的時候可以先要別段" middle muted
caption 圖 3：兩種命令都由 SSD 動手。讀取用的是記憶體寫入，不必等回覆；寫入用的是記憶體讀取，要等主機把資料送來。
```

一筆封包能帶的資料有上限，所以 4 KiB 會切成很多筆。寫入時，SSD 一次能要多少也有上限。這兩個值是設定空間裡的 Max_Payload_Size 和 Max_Read_Request_Size，由系統設定。

SSD 照順序從同一個佇列拿命令，但可以用任何順序執行，先做完的先回報。命令之間有先後關係時，主機要自己等前一個完成再送下一個，題庫的 [[Q38]] 有例子。

@ P §3.4 12 | SSD 去拿命令，可以不照順序完成
@ V §4.3.1 158 | 位址清單 PRP
@ B §7.5.3.4 T7-21 959-961 | 一筆封包和一次讀取的上限
@ B §2.3.1.1 215 | 一次讀取可以分幾筆回覆

=== 回報結果：四個位置，誰推誰看
資料搬完，SSD 在完成佇列寫一個完成項目，再送出中斷。完成項目裡有命令的編號、所屬的提交佇列和結果。這兩個編號合起來，主機才知道是哪一個命令完成了，因為幾個提交佇列可以共用一個完成佇列。

每個佇列有兩個位置：Tail 是下一個要放的格子，Head 是下一個要拿的格子。推動位置的一方，要讓另一方知道，四個位置用了三種方法：

```draw 760 330 | 提交佇列的 Tail 由主機推、用 Doorbell 通知，Head 由 SSD 推、寫在完成項目裡；完成佇列的 Tail 由 SSD 推、主機看 Phase Tag，Head 由主機推、用 Doorbell 通知
text 10 88 "提交佇列" strong
box a0 130 62 66 44 ""
box a1 196 62 66 44 ""
box a2 262 62 66 44 "命令" accent
box a3 328 62 66 44 "命令" accent
box a4 394 62 66 44 "命令" accent
box a5 460 62 66 44 ""
box a6 526 62 66 44 ""
text 493 24 "Tail：主機推，用 Doorbell 告訴 SSD" middle
line 493 32 493 60 arrow
text 295 146 "Head：SSD 推，寫在完成項目裡告訴主機" middle accent
line 295 130 295 108 accent arrow
text 10 248 "完成佇列" strong
box b0 130 222 66 44 ""
box b1 196 222 66 44 "結果" accent
box b2 262 222 66 44 "結果" accent
box b3 328 222 66 44 ""
box b4 394 222 66 44 ""
box b5 460 222 66 44 ""
box b6 526 222 66 44 ""
text 361 190 "Tail：SSD 推，主機看 Phase Tag 才知道" middle accent
line 361 198 361 220 accent arrow
text 229 306 "Head：主機推，用 Doorbell 告訴 SSD" middle
line 229 290 229 268 arrow
caption 圖 4：四個位置。藍字是 SSD 推的，黑字是主機推的。有字的格子是還沒處理的項目。
```

完成佇列的 Tail 主機看不到。每個完成項目帶一個 Phase Tag 位元，佇列每繞一圈，新項目的值就反過來。主機往下看，遇到值沒有反過來的格子，就知道新的項目到此為止。題庫的 [[Q34]] 講完成項目的每一個欄位。

圖 1 的最後一步常被忘記。**主機沒有寫完成佇列的 Doorbell，SSD 就不知道那些格子可以再用。**格子用完時，SSD 不能再寫結果，相關的命令就停在那裡。

@ P §3.4 12-13 | 完成項目、通知和最後一次 Doorbell
@ V §3.3.1.2 89 | 誰更新哪一個位置，怎麼讓對方知道
@ V §3.3.1.2.1 90 | 完成佇列滿了會怎樣
@ V §2.1 22 | 怎麼認出是哪個命令

=== 數一數，總共有幾筆封包
回到分析儀的紀錄。下面是照圖 1 自己算的，不是規格給的數字。假設：一次只送一個命令、每個命令通知一次、一筆封包最多帶 256 bytes 的資料、資料剛好放在一頁裡。

| 步驟 | 誰發的 | 封包 | 帶的資料 |
|---|---|---|---|
| 2 按門鈴 | 主機 | 1 筆寫入 | 4 bytes |
| 3 拿命令 | SSD | 1 筆讀取要求，主機回 1 筆 | 64 bytes |
| 5 搬資料 | SSD | 16 筆寫入 | 4096 bytes |
| 6 完成項目 | SSD | 1 筆寫入 | 16 bytes |
| 7 通知 | SSD | 1 筆寫入 | 4 bytes |
| 9 按門鈴 | 主機 | 1 筆寫入 | 4 bytes |

總共 22 筆，其中 16 筆在搬資料，另外 6 筆是固定的手續。讀的資料越小，手續佔的比例越高。驅動程式累積幾個命令才按一次門鈴、SSD 把通知合起來，都是在減少這些手續。

@ V §4.1.1 139 | 命令的大小
@ V §4.2.1 144 | 完成項目的大小

=== 命令沒有回來，或回報失敗
出問題時，有三個地方會留下紀錄，說的是不同的事：

| 看哪裡 | 說的是什麼 |
|---|---|
| 完成項目裡的 Status | 這一個命令做得怎麼樣 |
| PCIe 的錯誤紀錄（第 12 章） | 封包在路上有沒有出事 |
| 控制器狀態裡的 Controller Fatal Status | 控制器嚴重出錯，連完成項目都沒辦法正常回報 |

它們可以同時有紀錄，也可以只有一個。例如主機在命令裡給了一個不存在的記憶體位址，SSD 搬資料會失敗，於是用 Data Transfer Error 結束這個命令。反過來，封包在路上壞了一次、重送成功，命令照樣回報成功，只有 PCIe 那邊留下紀錄。

命令一直沒有回來，就照圖 1 往下找：

1. SSD 拿得到命令嗎？查 Bus Master Enable，也確認 Doorbell 寫對了佇列。
2. SSD 還正常嗎？看 Controller Fatal Status，以及連線還在不在（第 11 章）。
3. 結果是不是已經寫好，只是沒有人知道？看完成佇列裡有沒有新的項目。有，就往中斷查（第 6 章）。
4. 完成佇列是不是滿了？看驅動程式有沒有更新 Head。

懷疑是訊號品質時，NVMe over PCIe 另外定義了一個 log page，可以讀出 SSD 接收端量到的訊號好壞。用之前先查 SSD 有沒有支援。

這份 NVMe over PCIe 規格引用的是 PCIe Base 6.2，本系列查的是 6.0。要確認很細的條文時，請對照自己手上的版本。

@ V §9.3 825 | 給了不存在的位址
@ V §3.1.4.6 F42 65 | Controller Fatal Status
@ P §3.9.1.1 39-40 | 量測訊號的 log page
@ P §1.5 7 | 引用的 PCIe 版本

--- confuse
主機去 SSD 把資料讀回來 | SSD 把資料寫進主機的記憶體，主機不用讀 SSD
Doorbell 裡面有命令 | 只有佇列的位置。命令在主機的記憶體，由 SSD 來拿
寫入命令時，主機把資料推給 SSD | 一般是 SSD 發出讀取要求，主機才把資料回過去
收到中斷就表示命令成功 | 只表示完成佇列有東西。成功或失敗要看完成項目的 Status
處理完結果就結束了 | 還要寫完成佇列的 Doorbell，SSD 才能再用那些格子

--- check
分析儀上看到主機寫了 Doorbell，之後 SSD 沒有發出任何封包。最先懷疑什麼？ | Bus Master Enable 沒有打開，SSD 不能發出記憶體讀取，拿不到命令。再來是 Doorbell 寫到別的佇列，或控制器還沒準備好。
新的驅動程式一開始正常，跑了一陣子所有命令都停住。每個命令的結果都有處理。漏了哪一步？ | 可能沒有更新完成佇列的 Head Doorbell。佇列的格子用完之後，SSD 不能再寫新的結果，命令就停住了。
讀取和寫入同樣大小的資料，哪一種 SSD 要等主機回答？ | 寫入。SSD 要發出讀取要求，等主機把資料送來。讀取時它直接寫進主機的記憶體，送出去就好。

--- next
一個命令的來回講完了，前提是連線一直好好的。第 8 章回到更早的時間，看這條連線一開始怎麼建立起來，又為什麼有時比預期的慢。

--- zh
NVMe over PCIe 的分工是：主機把命令放在自己的記憶體，按一下門鈴；拿命令、搬資料、回報結果都由 SSD 動手。

1. 主機先把命令寫進提交佇列，再寫 Doorbell。Doorbell 裡只有佇列的位置，沒有命令。
2. SSD 用記憶體讀取把命令拿走，執行的順序可以和送出的順序不同。
3. 讀取時，SSD 把資料寫進主機；寫入時，SSD 向主機要資料，要等回覆。
4. SSD 寫入完成項目，再送出通知。主機用 Phase Tag 分辨新的項目。
5. 主機處理完，要寫完成佇列的 Doorbell，那些格子才能再用。

命令出問題時分三層看：完成項目的 Status 說命令的結果，PCIe 的錯誤紀錄說封包有沒有出事，Controller Fatal Status 說控制器是不是已經無法正常回報。

--- en
In NVMe over PCIe, the host puts commands into its own memory and rings a doorbell. Fetching the command, moving the data and reporting the result are all done by the SSD.

1. The host writes the command into the submission queue first and the doorbell second. The doorbell holds only a queue position, never the command.
2. The SSD fetches commands with memory reads and may finish them in a different order from the one in which they were sent.
3. For a read, the SSD writes the data into host memory. For a write, it asks the host for the data and has to wait for the reply.
4. The SSD writes a completion entry and then sends the notice. The host tells new entries from old ones by the Phase Tag.
5. After processing, the host writes the completion queue doorbell; only then can those slots be used again.

When a command goes wrong, look at three layers: the status in the completion entry tells the result of the command, the PCIe error records tell whether packets had trouble, and Controller Fatal Status tells whether the controller can still report at all.
