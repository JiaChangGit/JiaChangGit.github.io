slug: find-and-map
number: 3
old: 3 4 29
title: 開機後，電腦怎麼找到 SSD、給它位址
title-en: How a computer finds an SSD and gives it an address

--- before
第 1 章說過，PCIe 是一棵樹：Root Complex 在最上面，Switch 分出幾條連線，裝置接在末端。第 2 章說過，每個裝置都有一塊設定空間，軟體靠它認識裝置。這一章把兩件事接起來。

讀完之後，你可以說出軟體從什麼都不知道，到能讀寫 NVMe 暫存器的六個步驟，也知道少做一步會看到什麼。

--- story
一台電腦剛通電。主機板上有一顆 Switch，下面接著一顆 NVMe SSD 和一張網卡。處理器上的軟體（先是韌體，之後是作業系統）還不知道有幾個裝置，也不知道它們接在哪裡。

這裡有個先後的問題。處理器平常用位址讀寫東西，可是 SSD 的暫存器還沒有位址。位址要由軟體寫進 SSD，但沒有位址，軟體要怎麼寫給它？

PCIe 的答案是準備兩種找裝置的方式。先用編號找到裝置，再用這條路把位址發給它，之後才用位址讀寫。下面的六個步驟就是照這個順序走。

```draw 760 350 | 六個步驟分三段：用編號找到裝置、把位址發下去、用位址讀寫
box b1 8 10 744 94 "" soft
box b2 8 128 744 94 "" soft
box b3 8 246 744 94 "" soft
text 22 52 "還沒有位址\n先用編號找" strong
text 22 170 "把位址\n發給裝置" strong
text 22 288 "有位址了\n直接讀寫" strong
box s1 160 26 180 62 "1 讀 Vendor ID\n這個編號有沒有裝置"
box s2 366 26 180 62 "2 給橋 Bus 編號\n打開往下一層的路"
text 562 52 "每往下一層，\n就從 1 再做一次" muted
box s3 160 144 180 62 "3 問 BAR\n需要多大的空間"
box s4 366 144 180 62 "4 寫入位址\n橋的視窗要包住它"
box s5 564 144 176 62 "5 打開開關\n裝置開始認位址"
box s6 160 262 180 62 "6 讀寫 NVMe 暫存器\n驅動程式接手" accent
line 340 57 364 57 arrow
line 456 88 456 116
line 456 116 250 116
line 250 116 250 142 arrow
line 340 175 364 175 arrow
line 546 175 562 175 arrow
line 652 206 652 234
line 652 234 250 234
line 250 234 250 260 arrow
caption 圖 1：從找到裝置到能讀寫它的六個步驟。第 1、2 步用編號，第 6 步用位址，中間三步把兩種方式接起來。
```

=== 先認識兩種找法：用編號，或用位址
PCIe 替樹上的每個位置編了號，由三個數字組成：Bus 是第幾段匯流排，Device 是那一段上的第幾個裝置，Function 是裝置裡的第幾個功能。這一章寫成 3:0.0，意思是 Bus 3、Device 0、Function 0。其中 Bus 編號由軟體分配，第 2 步會談到。文件裡常把這組編號叫做 BDF。

軟體用編號去讀寫設定空間，送出的要求叫 Configuration Request。裝置不用先有位址就收得到，所以它能當第一步。

| | 用編號找 | 用位址找 |
|---|---|---|
| 要求的種類 | Configuration Request | Memory Request |
| 送給誰 | 指定的 Bus、Device、Function | 位址落在誰的範圍，就送給誰 |
| 什麼時候能用 | 連線建立、裝置準備好之後 | 位址發完、開關打開之後 |
| 用來做什麼 | 認識裝置、做設定 | 讀寫裝置的暫存器 |

還有一個小問題：處理器的指令只會讀寫位址，不會讀寫編號。所以主機會保留一大段位址，專門對應設定空間。軟體讀其中一格，主機端的電路就把它換成給某個編號的 Configuration Request。這個做法叫 ECAM，那一段位址在哪裡，由韌體告訴作業系統。

@ B §7.3.2 912 | 編號由哪幾個欄位組成
@ B §7.2.2 906-907 | ECAM 怎麼把位址對應到設定空間

=== 第 1 步：讀 Vendor ID，看這個編號有沒有裝置
軟體挑一個編號，讀它的 Vendor ID（廠商編號）。結果有三種：

| 讀到什麼 | 意思 | 接下來 |
|---|---|---|
| 正常的廠商編號 | 這裡有裝置 | 再讀 Header Type 和 Class Code，看它是哪一種 |
| 每個位元都是 1 | 這個編號沒有裝置 | 換下一個編號 |
| 專門保留的「稍後再試」值 | 裝置在，但還沒準備好 | 等一下再讀同一個編號 |

全 1 不是裝置回的。那個編號沒有裝置時，這個要求會以「不支援」（Unsupported Request）結束，Root Complex 再替軟體把資料補成全 1。很多軟體靠全 1 判斷有沒有裝置，所以規格要求給這類軟體使用的主機都要這樣做。**往後只要讀到全 1，先想這個要求有沒有得到正常的回答，再想資料對不對。**

剛通電或剛重設時，不能馬上就問，裝置需要時間初始化。除非裝置有辦法通知自己已經就緒，軟體至少要等 100 毫秒；如果上面的埠支援超過 5 GT/s 的速度，這 100 毫秒要從連線建立之後才開始算。裝置則要在重設結束後 1 秒內，能夠正常回答。

這段期間裝置可以回答「還沒好，稍後再試」（Request Retry Status）。主機有支援，軟體也打開了對應的功能，才會讀到表中那個保留值，可以先去找別的裝置；沒打開的話，主機的硬體會自己重送，軟體只覺得這次讀取特別久。

不需要把每個編號都試過。一條連線的末端通常只有 Device 0。Header Type 裡的 Multi-Function 位元是 0 的話，也只需要看 Function 0。

@ B §7.5.1.1.1 917 | 沒有裝置時 Vendor ID 讀到什麼
@ B §2.3.2 220-221 | 全 1 和「稍後再試」值是誰產生的
@ B §6.6.1 722 | 重設之後要等多久
@ B §7.5.1.1.9 T7-7 925 | Multi-Function 位元

=== 第 2 步：遇到橋，就給它一段 Bus 編號，再往下找
Header Type 會說這是一般裝置還是橋。對軟體來說，Root Port 和 Switch 的每一個埠都是一座橋：上面接一段 Bus，下面接另一段 Bus。

軟體要替橋填兩個欄位。Secondary Bus Number 是橋正下方那一段的編號，Subordinate Bus Number 是橋底下最大的編號。要求來到橋的時候，橋看目標的 Bus 編號決定怎麼做：

- 等於 Secondary：目標就在正下方，把要求轉成給裝置的形式，送下去。
- 比 Secondary 大，但不超過 Subordinate：目標還在更下面，原樣往下送。
- 兩者都不是：不歸這座橋管，不往下送。

```draw 760 452 | 找完以後的 Bus 編號：Root Port 管 1 到 4，Switch 上行埠管 2 到 4，兩個下行埠各管 3 和 4
box rp 260 12 240 58 "Root Port　0:1.0\n管 Bus 1 到 4" soft
line 380 70 380 112 accent
text 394 96 "Bus 1" muted
box up 260 114 240 58 "Switch 上行埠　1:0.0\n管 Bus 2 到 4" soft
line 380 172 380 200 accent
line 200 200 560 200
line 200 200 200 232 accent
line 560 200 560 232
text 394 190 "Bus 2（Switch 內部）" muted
box d1 80 234 240 58 "Switch 下行埠　2:0.0\n管 Bus 3" soft
box d2 440 234 240 58 "Switch 下行埠　2:1.0\n管 Bus 4" soft
line 200 292 200 342 accent arrow
line 560 292 560 342 arrow
text 214 322 "Bus 3" muted
text 574 322 "Bus 4" muted
box ssd 80 344 240 58 "NVMe SSD\n3:0.0" accent
box nic 440 344 240 58 "網卡\n4:0.0"
text 80 434 "「管 Bus a 到 b」：Secondary 是 a，Subordinate 是 b。只有一個數字時，兩者相同。" muted
caption 圖 2：找完之後的編號。讀 SSD 的要求要去 Bus 3，Root Port 和 Switch 上行埠都看到 3 在自己的範圍裡，就往下送；到了左邊的下行埠，Bus 3 就在正下方。編號是為了說明而設的例子。
```

往下找的時候，軟體還不知道底下有幾段 Bus，Subordinate 該填多少？常見的做法是先填最大值，讓要求可以一路走到底；底下都找完了，再改成實際的最大編號。橋怎麼轉送是規格定的，先填最大值是軟體的習慣。

裝置的編號也不是自己決定的。它每完成一次寫入設定空間的要求，就把要求上的 Bus 和 Device 編號記下來，以後自己發出要求，就用這組編號表明身分。

@ B §7.5.1.3 F7-14 936 | 橋的設定空間有哪些欄位
@ B §7.5.1.3.4 937 | Secondary 和 Subordinate 的意思
@ B §7.3.3 912-913 | 橋怎麼決定往不往下送
@ B §2.2.6.2 156 | 裝置怎麼記下自己的編號

=== 第 3 步：問 BAR，裝置需要多大的空間
SSD 找到了，它的暫存器還是沒有位址。設定空間裡有幾個 BAR（Base Address Register），軟體先從這裡問出裝置要多大的空間，之後再把位址的起點寫進同一個 BAR。

```draw 760 196 | BAR 由三段組成：可以寫的高位、固定為 0 的低位、說明類型的最低幾位
box hi 10 40 330 60 "高位：軟體可以寫\n之後放位址的起點" accent
box lo 340 40 250 60 "低位：固定為 0\n寫 1 進去也不會變"
box ty 590 40 160 60 "最低幾位：類型\n只能讀" soft
text 10 26 "位址的高位" muted
text 750 26 "位址的低位" end muted
line 340 116 590 116
line 340 110 340 122
line 590 110 590 122
text 465 142 "固定為 0 的位元越多，要的空間越大" middle
text 10 180 "問大小：全部寫 1 → 讀回來 → 看哪些位元還是 0" strong
caption 圖 3：BAR 沒有專門寫大小的欄位，大小藏在「哪些位元寫不進去」裡。
```

問法是把每個位元都寫成 1，再讀回來。寫得進去的高位變成 1，固定的低位還是 0，軟體從 0 的多寡算出大小。這種設計有兩個結果：空間大小一定是 2 的次方，起點也一定要對齊自己的大小。

問之前，軟體要先關掉裝置對記憶體位址的回應，問完再把原來的值放回去。不然寫入全 1 的那段時間，裝置會把一段不屬於它的位址當成自己的。

最低幾位說明這塊空間的類型。對照 NVMe 控制器的 BAR0：

| 類型 | 說明什麼 | NVMe 的 BAR0 |
|---|---|---|
| Memory 或 I/O | 要的是記憶體位址，還是舊式的 I/O 位址 | 記憶體位址 |
| 32 或 64 位元 | 位址可以放多高；64 位元的會用掉相鄰兩個 BAR | 建議用 64 位元，所以和 BAR1 合成一個 |
| Prefetchable | 重複讀沒有副作用，寫入也可以合併 | 否 |

@ B §7.5.1.2.1 930 | 寫全 1 再讀回來的步驟
@ B §7.5.1.2.1 F7-11 929 | BAR 的類型位元
@ P §3.8.1.10 F20 19 | NVMe 的 BAR0 要填什麼類型

=== 第 4 步：寫入位址，再讓每座橋的視窗包住它
軟體收齊所有 BAR 的大小之後，排一張互不重疊的位址表，把起點寫進各個 BAR。

只寫 BAR 還不夠。處理器的讀寫從上往下走，路上的每座橋都要決定要不要往下送。橋不知道下面裝置的 BAR 寫了什麼，只看自己的視窗，也就是 Memory Base 和 Memory Limit 這兩個欄位圍出的範圍。位址落在視窗裡，才會往下送。

```draw 760 330 | 上層橋的視窗要包住下層的視窗和 BAR
text 10 44 "Root Port 的視窗"
text 10 104 "上行埠的視窗"
text 10 164 "下行埠的視窗"
text 10 224 "裝置的 BAR"
box w1 190 20 540 40 "" soft
box w2 190 80 540 40 "" soft
box w3 190 140 240 40 "SSD 那一邊" soft
box w4 490 140 240 40 "網卡那一邊" soft
box b1 190 200 100 40 "SSD BAR0" accent
box b2 490 200 170 40 "網卡的 BAR"
line 240 60 240 78 accent arrow
line 240 120 240 138 accent arrow
line 240 180 240 198 accent arrow
line 190 272 730 272 arrow
text 190 296 "位址低" muted
text 730 296 "位址高" end muted
text 300 225 "視窗裡沒用到的部分" muted
caption 圖 4：一次讀取 SSD 的要求，要依序落在三座橋的視窗裡，最後才會落在 SSD 的 BAR 裡。任何一層沒包住，要求就到不了。
```

視窗以 1 MiB 為單位，所以 SSD 只要一小塊空間，它上面的視窗也至少占 1 MiB。圖 4 左邊多出來的部分就是這樣來的。

橋還有第二個視窗，專門放 Prefetchable 的空間。兩個視窗差在位址能放多高：一般視窗的位址只有 32 位元，也就是 4 GiB 以下；Prefetchable 視窗可以放到 64 位元。NVMe 的 BAR0 不是 Prefetchable，只能放在一般視窗。因此 BAR0 雖然寬 64 位元，SSD 接在橋下面時，位址還是要在 4 GiB 以下。

@ B §7.5.1.3.8 940 | 一般視窗的範圍和單位
@ B §7.5.1.3.9 940-941 | Prefetchable 視窗支援 64 位元
@ P §3.8.1.11 F21 19 | NVMe 接在橋下面時的位址限制

=== 第 5 步：打開兩個開關
位址都寫好了，裝置還不會回應。設定空間的 Command 暫存器裡有兩個開關，預設都是關的，方向相反：

- Memory Space Enable 管別人讀寫裝置。關著的時候，收到的記憶體要求一律當作不支援。
- Bus Master Enable 管裝置自己發出要求。關著的時候，SSD 不能去主記憶體拿命令，也不能搬資料。MSI 和 MSI-X 中斷同樣送不出去，因為它們其實是一次記憶體寫入。

橋也有這兩個開關。橋的 Memory Space Enable 管它處不處理從上面來的記憶體讀寫，沒打開就不會往下送；橋的 Bus Master Enable 管它能不能把下面裝置的要求往上送。所以整條路上的每座橋都要打開。

前面任何一步沒做好，看到的現象會不一樣：

| 少了哪一步 | 會看到什麼 |
|---|---|
| 橋的 Bus 範圍沒有包住 SSD | 讀 SSD 的設定空間，結果和沒有裝置一樣 |
| 橋的視窗沒有包住 BAR0 | 設定空間讀得到，暫存器讀不到 |
| Memory Space Enable 沒打開 | 同樣是設定空間讀得到，暫存器讀不到 |
| Bus Master Enable 沒打開 | 暫存器讀寫都正常，送出命令卻沒有下文，也沒有中斷 |

@ B §7.5.1.1.3 T7-4 918-919 | 兩個開關各管什麼
@ B §7.5.1.1.3 T7-4 918-919 | 沒打開時，中斷和橋會怎樣

=== 第 6 步：NVMe 驅動程式接手
作業系統看設定空間裡的 Class Code，知道這是 NVMe 控制器，就交給 NVMe 驅動程式。驅動程式從 BAR0 拿到起點，從這裡開始都用位址讀寫。

```draw 760 210 | BAR0 的前段是控制器暫存器，後段是 Doorbell
box a 10 44 360 64 "控制器暫存器\nCAP、CC、CSTS、Admin Queue 的位址" soft
box b 370 44 380 64 "Doorbell\n每個 Queue 各有自己的一格" accent
line 10 34 10 12
text 22 24 "BAR0 指向這裡" strong
text 10 138 "啟用和停用控制器時使用\n由 NVMe Base 規格定義" muted
text 370 138 "每次送命令、收結果時使用\n由 NVMe over PCIe Transport 規格定義" muted
text 10 192 "往右位址越來越高" muted
caption 圖 5：從 BAR0 的起點往後，依序是控制器暫存器和 Doorbell。
```

接下來的事屬於 NVMe：驅動程式讀 CAP 了解控制器的能力，設定 Admin Queue，再啟用控制器。這些步驟在題庫的 [[Q1]] 到 [[Q3]] 有完整說明。

到這裡，處理器已經能讀寫 SSD。反過來，SSD 去主記憶體拿命令、搬資料，用的是第 5 步打開的 Bus Master Enable，第 5 章再談。

@ P §3.1.2 F4 9 | BAR0 裡 Doorbell 的位置
@ V §3.1.4 F33 52 | BAR0 前段有哪些控制器暫存器
@ P §3.8.1.5 F15 18 | Class Code 的三個欄位

=== 兩個例外：可以改大小，或不能改位址
Resizable BAR 讓裝置列出幾種可以接受的大小，由軟體挑一種。大的 BAR 可以一次看到裝置裡更多的記憶體，顯示卡常用這個功能。要在寫位址之前先挑好大小；如果位址已經寫了才改，原來的內容就不算數，得重寫一次。改的時候也要先關掉 Memory Space Enable。

Enhanced Allocation 剛好相反。裝置在另一組欄位裡直接列出自己用哪一段位址，用它取代 BAR，軟體要照著安排其他裝置。只有永久連在主機上的裝置可以這樣做，插在插槽上的 SSD 不行。

@ B §7.8.6 1135-1136 | 改大小的順序
@ B §6.23 810-811 | 哪些裝置可以用固定的位址

--- confuse
BAR 裡寫著裝置要多大的空間 | 沒有這個欄位。大小是寫全 1、再讀回來推算的
讀到全 1，表示裝置壞了 | 通常是要求沒有得到正常的回答。沒有裝置、Bus 範圍不對，都可能讀到全 1
Subordinate 是底下有幾段 Bus | 它是底下最大的 Bus 編號
寫好 BAR 就能讀寫裝置 | 還要每座橋的視窗都包住它，並打開 Memory Space Enable
Bus Master Enable 讓處理器可以讀寫裝置 | 它管的是另一個方向：裝置能不能自己發出要求

--- check
為什麼第一步不能直接用位址找 SSD？ | 這時 SSD 還沒有位址，軟體也不知道有沒有這顆 SSD。編號看的是它接在哪一段 Bus 上，Bus 編號寫在上面的橋裡，所以不用先設定 SSD 就能使用。
SSD 的暫存器都讀得到，送了命令卻沒有完成，也沒有中斷。先查什麼？ | 查 SSD 和路上每座橋的 Bus Master Enable。讀得到暫存器，表示往下的路是通的；命令沒有完成，問題多半在往上的路。
網卡換成需要更大空間的型號，哪些地方要跟著改？ | 網卡自己的 BAR，以及從它往上每一座橋的視窗。左邊 SSD 的下行埠不在這條路上；如果位址要重排，SSD 的 BAR 和視窗才會一起改。

--- next
第 4 章看一次讀取的完整路程：處理器讀一個暫存器，要求怎麼變成封包送到 SSD，資料又怎麼帶回來。

--- zh
電腦剛通電時，軟體不知道有沒有 SSD，SSD 的暫存器也還沒有位址。PCIe 的做法是先用編號找到裝置，再把位址發給它，之後才用位址讀寫。

1. 讀 Vendor ID，看這個編號有沒有裝置。讀到全 1 表示沒有；裝置還沒準備好時，可以晚一點再問。
2. 遇到橋，就給它一段 Bus 編號，打開往下一層的路，再從第 1 步做起。
3. 把 BAR 全部寫 1 再讀回來，從寫不進去的位元算出裝置需要多大的空間。
4. 把位址寫進 BAR，路上每座橋的視窗也要包住這段位址。
5. 打開 Memory Space Enable，裝置才會回應讀寫；打開 Bus Master Enable，裝置才能自己搬資料、送中斷。
6. NVMe 驅動程式從 BAR0 找到控制器暫存器和 Doorbell，開始初始化控制器。

容易搞混的有兩個地方。讀到全 1 通常表示要求沒有得到正常的回答，不一定是裝置壞了。暫存器讀寫正常、命令卻沒有完成時，先查 Bus Master Enable。

--- en
At power-on, software does not know whether there is an SSD, and the SSD's registers have no address yet. PCIe solves this in order: find the device by number, give it an address, and only then read and write it by address.

1. Read the Vendor ID to see whether a number has a device. All ones means no device; a device that is not ready yet can be asked again later.
2. At a bridge, assign a range of bus numbers. This opens the path to the next level, where step 1 starts again.
3. Write all ones to a BAR and read it back. The bits that stay zero tell how much space the device needs.
4. Write the address into the BAR, and make the window of every bridge on the path cover it.
5. Set Memory Space Enable so that the device answers reads and writes, and Bus Master Enable so that it can move data and send interrupts by itself.
6. The NVMe driver finds the controller registers and the doorbells through BAR0 and starts to initialize the controller.

Two points are easily confused. Reading all ones usually means that the request got no normal answer, not that the device is broken. When registers work but commands never complete, check Bus Master Enable first.
