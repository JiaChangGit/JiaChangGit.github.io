slug: power
number: 16
old: 10 23 24
title: 省電與供電：誰可以睡，睡多深
title-en: Saving power: what may sleep, and how deeply

--- before
前面幾章的 SSD 一直醒著。這一章看它閒下來的時候：哪些部分可以睡、誰決定、醒來要多久，以及插槽最多給它多少電。

先記得兩件事：連線正常工作的狀態叫 L0（第 8 章）；Function 是裝置裡一個可以單獨設定的功能（第 2 章）。

--- story
一台筆電放著不用，電池卻掉得比預期快。查下去，SSD 早就沒有工作，它和主機之間的連線卻一直醒著。

把省電打開之後，電池撐得久了，換來另一個抱怨：放幾分鐘再打開檔案，第一下特別慢。

這兩件事是同一個取捨：睡得越深越省電，醒來也越久。麻煩的是，可以睡的地方有三個，決定的人都不同。

```draw 760 300 | SSD 內部、連線和整個 Function 各自可以睡，插槽的功率上限管住全部
box s 10 40 440 190 ""
text 24 62 "SSD" strong
box n 30 80 190 90 "1 SSD 內部\n閒置夠久，自己換到\n比較省電的狀態" accent over
box f 240 80 190 90 "3 整個 Function\n作業系統叫它睡，\n甚至把電源切掉" soft over
box h 590 80 160 90 "主機"
line 450 125 590 125 accent
text 520 112 "2 連線" middle strong
text 520 150 "兩端的硬體" middle muted
text 520 168 "自己商量" middle muted
text 24 206 "4 插槽給的功率上限：醒著的時候也不能超過" muted
text 10 266 "1 和 2 設定好之後自己發生，軟體不用每次管。3 由作業系統每次下命令。" muted
caption 圖 1：編號 1 到 3 是可以睡的三個地方，4 是一直都在的上限。1 和 2 可以分開睡；裝置的 Function 全部像 3 那樣離開 D0 時，連線也會跟著睡。
```

=== 三個地方，三種決定的人
| 地方 | 醒著 | 睡著 | 誰決定什麼時候睡 | 怎麼醒 |
|---|---|---|---|---|
| 1 SSD 內部 | 可以讀寫的電源狀態 | 不能讀寫的電源狀態 | 軟體先訂好閒置多久，SSD 自己換 | 讀寫命令一到，自己醒 |
| 2 連線 | L0 | L1，以及更深的 L1.1、L1.2 | 軟體先打開功能，硬體自己決定 | 任何一端有東西要傳 |
| 3 整個 Function | D0 | D3hot、D3cold | 作業系統 | 作業系統改回 D0，或重新供電 |

D 開頭的是 Function 的狀態，L 開頭的是連線的狀態。D0 的 Function 是醒著的，但是它的連線一樣可以睡。反過來，Function 全部離開 D0 之後，連線一定會跟著進 L1。

@ B §5.1 599 | D 和 L 各管什麼
@ B §5.1 600 | Function 醒著，連線也能睡
@ B §5.2 601 | Function 睡了，連線跟著睡
@ V §8.1.19 666 | SSD 內部的電源狀態

=== 連線自己睡：ASPM
連線閒著的時候，硬體自己讓它睡，不用軟體每次下命令。這個功能叫 Active State Power Management（ASPM）。

進 L1 要兩端同意。SSD 那一端先問，上面的埠沒有東西要傳就答應，有事就拒絕。閒多久才問，規格沒有規定，由產品決定。之後任何一端有東西要傳，連線就醒來；規格希望從 L1 回到 L0 只要幾微秒。

L1 還可以睡得更深：

```draw 760 270 | 從 L0 到 L1，再依條件進 L1.1 或 L1.2，越往右越省電
box a 10 90 130 66 "L0\n正常傳輸" soft
box b 220 90 150 66 "L1\n兩端都不傳"
box c 540 20 210 66 "L1.1\n時脈也可以停"
box d 540 170 210 66 "L1.2\n連線上的電壓也可以放掉" accent
line 140 113 218 113 arrow
line 220 135 142 135 arrow muted
text 179 104 "1" middle strong
line 370 104 538 46 arrow
line 540 68 372 124 arrow muted
text 440 62 "2a" middle strong
line 370 144 538 210 arrow accent
line 540 186 372 126 arrow muted
text 440 194 "2b" middle strong
text 10 200 "1 閒著，兩端同意" muted
text 10 222 "2a 時脈可以停" muted
text 10 244 "2b 時脈可以停，而且 SSD 等得起" muted
caption 圖 2：越往右越省電，灰色的回程也越久。2a 和 2b 是 ASPM 的情況，兩種都打開時，先看能不能進 L1.2，不行才進 L1.1。
```

L1.1 和 L1.2 需要一條連接兩端的 CLKREQ# 訊號線，用它說「現在不需要時脈」和「我要醒來」。主機板沒有接好這條線，就不能打開這兩種狀態。

L1.2 醒來最久，所以還要多問一句：SSD 等得起嗎？SSD 用 Latency Tolerance Reporting（LTR）訊息告訴主機，它讀寫記憶體最多能等多久。這個時間不低於軟體設的門檻，或是 SSD 說沒有要求，ASPM 才會進 L1.2。

有一種提示的方向相反：主機可以用 OBFF 告訴裝置「現在要搬資料比較省電」。它只是建議，裝置不照做也可以。

@ B §5.4.1.3.1 627 | 閒多久才問，由產品決定
@ B §5.4.1.3.1 628 | 上面的埠什麼時候要答應
@ B §5.2 601 | L1 醒來要多久
@ B §5.5 640-641 | L1.1、L1.2 和 CLKREQ#
@ B §5.5.1 644 | 什麼時候進 L1.2，什麼時候進 L1.1
@ B §6.18 781 | LTR 說的是什麼
@ B §6.19 787 | OBFF 只是提示

=== 連線一直不睡，從哪裡查
情境裡的連線一直醒著。照這個順序查：

1. 兩端都支援、都打開了嗎？只要有一端不支援 ASPM L1，軟體就不能打開它。
2. 軟體是不是故意不開？SSD 會說自己最多能多等多久，軟體拿它和整條路醒來的時間比，太久就不開。
3. 中間有 Switch 嗎？每一段連線分開睡。Switch 往上的那一段，要等它下面每一段都睡了，才可以睡。
4. 停在 L1，進不了 L1.2？看 CLKREQ# 有沒有接、LTR 有沒有打開。從 Root Port 到 SSD，路上每一個 Switch 都支援 LTR，軟體才能替 SSD 打開它。

另外有兩個相近的名字。L0s 讓兩個方向各自短暫休息，用 Flit 傳輸或路上有 Retimer 時都不能用。用 Flit 傳輸時改用 L0p：讓幾條 Lane 休息，其他的照常傳。

@ B §5.4.1.3 627 | 兩端都支援才能打開
@ B §5.4.1.4 637 | 軟體怎麼決定開不開
@ B §5.4.1.3.1 628 | Switch 往上的那一段
@ B §6.18 781 | 整條路都要支援 LTR
@ B §4.2.6.6 445 | L0s 什麼時候不能用
@ B §4.2.6.7 445 | L0p 讓幾條 Lane 休息

=== SSD 自己睡：NVMe 的電源狀態
連線睡了，SSD 裡面的控制器和快閃記憶體還是在用電。這一塊由 NVMe 管。

SSD 會列出自己的電源狀態，從 0 開始編號，0 最耗電，編號越大，上限越低或相同。每個狀態都附上最多用多少電、進去要多久、出來要多久。有些狀態不能處理讀寫命令，這就是 SSD 內部的「睡著」。

軟體可以每次自己換狀態，也可以打開自動切換（SSD 有支援才行）：先訂好閒置多久、換到哪一個，之後由 SSD 自己換。這個功能預設是關的。睡著時收到讀寫命令，SSD 會自己回到上一個能工作的狀態，不用軟體叫它。

情境裡「第一下特別慢」，通常要先看這裡。NVMe 規格的例子裡，最深的狀態要 5 毫秒才能出來；PCIe 希望 L1 只要幾微秒。兩個數字都來自規格，拿來相比是這裡的推論，真正的值要看那顆 SSD 自己列出的表。

**第一次讀取變慢，不一定是連線的問題。**

@ V §8.1.19 666 | 編號和用電的關係
@ V §8.1.19 F739 667 | 規格的例子
@ V §8.1.19.1 668 | 不能讀寫的狀態，怎麼自己醒來
@ V §8.1.19.2 669 | 閒置多久才換
@ V §5.2.30.1.7 F475 468 | 自動切換預設是關的

=== 作業系統讓它睡：D3
要更省電，作業系統可以讓整個 Function 進 D3。它有兩種：

- D3hot：電還在。Function 只接受設定空間的要求和訊息，讀寫它的暫存器會失敗，所以驅動程式不能再碰它。
- D3cold：主電源切掉了。醒來等於重新供電，全部從頭設定（第 13 章）。NVMe 把它叫做 RTD3。

從 D3hot 回到 D0，通常要先等 10 毫秒才能碰它。設定還在不在，要看它有沒有宣告 No_Soft_Reset：有宣告，設定都留著；沒有宣告，軟體就要當作全部不見，重新設定。

切掉電源之前，要讓 SSD 有時間收尾：

```draw 760 340 | 先停命令、通知關機、等 SSD 說好了，再讓連線準備斷電，最後切電
text 90 22 "主機" middle strong
text 670 22 "SSD" middle strong
line 90 34 90 320 muted
line 670 34 670 320 muted
text 104 58 "1 不再送新命令，等舊的完成"
line 90 88 668 106 arrow
text 380 86 "2 通知：準備關機" middle
line 670 142 92 160 arrow accent
text 380 140 "3 收尾完成" middle accent
line 90 196 668 214 arrow
text 380 194 "4 訊息：要關電源了（PME_Turn_Off）" middle
line 670 232 92 250 arrow
text 380 230 "5 知道了，連線也準備好" middle
text 104 296 "6 切掉主電源" strong
caption 圖 3：第 2、3 步是 NVMe 的關機流程，第 4、5 步是 PCIe 的流程。PCIe 的步驟做完，不代表 SSD 的資料已經收好，所以第 3 步要等。
```

切電划不划算，看會閒多久。SSD 可以報告進去和醒來大約要多久（也可能說沒有提供），作業系統把兩個時間加起來，和預計閒置的時間比。

@ B §5.3.1.4.1 607 | D3hot 只回應設定空間
@ B §5.3.1.4 606 | 設定還在不在，要等多久
@ B §5.3.1.4.2 608 | D3cold 之後要全部重設
@ B §5.2 602-603 | PCIe 切電之前的步驟
@ V §3.6 114 | 等 SSD 說好了再切電
@ V §8.1.19.4 669 | RTD3 划不划算

=== 醒著的時候，最多能用多少電
插槽也有上限。上面的埠用一則訊息告訴插卡：這個插槽最多給你多少電。收到之前，插卡只能用這種外形規定的最低值。

NVMe 接著規定，主機不能選一個超過這個上限的電源狀態。不打算動態調整的主機，就選符合上限、編號最小的那個。

```draw 760 290 | 上限 15 W 時，狀態 0 到 2 超過，狀態 3 是能選的裡面編號最小的
box p0 60 70 76 150 "25 W" dash
box p1 160 112 76 108 "18 W" dash
box p2 260 112 76 108 "18 W" dash
box p3 360 130 76 90 "15 W" accent
box p4 460 160 76 60 "10 W" soft
box p5 560 172 76 48 "8 W" soft
box p6 660 190 76 30 "5 W" soft
line 40 130 750 130 dash accent
text 750 120 "插槽上限 15 W" end accent
text 98 242 "狀態 0" middle
text 198 242 "狀態 1" middle
text 298 242 "狀態 2" middle
text 398 242 "狀態 3" middle strong
text 498 242 "狀態 4" middle
text 598 242 "狀態 5" middle
text 698 242 "狀態 6" middle
text 198 272 "超過上限，不能選" middle muted
text 398 272 "選這個" middle accent
text 698 272 "不能讀寫" middle muted
caption 圖 4：各狀態的功率是 NVMe 規格的例子，15 W 的上限是這裡假設的。虛線框是不能選的狀態。
```

另外有三種機制，看到名字時知道用途就好：

- Power Budgeting：裝置說自己要多少電，讓系統先算夠不夠。它是為了可以熱插拔的插槽而加的（第 14 章）。
- Dynamic Power Allocation：PCIe 這一層的功率分級。它和 NVMe 的電源狀態同時使用時，以比較低的那個為準。
- Emergency Power Reduction：緊急時快速降低用電，用來避免系統損壞，不是平常省電的方法。

@ B §6.9 746 | 插卡不能超過的上限
@ P §3.6 16 | 主機怎麼選電源狀態
@ V §8.1.19 F739 667 | 圖 4 的功率
@ B §6.8 742 | Power Budgeting 為什麼存在
@ B §6.24 812 | 緊急降低用電

--- confuse
SSD 在 D0，連線就一定醒著 | 連線可以自己睡。ASPM 就是在 D0 時省電的方法
打開 ASPM，SSD 就省電了 | 只有連線會睡。SSD 內部要靠 NVMe 的電源狀態
支援 L1.2 就會進 L1.2 | 還要接好 CLKREQ#，而且 SSD 說自己等得起
D3hot 就是斷電 | 電還在，設定空間還能讀。切掉主電源的是 D3cold
連線準備好斷電，SSD 就可以切電 | 還要等 SSD 自己說收尾完成

--- check
SSD 沒有工作，但是作業系統沒有把它放進 D3。它的連線可以睡嗎？ | 可以。兩端都支援並打開 ASPM，連線閒著時就會自己進 L1。
連線支援 L1.2，也都打開了，CLKREQ# 也正常，卻總是停在 L1.1。先看什麼？ | 看 SSD 用 LTR 報的時間。它低於軟體設的門檻時，ASPM 只會進 L1.1。
放了十分鐘之後，第一次讀取多花了好幾毫秒。是連線的問題嗎？ | 先看 SSD 的電源狀態表。L1 希望幾微秒就醒來，SSD 內部最深的狀態可能要好幾毫秒。

--- next
這一章為了省電，讓資料多等一下。第 17 章看相反的情況：很多資料搶著走同一條路時，怎麼讓重要的先走，以及瓶頸在哪裡。

--- zh
閒置的 SSD 有三個地方可以睡，決定的人不同：

1. SSD 內部：軟體先訂好閒置多久，SSD 自己換到不能讀寫的電源狀態。讀寫命令一到就自己醒來。
2. 連線：軟體打開 ASPM，硬體自己決定何時進 L1。L1.2 睡得更深，需要 CLKREQ# 訊號線，還要 SSD 用 LTR 說自己等得起。
3. 整個 Function：由作業系統決定。D3hot 還有電，只回應設定空間；D3cold 切掉主電源，醒來要全部重新設定。

睡得越深越省電，醒來也越久。閒置之後第一次讀取特別慢，先看 SSD 自己列出的電源狀態，再看連線。

連線一直不睡時，依序查：兩端是否都支援並打開、軟體是否因為醒來太久而不開、Switch 下面是否還有醒著的連線、CLKREQ# 和 LTR 是否正常。

切電之前，先停止命令，通知 SSD 關機，等它說收尾完成，才讓連線準備斷電，最後切掉電源。

插槽會告訴插卡用電的上限。主機不能選超過這個上限的 NVMe 電源狀態。

--- en
An idle SSD can sleep in three places, and a different party decides for each.

1. Inside the SSD: software sets the idle time in advance, and the SSD moves by itself to a power state that handles no I/O. It wakes by itself when an I/O command arrives.
2. The link: software enables ASPM, and the hardware decides when to enter L1. L1.2 is deeper; it needs the CLKREQ# signal, and the SSD has to say through LTR that it can wait.
3. The whole function: the operating system decides. In D3hot there is still power, but only configuration space answers. In D3cold main power is gone, and everything has to be set up again.

Deeper sleep saves more power and takes longer to leave. When the first read after a pause is slow, look at the SSD's own list of power states first, then at the link.

When the link never sleeps, check in this order: both ends support and enable it; software did not leave it off because waking takes too long; no link below a switch is still awake; CLKREQ# and LTR work.

Before power is removed, stop the commands, tell the SSD to shut down, wait until it says it is finished, let the link get ready, and only then switch the power off.

The slot tells the card how much power it may use. The host must not choose an NVMe power state above that limit.
