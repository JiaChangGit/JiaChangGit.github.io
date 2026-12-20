slug: queues
zh: I/O Queue 的建立與刪除
en: Creating and deleting I/O queues
intro-zh: controller 就緒之後，手上只有一組 Admin Queue。讀寫資料用的 I/O queue 要由 Host 自己建立：先談好數量，再決定長度和記憶體，最後把 SQ 和 CQ 配在一起。這一冊照這個順序講，後半談建立失敗時怎麼看原因，以及刪除 queue 時，裡面的命令會怎樣。
intro-en: Once the controller is ready, only the Admin Queue exists. The host creates the I/O queues that carry reads and writes by agreeing on how many, choosing their length and memory, and pairing each SQ with a CQ. This volume follows that order, then covers failed creation and what happens to commands when a queue is deleted.

=== 12
zh: I/O queue 怎麼建立？為什麼 CQ 要比 SQ 先建？
en: How are I/O queues created, and why does the CQ come before the SQ?
--- zh
Host 從 Admin Queue 送出建立命令，先建 CQ，再建 SQ。

SQ 放命令，CQ 放結果。建立 SQ 時要指定結果放到哪一個 CQ，所以那個 CQ 必須已經存在。

SQ 和 CQ 各自編號，號碼相同不代表是一組。誰配誰，要看建立 SQ 時填的 CQID。
--- en
The host sends create commands through the Admin Queue, the CQ first and then the SQ.

An SQ holds commands and a CQ holds results. Creating an SQ means naming the CQ that will receive its results, so that CQ must already exist.

SQs and CQs are numbered separately, and equal numbers do not make a pair. The CQID given when the SQ was created decides which CQ it uses.
--- answer
Host 從 Admin Queue 送出建立命令，先建 CQ，再建 SQ。SQ 放命令，CQ 放結果；建立 SQ 時要用 CQID 指定結果放到哪一個 CQ，所以那個 CQ 必須已經存在。

SQ 和 CQ 各自編號，號碼相同不代表是一組。建立命令成功完成之後，queue 才能使用。
--- figures
B §3.3.1 88-89 | 建立 queue 的六個步驟 | 從設定數量到能送 I/O 命令的順序
B §5.3.1 F572 528 | QID 欄位 | 替新的 CQ 編號
B §5.3.1 F573 528 | IEN 和 IV 欄位 | 這個 CQ 用不用中斷、用哪一個
B §5.3.2 F577 529 | CQID 欄位 | SQ 的結果放到哪裡，以及指到不存在的 CQ 會怎樣
--- explain
除錯時發現 SQ 1 的命令，結果卻出現在 CQ 3，看起來像是韌體寫錯了地方。其實這很可能完全正常，因為命令和結果走的是兩條不同的路：

```draw 760 230 | Host 把命令放進 SQ 1，controller 處理完之後，依照建立時指定的 CQID 把結果放進 CQ 3，Host 再從 CQ 3 讀取結果。
box h 10 40 130 150 "" soft
text 75 120 "Host" middle strong
box sq 290 40 180 50 "SQ 1\n建立時指定 CQID=3"
box cq 290 140 180 50 "CQ 3"
box c 620 40 130 150 "" soft
text 685 120 "controller" middle strong
line 144 65 286 65 arrow accent
text 215 55 "① 命令" middle
line 474 65 616 65 arrow accent
text 545 55 "② 取走命令" middle
line 616 165 474 165 arrow accent
text 545 155 "③ 放入結果" middle
line 286 165 144 165 arrow accent
text 215 155 "④ 讀取結果" middle
line 380 94 380 136 dash accent
text 392 120 "綁定" start accent
caption 依 Base 2.4 §3.3.1 和 Figure 577 繪製。SQ 1 配的是 CQ 3，號碼不必相同。
```

① Host 把命令放進 SQ。② controller 取走處理。③ 結果放進 CQ，而不是放回 SQ。④ Host 從 CQ 得知成敗。

③ 要放進哪一個 CQ，是建立 SQ 的那一刻決定的。controller 收到建立 SQ 的命令，會先看 CQID 指的 CQ 在不在，不在就拒絕，所以順序只能是先 CQ、後 SQ。圖裡的 SQ 1 指定了 CQ 3，結果放進 CQ 3 才是對的。

中斷的設定跟著 CQ 走，也是同樣的道理。Host 想被通知的是「有新的結果」，而結果在 CQ 裡，所以要不要用中斷、用哪一個，都在建立 CQ 時決定。

實際流程還有前兩步：先用 Number of Queues 談好可以建立幾個（[[Q16]]），再確認長度和記憶體的限制（[[Q11]]）。
--- confuse
SQ 1 一定配 CQ 1 | 配對由 CQID 決定。很多系統習慣用相同的號碼，但規格沒有這樣要求
中斷要在 SQ 上設定 | 中斷通知的是新結果，所以設定在 CQ
送出建立命令後，queue 就可以用了 | 要等建立命令成功完成。失敗的話，那個 queue 並不存在
I/O queue 也可以用暫存器設定 | 只有 Admin Queue 用暫存器設定，I/O queue 一律用命令建立

=== 16
zh: Number of Queues 回報的數量代表什麼？
en: What does Number of Queues report?
--- zh
它回報 controller 分配了幾個 I/O SQ、幾個 I/O CQ 可以使用。這時 queue 還沒有建立。

數量要在建立第一個 I/O queue 之前談好，之後到下次重設都不會變。queue 的編號也不能超過這個數量。

分配到的數量可能比要求的少，也可能比較多，所以要看回報的值。
--- en
It reports how many I/O SQs and I/O CQs the controller has allocated for use. No queue has been created at that point.

The number is settled before the first I/O queue is created and stays the same until the next reset. A queue's identifier may not exceed it either.

The allocation may be smaller or larger than the request, so the reported value is the one to use.
--- answer
它回報 controller 分配了幾個 I/O SQ、幾個 I/O CQ 可以使用，這時 queue 還沒有建立。分配到的數量可能比要求的少，也可能比較多，所以要看回報的 NSQA 和 NCQA。

數量要在建立第一個 I/O queue 之前談好，之後到下次 Controller Level Reset 都不會變。queue 的編號也不能超過分配到的數量。
--- figures
B §5.2.30.1.5 465 | 圖表前的說明文字 | 什麼時候可以設定，設定後維持到什麼時候
B §5.2.30.1.5 F472 465 | NSQR、NCQR 和下方的 Note | Host 要求的數量，以及分配結果為什麼會不同
B §5.2.30.1.5 F473 466 | NSQA、NCQA | controller 實際分配的數量
B §5.3.1 F572 528 | QID 欄位 | 編號不能超過分配到的數量
--- explain
驅動程式想替 32 個 CPU 核心各準備一組 queue，最後卻只建得出 8 組。這裡有三個容易混在一起的數量：

```draw 760 150 | 三個階段：Host 提出要求，controller 回報分配結果，Host 再用建立命令一個一個建立。
box a 10 30 210 70 "① 要求\nNSQR、NCQR"
line 220 65 270 65 arrow accent
box b 274 30 210 70 "② 分配\nNSQA、NCQA" soft
line 484 65 534 65 arrow accent
box c 538 30 210 70 "③ 建立\n不能超過分配到的數量"
text 115 130 "Host 提出" middle muted
text 379 130 "controller 回報" middle muted
text 643 130 "Host 逐一建立" middle muted
caption 依 Base 2.4 §5.2.30.1.5 和 §5.3 整理。
```

① Host 說想要幾個。② controller 說可以給幾個。兩者不同很正常：controller 的資源可能不夠，只能少給；也可能它一次固定配一批，為了湊滿一批就多給。多給的不一定要用完。③ Host 再用建立命令一個一個建，編號不能超過 ② 的數量。

② 只能談一次。重設之後第一次成功的設定決定了分配結果，之後再設定也不會改變。如果已經建立了 I/O queue 才去設定，controller 會回報 Command Sequence Error，因為順序錯了。

SQ 和 CQ 的數量分開回報，因為幾個 SQ 可以共用一個 CQ（[[Q13]]），兩邊不需要一樣多。像上面的例子，就要讓幾個核心共用一組 queue。
--- confuse
設定成功，queue 就建好了 | 設定成功只是分到名額，還要用建立命令一個一個建
要求幾個就會分到幾個 | 可能比較少，也可能比較多，以回報的 NSQA、NCQA 為準
之後不夠用，再設定一次就好 | 分配結果到下次重設之前都不會變
回報的值就是數量 | 欄位填的是數量減 1，而且不包含 Admin Queue

=== 11 14
zh: queue 的長度和記憶體有什麼限制？
en: What limits apply to a queue's length and memory?
--- zh
每個 queue 最少兩格，I/O queue 的上限看 CAP.MQES，Admin Queue 最多 4,096 格。記憶體要對齊 page；可不可以拆成不連續的幾塊，看 CAP.CQR。

queue 是 Host 的記憶體，controller 要自己去讀寫，所以雙方要先說好從哪裡開始、有多長、怎麼排列。

能放的命令比格數少一個。空和滿都靠頭尾位置判斷，必須留一格才分得出來。
--- en
Every queue has at least two slots. CAP.MQES limits I/O queues, and an Admin Queue has at most 4,096 slots. The memory is page aligned, and CAP.CQR says whether it may be split into separate pieces.

A queue is host memory that the controller reads and writes by itself, so both sides must agree on where it starts, how long it is and how it is laid out.

A queue holds one entry fewer than its slots. Empty and full are both judged from the head and tail positions, and one slot has to stay free to tell them apart.
--- answer
每個 queue 最少兩格。I/O queue 的上限看 CAP.MQES，Admin Queue 最多 4,096 格。記憶體要對齊 page；可不可以拆成不連續的幾塊，看 CAP.CQR。

能放的命令比格數少一個，因為空和滿都靠頭尾位置判斷，必須留一格才分得出來。queue 還在使用時，它的記憶體和 PRP List 都不能改動。
--- figures
B §3.3.3 101 | Queue Size 那一段 | 最少和最多幾格，以及為什麼有一格不能用
B §3.1.4 F36 58 | MQES 和 CQR 欄位 | 這個 controller 的上限，能不能不連續
B §5.3.2 F575 529 | PRP1 的說明 | 連續和不連續時，位址各代表什麼
B §5.3.2 F576 529 | QSIZE 欄位 | 長度太短或太長會怎樣
B §3.3.1 F73-74 91 | Head 和 Tail 的位置 | 空和滿怎麼定義
--- explain
測試程式把 queue 的每一格都放進命令，controller 卻一筆也沒有取走。問題出在最後那一格。可以把 queue 想成一圈座位，放的人記住下一個空位（Tail），取的人記住下一個要取的位置（Head）：

```draw 760 250 | 左邊是空的 queue，Head 和 Tail 指到同一格。右邊是滿的 queue，Tail 再往前一格就會碰到 Head，所以留下一格不用。
text 190 24 "① 空：Head 等於 Tail" middle strong
box a0 20 60 60 50 ""
box a1 84 60 60 50 ""
box a2 148 60 60 50 ""
box a3 212 60 60 50 ""
box a4 276 60 60 50 ""
line 178 168 178 114 arrow accent
text 178 190 "Head、Tail" middle accent
text 570 24 "② 滿：Tail 的下一格就是 Head" middle strong
box b0 400 60 60 50 "命令" soft
box b1 464 60 60 50 "空著" dash
box b2 528 60 60 50 "命令" soft
box b3 592 60 60 50 "命令" soft
box b4 656 60 60 50 "命令" soft
line 494 168 494 114 arrow accent
text 494 190 "Tail" middle accent
line 558 168 558 114 arrow accent
text 558 190 "Head" middle accent
caption 依 Base 2.4 Figure 73 和 Figure 74 繪製，以五格為例。
```

① 兩個位置相同，表示沒有東西可以取。② Tail 再往前一格就會碰到 Head，這時就算滿了。如果把最後一格也填滿，Tail 追上 Head，看起來和 ① 完全一樣，所以規格規定留一格不用。

長度談好之後，還要決定記憶體怎麼放。queue 可以放在一整塊連續的記憶體裡，建立命令直接給起始位址；也可以拆成好幾個 page，命令改給一張清單（PRP List），清單再列出每個 page 在哪裡。CAP.CQR 為 1 的 controller 只接受連續的記憶體。

使用清單時要注意它的壽命。從建立 queue 開始，到刪除成功或 controller 重設為止，清單的位置和內容都不能改變，否則結果是 undefined。
--- confuse
MQES 也限制 Admin Queue | MQES 只管 I/O queue。Admin Queue 的長度寫在 AQA，上限固定
CQR=0 表示記憶體一定要分散 | 那只表示可以分散，用連續的記憶體也可以
queue 建好之後，PRP List 就可以釋放 | 要等刪除成功或 controller 重設之後
有幾格就能放幾筆命令 | 要留一格分辨空和滿，所以會少一筆

=== 13 30
zh: 幾個 SQ 可以共用一個 CQ 嗎？怎麼知道結果是誰的？
en: Can several SQs share a CQ, and how is each result matched to its command?
--- zh
可以共用。每個 CQE 都寫著 SQID 和 CID，合起來就知道是哪個 SQ 的哪一筆命令。

CID 只在自己的 SQ 裡不重複，不同 SQ 可以用相同的 CID，所以共用時一定要連 SQID 一起看。

共用可以少管理幾個 CQ，但它們也會互相影響：CQ 滿了，用它的 SQ 都可能停下來。
--- en
Yes. Every CQE carries an SQID and a CID, and together they identify the command and the SQ it came from.

A CID is unique only within its own SQ, and different SQs may use the same one, so a shared CQ needs both values.

Sharing leaves fewer CQs to manage but ties the SQs together: when the CQ is full, every SQ using it may stall.
--- answer
可以共用。每個 CQE 都寫著 SQID 和 CID，合起來就知道是哪個 SQ 的哪一筆命令。CID 只在自己的 SQ 裡不重複，所以共用時一定要連 SQID 一起看。

共用可以少管理幾個 CQ，代價是互相影響：CQ 滿了，用到它的 SQ 都可能停下來；要刪除 CQ，也得先刪除所有用到它的 SQ。
--- figures
B §3.3 88 | 第一段 | 多個 SQ 可以使用同一個 CQ
B §4.2.1 F98 144 | SQID 和 SQHD 欄位 | 結果來自哪個 SQ，那個 SQ 的進度到哪裡
B §4.2.1 F99 145 | CID 欄位 | SQID 加 CID 才能認出一筆命令
B §4.1.1 F92 139 | CID 欄位 | CID 的唯一性要和 SQ 的編號一起算
B §3.3.1 90 | Completion Queue Flow Control 那一段 | CQ 滿了會影響哪些 SQ
--- explain
兩筆結果都寫著 CID 7，其中一筆失敗了。只看 CID，分不出是哪一筆命令出錯：

```draw 760 250 | SQ 1 和 SQ 2 各有一筆 CID 為 7 的命令，結果都放進同一個 CQ。兩個 CQE 的 CID 相同，要靠 SQID 分辨。
box s1 10 30 190 60 "SQ 1\n有一筆 CID=7"
box s2 10 150 190 60 "SQ 2\n也有一筆 CID=7"
box cq 400 10 350 220 "" soft
text 575 40 "共用的 CQ" middle strong
box e1 430 62 290 56 "① CQE：SQID=2，CID=7"
box e2 430 142 290 56 "② CQE：SQID=1，CID=7"
line 204 60 426 160 arrow accent
line 204 180 426 100 arrow accent
caption 依 Base 2.4 Figure 98 和 Figure 99 繪製。結果的順序也不一定和送出的順序相同。
```

① 和 ② 的 CID 相同，SQID 不同，所以是兩個 SQ 各自的第 7 號命令。SQID 回答「從哪個 SQ 來」，CID 回答「是那個 SQ 裡的哪一筆」。兩個一起看，才認得出命令。圖中 SQ 2 的結果先出現，也說明結果的順序不必和送出的順序相同。

該共用還是分開，主要看彼此的影響：

| 比較 | 幾個 SQ 共用一個 CQ | 每個 SQ 有自己的 CQ |
|---|---|---|
| 要管理的 CQ | 比較少 | 比較多 |
| CQ 滿了 | 用到它的 SQ 都可能停下來 | 只影響自己的 SQ |
| 認出命令 | SQID 和 CID 都要看 | CQ 只對應一個 SQ，看 CID 就夠 |
| 刪除 CQ | 要先刪除所有用到它的 SQ | 只要先刪除一個 SQ |

CQ 沒有空位時，controller 不能再放結果，可以暫停處理用到這個 CQ 的 SQ。其他 CQ 的 SQ 不受影響，controller 必須繼續處理，[[Q28]] 有恢復的方法。
--- confuse
只看 CID 就知道是哪筆命令 | 共用 CQ 時，不同 SQ 可能用相同的 CID，要加上 SQID
CQE 裡的 SQHD 是 CQ 的進度 | SQHD 說的是 SQID 指的那個 SQ 被取走到哪裡，和 CQ 的位置無關
結果會照送出的順序回來 | 規格不保證完成的順序，同一個 SQ 裡也一樣
SQHD 前進，表示命令做完了 | 那只表示 SQ 的格子可以重新使用。命令做完，要看它自己的 CQE

=== 15
zh: 建立 queue 失敗時，Status 說明了什麼？
en: What does the status say when creating a queue fails?
--- zh
Status 會指出哪一類欄位有問題。編號錯是 Invalid Queue Identifier，長度錯是 Invalid Queue Size，CQ 還沒建立是 Completion Queue Invalid，中斷號碼錯是 Invalid Interrupt Vector。

建立命令的每個欄位各管一件事，所以看 Status 就能縮小範圍。同一個 Status 可能來自兩個欄位，例如 QID 和 CQID，要回頭對照命令。

CQID 有兩種錯法：填 0 或超出範圍，是編號無效；編號合理但還沒建立，才是 Completion Queue Invalid。
--- en
The status points to the kind of field at fault: Invalid Queue Identifier for a bad number, Invalid Queue Size for a bad length, Completion Queue Invalid for a CQ that has not been created, and Invalid Interrupt Vector for a bad vector.

Each field of a create command covers one matter, so the status narrows the search. One status may come from two fields, such as QID and CQID, so compare it with the command.

A CQID can be wrong in two ways. Zero or out of range is an invalid identifier; a reasonable number that has not been created is Completion Queue Invalid.
--- answer
Status 會指出哪一類欄位有問題：編號錯是 Invalid Queue Identifier，長度錯是 Invalid Queue Size，指定的 CQ 還沒建立是 Completion Queue Invalid，中斷號碼錯是 Invalid Interrupt Vector。

同一個 Status 可能來自兩個欄位，例如 QID 和 CQID，要回頭對照命令。CQID 的檢查是強制的；QID 和 QSIZE 的錯誤回報，規格寫的是建議。
--- figures
B §5.3.1 F574 528 | 三種 Status 的說明 | 建立 CQ 時可能的錯誤
B §5.3.2 F579 530-531 | 三種 Status 的說明 | 建立 SQ 時可能的錯誤
B §5.3.2 F577 529-530 | CQID 的三種情況和 PC | CQID 怎樣算無效，記憶體不連續會怎樣
B §5.3.2 F576 529 | QSIZE 和 QID | 哪些值不能用
--- explain
建立 SQ 失敗，Status 是 Invalid Queue Identifier，可是 SQ 的編號明明沒有人用過。這時要看另一個編號，也就是 CQID。controller 對它的檢查分成兩關：

```draw 760 210 | CQID 的兩關檢查。第一關看編號能不能用，填 0 或超出範圍是 Invalid Queue Identifier。第二關看這個 CQ 是否已經建立，還沒建立是 Completion Queue Invalid。都通過才和 CQ 綁定。
box a 10 30 220 70 "① 編號能用嗎？\n不是 0，也沒超出範圍"
line 230 65 266 65 arrow accent
box b 270 30 220 70 "② 這個 CQ\n已經建立了嗎？"
line 490 65 526 65 arrow accent
box c 530 30 220 70 "和這個 CQ 綁定" soft
line 120 100 120 136 arrow
text 120 158 "Invalid Queue Identifier" middle
text 120 180 "換一個編號" middle muted
line 380 100 380 136 arrow
text 380 158 "Completion Queue Invalid" middle
text 380 180 "先把 CQ 建起來" middle muted
caption 依 Base 2.4 Figure 577 整理。
```

① 是號碼根本不能用。② 是號碼沒錯、只是順序錯了。兩種 Status 指向不同的修法。其他欄位對照下表：

| 有問題的欄位 | Status | 什麼情況 |
|---|---|---|
| 新 queue 的編號（QID） | Invalid Queue Identifier | 填 0、超過分配到的數量，或已經有人使用 |
| 長度（QSIZE） | Invalid Queue Size | 只有一格、超過上限，或 CC 裡還沒設定每一格的大小 |
| SQ 要配的 CQ（CQID） | Invalid Queue Identifier | 填 0，或超出範圍 |
| SQ 要配的 CQ（CQID） | Completion Queue Invalid | 編號在範圍內，但那個 CQ 還沒建立 |
| CQ 的中斷（IV） | Invalid Interrupt Vector | 指定的中斷號碼無效 |
| 記憶體是否連續（PC） | Invalid Field in Command | controller 要求連續，命令卻說不連續 |

規格對這些情況的要求不完全相同。CQID 的檢查寫的是 shall，controller 一定要這樣回；QID 和 QSIZE 的說明寫的是 should，屬於建議。驗證韌體時看到別的 Status，不一定就是違規。
--- confuse
CQID 有錯，一定回 Completion Queue Invalid | 填 0 或超出範圍時，是 Invalid Queue Identifier
Invalid Queue Size 表示長度太大 | 太短也會，CC 裡還沒設定每一格的大小也會
代碼相同，意思就相同 | 這些是命令專用的 Status。同一個數字在別的類型裡是別的意思，要連 SCT 一起看
回了別的 Status 就是韌體違規 | 要看那個欄位的要求是 shall 還是 should

=== 17 18
zh: 為什麼要先刪 SQ，才能刪 CQ？
en: Why must SQs be deleted before their CQ?
--- zh
因為 SQ 的結果要放進 CQ。還有 SQ 指向某個 CQ 時，controller 會拒絕刪除它，回報 Invalid Queue Deletion。

建立時先 CQ、後 SQ，刪除時剛好反過來。這樣就不會留下一個有命令、卻沒有地方放結果的 SQ。

刪除不存在的 queue 是另一種錯誤，回報的是 Invalid Queue Identifier。Admin Queue 也不能刪除，結果相同。
--- en
An SQ's results go into its CQ. While any SQ still points to a CQ, the controller refuses to delete it and reports Invalid Queue Deletion.

Creation goes CQ first and then SQ, and deletion is the reverse. No SQ is ever left with commands and nowhere to put their results.

Deleting a queue that does not exist is a different error, Invalid Queue Identifier. The Admin Queue cannot be deleted either and gives the same status.
--- answer
因為 SQ 的結果要放進 CQ。只要還有 SQ 指向某個 CQ，controller 就會拒絕刪除它，回報 Invalid Queue Deletion。所以建立時先 CQ、後 SQ，刪除時剛好反過來。

如果收到的是 Invalid Queue Identifier，問題不在順序，而是這個編號的 queue 不存在，或指定了不能刪除的 Admin Queue。
--- figures
B §3.3.1 89 | 建立和刪除要照順序的那一段 | 先刪完相關的 SQ，才能刪 CQ
B §5.3.3 F581 531 | Invalid Queue Deletion | 還有 SQ 沒刪時的錯誤
B §5.3.4 F583 532 | Invalid Queue Identifier | 編號無效，或指定 Admin Queue
B §3.7.3 124 | CQ 重建的說明 | 沒有 CQ 的 SQ，行為是 undefined
--- explain
卸載驅動程式時，刪除 CQ 一直被拒絕，重試幾次都一樣。原因是還有 SQ 在用它。SQ 依賴 CQ，CQ 不依賴 SQ，只要記住這個方向，順序就不用硬背：

```draw 760 220 | SQ 1 和 SQ 2 都使用 CQ 1。刪除時先刪 SQ 1 和 SQ 2，等兩個都成功，最後才刪 CQ 1。
box s1 60 20 200 56 "① SQ 1\n先刪除"
box s2 60 130 200 56 "② SQ 2\n也要刪除"
box cq 500 75 200 56 "③ CQ 1\n最後才刪除" soft
line 264 48 496 92 arrow accent
line 264 158 496 114 arrow accent
text 380 30 "結果放進 CQ 1" middle muted
caption 依 Base 2.4 §3.3.1 繪製。兩個 SQ 誰先刪都可以，CQ 必須最後刪。
```

① 和 ② 誰先刪都可以，但兩個都要等到刪除成功。③ 才輪到 CQ 1。

共用 CQ 時最容易漏掉其中一個。刪掉 SQ 1 之後，CQ 1 仍然有 SQ 2 在用，這時刪除 CQ 1 還是會失敗。

兩種錯誤的修法也不同。Invalid Queue Deletion 是順序問題，把剩下的 SQ 刪掉再試就可以；Invalid Queue Identifier 是對象問題，重試沒有用，要先查編號是不是填錯，或那個 queue 早就刪掉了。
--- confuse
刪除 CQ 會連帶刪除它的 SQ | 不會。controller 會直接拒絕
SQ 裡還有命令就不能刪 | 可以刪。沒做完的命令會一起有結論，見 [[Q19]]
刪除 SQ 後，CQ 裡的結果也沒了 | CQ 還在，先前放進去的結果仍然有效，Host 還是要讀
送出刪除 SQ 的命令，就可以接著刪 CQ | 要等刪除 SQ 成功完成，SQ 才算不再使用這個 CQ

=== 19 20 313
zh: 刪除 SQ 時，還沒完成的命令會怎樣？
en: What happens to unfinished commands when an SQ is deleted?
--- zh
刪除成功時，每一筆命令都算有了結論。有些在那之前 controller 已經寫好 CQE；沒有寫 CQE 的，之後也不會再有，一律視為 Command Aborted due to SQ Deletion。

刪除命令成功的 CQE 是分界線。controller 要等舊命令都完成或中止才會放出它，之後不能再替舊命令回報結果。

中止不代表什麼都沒發生。寫入命令被中止時，不能假設資料一定沒變。
--- en
Once deletion succeeds, every command has an outcome. Some received a CQE before that; the rest never will and count as Command Aborted due to SQ Deletion.

The successful CQE of the delete command is the boundary. The controller posts it only after the old commands have completed or been aborted, and reports nothing more for them afterwards.

Aborted does not mean nothing happened. After an aborted write, the data cannot be assumed unchanged.
--- answer
刪除成功時，每一筆命令都算有了結論。有些在那之前已經收到自己的 CQE；沒有收到的，之後也不會再有，一律視為 Command Aborted due to SQ Deletion。

刪除命令成功的 CQE 是分界線，在它之前不能回收 queue 的記憶體。中止不代表什麼都沒發生，被中止的寫入可能已經改變了部分資料。
--- figures
B §5.3.4 531-532 | 命令說明的第二段 | 哪些命令有 CQE，哪些用刪除成功代表結束
B §4.2.3 F103 147 | Command Aborted due to SQ Deletion | 這個 Status 的意思
B §3.7.3 124 | 刪除後重建的流程 | Queue Level Reset 就是刪除再建立
B §3.3.1 90 | Queue Abort 那一段 | 用刪除 SQ 來中止大量命令
B §5.2.1 182 | Immediate Abort 的要求 | 哪一種中止才保證命令沒有影響
--- explain
有一個 I/O queue 卡住了，Host 決定刪掉重建。裡面還有幾十筆沒有結果的命令，需要一筆一筆等嗎？不用。規格用刪除命令自己的 CQE 當作總結：

```draw 760 210 | 時間軸：Host 送出刪除命令之後，舊命令仍可能各自收到 CQE。等刪除命令成功的 CQE 出現，沒有收到 CQE 的舊命令都視為已中止，之後不會再有舊命令的結果。
line 20 100 740 100 arrow
line 140 80 140 120 accent
text 140 66 "① 送出刪除 SQ" middle strong
line 500 80 500 120 accent
text 500 66 "③ 刪除成功的 CQE" middle strong
text 320 130 "② 舊命令可能各自收到 CQE\n（成功，或因刪除而中止）" middle muted
text 620 130 "不會再有舊命令的結果\nqueue 的記憶體可以回收" middle accent
caption 依 Base 2.4 §5.3.4 整理。
```

① 送出刪除命令之後，② 舊命令仍可能各自收到 CQE，也可能什麼都沒有。③ 刪除成功的 CQE 出現，就是分界線：controller 要等舊命令都完成或中止才會放出它，之後不能再替舊命令回報結果。

這條線也決定了記憶體什麼時候可以回收。③ 之前，controller 還可能用到這個 queue；③ 之後，就不應該再去碰它。

只刪除 I/O queue 再重新建立，規格稱為 Queue Level Reset，影響比重設整個 controller 小得多（[[Q8]]）。如果不急，規格建議先等命令做完再刪；如果目的就是中止大量命令，直接刪除 SQ 也是規格列出的做法。

至於命令做到哪裡，刪除成功並沒有回答。重送之前，要先想清楚能不能重做，見 [[Q115]]。
--- confuse
每筆被中止的命令都會有一個 CQE | 刪除成功之後就不會再有。沒收到 CQE 的，由刪除成功代表結束
送出刪除命令之後，就可以回收記憶體 | 要等刪除成功。等太久而逾時，不等於刪除成功
舊的 CQE 在刪除後才讀到，表示 controller 違規 | 它可能在刪除完成前就放進 CQ，只是 Host 比較晚讀
重建後，舊命令會繼續執行 | 新的 queue 是空的，舊命令不會搬過去，需要時要重新送

=== 335
zh: SQ 可以綁定某個 NVM Set 嗎？有什麼好處？
en: Can an SQ be tied to one NVM Set, and what is gained?
--- zh
支援 SQ Associations 的 controller 可以。建立 SQ 時在 NVMSETID 填入 NVM Set 的編號，就和那個 Set 建立關聯。

這是給 controller 的提示：它事先知道哪個 queue 的命令會用到哪個 Set，啟用 Predictable Latency Mode 時，可以讓延遲更穩定。

它不是權限控制。命令送錯 queue 不會因此被拒絕，只是可能影響延遲的穩定。
--- en
Yes, when the controller supports SQ Associations. Putting an NVM Set's identifier in NVMSETID when the SQ is created associates the two.

It is a hint. The controller knows in advance which queue's commands use which set, and can keep latency steadier while Predictable Latency Mode is enabled.

It is not access control. A command sent to the wrong queue is not refused for that reason; it may only disturb the steady latency.
--- answer
支援 SQ Associations 的 controller 可以。建立 SQ 時在 NVMSETID 填入 NVM Set 的編號，就和那個 Set 建立關聯；填 0 表示沒有指定。

關聯是給 controller 的提示，好處在啟用 Predictable Latency Mode 時才看得到。要有效果，Host 得配合兩件事：每個 SQ 都有關聯，而且每個 SQ 只送給那個 Set 裡的 namespace。
--- figures
B §8.1.28 732-733 | 兩段說明和 a、b 兩個條件 | 用途是什麼，Host 要配合什麼
B §5.3.2 F578 530 | NVMSETID 欄位 | 建立 SQ 時怎麼指定，編號錯誤會怎樣
B §5.2.14.2.1 F338 346 | CTRATT 裡的 SQ Associations | controller 有沒有支援
--- explain
同一顆 SSD 上有兩種工作：線上查詢要求延遲穩定，備份只要最後做得完。兩者放在不同的 NVM Set，備份進行時，查詢的延遲還是偶爾變長。SQ Associations 讓 controller 在命令還沒送來之前，就知道哪個 queue 會用到哪個 Set：

```draw 760 240 | 線上查詢用 SQ 1，關聯到 NVM Set 1；備份用 SQ 2，關聯到 NVM Set 2。從 SQ 2 送命令給 Set 1 裡的 namespace，命令仍然有效，但延遲可能受影響。
box a 10 30 170 60 "線上查詢"
box b 10 150 170 60 "備份"
box s1 270 30 180 60 "① SQ 1\n關聯到 Set 1" accent
box s2 270 150 180 60 "② SQ 2\n關聯到 Set 2" accent
box n1 560 30 190 60 "NVM Set 1\n查詢用的 namespace" soft
box n2 560 150 190 60 "NVM Set 2\n備份用的 namespace" soft
line 180 60 266 60 arrow
line 180 180 266 180 arrow
line 450 60 556 60 arrow accent
line 450 180 556 180 arrow accent
line 450 156 556 90 arrow dash muted
text 520 134 "③ 走錯路" start muted
caption 依 Base 2.4 §8.1.28 繪製。虛線的命令仍會執行，只是可能影響延遲。
```

① 和 ② 是正確的用法：每個 SQ 都有自己的 Set，Host 也把命令送到對應的 SQ。

③ 把備份用的 SQ 拿去讀寫 Set 1。規格建議 Host 不要這樣做，因為可能影響延遲的可預測性，不過命令不會因此被拒絕。會被拒絕的是另一種錯誤：建立 SQ 時，填了 NVM Set List 裡沒有的編號。

這個功能是選配。支援它的 controller，也一定支援 NVM Set 和 Predictable Latency Mode；反過來，Predictable Latency Mode 不需要它也能運作，見 [[Q363]]。
--- confuse
關聯之後，SQ 只能存取那個 Set | 它只是提示，不是存取限制
只替重要的 SQ 設定就有效果 | 規格要求每個 SQ 都要有關聯，效果才會出現
沒有啟用 Predictable Latency Mode 也有好處 | 規格只說明啟用這個模式時的用途
建立之後可以再改關聯 | 關聯在建立 SQ 時決定。要換，就得刪除再重建
