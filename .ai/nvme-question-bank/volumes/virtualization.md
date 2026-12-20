slug: virtualization
zh: 多個 controller 與虛擬化
en: Multiple controllers and virtualization
intro-zh: 一個 NVM subsystem 裡可以有好幾個 controller，用途有兩種：給 Host 多條路徑，或是分給多台虛擬機各自使用。這一冊先說明 primary 和 secondary controller 的關係、資源怎麼分、secondary 什麼時候能用、重設之後資源還在不在。後半談多條路徑：一個 controller 重設時，其他路徑會不會受影響，以及有好幾條路徑時，怎麼用 ANA 判斷該走哪一條。
intro-en: An NVM subsystem can hold several controllers, either to give a host several paths or to hand parts of the device to separate virtual machines. This volume first covers how primary and secondary controllers relate, how resources are divided, when a secondary controller is usable, and whether the resources survive a reset. The second half covers multiple paths: whether other paths are affected when one controller is reset, and how ANA tells which path to use.

=== 246
zh: Primary 和 secondary controller 是什麼關係？
en: How do primary and secondary controllers relate?
--- zh
Primary controller 是支援 Virtualization Management 命令的 controller，一個 subsystem 可以有好幾個。Secondary controller 要靠 primary 分配資源。Host 對 primary 讀 Secondary Controller List，就看得到它底下有哪些 secondary。

每個 secondary 必須和它的 primary 在同一個 domain。有 SR-IOV 時，PF 都是 primary，VF 都是 secondary。

規格建議只有 primary 支援特權動作，這是建議，不是必須。
--- en
A primary controller is one that supports the Virtualization Management command, and a subsystem may have several. A secondary controller depends on a primary for its resources. Reading the Secondary Controller List from a primary shows which secondaries belong to it.

Each secondary must be in the same domain as its primary. With SR-IOV, every PF is a primary and every VF is a secondary.

The specification recommends that only primaries support privileged actions. That is a recommendation, not a requirement.
--- figures
B §1.5.85 13 | primary controller 的定義 | 哪種 controller 算 primary
B §1.5.95 13 | secondary controller 的定義 | secondary 依賴 primary 什麼
B §8.2.7 754 | 第一段 | 怎麼找到 primary 底下的 secondary，domain 的限制
B §8.2.7 755 | 「建議只有 primary 支援特權動作」那一句 | 為什麼 secondary 的功能要比較少
B §5.2.14.3.2 F361-362 403-404 | PCID、SCID 和 SCS | Secondary Controller List 的每一項說明什麼
B §5.2.14.2.1 F338 352 | OACS 的 VMS 位元 | controller 支不支援 Virtualization Management
B §8.2.7 756 | SR-IOV 那一段 | PF 和 VF 各是 primary 還是 secondary
--- explain
一顆 SSD 要分給幾台虛擬機，得先分清楚誰管資源、誰只是拿來用。Primary controller 管資源，secondary controller 向它取得資源。管理用的命令是 Virtualization Management，由 primary 支援，Host 把它送給 primary。

```draw 760 250 | 一個 primary controller 和三個 secondary controller。Virtualization Management 命令送到 primary，由它分配資源給 secondary。三者在同一個 domain。
box d 8 10 744 230 ""
text 380 34 "同一個 domain" middle muted
box p 40 90 190 80 "Primary controller\n管理資源" accent
box s1 450 52 280 40 "Secondary controller 1" soft
box s2 450 106 280 40 "Secondary controller 2" soft
box s3 450 160 280 40 "Secondary controller 3" soft
line 230 120 446 72 arrow accent
line 230 130 446 126 arrow accent
line 230 140 446 180 arrow accent
text 340 222 "分配資源（Virtualization Management）" middle muted
caption 依 Base 2.4 §8.2.7 繪製。secondary 的數量只是示意。
```

Host 用 Identify 對 primary 讀 Secondary Controller List，就可以知道它底下有哪些 secondary。清單裡每一項有 secondary 自己的識別碼、primary 的識別碼、目前的狀態，以及分到多少資源。就算某個 secondary 因為 SR-IOV 的設定而處在 Offline，也會列在清單裡。

有 SR-IOV 的時候，對應很直接：

| SR-IOV | 在 NVMe 裡的角色 |
|---|---|
| Physical Function（PF） | primary controller |
| Virtual Function（VF） | 對應 PF 的 secondary controller |

規格建議只有 primary 支援特權動作，這樣使用 secondary 的 Host 即使不受信任，也不會影響整個 subsystem 的狀態。
--- confuse
Secondary controller 可以自己決定要多少資源 | 資源由 primary 用 Virtualization Management 分配
Virtualization Management 可以送給任何 controller | 是 primary 支援的命令，要送給 primary
Offline 的 secondary 不會出現在清單裡 | 清單包含所有 secondary，Offline 的也在
Secondary 可以屬於別的 domain 的 primary | 規格寫的是必須在同一個 domain

=== 254
zh: 要把 queue 和中斷分給 secondary controller，資源怎麼分？
en: How are queues and interrupts divided among secondary controllers?
--- zh
資源分兩種類型：VQ 是一組 SQ 和 CQ，VI 是一個中斷 vector。可以分的叫 Flexible，由 primary 用 Virtualization Management 分給 secondary。固定屬於某個 controller 的叫 Private，不能調。

分的時候 secondary 必須是 Offline。可分的總數和每個 secondary 的上限，看 Primary Controller Capabilities。

如果支援這兩種資源，要上線至少要有兩個 VQ，和 vector 0 的 VI。
--- en
There are two types: VQ is one SQ and CQ pair, and VI is one interrupt vector. The assignable ones are Flexible, and the primary hands them to secondaries with Virtualization Management. Those fixed to one controller are Private and cannot be moved.

The secondary must be Offline while this is done. The total and the per-secondary limit are in Primary Controller Capabilities.

When these resources are supported, going Online needs at least two VQs and the VI for vector 0.
--- figures
B §8.2.7 754-755 | Flexible 和 Private 的說明 | 哪些資源可以調，secondary 的資源怎麼排
B §8.2.7 755 | 第一個列表 | Primary Controller Capabilities 告訴 Host 哪些數字
B §8.2.7 756-757 | VQ 和 VI 兩小節 | 兩種資源各管什麼，最少要分多少
B §5.2.14.3.1 F360 402-403 | CRT、VQFRT、VQFRSM、VQGRAN 等欄位 | 總數、上限、建議的分配單位
B §5.3.6 F587-588 533-534 | ACT、RT、NR 欄位 | 分配這件事怎麼下命令
B §5.3.6 F589 535 | 四個 Status | 分配失敗時，每一種的意思
B §5.3.6 F590 535 | NRM 欄位 | 實際分配了多少
--- explain
要給一台虛擬機 4 組 queue 和幾個中斷，先問兩件事：這顆裝置支援這種資源嗎？總共有多少可以分？答案都在 Primary Controller Capabilities（用 Identify 對 primary 讀）。CRT 說明支援 VQ 還是 VI，其他欄位說明可分的總數、已經分給 secondary 和 primary 的數量、單一 secondary 的上限，以及建議的分配單位。

```draw 760 150 | 一種資源的 Flexible 總數，分成分給 primary、分給 secondary 和還沒分配三部分。Private 資源不在這個總數裡。
box a 30 30 700 44 "Flexible 資源的總數"
box b 30 90 210 44 "分給 primary" soft
box c 244 90 280 44 "分給各個 secondary" accent
box d 528 90 202 44 "還沒分配" dash
caption 示意圖，依 Base 2.4 §8.2.7 和 Figure 360 的欄位整理。長度不代表實際比例。
```

secondary 的資源有幾條限制。一種資源要嘛全部是 Private，要嘛全部是 Flexible。分到的資源編號一定從 0 開始、連續沒有缺口。Primary 則可以兩者混用，Private 的在編號前段。一份 Flexible 資源同一時間最多分給一個 controller。

下命令之後，失敗的原因看 Status：

| Status | 意思 |
|---|---|
| Invalid Secondary Controller State | 指定的 secondary 不是 Offline，無法分配 |
| Invalid Number of Controller Resources | 要的數量超過 Flexible 總數，或超過單一 secondary 的上限 |
| Invalid Resource Identifier | 要的範圍不存在、是 Private，或已經被別人使用 |
| Invalid Controller Identifier | 指定的不是這個 primary 底下的 secondary |

成功時，回覆的 Dword 0 說明實際調整了多少。這個數字可能比要求的小，也可能比要求的大，所以不能假設分到的剛好等於送出的數量。
--- confuse
Private 資源也可以用 Virtualization Management 調整 | 不支援，Private 是固定的
Secondary 分到的 queue 編號可以有空洞 | 一定從 0 開始，連續沒有缺口
命令要求幾個，就會分到幾個 | Dword 0 的 NRM 才是實際調整的數量，可能更多或更少
Secondary 運作時也可以增減資源 | 增減要在 Offline 時做

=== 253
zh: Secondary controller 什麼時候能用？Online 和 Offline 差在哪？
en: When can a secondary controller be used, and how do Online and Offline differ?
--- zh
Online 時，Host 可以使用 secondary，也可以啟用它。Offline 時不能使用，CSTS.CFS 必須是 1，除了 CSTS 之外，其他 controller 屬性都沒有定義。用 Virtualization Management 切換。

可以這樣理解，資源只能在 Offline 時分配，所以流程是 Offline、分配、重設、Online。

Primary 被停用、重設或關機時，secondary 會自動變成 Offline。
--- en
When Online, the host can use the secondary controller and enable it. When Offline, it cannot be used, CSTS.CFS must be 1, and every controller property other than CSTS is undefined. Virtualization Management switches between them.

One way to see it: resources can be assigned only while Offline, so the flow is Offline, assign, reset, Online.

When the primary is disabled, reset or shut down, the secondary becomes Offline on its own.
--- figures
B §8.2.7 757 | Online 和 Offline 的定義 | 兩種狀態各代表什麼，CSTS.CFS 是多少
B §8.2.7 757 | 讓 secondary 上線的四個步驟 | 建議的順序
B §8.2.7 758 | 第一段 | 哪些情況會讓 secondary 自動變 Offline
B §5.3.6 F587 534 | Offline、Assign、Online 三個動作 | 每個動作在什麼狀態可以做，失敗的 Status
B §5.2.14.3.2 F362 404 | SCS 欄位 | Host 怎麼知道現在是哪個狀態
--- explain
Host 打開一台虛擬機，發現分到的 NVMe controller 的 CSTS.CFS 是 1，以為壞了。先讀 primary 的 Secondary Controller List，看這個 secondary 的 OLS 位元。是 0，就是 Offline。這時 CFS 本來就必須是 1。一般 controller 的 CFS=1 要怎麼處理，見 [[Q6]]。

兩個狀態的差別：

| | Online | Offline |
|---|---|---|
| Host 可以使用 | 可以 | 不可以 |
| 可以啟用（CC.EN、CSTS.RDY） | 可以 | 不可以 |
| CSTS.CFS | 沒有特別規定 | 必須是 1 |
| 其他 controller 屬性 | 沒有特別限制 | 沒有定義 |
| 分配、移除資源 | 不可以 | 可以 |

```draw 760 190 | secondary controller 的兩個狀態。Offline 經 Virtualization Management 的 Online 動作變成 Online，前提是資源已經齊全且 primary 已啟用。Online 經 Offline 動作，或 primary 停用、重設、關機而變成 Offline。
box a 40 60 200 64 "Offline\n資源在這裡調整" soft
box b 520 60 200 64 "Online\nHost 可以使用" accent
line 240 76 516 76 arrow accent
text 378 62 "Online 動作" middle
line 516 108 240 108 arrow
text 378 134 "Offline 動作，或 primary 停用、重設、關機" middle muted
text 378 40 "資源齊全，primary 已啟用" middle muted
caption 依 Base 2.4 §8.2.7 和 §5.3.6 整理。
```

要上線，資源要先分配好，所以順序是：先設成 Offline，分配 VQ 和 VI，做一次 Controller Level Reset，最後設成 Online。這個順序是規格建議的流程，目的是讓 Host 讀到 secondary 正確的能力。如果資源沒有分到最低數量，或 primary 還沒啟用，要求 Online 會失敗。對已經是 Online 或 Offline 的 secondary 再送同樣的動作，不算錯誤。
--- confuse
Offline 的 secondary 一定是壞了 | Offline 時 CFS 必須是 1，這是狀態的定義
Primary 重設，secondary 不受影響 | Primary 停用、重設或關機時，secondary 會自動變 Offline
Online 的時候也可以調整資源 | 規格要求資源只在 Offline 時分配
重複要求 Offline，會得到錯誤 | 規格寫明這不算錯誤

=== 255
zh: 重設或斷電之後，分配好的資源還在嗎？
en: After a reset or power cycle, are the assigned resources still there?
--- zh
Primary 自己的 Flexible 資源，規格寫明跨過斷電和重設都會保留。但新的分配要等下一次 Controller Level Reset 才生效，而且 Controller Reset（清除 CC.EN）不算。

Secondary 要看狀態。照規格字面，Online 變成 Offline 時，Flexible 資源都會移除。

Secondary 的資源在斷電之後有沒有保留，規格這幾節沒有寫。
--- en
For the primary's own Flexible resources, the specification says they persist across power cycles and resets. A new allocation, though, takes effect only at the next Controller Level Reset, and a Controller Reset (clearing CC.EN) does not count.

For a secondary, it depends on its state. Read literally, when it goes from Online to Offline, all its Flexible resources are removed.

Whether a secondary's resources survive a power cycle is not stated in these sections.
--- figures
B §5.3.6 F587 534 | Primary Controller Flexible Allocation 那一列 | 分配的值保留多久，什麼時候生效
B §8.2.7 757 | Online 和 Offline 兩項後面的第一段 | Online 變 Offline 時資源怎麼辦
B §8.2.7 757-758 | 第一段 | 哪些情況讓 secondary 自動變 Offline
B §5.2.14.3.1 F360 402-403 | VQRFAP 和 VIRFAP | 目前分給 primary 的資源，什麼時候會改變
B §5.2.24 444 | 第一段 | 附加和分離在 secondary 設為 Offline 時會不會保留
--- explain
重新啟動之後，虛擬機的 queue 數量回到預設值，分配好的資源像是不見了。答案要分 primary 和 secondary 來看。

先看 primary。Primary Controller Flexible Allocation 設定的值，跨過斷電和重設都會保留。但設定之後，不是馬上改變，而是要等下一次 Controller Level Reset 才生效，而且是 CC.EN 清除那種 Controller Reset 以外的方式。所以剛下命令時，Primary Controller Capabilities 裡的 VQRFAP 和 VIRFAP 讀到的，還是目前生效的值。

Secondary 的情況不一樣：

| 發生什麼事 | 規格怎麼說 |
|---|---|
| 用 Offline 動作 | 設成 Offline，並移除所有 Flexible 資源 |
| Online 變成 Offline，不論原因 | 所有 Flexible 資源都移除 |
| Primary 停用、重設或關機 | secondary 自動變成 Offline |
| 斷電之後 | 這幾節沒有說明，要重新讀 Secondary Controller List 確認 |

照這張表的字面推論，primary 重設之後，secondary 的 Flexible 資源也會被移除，要重新分配，再依 [[Q253]] 的順序上線。這是從兩條規定合起來讀的結論，規格沒有用一句話直接寫出來。

namespace 的附加和分離不會因此消失，在 Virtualization Management 命令把 secondary 設為 Offline 時，也是保留的。
--- confuse
分配 primary 資源，馬上就生效 | 要等下一次 Controller Level Reset，Controller Reset 不算
Primary 重設，secondary 的設定不變 | 它會自動變 Offline，Flexible 資源也會被移除
用命令把 secondary 設成 Offline，namespace 附加也消失 | 附加和分離會保留
斷電之後 secondary 的資源一定還在 | 規格這幾節沒有寫，要重新讀確認

=== 249
zh: 一個 controller 重設了，其他路徑還能存取同一個 namespace 嗎？
en: When one controller is reset, can other paths still reach the same namespace?
--- zh
要看是哪一種重設。規格的範例是兩個 controller 各有獨立的 PCIe port，一個 port 重設，只影響那個 controller，另一個 controller 和共享 namespace 都不受影響。

NVM Subsystem Reset 不同，範圍內的所有 controller 都會做 Controller Level Reset。有多個 domain 時，範圍可能是一個 domain，也可能是全部。

Cross-Controller Reset 命令也可以讓別的 controller 重設，所以不能一律說只影響自己。
--- en
It depends on the kind of reset. The specification's example has two controllers on independent PCIe ports. Resetting one port affects only that controller, and neither the other controller nor the shared namespace is affected.

An NVM Subsystem Reset is different: it starts a Controller Level Reset on every controller in its scope. With several domains, the scope may be one domain or all of them.

A Cross-Controller Reset command can also reset another controller, so it cannot be said that a reset always affects only itself.
--- figures
B §2.4.1 F21 36 | 圖前面的說明 | 一個 port 重設，對另一個 controller 和共享 namespace 的影響
B §3.7.1 120-121 | 發生 NVM Subsystem Reset 的那一段 | 它會讓哪些 controller 重設
B §3.7.2 122 | Controller Level Reset 的方法清單 | 哪幾種重設會影響別的 controller
B §5.4.1 535 | 第一段 | Cross-Controller Reset 怎麼讓另一個 controller 重設
B §2.4.1 36 | 頁首第一段 | 不同 controller 的命令順序誰負責
B §8.2.7 757-758 | Primary 停用或重設那一段 | primary 重設時，secondary 會怎樣
--- explain
多路徑的測試裡，其中一個 controller 重設了，另一條路徑照常做 I/O。這是設計出來的，還是運氣好？

Figure 21 的範例可以回答一部分。它有兩個 controller，各自接在獨立的 PCIe port，每個 port 有自己的重設和時脈。重設一個 port 只影響那個 port 的 controller，對另一個 controller、共享 namespace，和另一個 controller 對共享 namespace 做的操作，都沒有影響。

可是這是一個特定的拓樸。同樣是重設，範圍可以很不同：

| 重設 | 影響範圍 |
|---|---|
| Controller Reset，也就是清除 CC.EN | 那個 controller 的 Controller Level Reset |
| 範例中的獨立 port 重設 | 只有那個 port 的 controller |
| NVM Subsystem Reset | 範圍內的所有 controller。有多個 domain 時，由實作決定是一個 domain 還是全部（[[Q8]]） |
| Cross-Controller Reset 命令 | 被指定的另一個 controller |
| 有 secondary 時，primary 被重設 | 它底下的 secondary 會變 Offline |

所以判斷時，先問重設是怎麼觸發的、範圍多大，再回答其他路徑受不受影響。如果其他路徑沒有被重設，Host 對共享 namespace 的存取可以由那條路徑繼續。被重設的那個 controller 本身，queue 和進行中的命令都會消失，重設種類的細節見 [[Q175]]。

Host 還要自己處理順序。不同 controller 對共享 namespace 的命令，如果有先後順序的要求，Host 必須自己維持。重設前送到被重設路徑的命令，改走另一條路徑重送時，這一點尤其要注意。
--- confuse
重設一個 controller，其他 controller 就一定不受影響 | 要看是哪一種重設。NVM Subsystem Reset 會影響範圍內的全部 controller
共享 namespace 在一個 controller 重設時會消失 | 範例說，另一個 controller 和共享 namespace 不受影響
Cross-Controller Reset 只影響送命令的那個 controller | 它讓被指定的另一個 controller 重設
Primary 重設，secondary 照常運作 | secondary 會自動變成 Offline

=== 252
zh: 有好幾條路徑時，怎麼知道該走哪一條？
en: With several paths available, how do you know which one to use?
--- zh
看 ANA。每個 controller 對每個 ANA Group 有一個狀態，Host 用 Asymmetric Namespace Access log 讀。Optimized 最好；Non-Optimized 可以用，可能比較慢；Inaccessible 和 Persistent Loss 不能存取資料。

可以這樣理解，同一個 namespace 從不同 controller 看，條件可能不一樣，所以規格建議 Host 選路徑時要考慮。

Change 是轉換中。Persistent Loss 不會再轉到別的狀態。
--- en
Look at ANA. Each controller has one state per ANA Group, which the host reads from the Asymmetric Namespace Access log. Optimized is best, Non-Optimized works but may be slower, and Inaccessible and Persistent Loss cannot reach the data.

One way to see it: the same namespace can look different through different controllers, so the specification advises the host to take that into account when picking a path.

Change means a transition is under way. Persistent Loss never moves to another state.
--- figures
B §8.1.1 578 | 開頭到「Shared namespaces」那兩段 | 對稱和不對稱存取是什麼，為什麼要考慮路徑
B §8.1.1 581 | 狀態清單、Optimized 和 Non-Optimized | 每種狀態的意思，命令會不會受影響
B §8.1.1 582 | Inaccessible 和 Persistent Loss | 命令會得到什麼 Status，Host 該怎麼做
B §8.1.1 582-583 | Change 和後面的通知 | 轉換中怎麼重試，什麼時候會通知 Host
B §5.2.13.1.13 F230-231 242-244 | 整節 | log 怎麼讀，每個 ANA Group 的狀態在哪裡
B §5.2.14.2.1 F338 363 | ANATT 和 ANACAP | 重試要多久，controller 能報告哪些狀態
B §5.2.14.2.1 F338 341 | CMIC 的 ANARS | controller 支不支援 ANA Reporting
--- explain
Host 發現某個 namespace 的 I/O 突然變慢，同時有一條路徑在回 Asymmetric Access Inaccessible。要判斷該走哪條，先確認 CMIC 的 ANARS 是不是 1，確定支援 ANA。再對每個接著這個 namespace 的 controller，讀 Asymmetric Namespace Access log。

ANA 的狀態是 controller 和 ANA Group 之間的關係，不是 namespace 單獨的屬性。同一個 ANA Group 的 namespace，狀態一定一起轉換。log 對 controller 上有 namespace 的每個 ANA Group 回報一個描述，描述裡有狀態。

選擇的原則可以整理成：

| 狀態 | 命令的結果 | Host 該怎麼做 |
|---|---|---|
| Optimized | 一切照規格，存取特性最佳 | 優先使用 |
| Non-Optimized | 一切照規格，但有的命令可能比較慢 | 可以使用，Optimized 優先 |
| Inaccessible | 除了規格另外列出的命令，其他命令被中止，Status 是 Asymmetric Access Inaccessible | 建議改用 Optimized 或 Non-Optimized 的 controller；都沒有的話，建議在原 controller 重試至少 ANATT 秒 |
| Persistent Loss | 同樣除了另外列出的命令，其他被中止，Status 是 Asymmetric Access Persistent Loss | 這個關係不會再轉到別的狀態，建議改用別的 controller |
| Change | 同樣除了另外列出的命令，其他被中止，Status 是 Asymmetric Access Transition | 建議稍等後在原 controller 重試至少 ANATT 秒，或改用別的 controller |

狀態是會變的。啟用 Asymmetric Namespace Access Change Notices 之後，狀態轉換失敗，或進入前四種狀態，controller 會通知 Host，但因為附加 namespace 而進入這些狀態時不通知。如果 Host 分幾次讀 log，建議再讀一次開頭，確認 Change Count 沒有變，不然讀到的是不一致的資料，要重讀。
--- confuse
ANA 是 namespace 自己的屬性 | 它是 controller 和 ANA Group 之間的關係，換一個 controller 就可能不同
Non-Optimized 的路徑不能用 | 它仍然完全照規格運作，只是特性比較差
Inaccessible 就是永遠不能用 | 之後可能轉換成可以存取，Persistent Loss 才不會再轉換
同一個 ANA Group 的 namespace 可以各自轉換狀態 | 規格寫的是一起轉換
