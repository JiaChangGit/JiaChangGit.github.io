slug: namespace-management
zh: Namespace：建立、附加、刪除
en: Namespaces: create, attach and delete
intro-zh: namespace 的一生分成幾步：建立、附加到 controller、分離、刪除。每一步由不同的命令負責，Host 看到的結果也不同，所以最常見的問題都是「做了，卻看不到」。這一冊從現場會遇到的狀況開始，說明怎麼確認支援、建立時怎麼填大小、失敗時怎麼讀 Status，以及附加、分離、刪除之後，Host 和其他 controller 會看到什麼。最後談重設之後還在不在，和私有、共享 namespace 的差別。
intro-en: A namespace goes through creation, attachment to a controller, detachment and deletion. Different commands handle each step and the host sees different results, so the most common complaint is that something was done but cannot be seen. This volume starts from situations met at work: how to confirm support, how to fill in size when creating, how to read a failed Status, and what the host and other controllers see after attach, detach and delete. The last questions cover what survives a reset and how private and shared namespaces differ.

=== 157
zh: 要做 namespace 管理之前，怎麼確認支援？
en: Before managing namespaces, how do you confirm support?
--- zh
看 Identify Controller 的 OACS，NMS 是 1 就支援 Namespace Management。有支援的 controller 必須同時支援 Namespace Attachment。還原預設配置是選配，看 RDNCS。

可以這樣理解，Management 負責建立和刪除，Attachment 負責接上和移除，兩個一起才完整。

NMS 是 0 不代表不能附加或分離。只有 Attachment 的 controller 也是允許的。
--- en
Read OACS in Identify Controller. If NMS is 1, Namespace Management is supported, and such a controller must also support Namespace Attachment. Restoring the default configuration is optional and is shown by RDNCS.

One way to see it: Management creates and deletes, Attachment connects and disconnects, and the two are complete only together.

An NMS of 0 does not rule out attach and detach. A controller with Attachment alone is allowed.
--- answer
看 Identify Controller 的 OACS，NMS 是 1 就支援 Namespace Management，這時必須同時支援 Namespace Attachment。前者負責建立和刪除，後者負責接上和移除。還原預設配置是選配，看 RDNCS。

NMS 是 0 不代表不能附加或分離，規格允許只支援 Attachment 的 controller，要從 Commands Supported and Effects log 確認。
--- figures
B §5.2.14.2.1 F338 353 | OACS 的 NMS 位元 | 有沒有 Namespace Management 能力
B §8.1.17 660 | 開頭和 a 到 f 項 | 支援時必須做什麼，哪些是選配
B §8.1.17 660 | 支援 Attachment 但不支援 Management 的那一段 | 只有 Attachment 的 controller 怎麼表示
B §5.2.14.2.1 F338 365 | RDNCS 欄位 | 能不能還原預設的 namespace 配置
B §8.1.17 663 | Exported NVM Subsystem 那一段 | 沒有 Management 時，怎麼查 Attachment 支不支援
--- explain
要在一顆新的 SSD 上切出三個 namespace，送出建立命令，卻得到 Invalid Command Opcode。動手之前，先查這顆能做哪些事：

```draw 760 230 | 判斷流程。看 OACS 的 NMS：1 表示可以建立、刪除、附加、分離，還原預設另外看 RDNCS。0 表示不能建立和刪除，但可能還能附加和分離，要查 Effects log。
box a 10 80 180 66 "① OACS 的 NMS\n是多少？" soft
line 190 98 266 56 arrow accent
text 222 64 "1" middle
line 190 128 266 174 arrow accent
text 222 170 "0" middle
box b 270 22 230 66 "② 建立、刪除、\n附加、分離都支援" accent
box c 270 142 230 66 "③ 不能建立和刪除，\n可能還能附加和分離"
line 500 55 546 55 arrow
line 500 175 546 175 arrow
text 556 50 "還原預設配置是選配，" start
text 556 72 "另外看 RDNCS" start
text 556 170 "查 Commands Supported" start
text 556 192 "and Effects log" start
caption 依 Base 2.4 §8.1.17 整理。
```

② 的兩個命令一定一起出現，因為只能建立、不能接上，Host 還是用不到。③ 常見於已經由別的管理工具切好空間的裝置，Host 只能決定接不接。

支援 Namespace Management 時，相關項目的要求不一樣：

| 項目 | 規格怎麼說 |
|---|---|
| Attached Namespace Attribute Changed 事件 | 必須支援 |
| Allocated Namespace Attribute Changed 事件 | 建議支援 |
| Namespace Granularity | 可以支援 |
| 還原預設配置 | 可以支援，由 RDNCS 說明 |

不支援還原卻送出這個操作，會得到 Invalid Field in Command。支援之後，下一個問題是容量夠不夠，見 [[Q262]]。
--- confuse
NMS 是 0，就不能做 namespace 的附加和分離 | 規格允許只支援 Attachment，不支援 Management
支援 Management，Attachment 可以不用做 | 必須同時支援兩個命令
RDNCS 可以單獨說明有沒有 Management | RDNCS 的前提是 NMS 為 1。NMS 是 0 時，RDNCS 必須是 0
所有 controller 都可以建立 namespace | Exported NVM Subsystem 內的 controller 不會支援 Management

=== 158
zh: 建立 namespace 時，大小和容量為什麼要分開填？
en: When creating a namespace, why are size and capacity filled in separately?
--- zh
NSZE 是 namespace 一共有幾個 logical block，NCAP 是同一時間最多可以配置幾個。NSZE 不會小於 NCAP，NCAP 不會小於 NUSE。

NSFEAT 的 THINP 是 1，NCAP 才可以比 NSZE 小，controller 也必須記錄 NUSE。THINP 是 0 時，NCAP 必須等於 NSZE。

這兩個欄位的單位是 logical block，不是位元組。
--- en
NSZE is how many logical blocks the namespace has in total, and NCAP is the most that can be allocated at one time. NSZE is never below NCAP, and NCAP is never below NUSE.

NCAP may be smaller than NSZE only when THINP in NSFEAT is 1, and the controller must then track NUSE. With THINP at 0, NCAP must equal NSZE.

Both fields count logical blocks, not bytes.
--- answer
因為它們問的是不同的事。NSZE 是 namespace 一共有幾個 logical block，也就是 Host 看到的範圍；NCAP 是同一時間最多可以配置幾個。兩個欄位的單位都是 logical block，不是位元組。

支援 thin provisioning（THINP 是 1）的 namespace，NCAP 才可以比 NSZE 小，controller 也必須用 NUSE 記錄實際配置了多少；否則兩者必須相等。
--- figures
N §2.1 13 | NSZE、NCAP、NUSE 的定義和 THINP 的規定 | 三個數字的關係，THINP 改變什麼
N §4.1.5.1 F123 85 | NSFEAT 的 THINP 位元 | 這個 namespace 支不支援 thin provisioning
N §4.1.6.4 F134 112 | NSZE 和 NCAP | 建立時 Host 要填的欄位
N §5.8 165 | 粒度那兩段和 a、b、c 三項 | 怎樣填算完全配置，粒度是不是強制
B §5.2.25 F449 448 | Thin Provisioning Not Supported | 不支援卻要求的 Status
B §8.1.17 661 | 容量取整的那一段 | 實際占用的容量可能比請求的大
--- explain
第一次建立 namespace，看到大小和容量要分開填，大多數人會直接填一樣的數字。多半沒有問題，但想讓十台虛擬機各自看到 1 TB，實際只準備 4 TB 的空間時，就要分清楚：

```draw 760 190 | 三個欄位的包含關係。NSZE 最大，NCAP 在其中，NUSE 又在 NCAP 之內。
box a 30 20 700 44 "① NSZE：namespace 一共有幾個 logical block"
box b 30 76 460 44 "② NCAP：同一時間最多可以配置幾個" soft
box c 30 132 240 44 "③ NUSE：目前已配置幾個" accent
text 510 102 "THINP 是 1 才可以比 NSZE 小" start muted
caption 依 NVM Command Set 1.3 §2.1 繪製。長度只是示意。
```

① 是承諾給 Host 看的範圍。② 是真正準備好的上限，比 ① 小就叫 thin provisioning。③ 是目前用掉多少，會隨著寫入增加。③ 碰到 ② 之後，再寫沒有配置過的位置就會失敗，所以使用 thin provisioning 時要一直留意 NUSE。

controller 可能還會回報 Namespace Granularity，也就是它建立 namespace 的粒度。大小和容量都是粒度的整數倍，而且兩者相等，配置的容量才能完全用到。不符合也不會被中止，因為粒度只是提示。

實際占用的容量可能比請求的大，controller 可以向上取整。所以 NCAP 乘以區塊大小，不一定等於裝置少掉的容量（[[Q263]]）。
--- confuse
NSZE 和 NCAP 一定要相等 | 只有 THINP 是 0 才要求相等
NUSE 是 namespace 裡有資料的位元組數 | 它的單位是 logical block，數的是已配置的區塊
不符合粒度，Create 就會失敗 | 粒度只是提示，命令本身合法就不會中止
NCAP 乘以區塊大小，就是消耗的容量 | controller 可以向上取整，實際消耗可能更大

=== 159
zh: 建立失敗，怎麼從 Status 看出原因？
en: When creating fails, how does the Status show why?
--- zh
先看 Status。Insufficient Capacity 是空間不夠；Identifier Unavailable 是 namespace 的數量到了上限；Invalid Format 是指定的格式不能用；Thin Provisioning Not Supported 是不支援 thin provisioning。

規格另外說明，容量不夠時，Error Information 的 Command Specific Information 會記下建立需要多少未分配容量。

ANA Group Identifier Invalid 時，改填 0 重試可能成功。
--- en
Read the Status first. Insufficient Capacity means too little space, Identifier Unavailable means the number of namespaces has hit its limit, Invalid Format means the chosen format cannot be used, and Thin Provisioning Not Supported means thin provisioning is not offered.

For the capacity case, the specification adds that Command Specific Information in Error Information records how much unallocated capacity creation needs.

With ANA Group Identifier Invalid, retrying with 0 may succeed.
--- answer
看 Status。Namespace Insufficient Capacity 是空間不夠；Namespace Identifier Unavailable 是 namespace 的數量到了上限；Invalid Format 是指定的格式不能用；Thin Provisioning Not Supported 是不支援 thin provisioning。

空間不夠時，Error Information 的 Command Specific Information 會記下建立需要多少未分配容量。NSID 由 controller 選，成功之後在 CQE 的 Dword 0 回報，所以不會是編號填錯。
--- figures
B §5.2.25 F449 448 | 各個 Status 的說明 | 建立失敗有哪些原因，各自代表什麼
B §5.2.25 F449 448 | Namespace Insufficient Capacity | 該去 Error Information 讀哪個欄位
B §8.1.17 661 | NVM Set 和 Endurance Group 編號的組合規則 | 兩個編號怎麼搭配才合法
N §4.1.6.2 110 | 前兩段 | Protection Information 格式和設定的限制
B §5.2.25 446 | NSID 欄位 | Create 的 NSID 由誰決定
--- explain
自動化腳本建立 namespace 失敗，只印出「Create 失敗」就停了。原因寫在 Status 裡，先分成四類，就知道該改哪裡：

```draw 760 200 | 建立失敗的四類原因：空間不夠、數量滿了、格式或功能不支援、歸屬的編號不對，各有對應的處理。
box a 10 40 176 70 "① 空間不夠\nInsufficient Capacity" accent
box b 198 40 176 70 "② 數量滿了\nIdentifier Unavailable"
box c 386 40 176 70 "③ 格式或功能\n不支援"
box d 574 40 176 70 "④ 歸屬的編號\n不對"
text 98 138 "減少容量，或看\nlog 記的需求" middle muted
text 286 138 "刪掉不用的\nnamespace" middle muted
text 474 138 "換格式，或讓\nNSZE 等於 NCAP" middle muted
text 662 138 "檢查 Set、Group、\nANA group" middle muted
caption 依 Base 2.4 Figure 449 和 §8.1.17 整理。
```

① 和 ② 最容易混淆：空間還有很多，數量卻可能已經用完，這時減少容量沒有用。③ 和 ④ 要改的是命令裡填的資料。

詳細的對照：

| Status | 意思 | 下一步 |
|---|---|---|
| Invalid Format | 指定的格式不支援，或目前配置下沒有這種格式 | 換一個格式，或檢查是否資源不足 |
| Insufficient Capacity | 需要的未分配容量比現有的多 | 讀 Error Information 看需要多少 |
| Identifier Unavailable | 支援的 namespace 數量已經用完 | 先刪掉不用的 |
| Thin Provisioning Not Supported | controller 不支援 | 讓 NSZE 和 NCAP 相等 |
| ANA Group Identifier Invalid | 指定的 ANA group 不存在或不被接受 | 改填 0，由 controller 決定 |
| I/O Command Set Not Supported | 要建立的命令集不支援 | 換命令集 |

④ 的 NVM Set 和 Endurance Group 編號要互相符合，組合不合法會得到 Invalid Field in Command，規則見 [[Q258]]。建立 Endurance Group 時也有類似的「容量」和「數量」兩種失敗，見 [[Q265]]。
--- confuse
Create 要自己指定 NSID | NSID 欄位保留，由 controller 選，成功時在 Dword 0 回報
Insufficient Capacity 代表裝置滿了 | 只代表這次要的比未分配容量多，要看 Error Information 記的需求
Identifier Unavailable 是編號填錯 | 編號由 controller 選，這個 Status 代表數量用完
ANA Group Identifier Invalid 就沒辦法建立 | 填非 0 才出錯時，改填 0 重試可能成功

=== 160 162 248
zh: 建立成功了，Host 為什麼看不到它？
en: Creation succeeded, so why can the host not see the namespace?
--- zh
因為 Create 只是建立，不會附加到任何 controller。這時它出現在 Allocated 清單，不在任何 controller 的 Active 清單。

要送 Controller Attach，再看 Active 清單，並用 Namespace Attached Controller list 確認接到哪幾個 controller。

用一般的 Identify Namespace 查還沒接上的 NSID，回傳的是全 0 的資料，不是錯誤。
--- en
Because Create only creates the namespace and does not attach it to any controller. It then appears in the allocated list but in no controller's active list.

Send Controller Attach, read the active list again, and use the Namespace Attached Controller list to confirm which controllers have it.

Asking the ordinary Identify Namespace about an NSID that is not attached returns zeros, not an error.
--- answer
因為 Create 只是建立，不會附加到任何 controller。這時它出現在 Allocated 清單，不在任何 controller 的 Active 清單，Host 自然看不到。要再送 Controller Attach。

接上之後，從兩個方向確認：這個 controller 的 Active 清單有沒有它，以及 Namespace Attached Controller list 有沒有這個 controller。
--- figures
B §8.1.17 662 | 建立的步驟 5 | 建立成功之後，namespace 還沒有接到任何 controller
B §3.2.1 F65-66 78-79 | Allocated 和 Active 的分類 | 存在和接上是兩個層次
B §5.2.14.2.1 F336 338 | Allocated 清單、Namespace Attached Controller list 那幾列 | 該用哪種 Identify 看哪一種資料
B §5.2.14.2.11 395 | 整節 | 哪些 controller 接了這個 namespace，什麼情況會被中止
N §4.1.5.1 84 | 第一段 | 對 inactive NSID 做 Identify，回傳什麼
--- explain
用 Namespace Management 建好了 namespace，也拿到 NSID，Host 重新掃描卻看不到新磁碟。從建立到能用，中間還有一步：

```draw 760 230 | namespace 的三個階段。建立前是 unallocated；Create 之後是 allocated 但 inactive；Controller Attach 之後，對被接上的 controller 是 active。
box a 10 20 210 60 "① 還沒建立\nunallocated"
line 220 50 280 50 arrow accent
text 250 40 "Create" middle
box b 284 20 210 60 "② 已建立，沒接上\nallocated、inactive" soft
line 494 50 540 50 arrow accent
text 517 40 "Attach" middle
box c 544 20 206 60 "③ 已接上\nactive" accent
text 115 120 "Allocated 清單：沒有" middle muted
text 115 150 "Active 清單：沒有" middle muted
text 389 120 "Allocated 清單：有" middle muted
text 389 150 "Active 清單：沒有" middle muted
text 647 120 "Allocated 清單：有" middle muted
text 647 150 "Active 清單：有" middle muted
caption 依 Base 2.4 §3.2.1 和 §8.1.17 整理。Active 只對被接上的 controller 成立。
```

① 還沒有這個 NSID。② 已經存在、占用了容量，但沒有接到任何 controller，開頭的例子就停在這裡。③ 才能讀寫，而且只對接上的那個 controller 有效，想讓另一個 controller 也能用，要再接一次。

停在 ② 的時候，用一般的 Identify Namespace 查它，回傳的是全 0 的資料，Status 卻是成功，很容易誤以為建立壞了。要看它的內容，得用專門查 allocated namespace 的那一種。

接上之後，用兩個方向互相驗證：

| 想確認 | 看哪裡 |
|---|---|
| 這個 controller 能不能用它 | Active 清單裡有沒有這個 NSID |
| 哪些 controller 接了它 | Namespace Attached Controller list，NSID 不能用廣播值 |
| 系統有哪些 I/O controller | Controller list，列出存在的 I/O controller |

兩邊應該對得起來：某個 controller 的 Active 清單有這個 NSID，那個 controller 就該出現在 Attached Controller list。
--- confuse
Create 成功之後，所有 controller 都能用它 | Create 不會附加，要另外送 Controller Attach
Identify Namespace 回傳全 0，代表命令失敗 | 對 inactive NSID，它回傳全 0 的資料，Status 並不是錯誤
Allocated 清單有它，就代表我這個 controller 能用 | 要看這個 controller 的 Active 清單
Namespace Attached Controller list 可以用廣播 NSID 查全部 | 廣播值會被中止，回 Invalid Field in Command

=== 161 163
zh: 附加和分離時，怎麼指定 controller？重複附加會怎樣？
en: How are controllers chosen when attaching or detaching, and what if a namespace is attached twice?
--- zh
用一個 Controller List 指定，裡面放 controller 的識別碼。SEL 選 Attach 或 Detach。

處理清單時遇到錯誤就停下來，不處理後面的項目，Error Information 會記下第一個失敗項目的位置。

重複附加會得到 Namespace Already Attached，分離沒接上的會得到 Namespace Not Attached。
--- en
Name the controllers in a Controller List holding their identifiers, and let SEL choose Attach or Detach.

Processing stops at the first entry that fails and the rest are not processed. Error Information records where the first failure was.

Attaching twice returns Namespace Already Attached, and detaching one that is not attached returns Namespace Not Attached.
--- answer
用一個 Controller List 指定，裡面放 controller 的識別碼，由小到大排列，SEL 選 Attach 或 Detach。重複附加會得到 Namespace Already Attached，分離沒接上的會得到 Namespace Not Attached，都不會被忽略。

處理清單時遇到錯誤就停下來，後面的項目不會處理，Error Information 會記下第一個失敗項目的位置。失敗之後，建議重新讀清單確認目前的狀態。
--- figures
B §5.2.24 444 | 第三段到第四段 | 命令用什麼資料結構，SEL 是什麼意思
B §4.6.1 F139 172 | Controller List 的格式 | 清單裡放什麼，最多幾個
B §5.2.24 F444 445 | 各個 Status 的說明 | 重複附加、沒接上就分離、私有 namespace、清單不合法
B §5.2.24 445 | Command Completion 的第一段 | 失敗時 Error Information 記什麼，後面的項目會不會處理
B §5.2.14.2.1 F338 378 | MAXDNA 和 MAXCNA | 一個 controller、一個 domain 最多接幾個
--- explain
腳本要把一個 namespace 接到三個 controller 上，其中一個在上一次已經接過。結果只收到一個失敗的 Status，到底接上了幾個？controller 是照清單一個一個處理的：

```draw 760 220 | Controller List 有三項。第一項處理完成，第二項因為已經附加而失敗，命令在這裡停止，第三項沒有處理。Error Information 記下第二項的位置。
box a 20 40 200 60 "① controller 1" soft
line 220 70 276 70 arrow accent
box b 280 40 200 60 "② controller 2\n已經接過" accent
line 480 70 536 70 dash
box c 540 40 200 60 "③ controller 3" dash
text 120 128 "處理過" middle muted
text 380 128 "失敗，在這裡停下來" middle accent
text 640 128 "沒有處理" middle muted
text 380 176 "Error Information 記下第一個失敗項目的位置" middle
caption 依 Base 2.4 §5.2.24 舉例。
```

② 出錯之後就停了，所以 ③ 一定還沒接上。① 呢？規格沒有說前面已經處理的項目會不會保留，所以不要推測，重新讀一次 Active 清單和 Attached Controller list。

要避免這種情況，可以先查再接，或一次只放一個 controller。

失敗的原因看 Status：

| Status | 發生的情況 |
|---|---|
| Namespace Already Attached | 已經接到那個 controller 了 |
| Namespace Not Attached | 要分離，但本來就沒接 |
| Namespace Is Private | 私有 namespace 已經接在一個 controller 上，再接第二個 |
| Controller List Invalid | 清單不合法，或清單裡有 Administrative controller |
| Namespace Attachment Limit Exceeded | 接上之後，超過 MAXCNA 或 MAXDNA 的上限 |
| I/O Command Set Not Supported 或 Not Enabled | controller 不支援，或被設定限制 |
| ANA Attach Failed | 接上會造成 ANA 狀態出問題，例如 Persistent Loss |
--- confuse
Controller List 可以放任何 controller | 不能放 Administrative controller，否則會得到 Controller List Invalid
一個命令失敗，其他項目照樣處理 | 出錯之後，後面的項目不會處理
重複附加沒有影響，會忽略 | 會得到 Namespace Already Attached
私有 namespace 可以接到兩個 controller | 已經接在一個上時，再接會得到 Namespace Is Private

=== 164 165 315
zh: 分離之後，為什麼還有命令成功？
en: After a detach, why do some commands still succeed?
--- zh
分離之後，那個 NSID 對這個 controller 變成 inactive。之前送出還沒完成的，和之後才送的命令，都照 inactive NSID 的規則處理。

一般的規則是回 Invalid Field in Command，但規格寫了「除非另有規定」。例如 Identify Namespace 對 inactive NSID 會回全 0 的資料。

在分離之前已經完成的命令，當然是成功的。
--- en
After a detach the NSID is inactive on that controller. Commands submitted earlier but not completed, and those submitted afterwards, are handled as if sent to an inactive NSID.

The general rule is Invalid Field in Command, but the specification says unless otherwise specified. For example, Identify Namespace returns zeros for an inactive NSID.

A command that completed before the detach was, of course, successful.
--- answer
可能那筆命令在分離之前就完成了，也可能是規格允許的例外。分離之後，還沒完成的和之後才送的命令，都照 inactive NSID 的規則處理，一般是得到 Invalid Field in Command。

例外寫在各個命令裡，例如 Identify Namespace 對 inactive NSID 會成功，並回傳全 0 的資料。另外，分離只針對指定的 controller，送到其他仍然接著的 controller 的命令照常成功。
--- figures
B §8.1.17 660 | 倒數第二段 | 分離、刪除之後，NSID 變成什麼，進行中的命令怎麼處理
B §3.2.1 78 | NSID and Namespace Relationships 的第一段 | inactive NSID 的預設結果
N §4.1.5.1 84 | 第一段 | 對 inactive NSID 做 Identify Namespace，回傳什麼
B §5.2.27 452 | 指定 inactive NSID 的那一項 | Sanitize Namespace 另外規定的 Status
--- explain
namespace 已經從 controller 分離，記錄裡卻還有命令回 Success，看起來像韌體漏掉檢查。先把命令放到時間軸上：

```draw 760 230 | 時間軸。分離之前完成的命令正常成功；分離時還沒完成的命令照 inactive 處理；分離之後才送的命令也照 inactive 處理，但 Identify 等有例外。
line 20 100 740 100 arrow
line 380 40 380 130 accent
text 380 30 "分離完成" middle strong
box a 60 60 180 56 "① 已經完成" soft
box b 290 60 180 56 "② 還沒完成" accent
box c 530 60 180 56 "③ 之後才送" dash
text 150 148 "成功，\n當時還接著" middle
text 400 160 "照 inactive 的規則，\n多數會失敗" middle
text 620 148 "照 inactive 的規則，\nIdentify 等有例外" middle
caption 依 Base 2.4 §8.1.17 整理。
```

① 的成功沒有問題。② 不會因為「已經開始」就保證做完。③ 的預設結果是 Invalid Field in Command，但規格加了一句「除非另有規定」，所以不同命令的結果不同：Identify Namespace 回全 0 的資料，Status 是成功；Sanitize Namespace 則規定要回 Invalid Namespace or Format。

看到成功時，依序確認三件事：

| 情況 | 為什麼 |
|---|---|
| 命令在分離之前就完成 | 當時 NSID 還是 active |
| Identify Namespace | 規格寫明，對 inactive NSID 回全 0 資料 |
| 命令送到另一個仍然接著的 controller | 分離是針對指定的 controller，共享 namespace 在其他 controller 上仍然是 active |

規格沒有再細寫時間點。要判斷一筆命令在分離之前還是之後完成，只能看它的完成時間。
--- confuse
分離之後，所有命令都會失敗 | 預設是 Invalid Field in Command，但有命令另有規定，例如 Identify 回全 0
分離會影響所有 controller | 分離只對指定的 controller，其他 controller 仍可使用
分離時，正在做的命令會做完 | 規格說還沒完成的也照 inactive NSID 的規則處理
inactive NSID 的 Status 都一樣 | 預設是 Invalid Field in Command，Sanitize 是 Invalid Namespace or Format

=== 166
zh: 刪除 namespace，要先分離嗎？
en: Does a namespace have to be detached before it is deleted?
--- zh
規格建議先分離，不是必須。刪除本身會讓 namespace 從所有 controller 上消失，沒有先分離，仍然會刪成功，只是接著的 controller 會收到事件。

刪除後，NSID 對整個 NVM subsystem 變成 unallocated。

NSID 填廣播值，代表刪除所有 namespace。
--- en
The specification recommends detaching first but does not require it. Deletion removes the namespace from every controller, and it succeeds even if still attached, though the controllers holding it receive events.

After deletion the NSID is unallocated in the whole NVM subsystem.

An NSID of the broadcast value deletes all namespaces.
--- answer
規格建議先分離，但不是必須。刪除本身就會讓 namespace 從所有 controller 上消失，沒有先分離，仍然會刪成功，差別在其他 controller 會收到什麼通知。

刪除後，NSID 對整個 NVM subsystem 變成 unallocated。要特別小心廣播值：NSID 填廣播值，代表刪除所有 namespace。
--- figures
B §5.2.25 446 | 第四段 | 建議先分離，沒分離會有什麼事件
B §8.1.17 662 | 刪除的範例步驟 1 到 4 | 有沒有接上，會收到哪些事件
B §8.1.17 663 | Namespace Deletion Asynchronous Event Reporting | 哪些 controller 會送事件，處理命令的那個會不會
B §8.1.17 660 | 倒數第二段 | 刪除後 NSID 變成什麼，進行中的命令怎麼處理
B §5.2.25 446 | Delete 的 NSID 說明和 Exported 那一段 | 廣播值的意思，什麼情況會得到 Command Sequence Error
--- explain
清理測試環境的工具直接刪除 namespace，沒有先分離，命令也成功了。另一台正在使用它的 Host 卻突然讀不到資料。兩種做法的結果相同，差別在別人有沒有準備：

```draw 760 240 | 兩種刪除方式。先分離再刪除：其他 Host 停止使用、逐一分離，最後刪除。直接刪除：一次就從所有 controller 消失，其他 controller 用事件通知。
text 10 30 "① 先分離，再刪除" start strong
box a1 10 46 220 54 "請各台 Host 停止使用"
line 230 73 266 73 arrow accent
box a2 270 46 220 54 "一個一個分離"
line 490 73 526 73 arrow accent
box a3 530 46 220 54 "刪除" soft
text 10 144 "② 直接刪除" start strong
box b1 10 160 220 54 "刪除" accent
line 230 187 266 187 arrow accent
box b2 270 160 480 54 "從所有 controller 同時消失，其他 controller 送出事件"
caption 依 Base 2.4 §5.2.25 和 §8.1.17 整理。
```

① 比較安全，每一台 Host 都有機會先把資料寫完。② 也合規格，但其他 Host 是在資料消失之後才收到通知，而且要事先開啟這種事件。處理刪除命令的那個 controller 不會通知自己的 Host。

誰會送事件，看刪除是透過什麼送出的：

| 刪除是透過什麼送出的 | 誰送事件 |
|---|---|
| Admin Submission Queue 上的命令 | 接著這個 namespace 且開啟 Attached 通知的其他 controller，以及開啟 Allocated 通知的其他 controller；處理命令的那個不送 |
| 別的管道，例如 Management Endpoint | 接著且開啟 Attached 通知的 controller，以及開啟 Allocated 通知的 controller，都要送 |

另外，如果要刪的是一個 Underlying Namespace，而它還對應著 Exported Namespace，controller 必須回 Command Sequence Error。
--- confuse
沒有先分離，Delete 就會失敗 | 規格只是建議，沒分離也能刪，只是會產生事件
刪除之後，NSID 只是 inactive | 對整個 NVM subsystem 變成 unallocated
處理刪除命令的 controller 也一定會收到事件 | 透過 Admin Submission Queue 刪除時，處理的那個不送
Delete 不能用廣播 NSID | Delete 的 NSID 填廣播值，就是刪除 NVM subsystem 內所有 namespace

=== 167 168 251
zh: namespace 變了，其他 controller 上的 Host 怎麼知道？清單放不下怎麼辦？
en: A namespace changed. How do hosts on other controllers learn of it, and what if the list overflows?
--- zh
controller 用非同步事件通知。接上、分離、屬性改變會有 Attached Namespace Attribute Changed。這幾種再加上建立、刪除，也會有 Allocated Namespace Attribute Changed。事件只說有變，哪幾個要讀對應的 log。

log 最多列 1024 個。超過時，第一個項目是廣播值，後面都是 0。

這個事件要先開啟才會送。
--- en
The controller reports through asynchronous events. Attach, detach and attribute changes raise Attached Namespace Attribute Changed, and those plus creation and deletion raise Allocated Namespace Attribute Changed. An event says only that something changed, so read the matching log for which ones.

The log lists at most 1,024 entries. Beyond that, the first entry is the broadcast value and the rest are zero.

The events are sent only after they are enabled.
--- answer
controller 用非同步事件通知。接上、分離、屬性改變，會有 Attached Namespace Attribute Changed；再加上建立和刪除，會有 Allocated Namespace Attribute Changed。兩種都要先開啟才會送。

事件只說有變，是哪幾個要讀對應的 log。log 最多列 1,024 個，超過時第一個項目是廣播值，後面都是 0，這時要重新用 Identify 把整份清單讀一遍。
--- figures
B §5.2.2 F155 186 | Attached Namespace Attribute Changed | 哪些變動會通知，怎麼清除
B §5.2.2 F155 188 | Allocated Namespace Attribute Changed | 哪些變動會通知，怎麼清除
B §5.2.13.1.5 226 | 整節 | Changed Attached Namespace List 列出哪些 namespace，放不下怎麼辦
B §5.2.13.1.27 290-291 | 整節 | Changed Allocated Namespace List 列出哪些，放不下怎麼辦
B §8.1.17 663 | Namespace Deletion Asynchronous Event Reporting | 刪除時哪些 controller 送事件
B §5.2.30.1.6 F474 467-468 | ANSAN 和 NAN 位元 | Host 要先開啟哪個通知
--- explain
兩台 Host 各用一個 controller，共用一個 namespace。其中一台刪掉了它，另一台要怎麼知道？通知分成三步，每一步說得更細一點：

```draw 760 230 | 三個步驟。事件只說有變；log 列出是哪幾個；Identify 說明變成什麼。log 放不下時，第一項是廣播值，要重新讀整份清單。
box a 10 40 190 70 "① 非同步事件\n有東西變了" accent
line 200 75 266 75 arrow accent
box b 270 40 210 70 "② 讀對應的 log\n是哪幾個" soft
line 480 75 546 75 arrow accent
box c 550 40 200 70 "③ Identify\n變成什麼"
line 375 110 375 150 arrow dash
text 375 172 "放不下：第一項是廣播值" middle
text 375 194 "改成重新讀整份清單" middle muted
caption 依 Base 2.4 Figure 155、§5.2.13.1.5 和 §5.2.13.1.27 整理。
```

① 沒有說是哪一個 namespace。② 列出的是「上次讀取之後」變過的，讀一次就把這段變動帶走，所以同一台 Host 上有兩個程式在讀，會有一個看不到內容。③ 才知道新的屬性。

兩種事件涵蓋的範圍不一樣：

| 事件 | 涵蓋的變動 | 清除方式 |
|---|---|---|
| Attached Namespace Attribute Changed | 接在這個 controller 上的 namespace 變了，或 Active 清單變了 | 讀 Changed Attached Namespace List，Retain Asynchronous Event 設 0 |
| Allocated Namespace Attribute Changed | 存在於 subsystem 的 namespace 變了，包括建立和刪除 | 讀 Changed Allocated Namespace List，Retain Asynchronous Event 設 0 |

開頭的例子，另一台 Host 要開啟其中一種通知，而且有 AER 在等，才收得到（[[Q88]]）。送出刪除命令的那個 controller 不會通知自己的 Host，因為它已經知道了。
--- confuse
收到事件，就知道改了哪個 namespace | 事件只說有變，哪幾個要讀 log
每個 controller 都會因為自己刪除 namespace 收到事件 | 透過 Admin Submission Queue 刪除時，處理的那個不送
log 滿了，後面的變動就丟掉 | 第一個項目變成廣播值，表示放不下，要重新 Identify 整份清單
不用先開啟，就會收到通知 | 要先用 Async Event Configuration 開啟

=== 169
zh: 重設或斷電之後，namespace 和附加關係還在嗎？
en: After a reset or power cycle, do namespaces and attachments remain?
--- zh
附加和分離的結果，規格寫明在所有重設事件之後都會保留，Virtualization Management 把 secondary controller 設成 offline 時也一樣。

namespace 本身在斷電之後的狀態，這幾節沒有逐句寫。有明確寫的是 NSID 可能在斷電後改變，但建議保持不變。

識別碼要看 UUID、NGUID 或 EUI64。
--- en
The result of attach and detach is written to persist across all reset events, and also when Virtualization Management sets a secondary controller offline.

What happens to the namespace itself after a power loss is not spelled out in these sections. What is written is that NSIDs may change across power off, though keeping them fixed is recommended.

Identity is shown by UUID, NGUID or EUI64.
--- answer
附加和分離的結果，規格寫明在所有重設事件之後都會保留，Virtualization Management 把 secondary controller 設成 offline 時也一樣。所以重設之後不需要重新附加。

NSID 可能在斷電後改變，規格只建議保持不變，所以認 namespace 要看 UUID、NGUID 或 EUI64。namespace 本身在斷電之後的保存方式，這幾節沒有逐句寫。
--- figures
B §5.2.24 444 | 第一段 | 附加和分離在哪些情況下會保留
B §3.2.1 80 | NSID and Namespace Usage 的後半 | 斷電之後 NSID 會不會變，建議怎麼做
B §3.2.1 80 | 同一段後半 | 用什麼識別碼確認是不是同一個 namespace
B §5.2.14.2.3 387 | 倒數第二段 | 識別碼清單在重設、格式化之後保留
--- explain
機器重新開機之後找不到磁碟，第一個被懷疑的常常是「附加關係在重設時消失了」。把三樣東西分開看，就能縮小範圍：

```draw 760 200 | 重設或斷電之後的三樣東西。附加關係保留；識別碼保留；NSID 在斷電後可能改變。
box a 10 40 236 70 "① 附加關係" soft
box b 262 40 236 70 "② 識別碼\nUUID、NGUID、EUI64" soft
box c 514 40 236 70 "③ NSID" dash
text 128 138 "所有重設之後都保留" middle accent
text 380 138 "重設和格式化之後都保留" middle accent
text 632 138 "斷電後可能改變，\n只建議保持不變" middle muted
caption 依 Base 2.4 §5.2.24、§5.2.14.2.3 和 §3.2.1 整理。
```

① 可以排除，Active 清單應該和重設前一樣，分離的結果也不會被還原。比較可疑的是 ③：開機設定如果用 NSID 認磁碟，編號一變就找不到了。改用 ② 就不會有這個問題，識別碼在哪裡查：

| 識別碼 | 在哪裡 |
|---|---|
| UUID | Namespace Identification Descriptor |
| NGUID | Identify Namespace，或 Namespace Identification Descriptor |
| EUI64 | 同上 |

至於 namespace 的內容和配置，在斷電之後的保存方式，規格在這幾節沒有逐句說明，不能從附加關係的規定推論出來。要確認時，以重新上電之後讀到的 Allocated 清單為準。
--- confuse
重設之後，要重新附加 namespace | 附加和分離在所有重設事件之後都保留
NSID 在斷電之後一定相同 | 規格說可能改變，只是建議保持不變
用 NSID 就能認出同一個 namespace | 要用 UUID、NGUID 或 EUI64
分離也會在重設之後恢復 | 分離同樣會保留，重設不會把它還原成附加

=== 170 247
zh: 私有和共享的 namespace 差在哪裡？
en: How do private and shared namespaces differ?
--- zh
私有 namespace 一次只能接到一個 controller。共享 namespace 可以同時接到兩個以上。建立時由 NMIC 決定，SHRNS 是 1 就是共享。

共享 namespace 在所有接著的 controller 上，NSID 必須相同，回傳的 Identify 內容也一樣。

私有 namespace 已經接在一個 controller 上，再接第二個，會得到 Namespace Is Private。
--- en
A private namespace attaches to only one controller at a time, and a shared one can attach to two or more at once. NMIC decides this at creation, and SHRNS of 1 means shared.

A shared namespace must have the same NSID on every controller that holds it, and Identify returns the same content.

Attaching a private namespace to a second controller returns Namespace Is Private.
--- answer
私有 namespace 一次只能接到一個 controller；共享 namespace 可以同時接到兩個以上。建立時由 NMIC 決定，SHRNS 是 1 就是共享，之後不能用附加的命令改變。

共享 namespace 在所有接著的 controller 上，NSID 必須相同，回傳的 Identify 內容也一樣。不同 controller 的命令之間如果有順序要求，要由 Host 自己維持。
--- figures
B §1.5.86 13 | private namespace 的定義 | 一次只能接一個 controller
B §1.5.96 14 | shared namespace 的定義 | 可以同時接兩個以上
B §5.2.14.2.1 F346 391 | NMIC 的 SHRNS 位元 | 這個 namespace 是私有還是共享
B §2.4.1 F20 35 | 兩個 controller 共用 namespace B | 共享時，NSID 和 Identify 的內容怎麼對應
B §2.4.1 35-36 | 圖後面兩段 | 並行存取時，誰負責順序
B §5.2.24 F444 445 | Namespace Is Private | 私有 namespace 被接到第二個 controller 的結果
N §4.1.6.4 F134 112 | NMIC | 建立時由 Host 指定
--- explain
想替一個 namespace 多接一條路徑，Attach 卻回 Namespace Is Private。不是命令填錯，而是建立的時候就決定了：

```draw 760 260 | 左邊私有 namespace 只能接一個 controller，接第二個會被拒絕。右邊共享 namespace 同時接兩個 controller，NSID 相同。
text 180 26 "① 私有" middle strong
box a1 30 44 130 56 "controller A" soft
box a2 200 44 130 56 "controller B" dash
box n1 90 170 180 56 "namespace\nSHRNS=0"
line 95 100 140 166 accent
line 265 100 224 166 dash muted
text 290 140 "被拒絕" middle muted
text 570 26 "② 共享" middle strong
box b1 420 44 130 56 "controller A" soft
box b2 590 44 130 56 "controller B" soft
box n2 480 170 180 56 "namespace\nSHRNS=1" accent
line 485 100 530 166 accent
line 655 100 612 166 accent
text 570 136 "NSID 相同" middle accent
caption 依 Base 2.4 §1.5.86、§1.5.96 和 §2.4.1 繪製。
```

① 的第二條路徑會被拒絕。要改成共享，只能建立一個新的 namespace，把資料搬過去。② 可以同時從兩邊讀寫，適合多路徑或叢集。

② 帶來幾件要注意的事：

| 項目 | 規格怎麼說 |
|---|---|
| NSID | 所有接著這個 namespace 的 controller，NSID 必須相同 |
| Identify 內容 | 各 controller 回傳的 Identify Namespace 內容相同 |
| 路徑辨識 | 有全域唯一的識別碼，可以用來判斷是不是同一個 namespace 的多條路徑 |
| 並行存取 | controller 可以同時操作；每個 controller 的操作，在它自己的寫入原子性範圍內是原子的 |
| 順序 | 不同 controller 的命令之間如果有順序要求，要由 Host 自己維持 |

好幾台 Host 一起寫同一個共享 namespace，SSD 不會替它們排隊，可以用 Reservation 避免互相蓋掉，見 [[Q329]]。

NSID 的唯一性也有規定。支援 Namespace Management、ANA、NVM Set 或 Sanitize Namespace 時，NSID 在整個 subsystem 內必須唯一；都沒有時，只有共享 namespace 的 NSID 必須唯一。
--- confuse
共享 namespace 可以在不同 controller 用不同的 NSID | 規格寫的是必須相同
共享就代表 Host 不用管寫入順序 | 不同 controller 之間的順序要由 Host 自己負責
私有 namespace 永遠只能存在一個 controller | 定義寫的是「一次」只能接到一個 controller
私有和共享要在接上時才選 | 在建立時由 NMIC 決定
