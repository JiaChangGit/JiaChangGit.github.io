slug: command
zh: 命令格式、資料指標與完成狀態
en: Commands, Data Pointers and Completion Status
intro-zh: 一筆命令出問題時，手上通常只有一段 SQE 和一段 CQE。這一冊練習把它們對到正確的圖：先確認是哪一筆命令，再看 Status 屬於哪一張錯誤表，最後才去查欄位和位址。
intro-en: When a command goes wrong, what you have is usually one SQE and one CQE. This volume practises matching them to the right figures: first which command it is, then which status table applies, and only then the fields and addresses.

=== command-01
zh: 同一個 CID 出現兩次，是重複完成嗎？
en: The same CID appears twice. Did a command complete twice?
--- zh
不一定。CID 只在同一個 SQ 裡不能重複，所以要把 SQID 和 CID 一起看，才認得出是哪一筆命令。

先看 CQE 的 Phase Tag，確認這一格是新的；再從同一個 CQE 讀 SQID 和 CID，回去找當時的 SQE。

Phase Tag 不對的那一格，是上一輪留下來的內容，不能當成新的完成。
--- en
Not necessarily. A CID must be unique only within one SQ, so SQID and CID together identify a command.

Check the Phase Tag in the CQE first to see that the entry is new. Then read SQID and CID from the same CQE and go back to the SQE.

An entry with the wrong Phase Tag is left over from the last round and is not a new completion.
--- figures
B99 | P（Phase Tag） | 這一格是不是這一輪新寫的
B98 | SQID、SQHD | 命令從哪一個 SQ 來
B99 | CID | 在那個 SQ 裡是哪一筆
B92 | CID、OPC | 回到 SQE，確認當時送的是什麼命令
B97 | 整張圖 | 上面這些欄位各在 CQE 的哪個 Dword
--- explain
除錯工具每隔一陣子就跳出「重複完成」的警告，資料卻都是對的。打開它的紀錄，兩筆 CQE 的 CID 一樣：

```draw 760 250 | 讀 CQE 的順序。先看 Phase Tag，不符合就不是新的。符合才看 SQID 和 CID，兩個合起來找到原本的 SQE，再看 Status。
box a 10 50 170 80 "① Phase Tag\n是這一輪的嗎？" accent
line 180 90 206 90 arrow
box b 210 50 170 80 "② SQID\n哪一個 SQ" soft
line 380 90 406 90 arrow
box c 410 50 170 80 "③ CID\n那個 SQ 的哪一筆" soft
line 580 90 606 90 arrow
box d 610 50 140 80 "④ 找到 SQE，\n再看 Status"
line 95 130 95 176 arrow
text 95 198 "不是：舊內容，" middle muted
text 95 218 "不要往下讀" middle muted
text 395 176 "② 和 ③ 合起來才是命令的身分" middle accent
caption 依 Base 2.4 Figure 97 到 Figure 99 整理。
```

① 在 Figure 99 的 Dword 3。沒有先看它，就會把上一輪留下的內容讀成新的完成，這是「重複完成」的第一種假警報。

②和 ③ 不在同一個 Dword：SQID 在 Figure 98，CID 在 Figure 99。只拿 CID 比對的工具，碰到兩個 SQ 剛好都用同一個 CID，就會誤報，這是第二種。

④ 用 SQID 找到當時的 SQ，再用 Figure 92 的 CID 找到那筆命令。命令結束之後，CID 可以再用，所以長時間的紀錄還要看時間。真的用錯 CID 會怎樣，見 [[Q338]]。
--- confuse
CID 是整個 controller 的流水號 | 只在同一個 SQ 裡不能重複
CQ 裡看到的每一格都是新的 | 要先用 Phase Tag 確認
SQID 可以從 CQ 的編號推出來 | 好幾個 SQ 可以共用一個 CQ，要讀 CQE 裡的 SQID

=== command-02
zh: Invalid Field in Command，到底是哪個欄位填錯？
en: Invalid Field in Command: which field was wrong?
--- zh
CQE 只說有欄位填錯，沒有說是哪一個。位置寫在 Error Information log 的 Parameter Error Location。

先用 Figure 101 和 102 確認是哪一類錯誤，再到 Figure 212 找 SQID 和 CID 相同的那一筆，讀出 byte 和 bit，最後對回 SQE。

找到的是位置，不是答案。那個位置是什麼欄位，要看這筆命令自己的格式。
--- en
The CQE says only that some field is wrong. The place is in Parameter Error Location of the Error Information log.

Use Figures 101 and 102 to settle the kind of error, find the entry with the same SQID and CID in Figure 212, read its byte and bit, and go back to the SQE.

What you find is a position, not an answer. Which field lies there depends on the format of that command.
--- figures
B101 | SCT、SC、M、DNR | Status 分成哪幾部分；M 是 1，表示 log 裡可能有更多資料
B102 | SCT 的各個值 | 該去查哪一張錯誤表
B103 147 | Invalid Field in Command | 這個 Status 的意思
B212 218-219 | SQID、CID、Parameter Error Location | 同一筆命令，錯在第幾個 byte 的第幾個 bit
B93 | 整張圖 | 第幾個 byte 屬於哪個 Dword
--- explain
新寫的工具送一筆 Admin 命令，每次都得到 Invalid Field in Command。命令有六十四個 byte，從哪裡看起？

```draw 760 250 | 從 Status 找到欄位的路線。CQE 的 SCT 決定查哪張表，SC 說是欄位錯誤；Error Information log 的同一筆給出 byte 和 bit；共同格式找到 Dword；命令自己的格式說明是什麼欄位。
box a 10 40 170 90 "① SCT 和 SC\n是哪一類錯誤" soft
line 180 85 206 85 arrow
box b 210 40 180 90 "② Error\nInformation log\nbyte 和 bit" accent
line 390 85 416 85 arrow
box c 420 40 150 90 "③ SQE 的\n哪個 Dword" soft
line 570 85 596 85 arrow
box d 600 40 150 90 "④ 命令自己的\n欄位表" accent
text 300 160 "用 SQID 和 CID 找同一筆" middle muted
text 675 160 "才知道是什麼欄位" middle muted
caption 依 Base 2.4 Figure 101、Figure 102、Figure 212 和 Figure 93 整理。
```

① 先看 SCT，再看 SC。同一個 SC，在不同的 SCT 代表不同的意思，所以 Figure 102 是路標，Figure 103 才是內容。

② 要比對 SQID 和 CID，因為 log 裡有很多筆，最新的不一定是你的。讀出來的位置從 SQE 的開頭算起，**不是資料 buffer 裡的位置**。

③ 的 Figure 93 是所有命令共用的格式，只能告訴你在哪個 Dword。④ 要換成這筆命令的圖，例如 Get Log Page 就看它自己的 Dword 10。

找到欄位以後，問題可能是用了保留值、裝置不支援，或和別的欄位搭不起來，不是把那個 bit 反過來就好。觀念見 [[Q32]] 和 [[Q100]]。
--- confuse
SC 一樣，錯誤就一樣 | 要和 SCT 一起看
log 的第一筆一定是剛才的錯 | 要比對 SQID 和 CID
位置是指資料 buffer | 是指 SQE
每次都會有位置可以看 | 位置可能沒有填，要看那個欄位有沒有效

=== command-03
zh: PRP2 這個位址，指到的是資料還是清單？
en: Does PRP2 point to data or to a list?
--- zh
看這筆資料總共跨過幾個記憶體頁。兩頁以內，PRP2 直接指到第二頁的資料；超過兩頁，它指到一份清單。

頁有多大看 Figure 41 的 MPS，第一頁從哪裡開始看 PRP1 的 offset（Figure 111），清單的樣子看 Figure 113。

SQE 裡沒有欄位說明 PRP2 是哪一種，要自己算跨了幾頁。
--- en
Count the memory pages the transfer touches. Up to two pages, PRP2 points straight at the data in the second page. Beyond that it points at a list.

The page size is MPS in Figure 41, the start inside the first page is the offset of PRP1 in Figure 111, and the list is drawn in Figure 113.

No field in the SQE says which kind PRP2 is. It follows from the number of pages.
--- figures
B41 61 | MPS | 一個記憶體頁有多大
B111 | Offset | 第一頁從中間開始，還剩多少可以用
B93 141-142 | DPTR 的 PRP Entry 2（PRP2） | 什麼情況是資料，什麼情況是清單
B113 | 整張圖 | 清單裡每一項都指到一個頁
--- explain
同一個程式，資料稍微長一點就壞掉。比較兩筆命令，PRP1 一樣，PRP2 的位址也看不出差別：

```draw 760 280 | 兩種情況。上面資料跨兩頁，PRP1 指到第一頁中間，PRP2 指到第二頁。下面資料跨三頁，PRP2 指到清單，清單再指到第二頁和第三頁。
text 10 50 "① 跨兩頁" start strong
box a1 120 24 150 44 "PRP1" soft
box a2 120 78 150 44 "PRP2" accent
line 270 46 316 46 arrow
line 270 100 316 100 arrow accent
box p1 320 24 200 44 "第 1 頁（從中間開始）"
box p2 320 78 200 44 "第 2 頁"
text 10 180 "② 跨三頁" start strong
box b1 120 154 150 44 "PRP1" soft
box b2 120 208 150 44 "PRP2" accent
line 270 176 316 176 arrow
line 270 230 316 230 arrow accent
box q1 320 154 200 44 "第 1 頁（從中間開始）"
box l 320 208 130 44 "③ PRP List" accent
line 450 224 546 208 arrow accent
line 450 238 546 256 arrow accent
box q2 550 186 200 40 "第 2 頁"
box q3 550 236 200 40 "第 3 頁"
caption 依 Base 2.4 §4.3.1 和 Figure 113 整理。
```

① 和 ② 差在第一頁剩下多少。從頁的中間開始，第一頁能放的就比較少，後面就多跨一頁。所以「多長會變成清單」沒有固定答案，跟起點有關。

③ 的清單裡，每一項指到一個頁。**把清單當成資料來讀寫，就會蓋掉清單或讀到一堆位址**，這正是開頭那種「長一點就壞」的樣子。

讀紀錄的時候，順序是：先從命令算出資料多長，再看頁的大小和 PRP1 的 offset，最後才決定怎麼解讀 PRP2。觀念見 [[Q276]]，清單怎麼接下去見 [[Q278]]。
--- confuse
PRP2 永遠是第二頁的資料 | 超過兩頁時指到清單；只用到一頁時，這個欄位不使用
資料超過某個固定長度，就會用清單 | 還要看第一頁從哪裡開始
頁的大小是固定的 | 由 Host 在 CC.MPS 選擇
SQE 有一個 bit 說明 PRP2 的種類 | 沒有，要自己判斷

=== command-04
zh: SGL 的位址都正確，為什麼還是說長度不對？
en: The SGL addresses are right. Why is the length wrong?
--- zh
位址只說資料放在哪裡，長度才說能放多少。把所有 Data Block 的長度加起來，要剛好夠這筆命令用。

先用 Figure 116 看描述子的種類，再用 Figure 119 讀 Data Block 的長度。Segment 的長度（Figure 121）是清單自己的大小，不能加進去。

加總的時候把清單的大小也算進去，缺少的資料就會被蓋住，看不出來。
--- en
An address says where the data goes, and a length says how much fits. The lengths of all Data Blocks together must suit the command.

Read the kind of descriptor in Figure 116, then the length of each Data Block in Figure 119. The length of a Segment in Figure 121 is the size of the list itself and must not be added.

Adding the size of the list hides the missing data.
--- figures
B116 | SGL Identifier 的 Type | 這個描述子是資料，還是下一段清單
B119 | Address、Length | 一塊資料在哪裡、多長
B121 | Length | 下一段清單有多大，不是資料
B114 | 各種錯誤情況 | 長度不夠或種類不對，會得到什麼 Status
--- explain
Host 的 buffer 分散在好幾個地方，用 SGL 串起來。每個位址都查過，可以存取，命令卻得到 Data SGL Length Invalid：

```draw 760 270 | SGL 的走法。第一段有一個 Data Block 和一個 Last Segment，Last Segment 指到下一段，下一段有一個 Data Block。只有 Data Block 的長度要加起來，和命令需要的長度比較。
box s 10 30 240 180 ""
text 130 54 "第一段" middle strong
box d1 30 68 200 54 "① Data Block\n長度要加" soft
box g 30 136 200 54 "② Last Segment\n長度不要加" dash
line 230 163 296 120 arrow
box t 300 60 220 110 ""
text 410 84 "第二段" middle strong
box d2 310 98 200 54 "③ Data Block\n長度要加" soft
line 520 125 566 125 arrow
box r 570 80 180 90 "④ ① + ③\n和命令需要的\n長度比較" accent
text 410 200 "② 只是說「清單還有下一段」" middle muted
caption 依 Base 2.4 §4.3.2 舉例。
```

先看 Type，再看 Length，順序不能反過來。同樣叫做 Length，① 和 ③ 是資料有多長，② 是下一段清單有多長。

④ 的另一邊，要從命令本身算：幾個 LBA、每個 LBA 多大、metadata 有沒有放在一起。兩邊對不起來，就找到問題了。

Figure 114 列出哪些錯誤會讓 controller 拒絕這筆命令。它一次只回報一種，所以修好長度以後，可能還會看到別的錯。觀念見 [[Q281]] 和 [[Q280]]。
--- confuse
位址能存取，SGL 就沒有問題 | 還要看長度夠不夠
所有描述子的長度都要加起來 | 只加 Data Block
Length 在每種描述子都是同樣的意思 | 在 Segment 是清單的大小
controller 會一次列出所有錯誤 | Status 只會說一種

=== command-05
zh: 一份 log 要分段讀，長度和起點要看哪裡？
en: Reading a log in parts: where are the length and the start?
--- zh
長度分成兩半，放在兩個 Dword；起點又在另外兩個 Dword。三張圖要一起看。

長度的低半部在 Figure 204，高半部在 Figure 205。起點在 Log Page Offset，是位置還是編號，看 Figure 208 的 OT。

長度的單位是 Dword，而且從 0 開始算。有些 log 還有自己的規則，不能全部照這套算。
--- en
The length is split over two Dwords, and the start uses two more, so three figures belong together.

The low half of the length is in Figure 204 and the high half in Figure 205. The start is the Log Page Offset, and OT in Figure 208 says whether it is a position or an index.

The length counts Dwords and starts from 0. Some logs have rules of their own.
--- figures
B204 | NUMDL、LID、RAE | 長度的低半部；讀哪一份；讀了要不要當作已經處理事件
B205 | NUMDU、LSI | 長度的高半部；有些 log 用來選對象
B208 | OT、CSI | 起點是 byte 的位置，還是第幾筆資料
B232 | ACT | Persistent Event Log 自己多出來的動作
--- explain
要讀一份比 buffer 還大的 log，程式把想要的 byte 數直接填進去，結果收到的長度完全不對：

```draw 760 250 | Get Log Page 的四個部分。長度分成 NUMDL 和 NUMDU，起點在 Log Page Offset，OT 決定起點的單位，LID 決定讀哪一份，該 log 自己的規則可能改變前面的意思。
box a 10 40 170 90 "① 讀哪一份\nLID、LSI、CSI" soft
box b 200 40 170 90 "② 讀多長\nNUMDL 和\nNUMDU" accent
box c 390 40 170 90 "③ 從哪裡開始\nLog Page Offset" accent
box d 580 40 170 90 "④ 起點的單位\nOT"
line 560 85 576 85 muted
text 285 160 "Dword 的數量，從 0 開始算" middle muted
text 570 160 "byte 的位置，或第幾筆" middle muted
text 380 214 "最後看這份 log 自己有沒有特別的規則" middle
caption 依 Base 2.4 Figure 204、Figure 205 和 Figure 208 整理。
```

② 最常錯兩個地方：忘了單位是 Dword，或忘了它從 0 開始算。兩半要合起來看，只填低半部，遇到大的 log 就不夠用。

③ 和 ④ 要一起讀。OT 沒有設定時，起點是 byte 的位置；設定時，是第幾筆資料。**不是每份 log 都支援第二種**，要先查。

最後看 ① 選的那份 log。例如 Persistent Event Log 用 Figure 232 的 ACT 控制整個讀取流程，有一種動作只會回傳開頭，和你填的長度無關。分段讀的觀念見 [[Q75]]，選對象見 [[Q74]]。
--- confuse
長度填 byte 數 | 是 Dword 的數量，而且從 0 開始算
只看 Figure 204 就夠 | 長度的高半部在 Figure 205
起點一定是 byte 的位置 | 看 OT
讀 log 不會有副作用 | RAE 決定讀完後，事件是不是算處理過了

=== command-06
zh: Effects log 說這個命令會改 namespace，表示剛才改過了嗎？
en: The effects log says a command changes namespaces. Did it just do so?
--- zh
不是。這份 log 說的是「這種命令做了之後可能影響什麼」，不是「剛才發生了什麼」。

能力看 Figure 217 的 CSUPP 和 NIC；有沒有真的改變，要看那一筆命令的 Status，再重新讀 Identify 的清單。

看到 NIC 就把 namespace 數量加一，遇到刪除或失敗的命令就會算錯。
--- en
No. The log describes what a kind of command may affect, not what has just happened.

Capability is in CSUPP and NIC of Figure 217. Whether anything changed is told by the status of that one command and by a fresh Identify list.

Adding one namespace whenever NIC is set goes wrong for deletions and for failed commands.
--- figures
B217 229 | CSUPP | 這個命令有沒有支援
B217 229 | LBCC、NCC、NIC、CCC | 執行後，哪些東西可能改變
B336 | 兩種 namespace 清單的 CNS | 現在實際有哪些 namespace
B101 146 | SCT、SC | 那一筆命令有沒有成功
--- explain
監控程式的 namespace 數量越來越多，實際上沒有人新增。它的作法是：看到 NIC 是 1 的命令完成，就加一：

```draw 760 240 | 能力和事實的分別。Effects log 說明命令可能影響什麼，是能力。命令的 Status 說明這次有沒有成功，Identify 的清單說明現在有什麼，是事實。更新紀錄要根據後兩者。
box a 10 50 220 90 "① Effects log\n這種命令可能\n影響什麼" soft
line 230 95 266 95 arrow dash
box b 270 50 220 90 "② 這筆命令的\nStatus\n有沒有成功"
line 490 95 526 95 arrow
box c 530 50 220 90 "③ Identify 的清單\n現在有哪些" accent
text 120 170 "能力：執行前看" middle muted
text 510 170 "事實：執行後看" middle accent
caption 依 Base 2.4 Figure 217 和 Figure 336 整理。
```

① 適合在執行之前看。它告訴你做完之後要準備重讀什麼，以及需不需要先停下其他命令。

做完之後，換成 ② 和 ③。新增、刪除和失敗的命令，在 ① 看起來一模一樣，只有 ③ 才知道最後剩下哪些。

讀 Figure 217 時還要注意：Admin 命令和 I/O 命令在 log 裡分成兩區，同一個編號在兩區是不同的命令。I/O 命令還要先選對 command set。怎麼在執行前使用這份 log，見 [[Q81]]。
--- confuse
NIC 是 1，表示 namespace 剛剛改變了 | 表示這種命令可能會改變它
CSUPP 是 1，這次就會成功 | 只表示支援
命令編號一樣，就是同一個命令 | Admin 和 I/O 分開看，I/O 還要看 command set

=== figures
B104 | 命令專屬的錯誤。同一個代碼在不同命令可能是不同的意思，查之前先確認是哪一筆命令。 | Errors that belong to one command. The same code may mean something else for another command, so settle the command first.
B107 | 媒體和資料完整性的錯誤：讀不出來、寫不進去、保護資訊檢查失敗。 | Media and data integrity errors: data that cannot be read or written, and failed protection checks.
B110 | 一個 PRP 怎麼分成頁的位址和頁內的 offset。分界跟 CC.MPS 選的頁大小有關。 | How a PRP splits into a page address and an offset. The border depends on the page size chosen in CC.MPS.
B122 | 最後一段清單的描述子。它仍然指到清單，不是指到資料。 | The descriptor of the last segment. It still points at a list, not at data.
N18 | NVM Command Set 補充的通用錯誤，例如 LBA 超出範圍、容量用完。 | Generic errors added by the NVM Command Set, such as an LBA out of range or exceeded capacity.
N19 | NVM Command Set 的命令專屬錯誤，Copy 的限制大多在這裡。 | Command-specific errors of the NVM Command Set. Most limits of Copy are here.
N20 | NVM Command Set 補充的媒體錯誤：Compare 不相同，以及讀到已經 deallocate 或沒寫過的區塊。 | Media errors added by the NVM Command Set: a failed Compare, and reading blocks that are deallocated or were never written.
