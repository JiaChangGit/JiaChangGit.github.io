slug: pointers
zh: PRP 與 SGL：告訴 controller 資料在哪裡
en: PRP and SGL: telling the controller where the data is
intro-zh: 命令裡放不下資料，只能寫資料在記憶體的哪裡。寫法有兩種，PRP 以 memory page 為單位，SGL 以任意長度的區塊為單位。這一冊用圖說明兩種寫法怎麼指到資料，以及寫錯時會發生什麼事。
intro-en: A command has no room for data, so it says where in memory the data is. There are two ways to write that. PRP works in memory pages and SGL in blocks of any length. This volume shows in figures how each one reaches the data, and what happens when it is written wrongly.

=== 276 277
zh: PRP2 有時候是資料，有時候是清單，怎麼分？
en: PRP2 is sometimes data and sometimes a list. How do you tell?
--- zh
看資料跨過幾次 memory page 的邊界。沒有跨過，只用 PRP1；跨過一次，PRP2 是第二頁；跨過兩次以上，PRP2 是 PRP List 的位置。

命令裡只有兩個位置可以放位址，所以短的資料直接寫，長的就改成寫一張清單。

要算的是跨頁次數，不是長度。同樣的長度，起點不在頁首時，可能多跨一頁。
--- en
Count how often the data crosses a memory page boundary. With no crossing only PRP1 is used, with one crossing PRP2 is the second page, and with two or more it is the place of a PRP List.

A command has room for two addresses, so short data is written directly and longer data through a list.

Crossings count, not length. The same length may cross one more page when it does not start at the top of a page.
--- answer
看資料跨過幾次 memory page 的邊界。沒有跨過，只用 PRP1；跨過一次，PRP2 是第二頁；跨過兩次以上，PRP2 是 PRP List 的位置。命令裡沒有欄位說明是哪一種，controller 和 Host 各自用長度和起點推算。

要算的是跨頁次數，不是長度。同樣的長度，起點不在頁首時，可能多跨一頁。
--- figures
B §4.1.1 F93 141-142 | PRP1 和 PRP2 的三個項目 | 三種情況各代表什麼
B §4.3.1 F110-111 158 | 整張圖和 PBAO 欄位 | 一個 PRP 包含頁的位址和頁內的起點
B §4.3.1 159 | Dependent on the command definition 開頭的那段 | 哪些 PRP 可以從頁的中間開始
--- explain
同樣是讀取兩頁的資料，有時候正常，有時候 controller 卻把資料寫到奇怪的地方。差別在起點：第二種從頁的中間開始，多跨了一頁。把記憶體想成一格一格大小相同的抽屉，每一格就是一個 memory page：

```draw 760 390 | 三種情況。第一列資料在同一頁，只用 PRP1。第二列跨過一次邊界，PRP1 指第一頁的起點，PRP2 指第二頁。第三列跨過三次邊界，PRP2 指向 PRP List，清單再列出後面的頁。
text 10 34 "① 沒有跨頁" start
box a0 20 50 90 36 "PRP1" soft
box a1 112 50 90 36 "PRP2 不用" dash
box p1 300 50 110 36 ""
box d1 330 50 60 36 "資料" accent
line 65 90 65 102 muted
line 65 102 330 102 muted
line 330 102 330 90 arrow muted
text 10 154 "② 跨過一次" start
box b0 20 170 90 36 "PRP1" soft
box b1 112 170 90 36 "PRP2" soft
box p2 300 170 110 36 ""
box p3 410 170 110 36 ""
box d2 350 170 60 36 "資料" accent
box d3 410 170 80 36 "資料" accent
line 65 210 65 226 muted
line 65 226 350 226 muted
line 350 226 350 210 arrow muted
line 157 166 157 152 muted
line 157 152 410 152 muted
line 410 152 410 166 arrow muted
text 10 278 "③ 跨過兩次以上" start
box c0 20 294 90 36 "PRP1" soft
box c1 112 294 90 36 "PRP2" soft
box l 232 264 100 96 "PRP List\n第二頁\n第三頁\n第四頁" soft
line 204 312 228 312 arrow muted
box q1 390 294 90 36 ""
box d4 420 294 60 36 "資料" accent
box d5 480 294 90 36 "資料" accent
box d6 570 294 90 36 "資料" accent
box q4 660 294 90 36 ""
box d7 660 294 40 36 "資料" accent
line 65 334 65 376 muted
line 65 376 420 376 muted
line 420 376 420 334 arrow muted
line 334 280 525 280 muted
line 525 280 525 290 arrow muted
text 640 250 "外框是一個 memory page" middle muted
caption 依 Base 2.4 Figure 93、Figure 110 到 Figure 113 繪製。第三列只畫出清單指到第二頁的箭頭。
```

① PRP1 指到資料開始的地方，可以在頁的中間。資料在這一頁就結束，PRP2 不使用。

② 資料到了頁尾還沒結束，PRP2 接著說下一頁在哪裡。兩頁在記憶體裡不必相鄰，這正是用位址來描述的好處。

③ 剩下的頁超過一頁，命令放不下，PRP2 就改成指向一張清單，清單再列出後面的每一頁。PRP1 的用途沒有變，仍然指第一段資料，不會重複寫進清單。

命令裡沒有任何欄位說「這次是清單」。controller 和 Host 各自用同一個公式推算，看起點、長度和 page 的大小，就知道會跨過幾次。所以只要兩邊對 page 大小的認定不同，或長度填錯，PRP2 就會被當成另一種東西。

大部分命令的 PRP1 指向資料，有些命令不一樣。例如建立 I/O queue 時，queue 如果不是一整塊連續的記憶體，PRP1 放的就是清單的位置。
--- confuse
資料超過一頁，就要用 PRP List | 只跨過一次邊界時，PRP2 直接指第二頁
長度剛好兩頁，一定不用清單 | 起點不在頁首時，會跨過兩次，要用清單
PRP List 的第一列是第一段資料 | 第一段由 PRP1 描述，清單從下一頁開始
命令會標示 PRP2 是不是清單 | 沒有標示，要由長度和起點推算

=== 278 279
zh: 資料很大時，PRP List 怎麼接下去？哪些位址要對齊？
en: How does a PRP List go on for large data, and which addresses must be aligned?
--- zh
清單用完一個 memory page 還不夠時，最後一列不寫資料，改成寫下一頁清單的位置，一頁一頁接下去。

清單每一列的大小固定，controller 可以直接跳到需要的那一列，不用從頭讀，所以能先搬後面的資料。

只有第一段資料和第一張清單可以從頁的中間開始。其他的 PRP 都要對齊頁首。
--- en
When one memory page of list is not enough, its last entry holds no data address but the place of the next list page, and so on page by page.

Every entry has the same size, so the controller can jump to the one it needs without reading from the start, and may move later data first.

Only the first piece of data and the first list may start inside a page. All other PRPs point to the top of a page.
--- answer
清單用完一個 memory page 還不夠時，最後一列不寫資料，改成寫下一頁清單的位置，一頁一頁接下去。清單每一列的大小固定，controller 可以直接跳到需要的那一列。

只有第一段資料和第一張清單可以從頁的中間開始，其他的 PRP 都要對齊頁首。沒有對齊時，controller 應該回報 PRP Offset Invalid，但這是建議，不是必須。
--- figures
B §4.3.1 158 | Figure 111 後面的第一段 | 最後一列什麼時候改成指向下一張清單
B §4.3.1 F112-113 159 | 兩張表的 Offset 那一欄 | 清單裡每一列的頁內起點都是 0
B §4.3.1 159 | 最後兩段 | 各種 PRP 的對齊要求，清單要排滿
B §4.3.1 F111 158 | PBAO 的說明和 Note | 沒有對齊時，controller 可以怎麼做
--- explain
小筆讀寫都正常，一次讀很大的資料就出錯，而且每次都錯在差不多的位置。這通常是清單換頁的地方沒有接好。很長的資料，一張清單寫不完，就像一本目錄接著下一本目錄：

```draw 760 330 | PRP2 指向第一張清單，清單的前面幾列指向資料頁，最後一列指向第二張清單。第二張清單從頁首開始，繼續指向資料頁。第一張清單可以從頁的中間開始。
box cmd 10 110 110 70 "命令\nPRP2" soft
line 122 145 156 145 arrow accent
text 235 30 "① 第一張清單" middle
box lp 160 44 150 220 ""
box l1 170 100 130 34 "資料頁"
box l2 170 138 130 34 "資料頁"
box l3 170 176 130 34 "資料頁"
box l4 170 214 130 42 "② 下一張清單" accent
text 235 78 "可以從中間開始" middle muted
line 304 235 356 235 accent
line 356 235 356 66 accent
line 356 66 396 66 arrow accent
text 475 30 "③ 第二張清單" middle
box lq 400 44 150 220 ""
box m1 410 52 130 34 "資料頁"
box m2 410 90 130 34 "資料頁"
box m3 410 128 130 34 "資料頁"
text 475 196 "一定從頁首開始" middle muted
line 554 69 606 69 arrow muted
box d1 610 44 140 50 "④ 資料\n頁首開始" 
text 235 290 "一個 memory page" middle muted
text 475 290 "一個 memory page" middle muted
caption 依 Base 2.4 §4.3.1 繪製。列數只是示意。
```

① PRP2 指到的第一張清單可以放在頁的中間，只要八個位元組對齊就好。不過清單不能跨頁，從中間開始，能寫的列數就比較少。

② 一頁寫到最後一列、後面卻還有資料時，這一列的意思就改變了，變成下一張清單的位置。資料剛好在這一列結束時，它仍然是資料頁，不需要再接。

③ 第二張之後的清單一定從頁首開始。清單要從第一列開始緊密排列，中間不能留空。

④ 清單指到的每一頁資料，也都從頁首開始，因為前一頁已經用到底了。

把對齊的規則放在一起看，其實只有一個原則。整段資料只有頭一段可以從半路開始，接下來都是完整的頁，所以位址裡「頁內起點」的部分必須是 0。

沒有照規則對齊時，controller 應該回報 PRP Offset Invalid，這是建議，不是必須。最低兩個位元不是 0 時，controller 甚至可以當作 0 繼續做。所以測試時沒看到錯誤，不能證明 Host 寫對了。
--- confuse
每張清單的最後一列一定指向下一張 | 資料在這一列剛好結束時，它就是資料頁
第一張清單也要對齊頁首 | 第一張可以從頁的中間開始，後面的才要對齊頁首
沒有對齊，一定會得到 PRP Offset Invalid | 規格用的是「應該」，controller 可能照樣執行
PRP List 裡的位址要連續 | 每一頁可以在記憶體的任何地方

=== 281
zh: SGL 怎麼把散在各處的資料串起來？
en: How does an SGL string together data that is spread around?
--- zh
SGL 由一個個 descriptor 組成，每個寫著位址和長度。一段寫不完，就用這一段的最後一個 descriptor 指到下一段。

指到下一段的有兩種。Segment 表示後面還有，Last Segment 表示下一段就是最後一段。

Last Segment 說的是「下一段」是最後，不是自己是最後。最後一段裡不能再有這兩種 descriptor。
--- en
An SGL consists of descriptors, each with an address and a length. When one segment is not enough, its last descriptor points to the next segment.

Two kinds point onward. Segment means that more follow, and Last Segment means that the next segment is the final one.

Last Segment speaks about the next segment, not about itself. The final segment may contain neither kind.
--- answer
SGL 由一個個 descriptor 組成，每個寫著位址和長度。一段寫不完，就用這一段的最後一個 descriptor 指到下一段。Segment 表示後面還有，Last Segment 表示下一段就是最後一段。

Last Segment 說的是「下一段」是最後，不是自己是最後，最後一段裡不能再有這兩種 descriptor。讀取時還可以用 Bit Bucket 略過不需要的部分。
--- figures
B §4.3.2.1 F125 166 | 整張範例圖 | 三段 SGL 怎麼接起來，哪裡的資料被略過
B §4.3.2 F117 161-162 | 各種類型 | 哪些描述資料，哪些描述下一段
B §4.3.2 F121-122 163-164 | 兩張表的說明和 LEN 欄位 | 下一段在哪裡、有多長
B §4.3.2 F120 163 | LEN 欄位 | 讀取時怎麼略過一部分資料
--- explain
應用程式一次讀取一大段，卻只需要其中三小塊，而且要分別放進三個不同的緩衝區。用 SGL 可以一筆命令做完。規格附了一個這樣的例子，先看整張圖：

```draw 760 370 | 三段 SGL。第一段有資料 A 和 Segment，指到第二段。第二段有資料 B、Bit Bucket 和 Last Segment，指到第三段。第三段只有資料 C。下方是讀出的資料，依序放到 A、B、略過、C。
text 95 28 "第一段" middle
box s0 10 40 170 100 ""
box s0a 18 48 154 40 "① 資料 → A" soft
box s0b 18 92 154 40 "② Segment" accent
line 184 112 266 112 arrow accent
text 360 28 "第二段" middle
box s1 270 40 180 148 ""
box s1a 278 48 164 40 "③ 資料 → B" soft
box s1b 278 92 164 40 "④ Bit Bucket，略過" dash
box s1c 278 136 164 44 "⑤ Last Segment" accent
line 454 158 546 158 arrow accent
text 640 120 "第三段，也是最後一段" middle
box s2 550 132 180 56 ""
box s2a 558 140 164 40 "⑥ 資料 → C" soft
text 10 246 "從儲存媒體讀出的資料" start
box r1 10 260 170 44 "放到 A" soft
box r2 184 260 190 44 "放到 B" soft
box r3 378 260 130 44 "不傳" dash
box r4 512 260 218 44 "放到 C" soft
line 10 326 730 326 arrow muted
text 370 350 "資料的順序" middle muted
caption 依 Base 2.4 Figure 125 改畫，省略實際的長度。
```

①③⑥ 是真正描述資料的 Data Block，每個寫著放到哪裡、多長。長度可以不同，A、B、C 在記憶體裡也沒有先後關係。

② 這一段寫完了，用 Segment 指到下一段，同時寫出下一段有多長，controller 才知道要讀幾個 descriptor。

④ Bit Bucket 是讀取專用的「丟掉」。儲存媒體還是讀了這一段，只是不傳給 Host。用在寫入時，它沒有任何作用。

⑤ 指到最後一段時改用 Last Segment。controller 看到它，就知道讀完下一段就不用再找了。

短的資料更簡單。命令裡本來就放得下一個 descriptor，資料只有一塊時，那一個 Data Block 就描述了全部，不需要任何分段。
--- confuse
Last Segment 就是最後一段 | 它指向最後一段，自己在倒數第二段的尾端
Segment 可以放在一段的任何位置 | 只能放在最後一個位置，否則是 Invalid Number of SGL Descriptors
Bit Bucket 可以用來略過寫入的資料 | 用在寫入時沒有作用
長度是 0 的 Data Block 是錯誤 | 它是合法的，只是不傳資料

=== 283
zh: 什麼時候用 PRP，什麼時候可以用 SGL？
en: When is PRP used, and when may SGL be used?
--- zh
在 PCIe 上，Admin 命令一定用 PRP。I/O 命令可以選，但 controller 要先在 SGLS 說明支援 SGL，每筆命令再用 PSDT 標明用哪一種。

兩種各有長處。PRP 每一列大小固定，容易跳著讀；SGL 一個 descriptor 可以描述任意長度，資料塊大而少時比較省。

支援 SGL 不表示每種都支援。對齊要求、Bit Bucket 這些，SGLS 還有各自的位元。
--- en
Over PCIe, Admin commands always use PRP. I/O commands may choose, provided that the controller reports SGL support in SGLS, and each command then says in PSDT which one it uses.

Each has its strength. PRP entries all have one size, which makes it easy to skip ahead. One SGL descriptor covers any length, which is shorter when the pieces are large and few.

Support for SGL does not mean support for every kind. Alignment, Bit Bucket and others have their own bits in SGLS.
--- answer
在 PCIe 上，Admin 命令一定用 PRP。I/O 命令可以選，但 controller 要先在 SGLS 說明支援 SGL，每筆命令再用 PSDT 標明用哪一種。

PRP 每一列大小固定，容易跳著讀；SGL 一個 descriptor 可以描述任意長度，資料塊大而少時比較省。支援 SGL 不表示每種都支援，對齊要求、Bit Bucket 這些，SGLS 還有各自的位元。
--- figures
B §4.1.1 F92 139-140 | PSDT 欄位 | 哪些命令一定用哪一種，每筆命令怎麼標示
B §5.2.14.2.1 F338 377-379 | SGLS 的各個位元 | 有沒有支援、要不要對齊、支援哪些類型
B §4.3.2 160 | 第三段之後 | 對齊要求、建議的 descriptor 數量
B §4.3.1 158 | 第一段 | PRP 為什麼用固定的大小
--- explain
把驅動程式從 PRP 改成 SGL，大筆傳輸變快了，小筆而零碎的卻變慢。兩種寫法各有適合的情況。假設資料放在兩大塊連續的記憶體，寫法長得很不一樣：

```draw 760 330 | 同一段資料的兩種描述。記憶體中有兩塊連續的資料，第一塊佔四頁，第二塊佔兩頁。PRP 要寫六列，每頁一列。SGL 只要兩個 descriptor，每塊一個。
text 380 24 "記憶體裡的資料" middle
box g1 110 36 320 44 "" accent
box g2 470 36 160 44 "" accent
text 270 102 "第一塊，四頁" middle
text 550 102 "第二塊，兩頁" middle
line 190 36 190 80 muted
line 270 36 270 80 muted
line 350 36 350 80 muted
line 550 36 550 80 muted
text 10 140 "① PRP" start
text 10 160 "一頁一列" start muted
box r1 110 122 76 50 "頁" soft
box r2 190 122 76 50 "頁" soft
box r3 270 122 76 50 "頁" soft
box r4 350 122 76 50 "頁" soft
box r5 470 122 76 50 "頁" soft
box r6 550 122 76 50 "頁" soft
text 10 222 "② SGL" start
text 10 242 "一塊一個" start muted
box t1 110 204 320 50 "位址、長度" soft
box t2 470 204 160 50 "位址、長度" soft
text 380 300 "PRP 要寫六列，SGL 只要兩個 descriptor" middle accent
caption 示意圖。PRP 依 Base 2.4 §4.3.1，SGL 依 §4.3.2。
```

① PRP 把記憶體看成一頁一頁，再大的資料也是每頁寫一列。好處是每一列都一樣大，controller 想找第幾頁，直接算位置就好。

② SGL 看的是連續的區塊，一個 descriptor 可以涵蓋很多頁。反過來，資料如果碎成許多小塊，descriptor 就會很多，controller 也要從頭讀才找得到中間的位置。SDT 說明建議的數量，超過時效能可能變差。

能不能用 SGL，依序看三件事：

| 先後 | 看什麼 | 結果 |
|---|---|---|
| 1 | 是不是 PCIe 上的 Admin 命令 | 是的話只能用 PRP |
| 2 | SGLS 有沒有說支援 | 沒有就用 PRP |
| 3 | SGLS 的其他位元 | 有的 controller 要求位址和長度對齊四個位元組，有的不支援 Bit Bucket |

每筆命令用 PSDT 標明自己用哪一種，所以同一個 queue 裡可以混著用。
--- confuse
支援 SGL 之後，所有命令都要改用 SGL | 在 PCIe 上，Admin 命令仍然用 PRP，I/O 命令可以逐筆選擇
SGL 一定比 PRP 快 | 要看資料怎麼放，碎成很多塊時，descriptor 也會很多
超過 SDT 就會失敗 | 它是建議值，超過時效能可能降低
SGL 沒有對齊的問題 | 有的 controller 要求四個位元組對齊，要看 SGLS

=== 354
zh: metadata 放在哪裡？和資料放一起或分開有什麼差別？
en: Where is metadata kept, and what changes when it is interleaved or separate?
--- zh
看 namespace 格式化時的選擇。一種是接在每個 LBA 的資料後面，一起傳；另一種是放在另一塊記憶體，用命令裡的 MPTR 指過去。

兩種寫在媒體上的內容相同，差別在 Host 的記憶體怎麼排。放一起只要一個指標；分開放，資料的位址才會整齊。

不能每筆命令自己選。要換，得重新 Format。
--- en
It depends on how the namespace was formatted. Metadata either follows the data of each LBA and travels with it, or sits in a separate buffer that MPTR in the command points to.

What reaches the media is the same; the difference is the layout in host memory. Together needs one pointer, while separate keeps the data neatly aligned.

A command cannot choose for itself. Changing it takes a Format.
--- answer
看 namespace 格式化時的選擇。接在每個 LBA 的資料後面，叫做 extended LBA，和資料用同一個指標一起傳；分開放，則由命令裡的 MPTR 指到另一塊記憶體。同一個 LBA 的 metadata 不能拆成兩邊。

支援哪一種看 Identify Namespace 的 MC，目前用哪一種看 FLBAS。不能每筆命令自己選，要換得重新 Format。有保護資訊時，它就放在 metadata 裡。
--- figures
N §2.1.6 22 | 整節 | 兩種放法，以及不能拆開
N §4.1.2 F91 63 | MSET 位元 | Format 時怎麼選
B §4.1.1 F93 140-141 | MPTR 欄位 | 分開放時，從哪裡找到 metadata
N §4.1.5.1 F123 86 | FLBAS 和 MC | 目前用哪一種，支援哪些
--- explain
從一台儲存系統換到另一台，同樣的讀取程式，資料卻每隔一段就錯位 8 個 bytes。兩邊的 LBA 都是 4 KiB，也都有 8 bytes 的 metadata，差在放的位置：

```draw 760 250 | 兩種放法。放在一起：每個 LBA 的資料後面接著它的 metadata。分開放：資料連續排列，metadata 集中在另一塊記憶體。
text 10 46 "① 放在一起" start strong
box a0 130 24 150 40 "資料 0" soft
box m0 280 24 40 40 "M0" accent
box a1 320 24 150 40 "資料 1" soft
box m1 470 24 40 40 "M1" accent
box a2 510 24 150 40 "資料 2" soft
box m2 660 24 40 40 "M2" accent
text 415 92 "只要一個指標，但資料不會剛好對齊" middle muted
text 10 156 "② 分開放" start strong
box b0 130 134 150 40 "資料 0" soft
box b1 280 134 150 40 "資料 1" soft
box b2 430 134 150 40 "資料 2" soft
box n0 620 134 40 40 "M0" accent
box n1 660 134 40 40 "M1" accent
box n2 700 134 40 40 "M2" accent
text 355 202 "資料由 Data Pointer 指到" middle muted
text 680 202 "MPTR 指到" middle muted
caption 依 NVM Command Set 1.3 §2.1.6 繪製。M0 是第 0 個 LBA 的 metadata。
```

① 讀回來的資料，每個 LBA 後面都夾著 metadata，程式如果當成連續的資料來用，就會像開頭那樣錯位。② 的資料是連續的，應用程式可以直接使用，代價是要多管理一塊記憶體。

兩種只是傳輸方式不同，寫入時，controller 都要把同一個 LBA 的資料和 metadata 當成一體。

換到新的裝置時，先讀 FLBAS 確認是哪一種，再決定緩衝區要留多大：① 的長度要把 metadata 算進去。用保護資訊時，要不要由 Host 提供，還看命令裡的 PRACT，見 [[Q326]]。
--- confuse
每筆命令可以自己決定放哪裡 | 由 namespace 的格式決定，要換得重新 Format
MPTR 每次都要填 | 只有分開放的格式才會用到
metadata 就是保護資訊 | 保護資訊只是其中一種用途，其餘的部分可以給應用程式使用
放在一起時，一次傳輸的長度和 LBA 大小剛好成倍數 | 還要加上每個 LBA 的 metadata

=== 280 282 284 285
zh: 資料的位址填錯了，會看到什麼錯誤？
en: What error appears when the data address is wrong?
--- zh
要看錯在哪裡。格式不對，會得到 PRP Offset Invalid 或 SGL 的幾種 Status。位址根本存取不到，會得到 Data Transfer Error。

controller 只看得出寫法合不合規則，以及那個位址能不能存取。它不知道你原本想放在哪裡。

最危險的是位址合法、卻不是你要的那一個。命令會成功，資料則寫到別的地方。
--- en
It depends on what is wrong. A bad format gives PRP Offset Invalid or one of the SGL status values. An address that cannot be accessed gives Data Transfer Error.

The controller sees only whether the rules were followed and whether the address can be reached. It does not know where you meant the data to go.

The dangerous case is a legal address that is not the one you wanted. The command succeeds and the data lands elsewhere.
--- answer
要看錯在哪裡。格式不對，會得到 PRP Offset Invalid 或 SGL 的幾種 Status；位址根本存取不到，會得到 Data Transfer Error。

controller 只看得出寫法合不合規則，以及那個位址能不能存取，不知道你原本想放在哪裡。最危險的是位址合法、卻不是你要的那一個：命令會成功，資料則寫到別的地方。
--- figures
B §4.2.3.1 F103 147-149 | Data Transfer Error、各種 SGL 的 Status、PRP Offset Invalid | 每一種 Status 指的是哪裡錯
B §4.3.2 F114 161 | 整張表 | SGL 哪些錯誤一定要回報、回報什麼
B §4.3.2 160 | If the requested data transfer length exceeds 開頭的那段 | SGL 太短時怎麼處理
B §4.3.1 F111 158 | Note | PRP 沒對齊時，controller 可以不回報
B §5.2.13.1.2 F212 219 | PEL 欄位 | 怎麼找到出錯的是哪一個欄位
--- explain
讀取命令成功了，應用程式卻拿到全部是 0 的資料，過一會兒另一個程式還當掉。資料其實讀出來了，只是放到了別人的記憶體。controller 拿到一個指標，會經過幾道關卡，錯誤停在哪一關，就得到哪一種結果：

```draw 760 380 | 指標依序經過三道關卡。第一關看格式，不合就是 PRP Offset Invalid 或 SGL 類 Status。第二關看長度夠不夠，SGL 太短是 Data SGL Length Invalid。第三關實際存取，失敗是 Data Transfer Error。全部通過就成功，但資料可能到了錯的地方。
box s 10 40 150 60 "PRP 或 SGL" soft
line 160 70 196 70 arrow
box a 200 40 160 60 "① 格式對嗎"
line 360 70 386 70 arrow
box b 390 40 160 60 "② 長度夠嗎"
line 550 70 576 70 arrow
box c 580 40 170 60 "③ 存取得到嗎"
line 280 100 280 156 arrow
box ea 190 160 180 90 "PRP Offset Invalid\nSGL 的幾種 Status" dash
line 470 100 470 156 arrow
box eb 380 160 180 90 "Data SGL Length\nInvalid" dash
line 640 100 640 156 arrow
box ec 570 160 180 60 "Data Transfer Error" dash
line 700 100 700 130
line 700 130 756 130
line 756 130 756 316
line 756 316 654 316 arrow accent
box ok 370 290 280 60 "④ 命令成功\n但位址可能不是你要的" accent
text 180 324 "controller 看不出來" middle accent
line 260 320 366 320 accent
caption 依 Base 2.4 §4.3 和 Figure 103 整理。檢查的先後由 controller 決定，圖上的順序只是方便說明。
```

① 格式錯誤是最容易查的。PRP 該對齊頁首卻沒有，或 SGL 的 Segment 放錯位置、類型不支援，都有自己的 Status。SGL 這幾種 controller 一旦檢查到就必須回報；PRP 的對齊則只是建議回報，有的 controller 會直接忽略最低的兩個位元。

② SGL 自己帶著長度，所以看得出夠不夠放。PRP 沒有長度，Host 少給了一頁，controller 會把清單裡接著讀到的內容當成位址，結果無法預料。

③ 格式都對，但那個位址不存在，或已經被 Host 收回，存取時才會失敗。這時得到的是 Data Transfer Error，要去查 Host 的記憶體管理，不是查儲存媒體（[[Q96]]）。

④ 位址 0、或某一塊屬於別人的記憶體，只要存取得到，controller 就沒有理由拒絕。**讀取成功不代表資料放對了地方。**遇到「命令都成功，但記憶體被改壞」，就要懷疑這一關。

要對回是哪一筆命令，先看 CQE 的 SQID 和 CID；如果 More 是 1，再讀 Error Information，裡面會指出錯在哪個欄位（[[Q100]]）。
--- confuse
位址填 0 會得到專屬的錯誤 | 規格沒有為 0 定義 Status，能存取就可能照做
Data Transfer Error 表示儲存媒體壞了 | 它指的是 Host 和 controller 之間的資料傳輸
命令失敗，資料就完全沒有傳 | SGL 的檢查可以邊做邊查，錯誤之前的資料可能已經傳了
PRP 太短會得到長度錯誤 | 只有 SGL 帶長度，PRP 沒有這種檢查
