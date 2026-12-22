slug: one-tree
number: 1
old: 0 1
title: PCIe 的全貌：一棵樹，三層分工
title-en: PCIe at a glance: one tree, three layers

--- before
這是第一章，不需要先懂 PCIe。只要知道電腦裡有處理器、記憶體和硬碟就好。

讀完之後，你可以指著一台電腦說出誰接著誰，也知道資料出問題時，該先懷疑哪一段、哪一層。後面每一章都會用到這兩張地圖。

--- story
一台電腦裡有一張網路卡和兩顆 SSD。它們來自三家公司，做的事完全不同，卻插在一樣的插槽上，作業系統也用同一種方法找到它們。

如果每種裝置都有自己的接法，主機板要準備好幾種插座，作業系統也要為每種接法各寫一套程式。PCIe 把這些事統一：怎麼接、怎麼傳、怎麼讓軟體認出裝置。至於 SSD 和網路卡各自要做什麼，PCIe 不管。

```draw 760 400 | 一棵樹：處理器和記憶體接在 Root Complex，往下經過連線和 Switch，末端是裝置
box c 150 10 200 44 "處理器"
box m 410 10 200 44 "記憶體"
line 250 54 250 90
line 510 54 510 90
box rc 90 92 580 86 ""
text 104 114 "1 Root Complex" strong
box p1 190 128 130 38 "Root Port" soft over
box p2 450 128 130 38 "Root Port" soft over
line 255 166 255 312 accent
text 268 246 "連線 A" muted
line 515 166 515 218 accent
text 528 200 "連線 B" muted
box s 390 220 250 44 "2 Switch" soft
line 445 264 445 312 accent
line 585 264 585 312 accent
text 432 294 "連線 C" end muted
text 598 294 "連線 D" muted
box a 180 314 150 52 "3 SSD 甲"
box b 370 314 150 52 "3 SSD 乙"
box n 550 314 150 52 "3 網路卡"
caption 圖 1：1 是樹根，2 把一條路分成好幾條，3 是樹的末端。每條藍線是一條 PCIe 連線，只接兩端。
```

=== 一棵樹，三種角色

| 角色 | 在哪裡 | 做什麼 |
|---|---|---|
| Root Complex | 樹根，靠近處理器 | 把處理器和記憶體接到 PCIe。它往下的每一個接口叫 Root Port |
| Switch | 中間，不一定有 | 把一條路分成好幾條，看封包要去哪裡，往那一邊送 |
| Endpoint | 末端 | 真正做事的功能，例如 SSD 或網路卡 |

規格說的 Endpoint 其實是一個「功能」（Function），不是一張卡。一張卡可以只有一個功能，也可以有好幾個（第 2 章）。

PCIe 的連線只接兩端，中間沒有別人。所以 SSD 甲再忙，也不會占用連線 C。SSD 乙和網路卡不一樣：它們各有自己的連線，但是要到記憶體，都得經過連線 B。兩個同時忙起來，就會搶這一段。

裝置之間也可以直接往來，不一定要經過處理器。SSD 乙要送資料給網路卡，Switch 可以直接轉過去；為了隔離虛擬機，也可以設定成一律往上繞（第 18 章）。SSD 甲要送給網路卡，就得穿過 Root Complex，而它有沒有這個能力，要看平台。

@ B §1.3.1 103 | Root Complex 是什麼
@ B §1.3.1 103 | 跨 Root Port 的往來是選用的
@ B §1.3.2 104 | Endpoint 是一種 Function
@ B §1.3.3 107 | Switch 怎麼轉送

=== 一條連線：兩個方向，幾條 Lane
連線由一條或多條 Lane 組成。每條 Lane 有兩對訊號線，一對送，一對收，所以兩個方向可以同時傳。

```draw 760 250 | x4 的連線有四條 Lane，每條 Lane 兩個方向各一對訊號線
box a 20 20 150 200 "Root Port" soft
box b 590 20 150 200 "SSD 甲" soft
line 172 44 588 44 arrow accent
line 588 58 172 58 arrow
line 172 94 588 94 arrow accent
line 588 108 172 108 arrow
line 172 144 588 144 arrow accent
line 588 158 172 158 arrow
line 172 194 588 194 arrow accent
line 588 208 172 208 arrow
text 380 36 "Lane 0" middle strong
text 380 86 "Lane 1" middle strong
text 380 136 "Lane 2" middle strong
text 380 186 "Lane 3" middle strong
caption 圖 2：一條 x4 的連線。藍色往下，黑色往上，兩個方向的 Lane 數一定一樣。
```

連線有多快，看兩件事：

- 寬度：有幾條 Lane。x4 就是四條。
- 速度：每條 Lane 每秒送幾個位元，單位是 GT/s。

通電之後，連線兩端的硬體會自己談好寬度和速度，不需要軟體。每一段各談各的，結果可以不同。所以 SSD 乙到記憶體能有多快，要看連線 C 和連線 B 裡比較慢的那一段，還要扣掉別人用掉的部分。怎麼談、為什麼會談出比較慢的結果，是第 8 章的主題。

「第三代」「第四代」這種說法容易出錯：它可能指規格的版本，也可能指速度。規格自己也建議不要用。要比較兩個裝置，直接說寬度和 GT/s。

@ B §1.2 100 | 兩個方向同時傳
@ B §1.2 102 | 寬度，以及兩端自己談好
@ B §1.2 T1-1 101 | 各種速度，以及為什麼不要說「第幾代」

=== 用封包說話：要求和回覆
連線上傳的是封包。軟體看得到的動作，都是用這種封包完成的，規格叫 TLP（Transaction Layer Packet）。它分成兩種：

- 要求（Request）：我要讀這裡，或是把這些資料寫到那裡。
- 回覆（Completion）：這是你要的資料，或是我做完了。

不是每個要求都有回覆。讀取一定有，因為要把資料帶回來。平常寫入記憶體沒有回覆，送出去就算完成，所以快，但是送的人不知道對方收到了沒有。第 4 章會從這裡講下去。

要求依照用途分成四類：

| 類別 | 用來做什麼 | 在哪一章 |
|---|---|---|
| Memory | 讀寫記憶體，或是裝置的暫存器。大部分的資料走這一類 | 第 4、5 章 |
| Configuration | 認識裝置、做設定 | 第 2、3 章 |
| Message | 通知事情，例如發生錯誤、準備關電源 | 第 12、16 章 |
| I/O | 給舊裝置用，新的裝置不應該依賴它 | 不另外介紹 |

@ B §2.2 119 | 什麼時候才有回覆
@ B §2.1.1 T2-1 116 | 四類要求
@ B §2.1.1.2 116 | I/O 是為了相容

=== 三層分工：每一層只管自己的事
封包從 SSD 送到記憶體，路上可能碰到雜訊，可能中間有 Switch，也可能對方暫時收不下。PCIe 把這些問題分給三層：

```draw 760 300 | 封包一層一層包起來：交易層寫內容，資料連結層加編號和檢查碼，實體層變成訊號
text 10 34 "交易層" strong
text 10 54 "要做什麼" muted
box h 250 16 130 50 "要求和位址" accent
box d 384 16 200 50 "資料" accent
text 10 124 "資料連結層" strong
text 10 144 "這一段有沒有送好" muted
box n 176 106 70 50 "編號" soft
box h2 250 106 130 50 "要求和位址"
box d2 384 106 200 50 "資料"
box k 588 106 80 50 "檢查碼" soft
text 10 214 "實體層" strong
text 10 234 "變成訊號" muted
box s 102 196 70 50 "開頭" soft
box n3 176 196 70 50 "編號"
box h3 250 196 130 50 "要求和位址"
box d3 384 196 200 50 "資料"
box k3 588 196 80 50 "檢查碼"
box e 672 196 70 50 "結尾" soft
line 417 68 417 104 arrow
line 417 158 417 194 arrow
text 250 280 "收到的一端，照相反的順序拆開"
caption 圖 3：藍框是要送的內容，淺藍色是各層加上去的。開頭和結尾讓對方知道封包從哪裡開始、到哪裡結束。用 Flit 傳輸時，下面兩層的包法不同（第 10 章）。
```

| 層 | 管什麼 | 管到哪裡 | 出問題時會看到什麼 |
|---|---|---|---|
| 交易層 | 讀寫哪裡、資料是什麼 | 從送的人到最後的目的地 | 讀不到、等不到回覆 |
| 資料連結層 | 有沒有送錯，送錯就重送 | 一段連線 | 資料沒有錯，但是偶爾變慢 |
| 實體層 | 訊號、寬度、速度 | 一段連線 | 連不上，或是降速 |

**資料連結層只保證這一段，不保證到達目的地。** SSD 乙的封包經過 Switch 時，Switch 先檢查收到的有沒有錯，再加上新的編號和檢查碼，送到下一段。所以連線 C 出錯，只有連線 C 重送，連線 B 不受影響。

交易層還有一件事是一段一段做的：先確定對方有空間收，才送出去（第 9 章）。

三層是規格用來說明的分法。晶片裡怎麼做，由廠商決定。

@ B §1.5 109 | 三層只是說明用的
@ B §1.5.1 110 | 交易層
@ B §1.5.2 110 | 資料連結層
@ B §1.5.3 111 | 實體層

=== 從現象找章節
有了兩張地圖，碰到問題就可以先問：是哪一段？哪一層？

| 你看到什麼 | 先懷疑什麼 | 看哪一章 |
|---|---|---|
| 完全找不到裝置 | 連線沒有建立，或是上面沒有打開往下的路 | 第 8、3 章 |
| 找得到，但是比預期慢 | 某一段的寬度或速度比較低 | 第 8 章 |
| 平常正常，偶爾變慢 | 某一段一直在重送 | 第 11 章 |
| 找得到，讀暫存器卻全部是 1 | 要求沒有得到正常的回答 | 第 3、12 章 |
| 命令送了，沒有反應 | 開關、通知，或是裝置自己停了 | 第 6、7 章 |
| 重設之後回不來 | 等得不夠久，或是設定沒有還原 | 第 13 章 |
| 閒置之後第一下特別慢 | 連線或裝置睡著了 | 第 16 章 |

這張表是整理出來的起點，不是規格的內容。同一個現象可能有別的原因。

@ B §2.3.2 220-221 | 為什麼會讀到全部是 1

--- confuse
PCIe 是大家共用的一條線 | 每條連線只接兩端。會搶的是 Switch 往上的那一段
x4 是第四代的意思 | x4 是四條 Lane，和速度無關
一張卡就是一個 Endpoint | Endpoint 是一個功能，一張卡可以有好幾個
裝置要互相傳資料，一定要經過處理器 | 同一個 Switch 下面可以直接轉送
資料連結層沒有錯誤，資料就一定到了 | 它只管一段連線。後面還有別的連線，也還有交易層的問題

--- check
SSD 乙和網路卡各自的連線都很快，單獨用也都正常，一起用就變慢。先看哪一段？ | 連線 B。兩個裝置到記憶體都要經過它。
連線 C 有雜訊，連線 B 很乾淨。重送會發生在哪裡？ | 只在連線 C。每段連線各自檢查、各自重送。
SSD 乙往記憶體寫了一筆資料。它會收到「寫好了」的回覆嗎？ | 不會。平常的記憶體寫入沒有回覆。第 5 章會說明怎麼確定資料到了。

--- next
作業系統沒見過這顆 SSD，怎麼知道它是 SSD，該用哪個驅動程式？第 2 章看每個裝置都有的自我介紹：設定空間。

--- zh
PCIe 是一棵樹：Root Complex 在樹根，接著處理器和記憶體；Switch 把一條路分成好幾條；Endpoint 在末端，是真正做事的功能。

- 每條連線只接兩端，由一條或多條 Lane 組成，兩個方向同時傳。寬度和速度由兩端的硬體自己談好，每一段可以不同，整條路受最慢的一段限制。
- 傳的是封包：要求和回覆。讀取有回覆，平常的記憶體寫入沒有。
- 交易層管要做什麼，從送的人到目的地；資料連結層管這一段有沒有送錯，錯了就重送；實體層管訊號、寬度和速度。

碰到問題，先問是哪一段，再問是哪一層。

--- en
PCIe is a tree. The Root Complex is at the top, next to the processor and the memory. Switches split one path into several. Endpoints are at the ends; each is a function that does the real work.

- Each link joins exactly two ends. It has one or more lanes, and both directions work at the same time. The hardware at the two ends agrees on width and speed; links can differ, and the slowest one limits the whole path.
- Everything travels in packets: requests and completions. Reads get a completion; ordinary memory writes do not.
- The transaction layer says what to do, from sender to destination. The data link layer checks one link and resends after an error. The physical layer handles signals, width and speed.

When something goes wrong, ask which link first, then which layer.
