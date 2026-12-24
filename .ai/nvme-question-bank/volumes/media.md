slug: media
zh: 媒體與資源歸屬：資料放在哪一塊
en: Media and ownership: which part holds the data
intro-zh: 同一顆裝置可以從好幾個角度切開，有的依故障範圍，有的依磨損，有的依寫入位置。這一冊每題只講一件事，把這些名稱分清楚。
intro-en: One device can be divided from several points of view, such as failure, wear or where data is written. Each question here covers one thing and keeps the names apart.

=== 268
zh: Domain、Set、Group、Media Unit，是一層包一層嗎？
en: Are domain, Set, Group and Media Unit nested layers?
--- zh
前三個是。Domain 包含 Endurance Group，Group 包含 NVM Set，namespace 在最裡面。

Media Unit 是另一種角度，說的是實體的零件，例如一顆晶粒。它回答「這些邏輯上的分組，實際用到哪些零件」。

所以 namespace 不是由某一個 Media Unit 組成。它屬於某個 Set，而這個 Set 用了好幾個 Media Unit。
--- en
The first three are. A domain contains Endurance Groups, a Group contains NVM Sets, and namespaces are innermost.

A Media Unit is another point of view. It is a physical part, such as a die, and answers which parts the logical groups really use.

A namespace is therefore not made of one Media Unit. It belongs to a Set, and that Set uses several Media Units.
--- answer
前三個是。Domain 包含 Endurance Group，Group 包含 NVM Set，namespace 在最裡面，這是邏輯上的分組。

Media Unit 是另一種角度，說的是實體的零件，例如一顆晶粒。namespace 不是由某一個 Media Unit 組成，它屬於某個 Set，而這個 Set 用了好幾個 Media Unit。
--- figures
B §3.8.1 125 | 第四段到第八段 | 容量怎麼一層一層分配
B §3.8.2.2 F87 127 | 整張圖 | Set、Group 和 Media Unit 怎麼對應
B §8.1.4.2 596 | 第一段 | Media Unit 代表什麼
--- explain
規劃兩個客戶的隔離時，有人問：「各自放在不同的 NVM Set，讀寫就不會互相搶了嗎？」要看兩個 Set 背後用到哪些零件。名稱分成兩邊，用歸屬關係連起來：

```draw 760 250 | 左邊由外到內是 Domain、Endurance Group、NVM Set、namespace。右邊是四個 Media Unit，其中兩個屬於這個 NVM Set。
box d 10 20 400 210 ""
text 24 42 "① Domain" start
box g 30 54 360 162 "" 
text 44 76 "Endurance Group" start
box s 50 88 320 114 "" soft
text 64 110 "NVM Set" start
box n 70 124 130 60 "namespace 1"
box m 216 124 130 60 "namespace 2"
box u1 560 30 180 40 "② Media Unit 0" accent
box u2 560 82 180 40 "Media Unit 1" accent
box u3 560 134 180 40 "Media Unit 2" dash
box u4 560 186 180 40 "Media Unit 3" dash
line 374 130 556 52 arrow accent
line 374 150 556 104 arrow accent
text 470 190 "③ 這個 Set 用到\n這兩個零件" middle accent
caption 示意圖，依 Base 2.4 §3.8 和 §8.1.4.2 繪製。
```

① 左邊是邏輯上的分組，一層包一層，決定容量和磨損怎麼算。② 右邊是實際的零件，沒有誰包含誰。③ 連線說明這個 Set 用到哪幾個零件。

讀寫會不會互相搶，看的是 ③。兩個 Set 用不同的 Media Unit，干擾就比較少；如果共用同一條 Channel，還是可能互相影響。Media Unit Status 會列出每個零件屬於哪個 Set、接在哪個 Channel 上（[[Q272]]）。

每一層都是選配的，一般的單顆 SSD 可能完全沒有這些分組，相關的編號就是 0。
--- confuse
一個 Media Unit 就是一個 namespace 的空間 | namespace 分散在 Set 用到的所有零件上
每個裝置都有這四層 | 每一種都是選配的，沒有支援時編號是 0
放在不同的 NVM Set，就完全不會互相影響 | 還要看有沒有共用零件或 Channel，而且同一個 Group 的磨損一起算

=== 269
zh: Domain 是什麼？什麼時候要在意它？
en: What is a domain, and when does it matter?
--- zh
Domain 是會一起故障的最小單位，裡面的 controller 和容量共用電源等狀態。一般的單顆碟只有一個 domain，不用在意。

有好幾個 domain 時，其中一個故障，其他的還可以工作，只是看不到它那邊的東西。

要不要在意，看 CTRATT 的 MDS 位元。它是 1 才有多個 domain。
--- en
A domain is the smallest unit that fails together. Its controllers and capacity share states such as power. An ordinary drive has one domain, and there is nothing to mind.

With several domains, one may fail while the others go on working without seeing what is on its side.

Whether it matters is shown by the MDS bit in CTRATT, which is 1 only when there are several.
--- answer
Domain 是會一起故障的最小單位，裡面的 controller 和容量共用電源等狀態。一般的單顆碟只有一個 domain，不用在意。CTRATT 的 MDS 位元是 1，才有多個 domain。

有好幾個 domain 時，其中一個故障，其他的還可以工作，只是看不到它那邊的東西。所以備份要放在不同的 domain。
--- figures
B §3.2.5.1 85-86 | 第一段和 division 的說明 | Domain 是什麼，分開之後會怎樣
B §3.2.5.4 88 | 兩個使用的例子 | 怎麼用 domain 編號判斷會不會一起故障
B §5.2.14.2.15 F351 397 | TDC 和 UDC 欄位 | 每個 domain 有多少容量
--- explain
一台大型儲存設備裡，兩份備份放在兩個不同的 namespace。有一天電源模組故障，兩份同時不見了，因為它們在同一個 domain：

```draw 760 260 | NVM subsystem 分成 Domain 1 和 Domain 2。兩份備份都在 Domain 1，故障時一起失去；放在不同 domain，另一份還在。
box s 10 14 740 190 ""
text 28 36 "NVM subsystem" start strong
box d1 30 50 340 138 "" dash
text 46 74 "① Domain 1：故障" start accent
box a 50 90 140 76 "備份甲"
box b 206 90 140 76 "備份乙"
box d2 392 50 340 138 "" soft
text 408 74 "② Domain 2：照常運作" start
box c 412 90 140 76 "controller"
box e 568 90 140 76 "③ 應該放在\n這裡" accent
text 380 232 "分成兩個 namespace 還不夠，要分在兩個 domain" middle accent
caption 依 Base 2.4 §3.2.5 舉例。
```

① 同一個 domain 裡的東西會一起故障，分成幾個 namespace 都一樣。② 其他 domain 還在工作，只是看不到 ① 那邊的資料。③ 第二份放到另一個 domain，才有備援的效果。

怎麼知道放在哪裡？每個 Endurance Group 的資料裡都寫著它屬於哪個 domain，Identify Controller 也寫著 controller 屬於哪個 domain，比對編號就知道。

重設的範圍也和 domain 有關。NVM Subsystem Reset 可能只影響其中一個 domain，見 [[Q8]]。
--- confuse
分成兩個 namespace 存放，就有備援效果 | 同一個 domain 的可能一起故障
有多個 controller，就有多個 domain | 一個 domain 裡可以有好幾個 controller
一個 domain 故障，整個 subsystem 就不能用 | 其他 domain 還可以工作

=== 270
zh: Reclaim Unit 是什麼？為什麼要讓 Host 知道它？
en: What is a Reclaim Unit, and why should the host know about it?
--- zh
Reclaim Unit 是 controller 回收空間時一次處理的一塊。Host 把壽命相近的資料寫進同一塊，整塊一起作廢，就不用先搬走還有用的資料。

這項功能叫 Flexible Data Placement（FDP），目的是減少內部多寫的量。

Host 不直接指定是哪一塊。它指定的是 RU Handle，也就是一個指標，目前指向哪一塊由 controller 決定，寫滿會自動換下一塊。
--- en
A Reclaim Unit is the piece the controller frees in one go. When the host writes data of similar lifetime into the same piece, the whole piece expires together and nothing useful has to be moved first.

The feature is called Flexible Data Placement (FDP), and its purpose is to cut internal extra writes.

The host does not name the piece. It names a Reclaim Unit Handle, a pointer whose present target the controller chooses, and which moves on by itself when the piece is full.
--- answer
Reclaim Unit 是 controller 回收空間時一次處理的一塊。Host 把壽命相近的資料寫進同一塊，整塊一起作廢，就不用先搬走還有用的資料，內部多寫的量會減少。這項功能叫 Flexible Data Placement（FDP）。

Host 不直接指定是哪一塊。它指定的是 RU Handle，也就是一個指標，目前指向哪一塊由 controller 決定，寫滿會自動換下一塊。
--- figures
B §3.2.4 F70 84-85 | 整張圖和前面的說明 | Reclaim Group、Reclaim Unit 和 RU Handle 的關係
B §8.1.12.1 647 | 第一段 | FDP 的目的和範圍
--- explain
資料庫的記錄檔每小時更新一次，使用者上傳的照片幾年都不會動。兩種資料混在一起寫，SSD 回收空間時就得一直搬照片，內部寫入量比 Host 寫的多出一倍。解法像分類垃圾桶，容易壞的和可以放很久的分開丟：

```draw 760 210 | 上排兩個 RU Handle，各自指向目前正在寫的 Reclaim Unit。短期資料寫進第一個，長期資料寫進第二個。寫滿後，指標改指向空的一塊。
text 10 42 "① 短期資料" start
line 90 37 146 37 arrow
box h0 150 14 150 46 "③ RU Handle 0" soft
text 10 142 "② 長期資料" start
line 90 137 146 137 arrow
box h1 150 114 150 46 "RU Handle 1" soft
line 300 37 366 37 arrow accent
box r0 370 14 150 46 "正在寫的一塊" accent
box r1 580 14 160 46 "空的，寫滿就換它" dash
line 520 37 576 37 arrow muted dash
line 300 137 366 137 arrow accent
box r2 370 114 150 46 "正在寫的一塊" accent
box r3 580 114 160 46 "空的，寫滿就換它" dash
line 520 137 576 137 arrow muted dash
caption 示意圖，依 Base 2.4 §3.2.4 繪製。
```

① 短期資料集中在同一塊，到期就整塊作廢，直接回收，不用搬東西。② 長期資料放在另一塊，也不會被別人拖累。③ RU Handle 只是指標，寫滿一塊，controller 就讓它指向下一塊空的，Host 不用管。

同一塊在同一時間，只會被一個 RU Handle 指到，所以兩種資料不會混進同一塊。Reclaim Group 則是把很多塊分成幾區，Host 可以選擇寫到哪一區。

寫入時怎麼指定要用哪個 RU Handle，見 [[Q271]]；和更早的 Streams 有什麼不同，見 [[Q361]]。
--- confuse
RU Handle 就是某一塊固定的空間 | 它是指標，指到的那一塊會改變
開啟 FDP 就會自動減少寫入 | 要 Host 把資料分得好才有效果
分得越細越好 | RU Handle 的數量有限，而且每一堆的壽命要真的相近才有用

=== 271
zh: 寫入時，怎麼說「這筆放那一堆」？
en: How does a write say which pile it belongs to?
--- zh
先打開 Data Placement 這種 Directive，再在寫入命令附上 Placement Identifier，裡面是 Reclaim Group 和 Placement Handle。沒有附的話，就用 Placement Handle 0，Reclaim Group 由 controller 選。

Placement Handle 是這個 namespace 自己的編號，建立 namespace 時才對應到真正的 RU Handle。

填錯編號，寫入不會因此失敗。controller 會自己選一個地方，並且可以留下一筆 FDP 事件。
--- en
Enable the Data Placement Directive first. Then attach a Placement Identifier to the write; it holds a Reclaim Group and a Placement Handle. Without one, Placement Handle 0 is used and the controller picks the Reclaim Group.

A Placement Handle is a number private to the namespace. It is tied to a real Reclaim Unit Handle when the namespace is created.

A wrong number does not make the write fail. The controller picks a place itself and may leave an FDP event.
--- answer
先打開 Data Placement 這種 Directive，再在寫入命令附上 Placement Identifier，裡面是 Reclaim Group 和 Placement Handle。沒有附的話，就用 Placement Handle 0，Reclaim Group 由 controller 選。

Placement Handle 是這個 namespace 自己的編號，建立 namespace 時才對應到真正的 RU Handle。填錯編號，寫入不會因此失敗，controller 會自己選一個地方，並且可以留下一筆 FDP 事件。
--- figures
B §8.1.12.1 F730 649 | 整張圖 | 每個 namespace 的 Placement Handle 對到哪個 RU Handle
B §8.1.12.1 648 | 編號無效時的說明 | 填錯時寫到哪裡、留下什麼
N §4.1.6 110-111 | Placement Handle List 的說明 | 建立 namespace 時怎麼對應
--- explain
開啟 FDP、也改了應用程式，內部多寫的量卻沒有下降。命令全部成功，最後發現編號從頭到尾都填錯了。寫入時的編號要經過一次對應：

```draw 760 240 | namespace A 和 B 各有自己的 Placement Handle 0 和 1。建立 namespace 時決定它們對應到哪個 RU Handle。A 的 0 對到 RU Handle 2，B 的 0 對到 RU Handle 5。
text 130 24 "① 寫入時填的" middle muted
text 380 24 "② 建立時決定" middle muted
text 640 24 "③ 資料放進這一堆" middle muted
box a0 20 40 220 44 "namespace A：Handle 0" soft
box a1 20 90 220 44 "namespace A：Handle 1" soft
box b0 20 160 220 44 "namespace B：Handle 0"
line 240 62 526 62 arrow accent
line 240 112 526 112 arrow accent
line 240 182 526 182 arrow
box r0 530 40 220 44 "RU Handle 2" accent
box r1 530 90 220 44 "RU Handle 3" accent
box r2 530 160 220 44 "RU Handle 5"
caption 依 Base 2.4 Figure 730 舉例，編號是假設的。
```

① 寫入時填的是 namespace 自己的編號。② 對應關係在建立 namespace 時就決定了。③ 資料才放進真正的那一堆。多這一層的理由，是讓各個 namespace 不用管別人：A 的 0 號和 B 的 0 號可以是不同的堆，也可以故意共用同一個。

填了不存在的編號，命令照樣成功，所以只看結果，看不出資料有沒有分對堆。要開啟 FDP 事件，或看 FDP 的統計資料，才能確認。開頭的例子就是少了這一步。
--- confuse
Placement Handle 和 RU Handle 是同一個編號 | 前者屬於 namespace，建立時才對應到後者
Placement Identifier 填錯會得到錯誤 | 寫入照樣進行，由 controller 選位置
對應關係可以隨時改 | 在建立 namespace 時就決定了

=== 272 273
zh: 某個 Media Unit 快用完了，上面的 namespace 就不能用了嗎？
en: A Media Unit is nearly worn out. Is the namespace on it lost?
--- zh
不能這樣判斷。Media Unit Status 說明每個零件的歸屬和磨損，沒有說哪個 namespace 受影響。

一個 namespace 的資料分散在很多零件上，controller 也會用備用空間替換，所以單一零件的數字不會直接反映在 namespace 上。

namespace 能不能用，要看它自己的狀態，或整個 Endurance Group 的警告。
--- en
That does not follow. Media Unit Status tells where each part belongs and how worn it is, not which namespace is affected.

The data of a namespace is spread over many parts, and the controller replaces worn areas with spare ones, so the number of one part does not carry over to a namespace.

Whether a namespace is usable is shown by its own state or by the warnings of its Endurance Group.
--- answer
不能這樣判斷。Media Unit Status 說明每個零件的歸屬和磨損，沒有說哪個 namespace 受影響。一個 namespace 的資料分散在很多零件上，controller 也會用備用空間替換，所以單一零件的數字不會直接反映在 namespace 上。

namespace 能不能用，要看它自己的狀態，或整個 Endurance Group 的警告。
--- figures
B §5.2.13.1.16 F264 272-273 | ENDGID、NVMSETID、AVSP、PUSED | 一個零件屬於誰、磨損多少
B §5.2.13.1.16 F264 272-273 | AVSP 和 PUSED 說明的最後一句 | 和 Endurance Group 的數字沒有規定關係
--- explain
巡檢報告上，Media Unit 3 的磨損已經超過 100，其他都只有四成。要馬上換掉整顆碟嗎？先看這個數字能說明什麼：

```draw 760 230 | 三層資訊。Media Unit Status 說零件的磨損；Endurance Group 說整組還能用多久；namespace 自己的狀態說能不能讀寫。零件的數字不能直接推到 namespace。
box a 10 40 210 80 "① Media Unit 3\n磨損超過 100" accent
box b 275 40 210 80 "② Endurance Group\n整組的警告和磨損" soft
box c 540 40 210 80 "③ namespace\n現在能不能用"
line 220 80 271 80 dash
line 485 80 536 80 dash
text 115 148 "估計值，\n規劃時參考" middle muted
text 380 148 "要不要換碟\n看這裡" middle strong
text 645 148 "壞掉沒有\n看這裡" middle strong
caption 依 Base 2.4 Figure 264 整理。虛線表示規格沒有規定數字之間的關係。
```

① 是估計值，超過 100 也不代表故障，controller 可以用備用空間替換。② 才是判斷壽命的依據，因為磨損是以整組來管理的。③ 說明現在能不能讀寫。

規格把話說得很清楚，① 的備用空間和磨損，跟 ② 裡同名的數字有什麼關係，不在規格範圍內。所以不能拿平均值去驗證韌體對不對。

這份 log 真正的用途是規劃。看哪些零件屬於哪個 Set、接在哪個 Channel 上，就知道兩個 Set 會不會搶同一條路。如果每一筆的 ENDGID 和 NVMSETID 都是 0，先看開頭的 SELC，它是 0 表示還沒選擇配置，所以沒有歸屬可以回報。
--- confuse
所有 Media Unit 的 PUSED 平均，應該等於 Endurance Group 的 PUSED | 規格沒有規定這個關係
某個零件的 PUSED 到 100，資料就有危險 | 它是估計值，要看整組的警告
看得出哪個 namespace 用到這個零件 | 只看得到屬於哪個 Group 和 Set

=== 274
zh: 媒體狀況變差時，會從哪裡知道？
en: How does the host learn that the media is getting worse?
--- zh
從範圍大的開始看。整個 controller 的問題看 SMART 的 Critical Warning，某一組的問題看 Endurance Group 的警告，兩者都可以觸發事件。

單一 Media Unit 沒有專用的通知。它的磨損只能自己定期去讀。

想知道過去發生過什麼，看 Persistent Event Log，前提是裝置有支援並記錄這類事件。
--- en
Work from the wide view down. Problems of the whole controller appear in the Critical Warning of SMART, and those of one Group in the Endurance Group warnings. Both can trigger an event.

A single Media Unit has no notice of its own. Its wear has to be read from time to time.

For what happened in the past, look at the Persistent Event Log, provided that the device supports and records such events.
--- answer
從範圍大的開始看。整個 controller 的問題看 SMART 的 Critical Warning，某一組的問題看 Endurance Group 的警告，兩者都可以觸發事件。單一 Media Unit 沒有專用的通知，只能自己定期去讀。

想知道過去發生過什麼，看 Persistent Event Log，前提是裝置有支援並記錄這類事件。
--- figures
B §5.2.13.1.3 F213 221-222 | CW 和 EGCWS 欄位 | 整個裝置和各組的警告
B §5.2.13.1.10 F225 238 | EGCW 欄位 | 某一組的警告
B §5.2.13.1.14 F243 255 | 兩種 Critical Warning 事件 | 事後可以查到的紀錄
--- explain
監控系統只接了 SMART 的通知，其中一組媒體快用完時，完全沒有人收到警告。三個範圍的通知方式不同：

```draw 760 220 | 由大到小三個範圍。整個 controller 看 SMART，會通知；一個 Endurance Group 看它的 Information log，會通知但要另外開啟；一個 Media Unit 看 Media Unit Status，不會通知。
box a 10 30 236 80 "① 整個 controller\nSMART 的 Critical Warning" soft
box b 262 30 236 80 "② 一個 Endurance Group\nEndurance Group Information" soft
box c 514 30 236 80 "③ 一個 Media Unit\nMedia Unit Status" dash
text 128 140 "會通知" middle accent
text 380 140 "會通知，每一組要分開設定" middle accent
text 632 140 "不會通知，自己定期讀" middle muted
line 250 180 10 180 arrow
text 380 186 "範圍越大，越先看" middle muted
caption 依 Base 2.4 §5.2.13.1.3、§5.2.13.1.10 和 §5.2.13.1.16 整理。
```

① 是第一道防線，設定方法見 [[Q196]]。② 有分組的裝置才有，而且每一組都要自己開啟，見 [[Q261]]，開頭的例子就是漏了這裡。③ 只能當作規劃的參考，不適合拿來當警報（[[Q272]]）。

兩層之間有一個連接。每一組都出現同一種警告時，SMART 也必須設定對應的位元。只有一組出現時，SMART 用另一個彙整欄位 EGCWS 轉達。所以定期讀 SMART 時，不要只看 Critical Warning，EGCWS 也要看。
--- confuse
磨損變化會一直發事件 | 只有低於門檻或狀態改變才會
沒收到事件，媒體就沒有問題 | 可能沒有開啟，或問題在沒有通知的範圍
SMART 正常，每一組就都正常 | 還要看 EGCWS

=== 355
zh: 哪些 LBA 以後可能讀不出來，可以先問出來嗎？
en: Can one ask in advance which LBAs may become unreadable?
--- zh
支援 Get LBA Status 的裝置可以。controller 會列出「可能救不回來」的 LBA 範圍，Host 就能趁早從備份重新寫一次。

有兩種問法：只問 controller 已經知道的，很快；或要求它現在掃描指定的範圍，比較完整，但很花時間。

名單上的 LBA 只是「可能」讀不出來，沒有列出的也不保證沒有問題。
--- en
Yes, on a device that supports Get LBA Status. The controller lists ranges of LBAs that may be unrecoverable, and the host can rewrite them from another copy early.

There are two ways to ask. One returns what the controller already knows and is quick. The other has it scan a range now, which is more complete but slow.

A listed LBA only may be unreadable, and one that is not listed is not guaranteed to be fine.
--- answer
支援 Get LBA Status 的裝置可以。controller 會列出「可能救不回來」（Potentially Unrecoverable）的 LBA 範圍，Host 趁還有備份的時候重新寫一次，就不用等到真的要讀時才失敗。

可以只問 controller 已經知道的，也可以要求它掃描一段範圍。裝置還能主動通知：啟用之後，累積到一定時間或數量，或有元件故障時，會送出事件。
--- figures
N §5.2.1 119-120 | 用途和通知條件 | 什麼是可能救不回來的 LBA，什麼時候會通知
N §4.2.1 F138 114 | ATYPE 的三個值 | 只問已知的，還是要求掃描
N §4.2.1.1.2 115-116 | 兩種報告的說明 | 已知的名單和掃描的差別
--- explain
磁碟陣列裡有一顆 SSD 故障，要用其他顆的資料重建。重建到一半，另一顆的某個位置讀不出來，那一段資料就永遠沒了。如果早一點知道，趁陣列還完整時就能修好：

```draw 760 210 | 流程。controller 累積可能讀不出來的名單，送出事件；Host 讀 LBA Status Information log 找出範圍，再用 Get LBA Status 查詳細的 LBA，最後從備份重新寫入。
box a 10 40 160 76 "① controller\n累積名單，\n送出事件"
line 170 78 196 78 arrow accent
box b 200 40 170 76 "② 讀 log\n哪個 namespace、\n哪一段"
line 370 78 396 78 arrow accent
box c 400 40 170 76 "③ Get LBA Status\n是哪些 LBA" accent
line 570 78 596 78 arrow accent
box d 600 40 150 76 "④ 從備份\n重新寫入" soft
text 485 148 "可以只問已知的，\n也可以要求掃描" middle muted
caption 依 NVM Command Set 1.3 §5.2.1 整理。
```

① 是選配的通知，要先啟用。② 的 log 只給大概的範圍，建議 Host 去查哪裡。③ 才問得到確切的 LBA。只問已經知道的，很快就有答案；要求掃描比較完整，但範圍越大越花時間。④ 重新寫入之後，那個位置就不再有問題。

名單不是保證。列出來的讀取時可能成功，沒列出來的也可能出錯，它只是讓 Host 有機會提早處理。

同一個命令還有另一種用法：問哪些 LBA 有寫過資料。複製整個 namespace 時，就不用連空的地方一起讀。
--- confuse
列出來的 LBA 已經壞了 | 只是可能讀不出來，也可能還讀得到
沒有列出來，就一定讀得到 | 沒有這種保證
controller 會自己把這些資料救回來 | 要由 Host 從別的備份重新寫入
這就是 SMART | SMART 說明整個裝置的狀況，這裡列出的是確切的 LBA

=== 275
zh: 編號一樣，指的就是同一個東西嗎？
en: Does the same number always mean the same thing?
--- zh
先看編號屬於哪個範圍。NVMSETID 和 ENDGID 在整個 subsystem 裡唯一，Media Unit 和 Channel 的編號只在一個 domain 裡唯一。

範圍不同，比較的方法就不同。有多個 domain 時，要把 domain 編號一起記下來。

NSID 比較特別。有的裝置允許兩個 controller 用同一個 NSID 指不同的私有 namespace，所以要用 UUID 這類識別碼確認。
--- en
First see over what range the number holds. NVMSETID and ENDGID are unique in the whole subsystem. Media Unit and Channel numbers are unique only within a domain.

The range decides how to compare. With several domains, record the domain number as well.

NSID is special. Some devices let two controllers use one NSID for different private namespaces, so confirm with an identifier such as a UUID.
--- answer
先看編號屬於哪個範圍。NVMSETID 和 ENDGID 在整個 subsystem 裡唯一，Media Unit 和 Channel 的編號只在一個 domain 裡唯一，Placement Handle 只在一個 namespace 裡有意義。有多個 domain 時，要把 domain 編號一起記下來。

NSID 比較特別。有的裝置允許兩個 controller 用同一個 NSID 指不同的私有 namespace，所以要用 UUID 這類識別碼確認。
--- figures
B §3.2.2 80 | NVM Set Identifier 的段落 | NVMSETID 在整個 subsystem 唯一
B §3.2.3 82 | Endurance Group Identifier 的段落 | ENDGID 在整個 subsystem 唯一
B §5.2.13.1.16 270-271 | Media Unit Identifier 和 Channel Identifier 的說明 | 這兩種只在 domain 裡唯一
B §3.2.1.6 79 | NSID and Namespace Usage | NSID 什麼時候才保證唯一
--- explain
兩份故障報告都寫著「Media Unit 5」，於是當成同一個零件反覆故障。後來才發現，一份來自 domain 1，一份來自 domain 2，是兩個不同的零件。每種編號的有效範圍不一樣大：

```draw 760 260 | 編號的有效範圍由大到小。整個 subsystem：ENDGID、NVMSETID、Domain 編號。一個 domain：Media Unit、Channel。一個 namespace：Placement Handle。
box a 10 14 740 210 ""
text 28 38 "① 整個 subsystem 唯一：ENDGID、NVMSETID、Domain 編號" start
box b 40 54 560 150 "" soft
text 58 78 "② 一個 domain 裡唯一：Media Unit、Channel" start
box c 70 94 400 90 "" accent
text 88 120 "③ 一個 namespace 裡有意義：" start
text 88 144 "Placement Handle" start
caption 依 Base 2.4 §3.2.2、§3.2.3、§5.2.13.1.16 和 §8.1.12 整理。
```

比較編號之前，先確認兩邊在同一個範圍。② 的編號要加上 domain，③ 的要加上 namespace。只有 ① 可以直接比。

0 的意思也不同，這是最容易出錯的地方：

| 編號 | 在哪個範圍內唯一 | 0 的意思 |
|---|---|---|
| ENDGID、NVMSETID | 整個 subsystem | 不是合法的編號 |
| Domain 編號 | 整個 subsystem | 沒有多個 domain |
| Media Unit、Channel 編號 | 一個 domain | 合法，就是第一個 |
| Placement Handle | 一個 namespace | 合法，就是第一個 |

有些編號的 0 表示「沒有」，有些就是「第一個」，寫程式或看記錄時要分開處理。

NSID 要不要加上 controller，看裝置的功能。要長期記住一個 namespace，用識別碼最可靠，見 [[Q340]]。
--- confuse
兩個 controller 的 NSID 1 一定是同一個 namespace | 支援 Namespace Management、ANA、NVM Set 或 Sanitize Namespace 時才有這個保證
編號 0 都代表沒有設定 | Media Unit 和 Placement Handle 的 0 是合法的
