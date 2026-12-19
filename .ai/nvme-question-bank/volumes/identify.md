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
--- figures
B §5.2.14 F336 338-339 | CNS 的定義，以及 NSID、CNTID、CSI 三欄的 Y 和 N | 每種資料要搭配哪些欄位
B §5.2.14 F333-334 337 | CNS、CNTID、CSI 欄位 | 這些欄位放在命令的哪裡
B §5.2.14 F337 340 | 命令集的編號 | CSI 可以填哪些命令集
B §5.2.14 337 | Figure 335 後面的說明文字 | 不支援時回哪個 Status
--- explain
Identify 像一個查詢櫃台，CNS 就是要填的「查詢項目」。每次只回一種資料，長度固定 4 KiB。

常用的項目可以依描述的對象分成幾類：

| 想知道什麼 | 查哪一種資料 | 還要指定什麼 |
|---|---|---|
| 這個 controller 的能力 | Identify Controller | 不用 |
| 某個 namespace 的屬性 | Identify Namespace | NSID |
| 有哪些 namespace 可以用 | Active Namespace ID list | NSID，代表從哪個編號之後開始列 |
| 某個命令集專用的資料 | I/O Command Set specific 的版本 | CSI，有些還要 NSID |
| subsystem 裡有哪些 controller | Controller List | CNTID，代表從哪個編號開始列 |
| 儲存空間怎麼分組 | NVM Set List、Endurance Group List、Domain List | 依各自的說明 |
| 虛擬化的 controller 關係 | Secondary Controller list | CNTID |

為什麼同一個 namespace 的屬性要分成好幾份？因為 NVMe 支援的命令集不只一種。和命令集無關的資料放在共用的一份，只有特定命令集才用得到的另外放，要用 CSI 說明是哪一種。Host 看不懂某個命令集時，仍然可以讀共用的那一份。

Figure 336 的表格值得學會怎麼讀。每一列的 Y 和 N 說明哪些欄位會用到；沒用到的欄位應該填 0。O/M 欄說明這一項是必備還是選配，選配的項目要先確認支援。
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
--- figures
B §5.2.14.2.1 F338 340 | SN、MN、FR | 裝置的身分和目前的韌體
B §5.2.14.2.1 F338 342 | MDTS、CNTLID、VER | 單筆命令的資料上限、controller 的編號和規格版本
B §5.2.14.2.1 F338 352-353 | OACS 的各個位元 | 支援哪些選配的 Admin 命令
B §5.2.14.2.1 F338 370-371 | ONCS 的各個位元 | 支援哪些選配的 I/O 命令
B §4.7.1 174 | 三種識別碼的說明 | 應該用什麼來辨認裝置
--- explain
這份資料有上百個欄位，不需要從頭背到尾。先分清楚一個欄位屬於哪一種，就知道該怎麼用：

| 種類 | 例子 | 用途 |
|---|---|---|
| 身分 | SN、MN、CNTLID | 認出是哪一個裝置、哪一個 controller |
| 目前狀態 | FR | 現在執行的是哪一版韌體 |
| 支不支援 | OACS、ONCS | 某個選配命令能不能用 |
| 數量和大小的上限 | MDTS、ACL、NN | 一次最多多少 |

**身分欄位**有一個容易用錯的地方。要辨認一個 NVM subsystem，規格建議用 NQN，不是只看序號。用 PCI Vendor ID、SN、MN 組合起來，是給還沒有 NQN 的舊裝置用的方法。CNTLID 只在同一個 subsystem 裡不重複，單獨拿來比較沒有意義。

**支不支援**用一個位元代表一種能力。OACS 管 Admin 命令，例如韌體更新、Format、自我測試；ONCS 管 I/O 命令。controller 支援好幾種命令集時，ONCS 回報的是合起來的結果，要知道個別命令集的情況，得查 [[Q50]] 提到的 log。

**MDTS** 用 2 的次方表示，單位是 controller 支援的最小 page。命令要求的資料超過這個上限，會得到 Invalid Field in Command，所以比較大的讀寫要由 Host 拆成好幾筆。
--- confuse
FR 是韌體檔案裡最新的版本 | FR 是目前正在執行的版本。已經下載但還沒啟用的，要看 Firmware Slot Information log
序號相同，就是同一個 controller | 同一個 subsystem 的所有 controller 序號都一樣，要用 CNTLID 區分
MDTS 是效能最好的傳輸大小 | 它只是上限，和效能無關
ONCS 的某個位元是 1，每個命令集都能用那個命令 | 支援好幾種命令集時，那是合起來的結果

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
--- figures
B §5.2.14.2.2 387 | 整節 | Active 清單的內容和排列方式
B §5.2.14.2.9 395 | 整節 | Allocated 清單的內容
B §3.2.1 F65-66 79 | Allocated、Active 的範圍 | 兩種分類的關係
B §5.2.14.2.3 387 | 描述 NID 的那一段 | 識別碼在 namespace 存在期間不會改變
B §4.7.1 174-175 | Namespace Unique Identifier | 哪些識別碼可以認出同一個 namespace
--- explain
用一個例子看最清楚。假設 subsystem 裡有三個 namespace，兩個 controller 各接了一部分：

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
text 500 84 "兩個 controller 看到的\nAllocated 清單相同：1、2、3" start
text 500 216 "3 已經建立，\n但還沒有接到任何 controller" start muted
caption 依 Base 2.4 §3.2.1 和 §5.2.14.2 的定義舉例。
```

Namespace 3 已經占用了空間，但從 Active 清單看不到它。只看 Active 清單，可能誤以為空間不見了。

Active 清單是每個 controller 自己的，所以兩個 controller 的結果可以不同。Allocated 清單描述整個 subsystem，支援 namespace 管理的 controller 必須提供，其他 controller 則是選配。

第三種資料是 Namespace Identification Descriptor list。它不列出 namespace，而是回答「這一個到底是誰」。識別碼在建立時就決定，在 namespace 存在期間不會改變；NSID 則可能在 namespace 刪除後給別人使用。所以要記住一個 namespace 時，應該記識別碼。
--- confuse
Active 表示正在讀寫 | 只表示已經接到這個 controller，和有沒有讀寫無關
不在 Active 清單，就是不存在 | 可能存在但沒有接到這裡，要看 Allocated 清單
NSID 相同，就是同一個 namespace | 原來的可能已經刪除，同一個編號換成了新的 namespace
清單一次就列完 | 一次最多 1,024 個，超過時要從最後一個編號繼續查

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
--- figures
B §5.2.13.1.6 F217 228-229 | CSUPP 和其他位元 | 命令支不支援，執行後可能影響什麼
B §5.2.13.1.6 227 | Figure 216 後面的說明文字 | 可能改變能力的命令，執行後應該重新查詢
B §5.2.14.2.1 F338 352-353 | OACS 的各個位元 | Identify 宣告的支援範圍
B §4.2.3 F103 147 | Invalid Command Opcode 和 Invalid Field in Command | 兩種失敗的差別
--- explain
同一個能力可能在好幾個地方出現，各自回答不同的問題：

| 看哪裡 | 回答的問題 |
|---|---|
| Identify 的 OACS、ONCS | 這一類選配功能有沒有？ |
| Commands Supported and Effects log | 這個 Opcode 支不支援？會影響什麼？ |
| 這次的 CQE | 這一筆成功了嗎？ |

所以「宣告支援」和「這次失敗」可以同時成立。判斷時由外往內看：

```draw 760 250 | 判斷順序：先看 Status 是不是 Invalid Command Opcode。是的話，和宣告支援矛盾，要核對有沒有查對 controller 和命令集。不是的話，檢查這次的欄位和當時的狀態。
box a 10 30 220 70 "Status 是\nInvalid Command Opcode？"
line 230 65 306 65 arrow accent
text 268 55 "是" middle
box b 310 30 440 70 "和宣告的支援矛盾\n先確認查的是同一個 controller、同一個命令集" accent
line 120 100 120 156 arrow accent
text 132 134 "否" start
box c 10 160 220 70 "命令認得，\n只是這次的條件不符合" soft
line 230 195 306 195 arrow accent
box d 310 160 440 70 "看是哪個欄位不合法，或當時的狀態不允許\n例如 namespace 沒有接上、媒體還沒準備好"
caption 依 Base 2.4 Figure 103 和 Figure 217 整理。
```

反過來的情況也會遇到：沒有宣告支援，命令卻成功了。這時同樣要先核對查詢的對象，特別是命令集。log 的內容會隨選用的命令集改變，沒有啟用的命令集會被當成不支援。如果對象都正確，仍然不一致，才可能是 controller 回報的內容有問題。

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
--- figures
B §5.2.2 F155 186 | Attached Namespace Attribute Changed | 哪些變動會有通知，哪些不會
B §5.2.13.1.5 226 | 整節 | 怎樣的 namespace 會列在清單裡
B §8.1.17 660 | 移除和刪除的說明 | NSID 會變成 inactive 還是 unallocated
B §5.2.13.1.6 F217 229 | NIC 和 NCC 位元 | 哪些命令可能改變 namespace
--- explain
先把操作和受影響的資料對起來：

| 做了什麼 | Active 清單 | Allocated 清單 | namespace 的屬性 |
|---|---|---|---|
| 建立 | 不變，還沒接上 | 多一個 | 新的 |
| 接到 controller | 多一個 | 不變 | 不變 |
| 從 controller 移除 | 少一個 | 不變 | 不變 |
| 刪除 | 原本接著的 controller 少一個 | 少一個 | 不再存在 |
| 重新格式化 | 不變 | 不變 | 可能改變，例如 LBA 大小 |

操作由別的 Host 或別的 controller 進行時，這個 Host 不會知道，所以需要通知：

```draw 760 170 | 通知的流程：namespace 變動，controller 送出非同步事件，Host 讀取 Changed Attached Namespace List 找出是哪幾個，再用 Identify 查新的內容。
box a 10 40 160 70 "namespace\n有變動"
line 170 75 196 75 arrow accent
box b 200 40 160 70 "非同步事件\n有東西變了" accent
line 360 75 386 75 arrow accent
box c 390 40 170 70 "Changed List\n是哪幾個"
line 560 75 586 75 arrow accent
box d 590 40 160 70 "Identify\n變成什麼" soft
text 280 140 "只是提醒" middle muted
text 475 140 "讀取後，記錄重新開始累積" middle muted
caption 依 Base 2.4 Figure 155 和 §5.2.13.1.5 整理。
```

清單記錄的是「上次讀取之後」的變動。一次最多列 1,024 個，超過時第一項會放一個特殊值，表示「太多了，列不完」，這時 Host 應該把所有 namespace 重新查一遍。

事件也有不送的時候。例如刪除 namespace 的命令就是從這個 controller 送的，規格不讓它再通知一次，因為下命令的 Host 已經知道了。所以沒有收到事件，不能證明沒有變動。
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
--- figures
B §5.2.14.2.1 F338 340 | FR 欄位 | 目前執行中的韌體版本
B §5.2.13.1.6 F217 229 | CCC 位元 | 更新韌體可能改變 CAP 回報的能力
B §3.11 135-137 | 啟用韌體的步驟 | 新韌體什麼時候才開始執行，失敗時會怎樣
B §3.11.1 137-138 | Modified UUID list | 新舊韌體的 UUID 清單可能不同
B §5.2.14.2.3 387 | 描述 NID 的那一段 | 識別碼在 namespace 存在期間不變
--- explain
可以把資料分成三種來源，來源沒有變，資料就不會變：

| 資料 | 由什麼決定 | 什麼時候可能改變 |
|---|---|---|
| FR、支援的命令、各種上限 | 執行中的韌體 | 啟用另一版韌體之後 |
| namespace 的清單和屬性 | namespace 的管理操作 | 建立、刪除、接上、移除、格式化之後 |
| namespace 的識別碼 | 建立 namespace 的那一刻 | 存在期間不變 |

更新韌體有一個常見的誤會：下載完成不等於開始使用。下載之後還要放進 slot，再經過重設或立即啟用，新韌體才會真的執行。所以 FR 沒有變，可能只是還沒走到最後一步。

如果新韌體載入失敗，controller 會退回先前的版本，並用非同步事件 Firmware Image Load Error 說明。這時 FR 會顯示退回之後的版本。

換韌體還可能影響一個不起眼的地方：UUID 清單。有些命令用「清單裡的第幾個」來指定廠商自訂的內容，清單順序變了，同一個號碼就可能指到別的東西。規格因此提醒廠商：新增的放在最後，不要的在原位置標成無效，不要讓同一個號碼換成別的東西。
--- confuse
下載新韌體之後，FR 就會改變 | 要等啟用完成。FR 說的是正在執行的版本
重設之後，所有 Identify 資料都要當成未知 | 能力通常不變，但重設可能同時啟用等待中的韌體，所以還是要看 FR
namespace 的識別碼會隨韌體更新改變 | 不會。它在 namespace 存在期間固定不變
韌體版本較新，功能一定比較多 | 以重新讀到的 Identify 和支援清單為準
