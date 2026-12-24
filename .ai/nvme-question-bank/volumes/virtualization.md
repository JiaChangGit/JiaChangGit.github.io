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
--- answer
Primary controller 是支援 Virtualization Management 命令的 controller，負責管理資源；secondary controller 要靠 primary 分配資源才能使用。Host 對 primary 讀 Secondary Controller List，就看得到它底下有哪些 secondary。

每個 secondary 必須和它的 primary 在同一個 domain。有 SR-IOV 時，PF 都是 primary，VF 都是 secondary。
--- figures
B §1.5.85 13 | primary controller 的定義 | 哪種 controller 算 primary
B §1.5.95 13 | secondary controller 的定義 | secondary 依賴 primary 什麼
B §8.2.7 754 | 第一段 | 怎麼找到 primary 底下的 secondary，domain 的限制
B §8.2.7 755 | 「建議只有 primary 支援特權動作」那一句 | 為什麼 secondary 的功能要比較少
B §5.2.14.3.2 F361-362 403-404 | PCID、SCID 和 SCS | Secondary Controller List 的每一項說明什麼
B §5.2.14.2.1 F338 352 | OACS 的 VMS 位元 | controller 支不支援 Virtualization Management
B §8.2.7 756 | SR-IOV 那一段 | PF 和 VF 各是 primary 還是 secondary
--- explain
一顆 SSD 要分給三台虛擬機，每台都想看到一個完整的 NVMe controller。得先分清楚誰管資源、誰只是拿來用：

```draw 760 250 | 一個 primary controller 和三個 secondary controller。Virtualization Management 命令送到 primary，由它分配資源給 secondary。三者在同一個 domain。
box d 8 10 744 230 ""
text 380 34 "同一個 domain" middle muted
box p 40 90 190 80 "① Primary controller\n管理資源" accent
box s1 450 52 280 40 "② Secondary controller 1" soft
box s2 450 106 280 40 "Secondary controller 2" soft
box s3 450 160 280 40 "Secondary controller 3" soft
line 230 120 446 72 arrow accent
line 230 130 446 126 arrow accent
line 230 140 446 180 arrow accent
text 340 222 "分配資源（Virtualization Management）" middle muted
caption 依 Base 2.4 §8.2.7 繪製。secondary 的數量只是示意。
```

① Primary 管資源。Host 把 Virtualization Management 命令送給它，決定每個 secondary 分到多少 queue 和中斷。② Secondary 分給虛擬機使用，對虛擬機來說，它就像一顆獨立的 NVMe controller。

Secondary 不能自己要資源，也不能送 Virtualization Management。規格還建議只有 primary 支援特權動作，這樣即使使用 ② 的虛擬機不受信任，也不會影響整個 subsystem 的狀態。

有 SR-IOV 的時候，對應很直接：

| SR-IOV | 在 NVMe 裡的角色 |
|---|---|
| Physical Function（PF） | primary controller |
| Virtual Function（VF） | 對應 PF 的 secondary controller |

Secondary Controller List 裡每一項有 secondary 自己的識別碼、primary 的識別碼、目前的狀態，以及分到多少資源。就算某個 secondary 還在 Offline，也會列在清單裡。怎麼分資源見 [[Q254]]，怎麼讓它上線見 [[Q253]]。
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
--- answer
資源分兩種類型：VQ 是一組 SQ 和 CQ，VI 是一個中斷 vector。可以調整的叫 Flexible，由 primary 用 Virtualization Management 分給 secondary；固定屬於某個 controller 的叫 Private，不能調。

分的時候 secondary 必須是 Offline。總數和每個 secondary 的上限，看 Primary Controller Capabilities。分到的數量可能和要求的不同，以回覆的 NRM 為準。
--- figures
B §8.2.7 754-755 | Flexible 和 Private 的說明 | 哪些資源可以調，secondary 的資源怎麼排
B §8.2.7 755 | 第一個列表 | Primary Controller Capabilities 告訴 Host 哪些數字
B §8.2.7 756-757 | VQ 和 VI 兩小節 | 兩種資源各管什麼，最少要分多少
B §5.2.14.3.1 F360 402-403 | CRT、VQFRT、VQFRSM、VQGRAN 等欄位 | 總數、上限、建議的分配單位
B §5.3.6 F587-588 533-534 | ACT、RT、NR 欄位 | 分配這件事怎麼下命令
B §5.3.6 F589 535 | 四個 Status | 分配失敗時，每一種的意思
B §5.3.6 F590 535 | NRM 欄位 | 實際分配了多少
--- explain
要給一台虛擬機 4 組 queue 和幾個中斷，命令送出去，實際分到的卻是另一個數字。先看可以分的資源從哪裡來：

```draw 760 150 | 一種資源的 Flexible 總數，分成分給 primary、分給 secondary 和還沒分配三部分。Private 資源不在這個總數裡。
box a 30 30 700 44 "① Flexible 資源的總數"
box b 30 90 210 44 "② 分給 primary" soft
box c 244 90 280 44 "③ 分給各個 secondary" accent
box d 528 90 202 44 "④ 還沒分配" dash
caption 示意圖，依 Base 2.4 §8.2.7 和 Figure 360 的欄位整理。長度不代表實際比例。
```

① 是可以調整的總數。它分成三部分：② primary 自己也會用一些，③ 已經分給各個 secondary，④ 還沒分配的才是現在可以給的。固定的 Private 資源不在這裡面。這些數字都在 Primary Controller Capabilities，CRT 說明支援 VQ 還是 VI，其他欄位說明總數、上限和建議的分配單位。

數量不同，通常是因為 controller 有自己的分配單位。成功時，回覆的 NRM 說明實際調整了多少，可能比要求的小，也可能比較大。

secondary 分到的資源有幾條限制：一種資源要嘛全部是 Private，要嘛全部是 Flexible；編號一定從 0 開始、連續沒有缺口；要上線的話，至少要有兩個 VQ，和 vector 0 的 VI。

失敗的原因看 Status：

| Status | 意思 |
|---|---|
| Invalid Secondary Controller State | 指定的 secondary 不是 Offline，無法分配 |
| Invalid Number of Controller Resources | 要的數量超過 Flexible 總數，或超過單一 secondary 的上限 |
| Invalid Resource Identifier | 要的範圍不存在、是 Private，或已經被別人使用 |
| Invalid Controller Identifier | 指定的不是這個 primary 底下的 secondary |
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

資源只能在 Offline 時分配，所以流程是 Offline、分配、重設、Online。

Primary 被停用、重設或關機時，secondary 會自動變成 Offline。
--- en
When Online, the host can use the secondary controller and enable it. When Offline, it cannot be used, CSTS.CFS must be 1, and every controller property other than CSTS is undefined. Virtualization Management switches between them.

One way to see it: resources can be assigned only while Offline, so the flow is Offline, assign, reset, Online.

When the primary is disabled, reset or shut down, the secondary becomes Offline on its own.
--- answer
Online 時，Host 可以使用 secondary，也可以啟用它。Offline 時不能使用，CSTS.CFS 必須是 1，其他 controller 屬性都沒有定義。用 Virtualization Management 切換。

資源只能在 Offline 時分配，所以建議的順序是：設成 Offline、分配資源、做一次 Controller Level Reset、設成 Online。Primary 被停用、重設或關機時，secondary 會自動變成 Offline。
--- figures
B §8.2.7 757 | Online 和 Offline 的定義 | 兩種狀態各代表什麼，CSTS.CFS 是多少
B §8.2.7 757 | 讓 secondary 上線的四個步驟 | 建議的順序
B §8.2.7 758 | 第一段 | 哪些情況會讓 secondary 自動變 Offline
B §5.3.6 F587 534 | Offline、Assign、Online 三個動作 | 每個動作在什麼狀態可以做，失敗的 Status
B §5.2.14.3.2 F362 404 | SCS 欄位 | Host 怎麼知道現在是哪個狀態
--- explain
打開一台虛擬機，發現分到的 NVMe controller 的 CSTS.CFS 是 1，看起來像發生了嚴重錯誤。先去讀 primary 的 Secondary Controller List，它可能只是還沒上線：

```draw 760 190 | secondary controller 的兩個狀態。Offline 經 Virtualization Management 的 Online 動作變成 Online，前提是資源已經齊全且 primary 已啟用。Online 經 Offline 動作，或 primary 停用、重設、關機而變成 Offline。
box a 40 60 200 64 "① Offline\n資源在這裡調整" soft
box b 520 60 200 64 "② Online\nHost 可以使用" accent
line 240 76 516 76 arrow accent
text 378 62 "Online 動作" middle
line 516 108 240 108 arrow
text 378 134 "Offline 動作，或 primary 停用、重設、關機" middle muted
text 378 40 "資源齊全，primary 已啟用" middle muted
caption 依 Base 2.4 §8.2.7 和 §5.3.6 整理。
```

① Offline 的 secondary，規格規定 CFS 必須是 1，這是正常的。② 上線之後才能使用。從 ① 到 ② 有兩個前提：資源已經分到最低數量，而且 primary 已經啟用，缺一個，Online 的要求就會失敗。

反過來，② 回到 ① 不一定是有人下命令。Primary 停用、重設或關機，它底下的 secondary 都會一起下線，所以多台虛擬機同時出問題時，先查 primary。

兩個狀態的差別：

| | Online | Offline |
|---|---|---|
| Host 可以使用 | 可以 | 不可以 |
| 可以啟用（CC.EN、CSTS.RDY） | 可以 | 不可以 |
| CSTS.CFS | 沒有特別規定 | 必須是 1 |
| 其他 controller 屬性 | 沒有特別限制 | 沒有定義 |
| 分配、移除資源 | 不可以 | 可以 |

上線之前要做一次 Controller Level Reset，目的是讓虛擬機讀到 secondary 正確的能力。對已經是 Online 或 Offline 的 secondary 再送同樣的動作，不算錯誤。一般 controller 的 CFS=1 要怎麼處理，見 [[Q6]]。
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
--- answer
Primary 自己的 Flexible 資源，規格寫明跨過斷電和重設都會保留；但新的分配要等下一次 Controller Level Reset 才生效，而且清除 CC.EN 的那一種不算。

Secondary 要看狀態。Online 變成 Offline 時，Flexible 資源都會移除，而 primary 停用、重設或關機都會讓它變成 Offline。斷電之後有沒有保留，這幾節沒有寫，要重新讀清單確認。
--- figures
B §5.3.6 F587 534 | Primary Controller Flexible Allocation 那一列 | 分配的值保留多久，什麼時候生效
B §8.2.7 757 | Online 和 Offline 兩項後面的第一段 | Online 變 Offline 時資源怎麼辦
B §8.2.7 757-758 | 第一段 | 哪些情況讓 secondary 自動變 Offline
B §5.2.14.3.1 F360 402-403 | VQRFAP 和 VIRFAP | 目前分給 primary 的資源，什麼時候會改變
B §5.2.24 444 | 第一段 | 附加和分離在 secondary 設為 Offline 時會不會保留
--- explain
Host 重新啟動之後，虛擬機的 queue 數量不對，分配好的資源像是不見了。答案要分 primary 和 secondary 來看：

```draw 760 230 | primary 重設之後的結果。primary 自己的 Flexible 資源保留；secondary 自動變成 Offline，它的 Flexible 資源被移除，要重新分配再上線。
box r 10 80 170 66 "Primary 重設" accent
line 180 98 246 52 arrow accent
line 180 128 246 176 arrow accent
box a 250 20 230 64 "① Primary 的\nFlexible 資源：保留" soft
box b 250 144 230 64 "② Secondary：\n自動變成 Offline"
line 480 176 526 176 arrow accent
box c 530 144 220 64 "③ 資源被移除，\n要重新分配再上線" dash
text 490 47 "新的分配要等重設才生效" start muted
caption 依 Base 2.4 §5.3.6 和 §8.2.7 整理。③ 是把兩條規定合起來讀的結論。
```

① 保留的是設定值。剛下命令時讀 Primary Controller Capabilities，看到的仍是目前生效的值，要等下一次 Controller Level Reset 才會換成新的。

② 到 ③ 是開頭那個問題的答案。管理程式在 primary 重設之後，要重新分配資源，再依 [[Q253]] 的順序上線。規格沒有用一句話直接寫出 ③，它是從「primary 重設會讓 secondary 下線」和「下線時移除資源」合起來推論的。

規定的原文整理如下：

| 發生什麼事 | 規格怎麼說 |
|---|---|
| 用 Offline 動作 | 設成 Offline，並移除所有 Flexible 資源 |
| Online 變成 Offline，不論原因 | 所有 Flexible 資源都移除 |
| Primary 停用、重設或關機 | secondary 自動變成 Offline |
| 斷電之後 | 這幾節沒有說明，要重新讀 Secondary Controller List 確認 |

namespace 的附加關係不受影響，把 secondary 設為 Offline 時也是保留的，不用重新附加。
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

走網路的 NVMe over Fabrics 還有 Cross-Controller Reset 命令，可以讓別的 controller 重設，所以不能一律說只影響自己。
--- en
It depends on the kind of reset. The specification's example has two controllers on independent PCIe ports. Resetting one port affects only that controller, and neither the other controller nor the shared namespace is affected.

An NVM Subsystem Reset is different: it starts a Controller Level Reset on every controller in its scope. With several domains, the scope may be one domain or all of them.

NVMe over Fabrics also has a Cross-Controller Reset command that resets another controller, so it cannot be said that a reset always affects only itself.
--- answer
要看是哪一種重設。只重設一個 controller，或規格範例裡各自獨立的 PCIe port 重設其中一個，另一個 controller 和共享 namespace 都不受影響。

NVM Subsystem Reset 則會影響範圍內的所有 controller。走網路的 NVMe over Fabrics 還有 Cross-Controller Reset 命令，會讓指定的另一個 controller 重設，用 PCIe 接的裝置沒有這個命令；primary 重設時，它底下的 secondary 也會下線。所以不能一律說只影響自己。
--- figures
B §2.4.1 F21 36 | 圖前面的說明 | 一個 port 重設，對另一個 controller 和共享 namespace 的影響
B §3.7.1 120-121 | 發生 NVM Subsystem Reset 的那一段 | 它會讓哪些 controller 重設
B §3.7.2 122 | Controller Level Reset 的方法清單 | 哪幾種重設會影響別的 controller
B §5.4.1 535 | 第一段 | Cross-Controller Reset 怎麼讓另一個 controller 重設
B §2.4.1 36 | 頁首第一段 | 不同 controller 的命令順序誰負責
B §8.2.7 757-758 | Primary 停用或重設那一段 | primary 重設時，secondary 會怎樣
--- explain
多路徑的測試裡，controller A 重設了，B 那條路徑照常做 I/O。換成另一種重設方式，兩條路徑卻同時中斷。差別在重設的範圍：

```draw 760 250 | 兩種重設的範圍。左邊只重設 controller A，B 仍可存取共享 namespace。右邊 NVM Subsystem Reset，A 和 B 都重設，兩條路徑都中斷。
text 180 26 "① 只重設 controller A" middle strong
box a1 30 44 130 56 "controller A" dash
box a2 200 44 130 56 "controller B" accent
box n1 60 170 240 50 "共享 namespace" soft
line 95 100 140 166 dash muted
line 265 100 224 166 arrow accent
text 290 138 "照常" middle accent
text 570 26 "② NVM Subsystem Reset" middle strong
box b1 420 44 130 56 "controller A" dash
box b2 590 44 130 56 "controller B" dash
box n2 450 170 240 50 "共享 namespace" soft
line 485 100 530 166 dash muted
line 655 100 612 166 dash muted
text 570 138 "兩條都中斷" middle muted
caption 依 Base 2.4 §2.4.1 和 §3.7 繪製。
```

① 來自規格 Figure 21 的範例：兩個 controller 各接在獨立的 PCIe port，重設一個 port，對另一個 controller 和它正在做的操作都沒有影響。② 影響範圍內所有的 controller，有多個 domain 時，由實作決定是一個 domain 還是全部。

常見的重設和它們的範圍：

| 重設 | 影響範圍 |
|---|---|
| Controller Reset，也就是清除 CC.EN | 那個 controller 的 Controller Level Reset |
| 範例中的獨立 port 重設 | 只有那個 port 的 controller |
| NVM Subsystem Reset | 範圍內的所有 controller。有多個 domain 時，由實作決定是一個 domain 還是全部（[[Q8]]） |
| Cross-Controller Reset 命令（只有 NVMe over Fabrics） | 被指定的另一個 controller |
| 有 secondary 時，primary 被重設 | 它底下的 secondary 會變 Offline |

改走另一條路徑時，要注意順序。A 在重設之前收到的寫入可能已經做了一部分，什麼時候可以從 B 重送，見 [[Q115]]。不同 controller 之間的先後，Host 必須自己維持。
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

同一個 namespace 從不同 controller 看，條件可能不一樣，所以規格建議 Host 選路徑時要考慮。

Change 是轉換中。Persistent Loss 不會再轉到別的狀態。
--- en
Look at ANA. Each controller has one state per ANA Group, which the host reads from the Asymmetric Namespace Access log. Optimized is best, Non-Optimized works but may be slower, and Inaccessible and Persistent Loss cannot reach the data.

One way to see it: the same namespace can look different through different controllers, so the specification advises the host to take that into account when picking a path.

Change means a transition is under way. Persistent Loss never moves to another state.
--- answer
看 ANA。每個 controller 對每個 ANA Group 有一個狀態，Host 用 Asymmetric Namespace Access log 讀。Optimized 最好；Non-Optimized 可以用，可能比較慢；Inaccessible 和 Persistent Loss 不能存取資料；Change 是轉換中。

狀態是 controller 和 ANA Group 之間的關係，不是 namespace 自己的屬性，所以每一條路徑都要各自查。狀態會改變，要開啟通知。
--- figures
B §8.1.1 578 | 開頭到「Shared namespaces」那兩段 | 對稱和不對稱存取是什麼，為什麼要考慮路徑
B §8.1.1 581 | 狀態清單、Optimized 和 Non-Optimized | 每種狀態的意思，命令會不會受影響
B §8.1.1 582 | Inaccessible 和 Persistent Loss | 命令會得到什麼 Status，Host 該怎麼做
B §8.1.1 582-583 | Change 和後面的通知 | 轉換中怎麼重試，什麼時候會通知 Host
B §5.2.13.1.13 F230-231 242-244 | 整節 | log 怎麼讀，每個 ANA Group 的狀態在哪裡
B §5.2.14.2.1 F338 363 | ANATT 和 ANACAP | 重試要多久，controller 能報告哪些狀態
B §5.2.14.2.1 F338 341 | CMIC 的 ANARS | controller 支不支援 ANA Reporting
--- explain
兩條路徑都連得上同一個 namespace，走 A 很快，走 B 卻慢了一截，過一陣子 A 又開始回 Asymmetric Access Inaccessible。每條路徑的狀態要分開看：

```draw 760 240 | Host 經過 controller A 和 B 存取同一個 ANA Group。A 的狀態是 Optimized，優先使用；B 是 Non-Optimized，備用。狀態改變時 controller 送出通知。
box h 10 80 120 70 "Host" soft
line 130 98 226 58 arrow accent
line 130 132 226 172 arrow
box a 230 26 180 64 "controller A"
box b 230 140 180 64 "controller B"
line 410 58 546 98 accent
line 410 172 546 132
box g 550 80 200 70 "ANA Group\n共享的 namespace" soft
text 500 50 "① Optimized：優先走" start accent
text 500 190 "② Non-Optimized：備用" start
text 70 180 "③ 狀態會改變，\n要開啟通知" middle muted
caption 依 Base 2.4 §8.1.1 舉例。
```

① 和 ② 都能正常讀寫，只是 ② 的效能可能比較差，所以沒有問題時走 ①。③ 狀態可能因為維護或故障而轉換，開頭的例子就是 A 變成了 Inaccessible，這時應該改走 B。

每種狀態該怎麼做：

| 狀態 | 命令的結果 | Host 該怎麼做 |
|---|---|---|
| Optimized | 一切照規格，存取特性最佳 | 優先使用 |
| Non-Optimized | 一切照規格，但有的命令可能比較慢 | 可以使用，Optimized 優先 |
| Inaccessible | 除了規格另外列出的命令，其他命令被中止，Status 是 Asymmetric Access Inaccessible | 建議改用 Optimized 或 Non-Optimized 的 controller；都沒有的話，建議在原 controller 重試至少 ANATT 秒 |
| Persistent Loss | 同樣除了另外列出的命令，其他被中止，Status 是 Asymmetric Access Persistent Loss | 這個關係不會再轉到別的狀態，建議改用別的 controller |
| Change | 同樣除了另外列出的命令，其他被中止，Status 是 Asymmetric Access Transition | 建議稍等後在原 controller 重試至少 ANATT 秒，或改用別的 controller |

要不要支援 ANA，看 CMIC 的 ANARS。同一個 ANA Group 的 namespace，狀態一定一起轉換，所以查一個就知道整組。分幾次讀 log 時，最後再看一次開頭的 Change Count，有變就要重讀（[[Q77]]）。
--- confuse
ANA 是 namespace 自己的屬性 | 它是 controller 和 ANA Group 之間的關係，換一個 controller 就可能不同
Non-Optimized 的路徑不能用 | 它仍然完全照規格運作，只是特性比較差
Inaccessible 就是永遠不能用 | 之後可能轉換成可以存取，Persistent Loss 才不會再轉換
同一個 ANA Group 的 namespace 可以各自轉換狀態 | 規格寫的是一起轉換
