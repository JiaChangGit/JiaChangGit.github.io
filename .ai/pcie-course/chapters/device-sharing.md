slug: device-sharing
number: 18
old: 26 28
title: 一個裝置，怎麼給好幾台虛擬機用
title-en: Sharing one device between virtual machines

--- before
到目前為止，一顆 SSD 只給一個作業系統用。這一章把它分給好幾台虛擬機：每台都覺得自己有一個 SSD，而且碰不到別人的資料。

先記得三件事：Function 是裝置裡可以單獨設定的功能（第 2 章）；軟體靠 BAR 給每個 Function 一塊位址（第 3 章）；SSD 會自己讀寫主機的記憶體（第 5 章）。

--- story
一台伺服器跑三台虛擬機，共用一顆 SSD。管理虛擬機的軟體把每一次讀寫都攔下來，檢查之後代替虛擬機送出去。

虛擬機越來越忙之後，SSD 還很閒，處理器卻先滿了：時間都花在攔截和轉送。直接把 SSD 交給其中一台，另外兩台就沒得用。

比較好的做法是讓 SSD 自己分成好幾份。管理軟體只負責分配，分好之後，每台虛擬機直接用自己的那一份。

```draw 760 330 | 管理軟體透過 PF 分配，虛擬機各自直接使用 VF，中間要經過隔離檢查
box m 10 14 170 62 "管理虛擬機的軟體" soft
box a 210 14 160 62 "虛擬機甲"
box b 400 14 160 62 "虛擬機乙"
box c 590 14 160 62 "虛擬機丙"
box g 10 134 740 40 "3 隔離：位址要經過轉換和檢查，不能走到別人那裡" accent
box s 10 220 740 100 ""
text 24 240 "SSD" strong
box p 24 250 142 58 "PF\n管理用的那一份" soft over
box va 224 250 132 58 "VF 1" over
box vb 414 250 132 58 "VF 2" over
box vc 604 250 132 58 "VF 3" over
line 95 76 95 132 arrow
line 95 174 95 248 arrow
text 108 110 "1 分配" strong
line 290 76 290 132 arrow accent
line 290 174 290 248 arrow accent
text 303 110 "2 直接讀寫" strong
line 480 76 480 132 arrow accent
line 480 174 480 248 arrow accent
line 670 76 670 132 arrow accent
line 670 174 670 248 arrow accent
caption 圖 1：1 只在開始和調整時發生。2 是平常的讀寫，不經過管理軟體。3 是分給虛擬機之前一定要先準備好的。
```

=== 分成兩種：PF 和 VF
這個做法叫 Single Root I/O Virtualization（SR-IOV）。它把 Function 分成兩種：

| | PF（Physical Function） | VF（Virtual Function） |
|---|---|---|
| 是什麼 | 完整的 Function，多了分出 VF 的能力 | 從 PF 分出來的精簡版 |
| 通常給誰 | 管理虛擬機的軟體 | 虛擬機 |
| 自己有什麼 | 完整的設定空間 | 讀寫資料要用的東西，例如佇列和中斷 |
| 種類 | 可以是 SSD、網路卡或其他 | 一定和它的 PF 同一種 |

虛擬機直接用 VF 讀寫資料，但是不應該直接改設定空間。設定的要求由管理軟體攔下來處理，不然一台虛擬機就可能影響別人。

每個 PF 和 VF 都有自己的編號（Routing ID），送出的每個要求都帶著它。後面的隔離靠它認出是誰送的。

@ B §9.1 1434-1435 | 為什麼要讓管理軟體退出讀寫
@ B §9.1 1437 | VF 給誰用，設定歸誰管
@ B §9.1 1437 | VF 和 PF 同一種
@ B §9.1 1440 | 每一個都有自己的編號

=== 打開 VF，要先準備什麼
VF 平常不存在。軟體在 PF 上打開之後，它們才會出現。打開之前要先決定三件事：

1. 要幾個。VF 打開之後就不能改數量，要先全部關掉再改。
2. 編號夠不夠。一個 Bus Number 最多放 256 個 Function，VF 太多時要用到下一個，上面的 Switch 也要先留好範圍。
3. 位址夠不夠。軟體只給第一個 VF 起點，後面的一個接一個排下去，所以要一次留一整塊。

```draw 760 220 | PF 有自己的位址，VF 的位址從同一個起點一個接一個排下去
box p 10 60 170 60 "PF 的 BAR\n指向自己的區域" soft
box q 10 140 170 60 "VF 的 BAR\n只寫第一個的起點" accent
box m0 330 20 180 40 "PF 的區域" soft
box m1 330 90 130 50 "VF 1 的區域" accent
box m2 460 90 130 50 "VF 2 的區域"
box m3 590 90 130 50 "VF 3 的區域"
line 180 80 328 42 arrow
line 180 165 328 120 arrow accent
text 330 168 "每一塊一樣大，連在一起" muted
text 330 192 "留的空間要夠放全部的 VF" muted
caption 圖 2：VF 的位址設定放在 PF 裡，VF 自己沒有。記憶體區域的開關也只有一個，全部的 VF 一起開、一起關。
```

打開之後還要等：通常至少 100 毫秒才能開始問 VF，1 秒之後還不正常回答，才能說它壞了。這和第 13 章重設之後的規則很像。

@ B §9.2.1.1 1445 | 在 PF 上打開，數量也在 PF 上設
@ B §9.2.1.2 1446 | 打開之後不能改數量
@ B §9.2.1.2 1448 | Bus Number 要先留夠
@ B §9.2.1.1.1 1445 | 後面的 VF 怎麼排位址
@ B §9.1 1439 | 記憶體區域一起開關
@ B §9.3.3.3.1 1456 | 要等多久

=== NVMe SSD 裡面怎麼分
PCIe 只說每個 VF 是一個獨立的 Function。SSD 裡面的佇列、中斷和資料怎麼分，由 NVMe 規定。

NVMe 把 PF 的控制器叫 Primary Controller，VF 的叫 Secondary Controller。SSD 支援 Virtualization Enhancements 這個選用功能時，佇列和中斷可以放在一起，由前者分給後者：

```draw 760 300 | 主控制器從共用的佇列和中斷裡，分給每個次控制器；資料可以私有或共用
box p 10 20 200 70 "Primary Controller\n（PF）負責分配" soft
box pool 280 20 200 70 "還沒分出去的\n佇列和中斷"
line 210 55 278 55 arrow
box a 550 10 200 60 "Secondary 1（VF 1）\n佇列 5 對，中斷 5 個" accent
box b 550 90 200 60 "Secondary 2（VF 2）\n佇列 2 對，中斷 2 個" accent
line 480 45 548 40 arrow accent
line 480 70 548 116 arrow accent
text 244 46 "1" middle strong
text 514 34 "2" middle strong
box n1 280 200 140 50 "資料區 A\n只給 VF 1"
box n2 445 200 140 50 "資料區 B\n兩個都能用"
box n3 610 200 140 50 "資料區 C\n只給 VF 2"
text 10 214 "3 資料區（Namespace）" strong
text 10 236 "另外決定誰看得到" muted
text 280 280 "佇列和中斷的數量是舉例。" muted
caption 圖 3：1 PF 的控制器管理共用的資源，2 分給每個 VF，3 再決定每個 VF 看得到哪些資料區。
```

這樣分配時，每個 VF 至少要兩對佇列：一對管理用，一對讀寫用。支援分配中斷的 SSD，還至少要給它一個中斷。不夠就不能上線。

分配的順序是：先讓那個 VF 離線，分給它佇列和中斷，對它做一次 FLR，再讓它上線。少了中間的 FLR，虛擬機看到的中斷數量可能還是舊的。

會影響整顆 SSD 的命令，例如刪除資料區，規格建議只讓 Primary Controller 做。

@ V §8.2.7 754-755 | 主控制器分配資源
@ V §8.2.7 756 | PF 和 VF 各是哪一種控制器
@ V §8.2.7.1 756 | 至少要兩對佇列
@ V §8.2.7.3 757 | 上線的順序
@ V §3.10 135 | 哪些命令只給主控制器
@ V §2.4.1 36 | 資料區可以私有，也可以共用

=== 分開了，還不等於隔離
分出 VF 只是讓每台虛擬機有自己的門。還有兩條路可以走到別人那裡：

1. 讀寫到別人的記憶體。虛擬機給 SSD 的位址是它自己以為的位址，直接拿去用會寫錯地方。主機要有硬體認出是哪個 VF，再轉換和檢查位址，這是第 19 章的內容。
2. 在 Switch 裡抄近路。Switch 只看位址轉送。VF 給的位址剛好落在旁邊另一個裝置的範圍時，封包會直接轉過去，根本不經過主機的檢查。

第二條路由 Access Control Services（ACS）管。它有好幾個開關，這裡用的是把鄰居之間的要求改成先往上送的那一個（P2P Request Redirect）：

```draw 760 310 | 沒有 ACS 時封包在 Switch 裡直接轉到隔壁；打開之後先送回主機檢查
text 185 22 "沒有打開 ACS" middle strong
box r1 85 34 200 48 "主機\n檢查位址" soft
box s1 35 130 300 50 "Switch"
box a1 20 242 140 52 "SSD 的 VF"
box b1 210 242 140 52 "另一個裝置"
line 90 242 90 182 arrow
line 110 180 110 206 252 206 252 240 arrow
text 185 200 "直接轉過去" middle
text 575 22 "打開 ACS" middle strong
box r2 475 34 200 48 "主機\n檢查位址" accent
box s2 425 130 300 50 "Switch"
box a2 410 242 140 52 "SSD 的 VF"
box b2 600 242 140 52 "另一個裝置"
line 480 242 480 182 arrow accent
line 520 130 520 84 arrow accent
line 630 82 630 128 arrow dash
line 670 180 670 240 arrow dash
text 510 112 "1 先送上去" end
text 640 112 "2 允許才送下來" 
caption 圖 4：左邊的封包沒有經過檢查就到了隔壁。右邊的先往上送，由主機決定放行還是擋下。
```

ACS 預設是關的。把 VF 交給虛擬機之前，要確認從主機到 SSD，路上的 Switch 和 Root Port 都支援並打開它。SSD 的各個 Function 如果可以直接互傳，SSD 自己也要打開。

還有一種封包，ACS 大多管不到：Multicast。它寫一次，就由 Switch 複製給好幾個裝置，有自己的一套允許名單。

@ B §6.12.3 758 | 為什麼會走錯，誰要先檢查
@ B §6.12.1.1 753 | 打開之後，先往上送
@ B §6.12 752 | 預設是關的，Multicast 不歸它管
@ B §6.14 765 | Multicast 怎麼分組和檢查

=== 換人用、重設，會影響誰
一台虛擬機關掉之後，它的 VF 可以交給下一台。交出去之前要先重設，清掉前一個使用者留下的狀態。重設哪一個，結果差很多：

| 做什麼 | 那個 VF | 其他 VF |
|---|---|---|
| 對一個 VF 做 FLR | 狀態清掉，但是還在，位址也不變 | 不受影響 |
| 對 PF 做 FLR | 消失 | 全部消失 |
| Hot Reset 或重新供電 | 消失 | 全部消失 |
| 重設 PF 裡的 NVMe 控制器（用上面的方法分配時） | 離線 | 全部離線 |

所以 **PF 出問題，所有虛擬機都會一起受影響**。平常只對 VF 做重設；要動 PF，先把虛擬機移走或停下來。

FLR 清的是控制器的狀態，不是 SSD 裡存的資料。換人用之前，資料區要另外處理。

@ B §9.2.2.2 1449 | 只重設一個 VF
@ B §9.2.2.3 1449 | 重設 PF，VF 都消失
@ B §9.2.2.1 1449 | Hot Reset 也一樣
@ V §8.2.7.3 758 | 主控制器重設，其他都離線

--- confuse
VF 是軟體模擬出來的 | 它是 SSD 真的提供的 Function，有自己的編號和佇列
有了 VF，虛擬機之間就隔離了 | 還要轉換位址，也要打開路上每一段的 ACS
VF 不夠用，隨時多開幾個 | 要先把全部的 VF 關掉，才能改數量
對 PF 做 FLR，只影響管理軟體 | 所有的 VF 都會消失
FLR 之後，SSD 裡的資料也清掉了 | 只清掉狀態。存進去的資料還在

--- check
三台虛擬機各用一個 VF，其中一台的 VF 卡住了。要重設什麼？ | 對那個 VF 做 FLR。它的位址不變，其他兩台不受影響。
SSD 支援 SR-IOV，主機也會轉換位址，但是中間有一個不支援 ACS 的 Switch。可以放心把 VF 交給虛擬機嗎？ | 不行。封包可能在 Switch 裡直接轉到隔壁的裝置，沒有經過主機的檢查。
剛打開 VF，馬上讀它的設定空間，沒有得到正常的回答。是壞了嗎？ | 還不能這樣說。通常要先等 100 毫秒，1 秒之後還不正常回答才算。

--- next
這一章說主機會「認出是誰，再轉換位址」。第 19 章看它怎麼做：每次都查表會變慢，所以裝置可以自己先把答案記起來，還要知道答案什麼時候過期。

--- zh
SR-IOV 讓一個裝置分成好幾份，每台虛擬機直接使用自己的那一份，平常讀寫不用經過管理軟體。

- PF 是完整的 Function，由管理軟體拿來分配。
- VF 是從 PF 分出來的精簡版，給虛擬機讀寫資料用。設定仍由管理軟體處理。

打開 VF 之前，先決定數量，並留夠編號和位址。打開之後通常要等 100 毫秒才能開始問。

支援這項功能的 NVMe SSD，由 PF 的控制器把佇列和中斷分給各個 VF，這樣分配時，每個 VF 至少兩對佇列。資料區另外決定誰看得到。

分開不等於隔離。主機要依照編號轉換和檢查位址；路上的 Switch 和 Root Port 要打開 ACS，不讓封包直接轉到隔壁的裝置。

對一個 VF 做 FLR，只影響它自己。對 PF 做 FLR 或 Hot Reset，所有 VF 都會消失。FLR 不會清掉 SSD 裡存的資料。

--- en
SR-IOV lets one device be divided, so that each virtual machine uses its own part directly. Normal reads and writes no longer pass through the software that manages the virtual machines.

- The PF is a full function. The managing software uses it to hand out resources.
- A VF is a light version that comes from the PF, for the data traffic of a virtual machine. Its configuration stays with the managing software.

Before enabling VFs, decide how many, and reserve enough bus numbers and addresses. After enabling them, usually wait 100 ms before the first request.

In an NVMe SSD that supports it, the controller of the PF gives queues and interrupts to each VF, and a VF then needs at least two pairs of queues. Which namespaces a VF can see is decided separately.

Divided does not mean isolated. The host has to translate and check addresses by the number of the sender, and the switches and root ports on the way need ACS enabled, so that no packet goes straight to a neighbouring device.

FLR on one VF affects only that VF. FLR on the PF, or a Hot Reset, removes all VFs. FLR does not erase the data stored in the SSD.
