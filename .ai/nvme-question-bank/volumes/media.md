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
--- figures
B §3.8.1 125 | 第四段到第八段 | 容量怎麼一層一層分配
B §3.8.2.2 F87 127 | 整張圖 | Set、Group 和 Media Unit 怎麼對應
B §8.1.4.2 596 | 第一段 | Media Unit 代表什麼
--- explain
左邊是邏輯上的分組，右邊是實際的零件，兩邊用歸屬關係連起來：

```draw 760 250 | 左邊由外到內是 Domain、Endurance Group、NVM Set、namespace。右邊是四個 Media Unit，其中兩個屬於這個 NVM Set。
box d 10 20 400 210 ""
text 24 42 "Domain" start
box g 30 54 360 162 "" 
text 44 76 "Endurance Group" start
box s 50 88 320 114 "" soft
text 64 110 "NVM Set" start
box n 70 124 130 60 "namespace 1"
box m 216 124 130 60 "namespace 2"
box u1 560 30 180 40 "Media Unit 0" accent
box u2 560 82 180 40 "Media Unit 1" accent
box u3 560 134 180 40 "Media Unit 2" dash
box u4 560 186 180 40 "Media Unit 3" dash
line 374 130 556 52 arrow accent
line 374 150 556 104 arrow accent
text 470 190 "這個 Set 用到\n這兩個零件" middle accent
caption 示意圖，依 Base 2.4 §3.8 和 §8.1.4.2 繪製。
```

邏輯的分組決定容量和磨損怎麼算，零件的分配決定讀寫會不會互相搶。兩個 Set 用不同的 Media Unit，互相干擾就比較少。
--- confuse
一個 Media Unit 就是一個 namespace 的空間 | namespace 分散在 Set 用到的所有零件上
每個裝置都有這四層 | 每一種都是選配的，沒有支援時編號是 0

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
--- figures
B §3.2.5.1 85-86 | 第一段和 division 的說明 | Domain 是什麼，分開之後會怎樣
B §3.2.5.4 88 | 兩個使用的例子 | 怎麼用 domain 編號判斷會不會一起故障
B §5.2.14.2.15 F351 397 | TDC 和 UDC 欄位 | 每個 domain 有多少容量
--- explain
最實際的用途是放備份。兩份資料如果放在同一個 domain，這個 domain 故障就兩份一起不見。

每個 Endurance Group 的資料裡都寫著它屬於哪個 domain，Identify Controller 也寫著 controller 屬於哪個 domain。比對編號，就知道兩份資料會不會同時受影響。
--- confuse
分成兩個 namespace 存放，就有備援效果 | 同一個 domain 的可能一起故障
有多個 controller，就有多個 domain | 一個 domain 裡可以有好幾個 controller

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
--- figures
B §3.2.4 F70 84-85 | 整張圖和前面的說明 | Reclaim Group、Reclaim Unit 和 RU Handle 的關係
B §8.1.12.1 647 | 第一段 | FDP 的目的和範圍
--- explain
像分類垃圾桶。容易壞的和可以放很久的分開丟，倒垃圾的時候就能整桶處理：

```draw 760 210 | 上排兩個 RU Handle，各自指向目前正在寫的 Reclaim Unit。短期資料寫進第一個，長期資料寫進第二個。寫滿後，指標改指向空的一塊。
text 10 42 "短期資料" start
line 90 37 146 37 arrow
box h0 150 14 150 46 "RU Handle 0" soft
text 10 142 "長期資料" start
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

同一塊在同一時間，只會被一個 RU Handle 指到。Reclaim Group 則是把很多塊分成幾區，Host 可以選擇寫到哪一區。
--- confuse
RU Handle 就是某一塊固定的空間 | 它是指標，指到的那一塊會改變
開啟 FDP 就會自動減少寫入 | 要 Host 把資料分得好才有效果

=== 271
zh: 寫入時，怎麼說「這筆放那一堆」？
en: How does a write say which pile it belongs to?
--- zh
在寫入命令附上 Placement Identifier，裡面是 Reclaim Group 和 Placement Handle。沒有附的話，就用 Placement Handle 0，Reclaim Group 由 controller 選。

Placement Handle 是這個 namespace 自己的編號，建立 namespace 時才對應到真正的 RU Handle。

填錯編號，寫入不會因此失敗。controller 會自己選一個地方，並且可以留下一筆 FDP 事件。
--- en
Attach a Placement Identifier, which holds a Reclaim Group and a Placement Handle. Without one, Placement Handle 0 is used and the controller picks the Reclaim Group.

A Placement Handle is a number private to the namespace. It is tied to a real Reclaim Unit Handle when the namespace is created.

A wrong number does not make the write fail. The controller picks a place itself and may leave an FDP event.
--- figures
B §8.1.12.1 F730 649 | 整張圖 | 每個 namespace 的 Placement Handle 對到哪個 RU Handle
B §8.1.12.1 648 | 編號無效時的說明 | 填錯時寫到哪裡、留下什麼
N §4.1.6 110-111 | Placement Handle List 的說明 | 建立 namespace 時怎麼對應
--- explain
多一層編號的理由是讓各個 namespace 不用管別人。namespace A 的 0 號，和 namespace B 的 0 號，可以對應到不同的 RU Handle，也可以故意共用同一個。

因為填錯也會成功，只看命令結果，看不出資料有沒有分對堆。要開啟 FDP 事件，或看 FDP 的統計資料，才能確認。
--- confuse
Placement Handle 和 RU Handle 是同一個編號 | 前者屬於 namespace，建立時才對應到後者
Placement Identifier 填錯會得到錯誤 | 寫入照樣進行，由 controller 選位置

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
--- figures
B §5.2.13.1.16 F264 272-273 | ENDGID、NVMSETID、AVSP、PUSED | 一個零件屬於誰、磨損多少
B §5.2.13.1.16 F264 272-273 | AVSP 和 PUSED 說明的最後一句 | 和 Endurance Group 的數字沒有規定關係
--- explain
規格把話說得很清楚，Media Unit 的備用空間和磨損，跟 Endurance Group 裡同名的數字有什麼關係，不在規格範圍內。不能拿平均值去驗證韌體對不對。

這份 log 真正的用途是規劃。看哪些零件屬於哪個 Set、接在哪個 Channel 上，就知道兩個 Set 會不會搶同一條路。

如果每一筆的 ENDGID 和 NVMSETID 都是 0，先看開頭的 SELC。它是 0 表示還沒選擇配置，所以本來就沒有歸屬可以回報。
--- confuse
所有 Media Unit 的 PUSED 平均，應該等於 Endurance Group 的 PUSED | 規格沒有規定這個關係
某個零件的 PUSED 到 100，資料就有危險 | 它是估計值，要看整組的警告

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
--- figures
B §5.2.13.1.3 F213 221-222 | CW 和 EGCWS 欄位 | 整個裝置和各組的警告
B §5.2.13.1.10 F225 238 | EGCW 欄位 | 某一組的警告
B §5.2.13.1.14 F243 255 | 兩種 Critical Warning 事件 | 事後可以查到的紀錄
--- explain
| 範圍 | 目前的狀態 | 會主動通知嗎 |
|---|---|---|
| 整個 controller | SMART 的 Critical Warning | 可以，見 [[Q196]] |
| 一個 Endurance Group | Endurance Group Information | 可以，見 [[Q261]] |
| 一個 Media Unit | Media Unit Status | 沒有，要自己讀 |

每一組都出現同一種警告時，SMART 也必須設定對應的位元。只有一組出現時，SMART 用另一個彙整欄位 EGCWS 轉達。
--- confuse
磨損變化會一直發事件 | 只有低於門檻或狀態改變才會
沒收到事件，媒體就沒有問題 | 可能沒有開啟，或問題在沒有通知的範圍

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
--- figures
B §3.2.2 80 | NVM Set Identifier 的段落 | NVMSETID 在整個 subsystem 唯一
B §3.2.3 82 | Endurance Group Identifier 的段落 | ENDGID 在整個 subsystem 唯一
B §5.2.13.1.16 270-271 | Media Unit Identifier 和 Channel Identifier 的說明 | 這兩種只在 domain 裡唯一
B §3.2.1.6 79 | NSID and Namespace Usage | NSID 什麼時候才保證唯一
--- explain
| 編號 | 在哪個範圍內唯一 | 0 的意思 |
|---|---|---|
| ENDGID、NVMSETID | 整個 subsystem | 不是合法的編號 |
| Domain 編號 | 整個 subsystem | 沒有多個 domain |
| Media Unit、Channel 編號 | 一個 domain | 合法，就是第一個 |
| Placement Handle | 一個 namespace | 合法，就是第一個 |

最容易出錯的是 0。有些編號的 0 表示「沒有」，有些就是「第一個」，寫程式或看記錄時要分開處理。
--- confuse
兩個 controller 的 NSID 1 一定是同一個 namespace | 支援 Namespace Management、ANA、NVM Set 或 Sanitize Namespace 時才有這個保證
編號 0 都代表沒有設定 | Media Unit 和 Placement Handle 的 0 是合法的
