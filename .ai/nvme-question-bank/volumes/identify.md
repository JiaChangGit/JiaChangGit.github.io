slug: identify
zh: Identify：認識 controller 和 namespace
en: Identify: getting to know controllers and namespaces
intro-zh: 暫存器只能說明最基本的能力，其他資料要靠 Identify 命令查詢。這一冊先講怎麼選對要查的資料、怎麼看懂常用欄位，再講 namespace 的清單為什麼有好幾種。後半談三個實際會遇到的問題：宣告支援和實際行為不同怎麼看、namespace 變動後要重查什麼、更新韌體後哪些資料會變。
intro-en: Registers describe only the basics, and the Identify command supplies the rest. This volume covers choosing the right data, reading the common fields, and why several namespace lists exist. The second half covers three practical matters: declared support that does not match behaviour, what to read again after namespaces change, and what a firmware update can alter.

=== 44 46 47 48
zh: 一個 Identify 命令，怎麼查到這麼多種資料？
en: How does one Identify command return so many kinds of data?
--- zh
靠 CNS 欄位選擇。不同的 CNS 值回傳不同的資料，例如 controller 的能力、某個 namespace 的屬性，或 namespace 的清單。

這些資料描述的對象不同，所以有的 CNS 還要搭配 NSID 指定 namespace，有的要搭配 CSI 指定命令集。

不支援的 CNS 會得到 Invalid Field in Command。namespace 的命令集不支援那個 CNS，則是 Invalid I/O Command Set。
--- en
The CNS field selects it. Each CNS value returns different data, such as the controller's capabilities, the attributes of one namespace, or a list of namespaces.

The data describes different things, so some CNS values also need an NSID to name the namespace, and some need a CSI to name the command set.

An unsupported CNS gives Invalid Field in Command. If the namespace's command set does not support that CNS, the status is Invalid I/O Command Set.
--- answer
靠 CNS 欄位選擇。不同的 CNS 值回傳不同的資料，例如 controller 的能力、某個 namespace 的屬性，或各種清單。有的 CNS 還要搭配 NSID 指定 namespace，或搭配 CSI 指定命令集，Figure 336 列出每一種要填哪些欄位。

不支援的 CNS 會得到 Invalid Field in Command。namespace 的命令集不支援那個 CNS，則是 Invalid I/O Command Set。
--- figures
B §5.2.14 F336 338-339 | CNS 的定義，以及 NSID、CNTID、CSI 三欄的 Y 和 N | 每種資料要搭配哪些欄位
B §5.2.14 F333-334 337 | CNS、CNTID、CSI 欄位 | 這些欄位放在命令的哪裡
B §5.2.14 F337 340 | 命令集的編號 | CSI 可以填哪些命令集
B §5.2.14 337 | Figure 335 後面的說明文字 | 不支援時回哪個 Status
--- explain
想知道 SSD 上有哪些 namespace，翻到 Identify 命令，才發現它可以查幾十種資料。不必全部記住，先問自己想知道的是哪一種對象：

```draw 760 260 | Identify 命令用 CNS 選擇資料。想知道 controller 的能力，不用其他欄位；想知道某個 namespace 的屬性，要填 NSID，必要時加 CSI；想要清單，NSID 或 CNTID 代表從哪裡開始列。
box i 10 90 170 80 "Identify 命令\nCNS 選資料種類" soft
line 180 110 286 50 arrow accent
line 180 130 286 130 arrow accent
line 180 150 286 210 arrow accent
box a 290 20 230 60 "① controller 的能力"
box b 290 100 230 60 "② 某個 namespace 的屬性"
box c 290 180 230 60 "③ 清單：有哪些？"
text 540 55 "不用其他欄位" start muted
text 540 125 "NSID 指定是哪一個，\n有些還要 CSI" start muted
text 540 205 "NSID 或 CNTID 是起點，\n從那裡開始列" start muted
caption 依 Base 2.4 Figure 336 整理，只列出常用的三類。
```

① 最單純，每個 controller 只有一份。② 的同一個 namespace 可能有好幾份屬性：和命令集無關的放在共用的一份，只有特定命令集才用得到的另外放，用 CSI 說明是哪一種。③ 的 NSID 意思變了，它是起點，不是想查的對象。

常用的項目整理如下：

| 想知道什麼 | 查哪一種資料 | 還要指定什麼 |
|---|---|---|
| 這個 controller 的能力 | Identify Controller | 不用 |
| 某個 namespace 的屬性 | Identify Namespace | NSID |
| 有哪些 namespace 可以用 | Active Namespace ID list | NSID，代表從哪個編號之後開始列 |
| 某個命令集專用的資料 | I/O Command Set specific 的版本 | CSI，有些還要 NSID |
| subsystem 裡有哪些 controller | Controller List | CNTID，代表從哪個編號開始列 |
| 儲存空間怎麼分組 | NVM Set List、Endurance Group List、Domain List | 依各自的說明 |
| 虛擬化的 controller 關係 | Secondary Controller list | CNTID |

Figure 336 的 O/M 欄說明這一項是必備還是選配，選配的項目要先確認支援。
--- confuse
CNS 是 namespace 的編號 | CNS 選的是資料種類，NSID 才是 namespace 的編號
查清單時，NSID 填的是想查的 namespace | 這時 NSID 是起點，清單只列出比它大的編號，填 0 表示從頭列
沒用到的 CSI 可以隨便填 | 應該填 0。填了別的值，controller 可以回 Invalid Field in Command
清單沒填滿就是有錯 | 項目比較少時，後面會補 0

=== 49
zh: Identify Controller 的識別資訊和能力欄位怎麼看？
en: How are the identity and capability fields of Identify Controller read?
--- zh
識別資訊回答「這是誰」：SN 是序號，MN 是型號，FR 是目前執行中的韌體版本。能力欄位回答「能做什麼」：OACS 和 ONCS 列出選配的命令，MDTS 限制一筆命令最多傳多少資料。

很多功能是選配的，Host 要先看這些欄位，才知道哪些命令可以送。

MDTS 填 0 是沒有上限，不是不能傳資料。
--- en
Identity fields say what this is: SN is the serial number, MN the model, and FR the firmware revision now running. Capability fields say what it can do: OACS and ONCS list optional commands, and MDTS limits the data one command may transfer.

Many features are optional, so the host reads these fields before it knows which commands it can send.

MDTS of 0 means no limit, not that no data may be transferred.
--- answer
識別資訊回答「這是誰」：SN 是序號，MN 是型號，FR 是目前執行中的韌體版本。能力欄位回答「能做什麼」：OACS 和 ONCS 列出選配的命令，MDTS 限制一筆命令最多傳多少資料。

要辨認一個 NVM subsystem，規格建議用 NQN，不是只看序號。同一個 subsystem 裡的 controller 序號都相同，要靠 CNTLID 區分。
--- figures
B §5.2.14.2.1 F338 340 | SN、MN、FR | 裝置的身分和目前的韌體
B §5.2.14.2.1 F338 342 | MDTS、CNTLID、VER | 單筆命令的資料上限、controller 的編號和規格版本
B §5.2.14.2.1 F338 352-353 | OACS 的各個位元 | 支援哪些選配的 Admin 命令
B §5.2.14.2.1 F338 370-371 | ONCS 的各個位元 | 支援哪些選配的 I/O 命令
B §4.7.1 174 | 三種識別碼的說明 | 應該用什麼來辨認裝置
--- explain
同一批 SSD 裡，有一顆不能用自我測試。要回報問題，先得說清楚是哪一顆、跑哪一版韌體、宣告支援什麼，答案都在這份資料裡。它有上百個欄位，先分清楚一個欄位屬於哪一類，就知道該怎麼用：

```draw 760 200 | Identify Controller 的欄位分成四類：身分、目前狀態、支不支援、數量和大小的上限，每一類回答不同的問題。
box a 10 40 176 80 "① 身分\nSN、MN、CNTLID" soft
box b 198 40 176 80 "② 目前狀態\nFR"
box c 386 40 176 80 "③ 支不支援\nOACS、ONCS" soft
box d 574 40 176 80 "④ 上限\nMDTS、ACL、NN"
text 98 146 "是哪一個？" middle muted
text 286 146 "現在跑哪一版？" middle muted
text 474 146 "能不能用？" middle muted
text 662 146 "最多多少？" middle muted
caption 依 Base 2.4 Figure 338 整理，只列出常用的欄位。
```

① CNTLID 只在同一個 subsystem 裡不重複，單獨拿來比較沒有意義。用 PCI Vendor ID、SN、MN 組合起來辨認裝置，是給還沒有 NQN 的舊裝置用的方法。

② FR 會隨韌體更新改變，其他身分欄位不會，見 [[Q52]]。

③ 用一個位元代表一種能力。OACS 管 Admin 命令，例如韌體更新、Format、自我測試；ONCS 管 I/O 命令。支援好幾種命令集時，ONCS 是合起來的結果，個別的情況要查 [[Q50]] 提到的 log。

④ 要注意 0 的意思。MDTS 是 0 表示沒有上限；有上限時，資料超過會得到 Invalid Field in Command，比較大的讀寫要由 Host 拆成好幾筆。
--- confuse
FR 是韌體檔案裡最新的版本 | FR 是目前正在執行的版本。已經下載但還沒啟用的，要看 Firmware Slot Information log
序號相同，就是同一個 controller | 同一個 subsystem 的所有 controller 序號都一樣，要用 CNTLID 區分
MDTS 是效能最好的傳輸大小 | 它只是上限，和效能無關
ONCS 的某個位元是 1，每個命令集都能用那個命令 | 支援好幾種命令集時，那是合起來的結果

=== 339
zh: 怎麼知道 namespace 支援哪些 LBA 格式、現在用哪一種？
en: Which LBA formats does a namespace support, and which one is in use?
--- zh
查 Identify Namespace。裡面有一張格式清單，每一項寫著 LBA 有多大、附帶多少 metadata、效能相對如何；FLBAS 指出目前用的是哪一項。

清單只說可以選什麼。要換成別的格式，得執行 Format，原來的資料也會跟著消失。

清單裡 LBA 大小填 0 的項目，表示支援但目前不能用。
--- en
Read Identify Namespace. It holds a list of formats, each with the size of an LBA, the metadata that comes with it and its relative performance. FLBAS points to the one in use.

The list only says what can be chosen. Changing to another format takes a Format command, and the existing data is lost.

An entry whose LBA size is 0 is supported but not available at the moment.
--- answer
查 Identify Namespace。裡面有一張 LBA 格式清單，每一項寫著 LBA 有多大、附帶多少 metadata、效能相對如何；FLBAS 指出目前用的是哪一項。清單有幾項，看 NLBAF；另外還有一些屬性不共用的格式，數量寫在 NULBAF。

要換格式，得執行 Format NVM，原來的資料也會跟著消失。LBA 大小填 0 的項目，表示支援但目前不能用。
--- figures
N §4.1.5.1 F123 86 | NLBAF、FLBAS | 清單有幾項，目前用哪一項
N §4.1.5.1 F125 94 | LBADS、MS、RP | 每一種格式的大小、metadata 和相對效能
N §5.6 F192 161 | 清單的兩個部分 | 共用屬性和各自不同屬性的格式怎麼排列
N §5.6 F193 162 | CNS 對照表 | 各自不同的格式要用哪個 CNS 查
--- explain
應用程式要求 4 KiB 的 LBA，裝置回報的卻是 512 bytes。先確認它能不能換，再看現在用的是哪一種：

```draw 760 250 | LBA 格式清單。每一項寫著 LBA 大小、metadata 和相對效能。FLBAS 指到目前使用的第 0 項，第 2 項目前不能用。
text 10 30 "Identify Namespace 裡的格式清單" start strong
box a 10 50 230 90 "格式 0\n512 bytes，沒有 metadata\n效能：好" accent
box b 260 50 230 90 "格式 1\n4 KiB，沒有 metadata\n效能：最好"
box c 510 50 240 90 "格式 2\nLBA 大小是 0\n③ 目前不能用" dash
line 125 200 125 146 arrow accent
text 125 222 "① FLBAS：現在用這一種" middle accent
line 375 200 375 146 arrow
text 375 222 "② 可以換成這一種" middle
caption 依 NVM Command Set 1.3 Figure 123、Figure 125 和 §5.6 舉例，數值是假設的。
```

① FLBAS 是目前的狀態，清單是可以選的範圍，兩個要分開看。② 想換格式，就從清單裡挑一項，用 Format NVM 重新格式化。資料會跟著消失，所以先備份，見 [[Q118]]。

③ 這種項目表示裝置認得這個格式，只是目前不提供。

相對效能只有四個等級，說的是同一個裝置裡各種格式的比較，不能拿來和別的 SSD 比。

如果 Host 沒有宣告看得懂比較長的清單，controller 最多只能回報 16 種格式。這個設定在 Host Behavior Support，見 [[Q341]]。
--- confuse
清單列出的格式，現在都能用 | LBA 大小填 0 的項目目前不能用
LBA 越大，效能一定越好 | 要看每一項的相對效能欄位
改 FLBAS 就能換格式 | FLBAS 只是回報。要執行 Format NVM 才會改變
NLBAF 就是格式的數量 | 它填的是數量減 1，而且不包含 NULBAF 說的那些格式

=== 45
zh: Active 和 Allocated 的 namespace 清單差在哪裡？
en: How do the active and allocated namespace lists differ?
--- zh
Active 清單列出接到這個 controller、可以直接使用的 namespace。Allocated 清單列出整個 NVM subsystem 裡存在的 namespace，包括沒有接到這裡的。

namespace 的存在和連接是兩件事：先建立，再接到 controller。管理空間時要看全部，讀寫資料時只看接上的。

NSID 是編號，不是身分。要確認是不是同一個 namespace，要看它的識別碼（EUI64、NGUID 或 UUID）。
--- en
The active list holds the namespaces attached to this controller and ready to use. The allocated list holds every namespace that exists in the NVM subsystem, including those not attached here.

Existing and being attached are separate: a namespace is created first and attached to a controller afterwards. Managing space needs the full list, while reading and writing needs only the attached ones.

An NSID is a number, not an identity. To confirm that two are the same namespace, compare its identifier (EUI64, NGUID or UUID).
--- answer
Active 清單列出接到這個 controller、可以直接使用的 namespace。Allocated 清單列出整個 NVM subsystem 裡存在的 namespace，包括沒有接到這裡的。

所以各個 controller 的 Active 清單可以不同，Allocated 清單描述的則是整個 subsystem。namespace 的存在和連接是兩件事：先建立，再接到 controller。
--- figures
B §5.2.14.2.2 387 | 整節 | Active 清單的內容和排列方式
B §5.2.14.2.9 395 | 整節 | Allocated 清單的內容
B §3.2.1 F65-66 79 | Allocated、Active 的範圍 | 兩種分類的關係
B §5.2.14.2.3 387 | 描述 NID 的那一段 | 識別碼在 namespace 存在期間不會改變
B §4.7.1 174-175 | Namespace Unique Identifier | 哪些識別碼可以認出同一個 namespace
--- explain
新的 namespace 建立成功，可用容量也變少了，作業系統卻看不到它。先分清楚要看哪一份清單：

```draw 760 280 | NVM subsystem 裡有 namespace 1、2、3。Controller A 接了 1 和 2，Controller B 接了 2。Allocated 清單在兩邊都是 1、2、3；Active 清單在 A 是 1、2，在 B 是 2。
box ca 10 20 170 60 "Controller A\nActive：1、2" soft
box cb 10 190 170 60 "Controller B\nActive：2" soft
box s 290 10 180 260 ""
text 380 36 "NVM subsystem" middle strong
box n1 315 54 130 50 "Namespace 1"
box n2 315 124 130 50 "Namespace 2"
box n3 315 194 130 50 "Namespace 3" dash
line 184 44 311 76 accent
line 184 60 311 140 accent
line 184 216 311 156 accent
text 500 84 "① 兩個 controller 看到的\nAllocated 清單相同：1、2、3" start
text 500 216 "② 3 已經建立，\n但還沒有接到任何 controller" start muted
caption 依 Base 2.4 §3.2.1 和 §5.2.14.2 的定義舉例。
```

① Allocated 清單回答「subsystem 裡有哪些」，所以從哪個 controller 查都相同。支援 namespace 管理的 controller 必須提供，其他 controller 則是選配。

② Namespace 3 已經占用了空間，但還沒有接到任何 controller，Active 清單自然看不到它。這就是開頭那個問題的答案：還差一步 attach。

Active 清單回答「我現在能用哪些」，每個 controller 各有一份。圖中 A 是 1 和 2，B 只有 2，兩邊都對。

兩份清單都只列 NSID。要確認是不是同一個 namespace，得看它的識別碼，見 [[Q340]]。
--- confuse
Active 表示正在讀寫 | 只表示已經接到這個 controller，和有沒有讀寫無關
不在 Active 清單，就是不存在 | 可能存在但沒有接到這裡，要看 Allocated 清單
兩個 controller 的 Active 清單應該相同 | 可以不同，要看各自接了哪些 namespace
清單一次就列完 | 一次最多 1,024 個，超過時要從最後一個編號繼續查

=== 340
zh: UUID、NGUID、EUI64 和 NSID，認碟要用哪一個？
en: UUID, NGUID, EUI64 or NSID: which one identifies a disk?
--- zh
用 UUID、NGUID 或 EUI64，不要用 NSID。前三種在全世界都不重複，而且在 namespace 存在期間不會改變。

NSID 只是編號。namespace 刪除之後，同一個編號可以給新的 namespace 使用，裡面已經是不同的資料。

controller 至少要提供三種裡的一種，但不一定三種都有，所以要先看它回報了哪些。
--- en
Use the UUID, the NGUID or the EUI64, not the NSID. The first three are globally unique and stay fixed for as long as the namespace exists.

An NSID is only a number. After a namespace is deleted, the same number may go to a new one that holds different data.

A controller has to offer at least one of the three but not necessarily all, so check which ones it reports.
--- answer
用 UUID、NGUID 或 EUI64，不要用 NSID。前三種是全域唯一的識別碼，建立 namespace 時決定，在它存在期間不會改變，重設或格式化也一樣。

NSID 只是 controller 上的編號，namespace 刪除之後可以給別人使用。controller 至少要回報三種識別碼裡的一種，Host 記錄時要連同類型一起記下來。
--- figures
B §5.2.14.2.3 F342 387-388 | NIDT 的各個值 | 有哪些識別碼，哪些情況一定要提供
B §5.2.14.2.3 387 | 描述 NID 的那一段 | 識別碼在 namespace 存在期間不變
B §4.7.1 174-175 | Namespace Unique Identifier | 哪些識別碼可以認出同一個 namespace
--- explain
開機設定寫著「掛載 NSID 1」。管理者刪掉舊的 namespace 再建立新的，設定一個字都沒改，系統卻掛到了不同的資料：

```draw 760 220 | 時間軸：第一個 namespace 的 NSID 是 1，UUID 是甲。刪除之後建立新的 namespace，NSID 又是 1，UUID 是乙。NSID 相同，但不是同一個 namespace。
box a 10 40 240 80 "① 原本的 namespace\nNSID=1\nUUID=甲" soft
line 250 80 306 80 arrow
box b 310 50 140 60 "② 刪除" dash
line 450 80 506 80 arrow
box c 510 40 240 80 "③ 新建的 namespace\nNSID=1\nUUID=乙" accent
line 130 120 130 160 muted
line 130 160 630 160 muted
line 630 160 630 120 muted
text 380 184 "NSID 相同，資料卻不同" middle accent
caption 依 Base 2.4 §5.2.14.2.3 舉例，甲、乙代表兩個不同的識別碼。
```

① 和 ③ 的 NSID 一樣，只看編號完全分不出來。識別碼不同，才知道換過了。

三種識別碼都記在 Namespace Identification Descriptor list 裡，用 NIDT 說明是哪一種。EUI64 和 NGUID 在 Identify Namespace 裡也有一份，填 0 表示沒有提供。兩種都沒有時，規格要求一定要回報 UUID，所以至少會有一種可以用。

多條路徑連到同一個 namespace 時，也是靠它判斷：從兩個 controller 查到的識別碼相同，才是同一份資料。
--- confuse
NSID 相同，就是同一個 namespace | 原來的可能已經刪除，同一個編號換成了新的 namespace
格式化之後，識別碼會換新 | 不會。格式化清掉的是資料，識別碼要到 namespace 刪除才結束
三種識別碼都會有值 | 至少一種。先看 NIDT 回報了哪些
裝置的序號也可以用來認 namespace | 序號屬於整個 subsystem，裡面可能有很多個 namespace

=== 50 53 297 298
zh: Identify 說支援，實際卻失敗，是誰錯了？
en: Identify declares support but the command fails. What went wrong?
--- zh
不一定有誰錯。「支援」只表示 controller 認得並能處理這個命令，這一次能不能成功，還要看欄位、namespace 的狀態和其他條件。

先看 Status：Invalid Command Opcode 才和「支援」矛盾。其他 Status 說的是這一次為什麼沒做成，要照它的意思找原因。

要確認個別命令，看 Commands Supported and Effects log。它逐一列出每個 Opcode 支不支援，還有執行後可能改變什麼。
--- en
Perhaps nothing. Support means only that the controller knows the command and can process it. Whether this attempt succeeds also depends on its fields, the state of the namespace and other conditions.

Look at the status first. Only Invalid Command Opcode contradicts declared support. Any other status tells why this attempt failed, so follow its meaning.

For a single command, read the Commands Supported and Effects log. It lists for each Opcode whether it is supported and what it may change.
--- answer
不一定有誰錯。「支援」只表示 controller 認得並能處理這個命令，這一次能不能成功，還要看欄位、namespace 的狀態和其他條件。

先看 Status。Invalid Command Opcode 才和「支援」矛盾，這時先確認查的是同一個 controller、同一個命令集；其他 Status 說的是這一次為什麼沒做成。要確認個別命令，看 Commands Supported and Effects log。
--- figures
B §5.2.13.1.6 F217 228-229 | CSUPP 和其他位元 | 命令支不支援，執行後可能影響什麼
B §5.2.13.1.6 227 | Figure 216 後面的說明文字 | 可能改變能力的命令，執行後應該重新查詢
B §5.2.14.2.1 F338 352-353 | OACS 的各個位元 | Identify 宣告的支援範圍
B §4.2.3 F103 147 | Invalid Command Opcode 和 Invalid Field in Command | 兩種失敗的差別
--- explain
Identify 明明說支援 Format，送出去卻失敗。先不要急著說韌體回報錯誤，「宣告支援」和「這次失敗」可以同時成立：

```draw 760 250 | 判斷順序：先看 Status 是不是 Invalid Command Opcode。是的話，和宣告支援矛盾，要核對有沒有查對 controller 和命令集。不是的話，檢查這次的欄位和當時的狀態。
box a 10 30 220 70 "① Status 是\nInvalid Command Opcode？"
line 230 65 306 65 arrow accent
text 268 55 "是" middle
box b 310 30 440 70 "② 和宣告的支援矛盾\n先確認查的是同一個 controller、同一個命令集" accent
line 120 100 120 156 arrow accent
text 132 134 "否" start
box c 10 160 220 70 "③ 命令認得，\n只是這次的條件不符合" soft
line 230 195 306 195 arrow accent
box d 310 160 440 70 "看是哪個欄位不合法，或當時的狀態不允許\n例如 namespace 沒有接上、媒體還沒準備好"
caption 依 Base 2.4 Figure 103 和 Figure 217 整理。
```

① Status 已經把問題分成兩種。② 這種才和宣告矛盾，但要先核對查詢的對象，特別是命令集：log 的內容會隨選用的命令集改變，沒有啟用的命令集會被當成不支援。對象都正確，仍然不一致，才可能是 controller 回報的內容有問題。

③ 這種比較常見。命令沒有問題，是這次的參數或當時的狀態不合。

同一個能力會在好幾個地方出現，各自回答不同的問題：

| 看哪裡 | 回答的問題 |
|---|---|
| Identify 的 OACS、ONCS | 這一類選配功能有沒有？ |
| Commands Supported and Effects log | 這個 Opcode 支不支援？會影響什麼？ |
| 這次的 CQE | 這一筆成功了嗎？ |

Effects log 還有一個用途：告訴 Host 執行命令之後要重查什麼。例如某個命令標示「可能改變 namespace 的能力」，規格建議先暫停使用那個 namespace，等命令完成後再重新 Identify。
--- confuse
支援，就是任何時候都會成功 | 支援的是命令，不是每一種參數組合，也不是任何狀態
Effects log 說會改變，就一定會改變 | 它描述可能的影響，實際要看這次的參數
OACS 已經宣告，就不必看 Effects log | OACS 只分大類，個別 Opcode 和影響範圍要看 log
兩個 controller 在同一個 subsystem，支援的命令就相同 | 能力由每個 controller 各自回報

=== 51 304
zh: namespace 變動之後，要重新查哪些資料？
en: Which data must be read again after namespaces change?
--- zh
看改變的是什麼。接上或移除，影響 Active 清單；建立或刪除，影響 Allocated 清單；重新格式化，改變那個 namespace 自己的屬性。

Host 先前查到的只是當時的內容，不會自動更新。controller 可以用非同步事件提醒，再用 Changed Attached Namespace List 說明是哪幾個。

收到事件只表示「有東西變了」。改成什麼，要重新 Identify 才知道。
--- en
It depends on what changed. Attaching or detaching affects the active list, creating or deleting affects the allocated list, and formatting changes the namespace's own attributes.

What the host read earlier is a snapshot and does not update itself. The controller can send an asynchronous event and then name the namespaces in the Changed Attached Namespace List.

An event says only that something changed. Reading Identify again shows what it became.
--- answer
看改變的是什麼。接上或移除，影響 Active 清單；建立或刪除，影響 Allocated 清單；重新格式化，改變那個 namespace 自己的屬性。

Host 先前查到的資料不會自動更新。controller 可以用非同步事件提醒，再用 Changed Attached Namespace List 說明是哪幾個。沒有收到事件，不能證明沒有變動。
--- figures
B §5.2.2 F155 186 | Attached Namespace Attribute Changed | 哪些變動會有通知，哪些不會
B §5.2.13.1.5 226 | 整節 | 怎樣的 namespace 會列在清單裡
B §8.1.17 660 | 移除和刪除的說明 | NSID 會變成 inactive 還是 unallocated
B §5.2.13.1.6 F217 229 | NIC 和 NCC 位元 | 哪些命令可能改變 namespace
--- explain
另一台 Host 剛刪掉一個 namespace，這一台還拿著舊的清單在讀寫。操作由別人進行時，這台 Host 不會知道，所以需要通知：

```draw 760 170 | 通知的流程：namespace 變動，controller 送出非同步事件，Host 讀取 Changed Attached Namespace List 找出是哪幾個，再用 Identify 查新的內容。
box a 10 40 160 70 "① namespace\n有變動"
line 170 75 196 75 arrow accent
box b 200 40 160 70 "② 非同步事件\n有東西變了" accent
line 360 75 386 75 arrow accent
box c 390 40 170 70 "③ Changed List\n是哪幾個"
line 560 75 586 75 arrow accent
box d 590 40 160 70 "④ Identify\n變成什麼" soft
text 280 140 "只是提醒" middle muted
text 475 140 "讀取後，記錄重新開始累積" middle muted
caption 依 Base 2.4 Figure 155 和 §5.2.13.1.5 整理。
```

① 到 ② 只是提醒有東西變了。③ 清單列出「上次讀取之後」變動過的 NSID，一次最多 1,024 個；超過時第一項會放一個特殊值，表示列不完，這時應該把所有 namespace 重新查一遍。④ 改成什麼，要重新 Identify 才知道。

不同的操作，影響的資料不同：

| 做了什麼 | Active 清單 | Allocated 清單 | namespace 的屬性 |
|---|---|---|---|
| 建立 | 不變，還沒接上 | 多一個 | 新的 |
| 接到 controller | 多一個 | 不變 | 不變 |
| 從 controller 移除 | 少一個 | 不變 | 不變 |
| 刪除 | 原本接著的 controller 少一個 | 少一個 | 不再存在 |
| 重新格式化 | 不變 | 不變 | 可能改變，例如 LBA 大小 |

事件也有不送的時候。例如刪除 namespace 的命令就是從這個 controller 送的，規格不讓它再通知一次，因為下命令的 Host 已經知道了。
--- confuse
建立 namespace 之後就能直接讀寫 | 還要接到 controller，才會出現在 Active 清單
移除就是刪除 | 移除只是不再接到這個 controller，資料還在
沒收到事件，就是沒有變動 | Host 可能沒有開啟通知、沒有等待中的 AER，或屬於規格不通知的情況
Changed List 會寫出改了什麼 | 它只列出 NSID，內容要重新 Identify

=== 52
zh: 更新韌體或重設之後，哪些 Identify 資料會改變？
en: Which Identify data changes after a firmware update or a reset?
--- zh
新韌體成功啟用之後，FR 會變成新的版本，支援的功能和上限也可能跟著改變。單純重設或重新上電，這些能力通常不會變。

能力是由韌體實作的，所以換了韌體，就應該把 Identify、CAP 和各種支援清單重新讀一次。

namespace 的識別碼不會因為重設改變。它從建立到刪除都固定。
--- en
After new firmware is activated successfully, FR shows the new revision, and supported features and limits may change too. A plain reset or power cycle does not normally change these capabilities.

Firmware implements the capabilities, so after it changes the host should read Identify, CAP and the support lists again.

A reset does not change a namespace's identifier. It stays fixed from creation to deletion.
--- answer
新韌體成功啟用之後，FR 會變成新的版本，支援的功能和上限也可能跟著改變，所以應該把 Identify、CAP 和各種支援清單重新讀一次。單純重設或重新上電，這些能力通常不會變。

namespace 的識別碼從建立到刪除都固定，不受韌體更新和重設影響。
--- figures
B §5.2.14.2.1 F338 340 | FR 欄位 | 目前執行中的韌體版本
B §5.2.13.1.6 F217 229 | CCC 位元 | 更新韌體可能改變 CAP 回報的能力
B §3.11 135-137 | 啟用韌體的步驟 | 新韌體什麼時候才開始執行，失敗時會怎樣
B §3.11.1 137-138 | Modified UUID list | 新舊韌體的 UUID 清單可能不同
B §5.2.14.2.3 387 | 描述 NID 的那一段 | 識別碼在 namespace 存在期間不變
--- explain
更新韌體之後，管理工具顯示的版本還是舊的。更新要走完四步，FR 到最後一步才會變：

```draw 760 170 | 韌體更新的四個步驟：下載、放進 slot、啟用、執行中。前三步 FR 都還是舊版本，新韌體開始執行之後 FR 才改變。
box a 10 40 160 64 "① 下載"
line 170 72 196 72 arrow accent
box b 200 40 160 64 "② 放進 slot"
line 360 72 386 72 arrow accent
box c 390 40 160 64 "③ 啟用\n重設或立即啟用"
line 550 72 576 72 arrow accent
box d 580 40 170 64 "④ 新韌體執行中" soft
text 280 138 "FR 還是舊版本" middle muted
text 665 138 "FR 變成新版本" middle accent
caption 依 Base 2.4 §3.11 和 Figure 338 整理。
```

所以 FR 沒有變，可能只是停在 ① 或 ②。另一種可能是 ③ 失敗：controller 載入不了新韌體時會退回先前的版本，並用非同步事件 Firmware Image Load Error 說明，這時 FR 顯示的是退回之後的版本。

走到 ④ 之後，哪些資料要重讀？看它由什麼決定：

| 資料 | 由什麼決定 | 什麼時候可能改變 |
|---|---|---|
| FR、支援的命令、各種上限 | 執行中的韌體 | 啟用另一版韌體之後 |
| namespace 的清單和屬性 | namespace 的管理操作 | 建立、刪除、接上、移除、格式化之後 |
| namespace 的識別碼 | 建立 namespace 的那一刻 | 存在期間不變 |

換韌體還可能影響一個不起眼的地方：UUID 清單。有些命令用「清單裡的第幾個」來指定廠商自訂的內容，清單順序變了，同一個號碼就可能指到別的東西。規格因此提醒廠商，新增的放在最後，不要的在原位置標成無效。
--- confuse
下載新韌體之後，FR 就會改變 | 要等啟用完成。FR 說的是正在執行的版本
重設之後，所有 Identify 資料都要當成未知 | 能力通常不變，但重設可能同時啟用等待中的韌體，所以還是要看 FR
namespace 的識別碼會隨韌體更新改變 | 不會。它在 namespace 存在期間固定不變
韌體版本較新，功能一定比較多 | 以重新讀到的 Identify 和支援清單為準
