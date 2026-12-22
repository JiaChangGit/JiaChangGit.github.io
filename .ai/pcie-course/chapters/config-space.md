slug: config-space
number: 2
old: 2 30
title: 設定空間：軟體怎麼認識一個裝置
title-en: Configuration space: how software gets to know a device

--- before
第 1 章看了整棵樹。這一章把其中一個裝置拿近，看它怎麼介紹自己。

軟體怎麼走到這個裝置面前，留到第 3 章。這裡先假設已經找到它，可以讀它的設定空間。

--- story
你換上一顆剛買的 SSD，開機，作業系統馬上就認得，也載入了正確的驅動程式。這個型號上市時，你的作業系統早就裝好了，不可能事先知道它。

過了幾個月，機器裡有兩顆同型號的 SSD，其中一顆壞了。它們的型號完全相同，換錯就麻煩了。

這兩件事都靠裝置自己帶著的資料。每個裝置都有一塊格式固定的空間，寫著它是誰、有哪些功能，這塊就叫設定空間。

```draw 760 372 | 設定空間分三個部分：固定的表頭、一般功能清單、延伸功能清單
box all 180 10 250 350 ""
box h 194 24 222 74 "1 表頭\n我是誰、要用哪個驅動程式" accent over
box c 194 114 222 84 "2 功能清單\n連線、中斷、省電……" soft over
box e 194 242 222 104 "3 延伸功能清單\n錯誤記錄、虛擬化、序號……" soft over
line 180 220 430 220 muted dash
text 168 60 "格式固定" end muted
text 168 152 "位置不固定\n要順著清單找" end muted
text 168 290 "位置不固定\n起點固定" end muted
line 446 24 446 212 muted
line 438 24 446 24 muted
line 438 212 446 212 muted
text 460 104 "前面 256 bytes"
text 460 126 "舊的方法也讀得到" muted
line 446 228 446 346 muted
line 438 228 446 228 muted
line 438 346 446 346 muted
text 460 276 "後面，直到 4 KiB"
text 460 298 "PCIe 才有的部分" muted
caption 圖 1：一個功能的設定空間。1 每個裝置都一樣排，2 和 3 裡有什麼，每個裝置不同。高度不照實際大小。
```

=== 每個功能各有一塊
裝置裡可以單獨設定的功能，叫 Function。最普通的 SSD 只有一個。有些卡一張有好幾個，例如兩個網路埠各是一個 Function。每個 Function 有自己的設定空間，所以要說「這個 Function 的設定」，不是「這張卡的設定」。

設定空間有 4 KiB。前面 256 bytes 沿用以前的 PCI，舊的軟體不用改就能認識 PCIe 裝置；後面是 PCIe 加上去的，要用 PCIe 的新方法（第 3 章的 ECAM）才讀得到。

它和裝置的暫存器是兩回事：

| | 設定空間 | 裝置的暫存器 |
|---|---|---|
| 用來做什麼 | 認識裝置、做設定 | 平常工作，例如通知 SSD 有新命令 |
| 格式 | PCIe 規定 | 裝置自己的規格規定，例如 NVMe |
| 什麼時候能用 | 找到裝置就能讀 | 要先給它位址（第 3 章） |
| 快慢 | 通常比較慢 | 通常比較快 |

所以規格建議：平常工作要用的東西，不要放在設定空間裡。

@ B §7.2 905 | 大小和兩個部分
@ B §7.1 903 | 每個 Function 各自一份
@ B §7.2.2.2 910 | 為什麼平常的暫存器不放這裡

=== 表頭：你是誰，該用哪個驅動程式
表頭裡有兩組身分，回答不同的問題：

| 欄位 | 回答什麼 | 誰決定 |
|---|---|---|
| Vendor ID、Device ID、Revision ID | 哪一家的晶片、哪一款、第幾版 | 晶片的廠商。Vendor ID 由 PCI-SIG 發放 |
| Subsystem Vendor ID、Subsystem ID | 哪一家做的卡、哪一個產品 | 做成整張卡的廠商 |
| Class Code | 哪一類東西、用哪一種標準的操作方式 | PCI-SIG 定義的代碼 |
| Header Type | 是一般裝置還是橋，會不會有好幾個 Function | 由這個 Function 的種類決定 |

情境的第一個問題，答案在 Class Code。它會說「我是儲存裝置，照 NVMe 的方式操作」。作業系統不需要認識這個型號，只要有一個 NVMe 驅動程式，就能操作所有照 NVMe 做的 SSD。

```draw 760 236 | 作業系統可以用型號找專用的驅動程式，也可以用類別找通用的
box s 10 84 170 66 "表頭" soft
box a 260 20 230 66 "1 型號\nVendor ID 加 Device ID" 
box b 260 146 230 66 "2 類別\nClass Code" accent
box x 580 20 170 66 "這一款專用的\n驅動程式"
box y 580 146 170 66 "通用的驅動程式\n例如 NVMe" accent
line 182 104 258 60 arrow
line 182 130 258 172 arrow accent
line 492 53 578 53 arrow
line 492 179 578 179 arrow accent
text 535 44 "對得上" middle muted
text 535 170 "對得上" middle muted
caption 圖 2：兩種找法都看表頭。先用哪一種，由作業系統決定，不是 PCIe 規定的。
```

身分還有一個常見的疑問：兩個牌子的卡，Vendor ID 和 Device ID 卻一樣。這不奇怪，它們用了同一款晶片。要分出是誰做的卡，看 Subsystem 那一組。

@ B §7.5.1.1.2 917 | 用身分選驅動程式
@ B §7.5.1.1.6 T7-6 924 | Class Code 說明操作的方式
@ B §7.5.1.2.3 932 | Subsystem 分的是產品
@ P §3.8.1.5 F15 18 | NVMe 的 Class Code

=== 功能清單：一個接一個找
表頭的格式固定，放不下所有功能。其他功能各自放成一小塊，叫 Capability。每一塊的開頭都寫著兩件事：我是哪一種功能、下一塊在哪裡。

```draw 760 232 | 從表頭的指標出發，一塊接一塊，直到「沒有下一塊」
box p 10 40 130 64 "表頭\n第一塊在哪裡" soft
box a 196 40 150 64 "我是：省電\n下一塊在……"
box b 402 40 150 64 "我是：MSI-X\n下一塊在……"
box c 608 40 142 64 "我是：PCIe\n沒有下一塊" accent
line 142 72 194 72 arrow
line 348 72 400 72 arrow
line 554 72 606 72 arrow
text 10 26 "一般清單" strong
box s 10 156 130 64 "固定的起點" soft
box d 196 156 150 64 "我是：錯誤記錄\n下一塊在……"
box e 402 156 150 64 "我是：序號\n沒有下一塊"
line 142 188 194 188 arrow
line 348 188 400 188 arrow
text 10 142 "延伸清單" strong
caption 圖 3：兩條清單各走各的。順序和內容是舉例，每個裝置都不一樣。
```

兩條清單的起點不同。一般清單的第一塊在哪裡，寫在表頭；延伸清單一定從後半段的開頭開始。

**不要記住某個功能在哪個位置，每次都要從頭找。** 換一款裝置，位置就可能不同。位置算錯也不容易發現：讀到沒有實作的地方，裝置會正常回答 0，不會報錯。所以讀到 0，要先確定是真的在讀那個功能。

要說「這個 Function 沒有某個功能」，得先查對清單，而且走到底。例如序號在延伸清單，在一般清單裡找不到是當然的。

有一塊每個 PCIe 裝置都有，叫 PCI Express Capability。裝置的種類、支援的速度、現在的速度都在裡面。

@ B §7.5.1.1.11 926 | 一般清單的起點，以及一定有的那一塊
@ B §7.6.1 1009 | 延伸清單的起點
@ B §7.6.3 T7-39 1010 | 每一塊的開頭寫什麼
@ B §7.3.3 913 | 沒有實作的地方讀到 0

=== 讀得到，不代表可以原樣寫回去
要打開一個開關，常見的做法是：讀出來，改一個位元，再寫回去。在設定空間裡這樣做，可能會弄丟資料。一次寫入常常涵蓋好幾個欄位，裡面的位元有好幾種：

| 種類 | 規格的寫法 | 寫的時候要注意 |
|---|---|---|
| 只能讀 | RO、HwInit | 寫了沒有作用 |
| 可讀可寫 | RW | 照要的值寫 |
| 寫 1 清除 | RW1C | 讀到 1 表示發生過某件事。寫 1 就清掉，寫 0 沒有影響 |
| 保留，要維持原樣 | RsvdP | 把讀到的值寫回去 |
| 保留，要寫 0 | RsvdZ | 不管讀到什麼，都寫 0 |

```draw 760 206 | 讀出來原樣寫回去，會把記錄清掉
text 10 24 "想做的事：只打開左邊的開關" strong
box a1 10 44 110 50 "開關\n0" 
box a2 124 44 110 50 "記錄\n1" soft
text 122 116 "1 讀出來" middle
line 242 69 316 69 arrow
box b1 322 44 110 50 "開關\n1" accent
box b2 436 44 110 50 "記錄\n1" soft
text 434 116 "2 改了開關，整個寫回去" middle
line 554 69 628 69 arrow
box c1 632 44 58 50 "1" accent
box c2 694 44 58 50 "0" soft
text 692 116 "3 記錄不見了" middle
text 10 158 "正確的做法：第 2 步把「記錄」改成 0 再寫。0 對它沒有影響，記錄會留著。"
caption 圖 4：「記錄」是寫 1 清除的位元。把讀到的 1 寫回去，就等於說「我看過了，清掉吧」。
```

這種錯誤很難查，因為開關有打開，看起來一切正常，只是第 12 章要用的錯誤記錄少了一筆。

@ B §7.4 T7-2 914 | 各種位元的規則
@ B §7.4 T7-2 914-915 | 兩種保留位元

=== 兩顆同型號的 SSD，怎麼分
情境的第二個問題，前面那些身分都幫不上忙，因為它們說的是型號。要認出「這一顆」，有幾個地方可以查：

| 資料 | 在哪裡 | 裡面有什麼 | 一定有嗎 |
|---|---|---|---|
| Device Serial Number | 延伸清單 | 每個裝置不同的序號 | 不一定 |
| Vital Product Data（VPD） | 一般清單 | 產品名稱、料號、序號等文字 | 不一定 |
| NVMe 的序號 | 不在設定空間，要送命令問 SSD | 廠商給的序號和型號 | NVMe SSD 都有這兩個欄位 |

NVMe 的序號最好用，但是要 SSD 能回答命令。壞掉的那一顆如果已經不回答，就要靠設定空間裡的序號，或是查它接在樹上的哪個位置。所以最好趁正常的時候，先把序號和位置記下來。

清單裡也可能有廠商自己定義的資料。每一塊都要先確認是哪一家定義的，再去解讀。同樣的編號，不同廠商的意思不一樣。

規格裡還有兩個和身分有關的名字，看到時知道用途就好：Hierarchy ID 讓很多棵樹放在一起時，還能分出是哪一棵；FPB 讓大型的樹把編號用得更省。

@ B §7.9.3 1205 | 序號是選用的
@ B §6.27 830-831 | VPD 有什麼，也是選用的
@ V §4.5.2 170 | NVMe 的序號和型號
@ B §7.9.5 1208 | 廠商自己定義的資料
@ B §6.25 815 | Hierarchy ID 的用途

--- confuse
一張卡有一塊設定空間 | 每個 Function 各有一塊
Vendor ID 就是這張卡的牌子 | 它說的是晶片。卡是誰做的，看 Subsystem Vendor ID
某個功能永遠在同一個位置 | 每種裝置都可能不同，要順著清單找
讀到 0，表示功能關著 | 沒有實作的地方也讀到 0。先確定真的找到了那個功能
讀出來再原樣寫回去，什麼都不會變 | 寫 1 清除的記錄會不見

--- check
作業系統沒聽過這個型號，為什麼還是能用？ | Class Code 說它照 NVMe 的方式操作，通用的 NVMe 驅動程式就能用。
你在一般清單裡找不到序號，可以說這個裝置沒有序號嗎？ | 不行。Device Serial Number 在延伸清單，要從那一條清單的起點走到底。
軟體打開一個開關之後，旁邊的錯誤記錄不見了。發生了什麼事？ | 軟體把讀到的 1 原樣寫回去，寫 1 清除的記錄就被清掉了。那幾個位元應該寫 0。

--- next
這一章假設軟體已經站在裝置面前。可是剛開機時，軟體連有幾個裝置都不知道。第 3 章從零開始：怎麼找到裝置，再給它位址。

--- zh
每個 Function 都有自己的設定空間，寫著它是誰、有哪些功能。前面 256 bytes 沿用以前的 PCI，後面是 PCIe 加上去的。

- 表頭的 Vendor ID 和 Device ID 說是哪一款晶片，Subsystem 那一組說是哪一張卡，Class Code 說用哪一種標準方式操作。通用的 NVMe 驅動程式就是靠 Class Code 找到 SSD。
- 其他功能放在兩條清單裡，每一塊寫著自己是什麼、下一塊在哪裡。位置不固定，每次都要從頭找。沒有實作的地方讀到 0，不會報錯。
- 有些記錄是寫 1 清除。讀出來原樣寫回去，記錄就不見了。
- 同型號的兩顆，要靠序號分。序號不一定在設定空間裡，最好平常就先記下來。

--- en
Every function has its own configuration space. It says who the function is and what it can do. The first 256 bytes keep the layout of the older PCI; the rest was added by PCIe.

- In the header, Vendor ID and Device ID name the chip, the Subsystem pair names the card, and Class Code names the standard way to operate it. A general NVMe driver finds an SSD through the Class Code.
- Other features sit in two linked lists. Each entry says what it is and where the next one starts. Positions differ between devices, so always walk the list from its start. Places that are not implemented read as 0, without an error.
- Some records are cleared by writing 1. Writing back exactly what was read erases them.
- To tell two devices of the same model apart, use the serial number. It is optional in configuration space, so note it down while everything still works.
