slug: errors
zh: 錯誤：看懂命令為什麼失敗
en: Errors: understanding why a command failed
intro-zh: 命令失敗時，controller 會在 CQE 的 Status 裡說明原因，有時還會在 Log 裡留下更多資料。這一冊先講幾組容易看錯的 Status，再講一筆錯誤會影響多大的範圍，最後是怎麼用 Log 找出原因，以及幾種紀錄對不起來時該怎麼判斷。Status 各個欄位的讀法，在「命令」那一冊。
intro-en: When a command fails, the controller gives the reason in the Status field of the CQE and sometimes leaves more in a log. This volume starts with status codes that are easily misread, then covers how far one error reaches, and ends with using the logs to find the cause and judging records that do not agree. How to read the parts of the Status field is covered in the commands volume.

=== 94 95
zh: Status 的名稱很像時，怎麼知道該改哪裡？
en: When status names look alike, how do you know what to correct?
--- zh
看兩件事：它說的是哪個東西，以及是哪個命令回的。同樣是「容量不夠」，不同命令指的是不同層的容量。

Command Specific 類的 Status 要和命令一起解讀，所以只看名稱會改錯地方。

像失敗的不一定是失敗。Firmware Commit 回 Firmware Activation Requires Controller Level Reset，表示韌體已經存好，只差重設。
--- en
Look at two things: what the status talks about and which command returned it. "Not enough capacity" from different commands means capacity at different levels.

A Command Specific status is read together with its command, so going by the name alone leads to the wrong correction.

A name that sounds like a failure may not be one. For Firmware Commit, Firmware Activation Requires Controller Level Reset means the image is stored and only a reset is missing.
--- figures
B §4.2.3.2 F104 151-152 | 兩欄對照著看 | 每個 Status 屬於哪個命令
B §5.2.25 F449 448 | Namespace Insufficient Capacity | 建立 namespace 時缺的是哪種容量
B §5.2.3 F165 195 | Insufficient Capacity | 建立 Endurance Group 或 NVM Set 時缺的是哪種容量
B §4.2.3.1 F103 150 | Capacity Exceeded | 超過的是 namespace 本身的容量
B §5.2.9 F189 204 | 三個 Firmware Activation Requires 的說明 | 開頭都寫著 firmware commit 已經成功
--- explain
先看最容易混在一起的三個「容量不夠」。NVMe 的容量是一層一層分下去的，三個 Status 各自管其中一層：

```draw 760 250 | 容量由外到內分三層：整個裝置或 domain 的容量、Endurance Group 和 NVM Set、namespace。在外層建立群組時不夠，是 Insufficient Capacity；建立 namespace 時不夠，是 Namespace Insufficient Capacity；存取超過 namespace 時，是 Capacity Exceeded。
box a 10 20 390 216 ""
text 26 44 "整個裝置的容量" start muted
box b 34 60 342 160 ""
text 50 84 "Endurance Group、NVM Set" start muted
box c 64 104 282 96 "namespace" soft
line 400 44 444 44 arrow accent
text 454 40 "建立群組時不夠" start
text 454 60 "Insufficient Capacity" start accent
line 376 130 444 130 arrow accent
text 454 126 "建立 namespace 時不夠" start
text 454 146 "Namespace Insufficient Capacity" start accent
line 346 190 444 206 arrow accent
text 454 204 "存取超過 namespace 的容量" start
text 454 224 "Capacity Exceeded" start accent
caption 依 Base 2.4 Figure 103、165、449 整理，省略 domain 這一層。
```

前兩個 Status 有個方便的地方：controller 可以在 Error Information log 的 Command Specific Information 欄位說明總共需要多少容量，Host 不用自己猜還差多少。

和「編號」有關的 Status 也可以用同樣的方法看：

| Status | 哪個命令會回 | 問題在哪裡 |
|---|---|---|
| Invalid Namespace or Format | 指定 namespace 的命令 | namespace 或它的格式不能用 |
| Invalid Log Page | Get Log Page | 這份 Log 不存在或不支援 |
| Invalid Queue Identifier | 建立或刪除 I/O queue | 編號是 Admin Queue 的、超出範圍，或新 queue 的編號已經有人用 |
| Completion Queue Invalid | 建立 I/O SQ | 要配對的 CQ 編號合理，但還沒建立 |
| Invalid Queue Size | 建立 I/O queue | 項目數量不合法 |
| Invalid Interrupt Vector | 建立 I/O CQ | 指定的中斷不能用 |

Completion Queue Invalid 和 Invalid Queue Identifier 特別容易混淆。建立 SQ 時會同時填兩個編號：SQ 自己的和要配對的 CQ 的。CQ 的編號在範圍內、只是還沒建立，才是 Completion Queue Invalid。SQ 的編號有問題，或 CQ 的編號是 0、超出範圍，都是 Invalid Queue Identifier（[[Q15]]）。

韌體的 Status 要分成兩群。Invalid Firmware Slot 和 Invalid Firmware Image 是真的沒有做成。三個 Firmware Activation Requires 開頭的 Status，意思是韌體已經存好，但要經過指定的重設才會開始使用。名稱後半就是要求的重設：Controller Level Reset、Conventional Reset 或 NVM Subsystem Reset。做了範圍比較小的重設，裝置會繼續用原來的韌體。

同一個名稱換了命令，意思也會變。Sanitize 也可能回 Firmware Activation Requires 開頭的 Status，這時說的是「有韌體在等重設，所以清除沒有開始」。
--- confuse
看到容量不夠，就刪掉一些資料 | 先看是哪一層不夠。建立 namespace 時缺的是還沒分配出去的容量
Firmware Activation Requires 開頭的都是更新失敗 | 對 Firmware Commit 來說，韌體已經存好，只是還沒啟用
Get Log Page 的 NSID 填錯，會回 Invalid Namespace or Format | 如果那份 Log 說的是整個 controller 或 subsystem，規格要求回 Invalid Field in Command
不支援的 Log 一定回 Invalid Log Page | 依 2.2 版以前的規格做的 controller，可能回 Invalid Field in Command

=== 96
zh: Data Transfer Error、Internal Error、Namespace Not Ready，問題各在哪裡？
en: Where is the problem with Data Transfer Error, Internal Error and Namespace Not Ready?
--- zh
Data Transfer Error 是資料在 Host 和 controller 之間沒有傳好。Internal Error 是 controller 自己內部出錯。Namespace Not Ready 是 namespace 現在還不能存取。

前兩種表示這次沒有做成，收到的資料不能用。最後一種可能只要等，DNR 會說明重送有沒有機會成功。

CSTS.RDY 為 1，只表示 controller 準備好了，不保證 namespace 也好了。
--- en
Data Transfer Error means the data did not move properly between the host and the controller. Internal Error is a fault inside the controller. Namespace Not Ready means the namespace cannot be accessed for now.

The first two say that the command did not succeed and that received data must not be used. The last may only need time, and DNR tells whether a later retry may succeed.

CSTS.RDY of 1 says that the controller is ready. It does not promise that the namespaces are.
--- figures
B §4.2.3.1 F103 147 | Data Transfer Error、Internal Error | 兩種錯誤各自的定義
B §4.2.3.1 F103 150 | Namespace Not Ready | 不包括 ANA 造成的情況，DNR 怎麼看
B §9.3 825 | 第二段 | Host 給了不存在的記憶體位址，會得到哪個 Status
B §9.4 825 | 整節 | 內部錯誤時，已經傳來的資料能不能用
B §3.5.3 110 | 兩種 ready 模式的說明 | 為什麼 RDY 為 1 時，namespace 可能還沒好
--- explain
一筆讀取命令要經過三個地方，三個 Status 剛好各指一處：

```draw 760 170 | 由左到右是 Host 記憶體、controller、namespace。Host 記憶體和 controller 之間傳輸出錯是 Data Transfer Error；controller 內部出錯是 Internal Error；namespace 還不能用是 Namespace Not Ready。
box a 10 40 180 64 "Host 記憶體"
box b 290 40 180 64 "controller" soft
box c 570 40 180 64 "namespace"
line 290 72 194 72 arrow accent
line 570 72 474 72 arrow
text 240 130 "Data Transfer Error" middle accent
text 240 152 "資料沒有傳好" middle muted
text 380 130 "Internal Error" middle accent
text 380 152 "內部出錯" middle muted
text 660 130 "Namespace Not Ready" middle accent
text 660 152 "現在還不能存取" middle muted
caption 以讀取為例，箭頭是資料的方向。依 Base 2.4 Figure 103 整理。
```

**Data Transfer Error** 常見的原因在 Host 這一邊，例如命令裡的記憶體位址根本不存在。規格把這類記憶體存取錯誤列為嚴重錯誤，沒有 Host 介入就無法恢復。所以要檢查的是 Host 給的位址，而不是儲存媒體。

**Internal Error** 是 controller 處理這筆命令時內部故障，例如它自己的記憶體出錯。規格提醒，這時就算有資料傳過來，也只能用來回報或診斷錯誤，不能當成正確的資料。詳細內容應該另外用非同步事件通知，Host 可以選擇重送，或把錯誤往上回報。

**Namespace Not Ready** 最常出現在剛啟用的時候。如果 Host 選了不等儲存媒體的 ready 模式，controller 會先說自己準備好，namespace 隨後才好。這段期間收到這個 Status、而且 DNR 是 0，是規格允許的。過了 CRTO 裡宣告的等待時間，就不能再用這個理由要 Host 等。如果 Host 選的是另一種「等媒體」的模式，RDY 變成 1 之後就不允許這樣回。

還有一個很像的 Status，Admin Command Media Not Ready。它只用在 Admin 命令：命令需要讀寫儲存媒體，但媒體還沒準備好。只有上面那種「不等媒體」的模式才會出現。
--- confuse
Internal Error 就是 controller 壞了，CFS 會變成 1 | 它只說這一筆命令失敗。CFS 是連 CQE 都寫不出來時才用（[[Q6]]）
命令失敗了，但資料看起來是對的，可以用 | 失敗時 Host 必須忽略讀到的資料
RDY 是 1，所有 namespace 就能讀寫 | 要看 ready 模式，namespace 可能比較晚才好
Namespace Not Ready 也用來表示 ANA 路徑不能用 | ANA 的情況另外有自己的 Status

=== 97
zh: 命令被中止時，怎麼從 Status 看出是誰造成的？
en: When a command is aborted, how does the status tell who caused it?
--- zh
被中止的命令，Status 會直接說明原因：Host 要求中止、SQ 被刪除、同組的另一筆命令失敗，或即將斷電。

這些不是命令本身填錯，原樣檢查命令是找不到問題的，要回頭看當時發生了什麼事。

不是每一筆被中止的命令都有 CQE。重設或刪除 SQ 時，可能完全沒有回覆。
--- en
The status of an aborted command names the cause: the host asked for it, its SQ was deleted, the other command of its pair failed, or power is about to be lost.

The command itself was not filled in wrongly. Checking its fields finds nothing, so look at what else was happening.

Not every aborted command gets a CQE. After a reset or the deletion of its SQ there may be no answer at all.
--- figures
B §4.2.3.1 F103 147-148 | 名稱裡有 Abort 的幾個 Status | 每一種中止的原因
B §3.4.2 102 | 列出的各項要求 | 一組 fused 命令要怎麼放，其中一筆失敗時怎麼辦
B §3.7.3 124 | 最後一段 | 刪除 queue 時，被中止的命令不一定有 CQE
B §3.7.2 123 | Note that all CLRs 那一段 | 哪些重設會讓 controller 立刻無法回報
--- explain
同樣是「命令沒有做完」，原因可能來自四個方向：

| Status | 誰造成的 | 接下來看哪裡 |
|---|---|---|
| Command Abort Requested | Host 送了 Abort 或 Cancel | 是哪一段程式決定中止的 |
| Command Aborted due to SQ Deletion | Host 刪除了這個 SQ | 為什麼在還有命令時刪除 queue |
| Command Aborted due to Failed Fused Command | 同組的另一筆命令失敗 | 看另一筆命令的 Status |
| Command Aborted due to Missing Fused Command | 找不到同組的另一筆 | 兩筆是否相鄰、有沒有一起送出 |
| Commands Aborted due to Power Loss Notification | 收到即將斷電的通知 | 電源方面的事件 |
| Command Aborted due to Preempt and Abort | 另一個 Host 用 reservation 的命令中止它 | reservation 現在由誰持有 |

中間兩個和 fused 命令有關。Fused 是把兩筆命令綁成一組，要一起做、中間不能插入別的。兩個 Status 的差別在於：

```draw 760 210 | 上排：兩筆命令相鄰，第一筆失敗，第二筆得到 Failed Fused Command。下排：兩筆中間夾了別的命令，綁在一起的條件不成立，得到 Missing Fused Command。
text 10 50 "有配成一組" start strong
box a 130 22 180 44 "第一筆：失敗" dash
box b 316 22 180 44 "第二筆" soft
line 500 44 540 44 arrow accent
text 550 40 "Failed Fused Command" start accent
text 550 60 "去看第一筆為什麼失敗" start muted
text 10 140 "沒有配成一組" start strong
box c 130 112 118 44 "第一筆" soft
box d 254 112 118 44 "別的命令" dash
box e 378 112 118 44 "第二筆" soft
line 500 134 540 134 arrow accent
text 550 130 "Missing Fused Command" start accent
text 550 150 "兩筆要放在相鄰的位置" start muted
caption 依 Base 2.4 §3.4.2 整理。
```

**沒有 CQE 的情況**也要算進去。controller 要有辦法寫 CQE，才能告訴 Host 原因。突然斷電或 PCIe 重設時，controller 會立刻失去和 Host 的聯繫，還沒完成的命令就沒有任何回覆。刪除 SQ 時，規格也說被中止的命令「可能有，也可能沒有」CQE。所以 Host 不能用「等到 CQE」當成命令結束的唯一依據，重設之後的處理方式見 [[Q115]]。

看到 Commands Aborted due to Power Loss Notification，表示 controller 事先收到通知，還來得及回報。真正突然斷電時，看不到這個 Status。
--- confuse
被中止就表示命令什麼都沒做 | 中止之前可能已經做了一部分
每一筆被中止的命令都有 CQE | 重設或刪除 SQ 時可能沒有
Failed 和 Missing Fused Command 意思一樣 | 前者是另一筆失敗，後者是根本沒有配成一組
每次斷電都會看到 Power Loss Notification 的 Status | 要先收到通知才有機會回報，突然斷電不會有

=== 104
zh: 一筆命令失敗，會不會影響其他命令？
en: Does one failed command affect the others?
--- zh
通常不會。多數錯誤只和那一筆命令有關，queue 還是好的，其他命令應該繼續處理。

錯誤影響多大，要看壞掉的是什麼：只有命令、整個 queue，還是連 Admin Queue 都不能用。範圍不同，恢復的方法也不同。

命令失敗後要不要重送，由 Host 決定。controller 回報失敗之後，不會再自己重做。
--- en
Usually not. Most errors concern only that command. The queue is still sound and the other commands should go on.

How far an error reaches depends on what broke: the command alone, a whole queue, or even the Admin Queue. Each case is recovered differently.

Whether to send the failed command again is the host's decision. Once a failure is reported, the controller does not repeat the command on its own.
--- figures
B §9.1 825 | 三個段落 | 三種影響範圍，各自建議怎麼處理
B §3.3.1.2 89 | 寫入無效 Doorbell 值的那一段 | 什麼時候整個 queue 要刪掉重建
B §9.5 825-826 | 整節 | controller 已經無法回報時怎麼辦
--- explain
可以用「壞掉的是哪一層」來決定要處理多大的範圍：

```draw 760 270 | 三層由小到大：只有一筆命令出錯，其他照常；一個 queue 出問題，刪除並重建它；Admin 命令嚴重錯誤或刪除 queue 沒有回覆，重設整個 controller。
box a 10 20 230 60 "只有這一筆命令" soft
line 240 50 296 50 arrow accent
text 306 46 "其他命令照常處理" start strong
text 306 68 "例如欄位不合法、媒體讀取錯誤" start muted
box b 10 105 230 60 "這個 queue 不能再用"
line 240 135 296 135 arrow accent
text 306 131 "刪除並重建相關的 queue" start strong
text 306 153 "例如命令指定了無效的 CQ、Doorbell 寫錯" start muted
box c 10 190 230 60 "連管理 queue 都有問題" accent
line 240 220 296 220 arrow accent
text 306 216 "重設整個 controller" start strong
text 306 238 "例如 Admin 命令嚴重錯誤，或刪除 queue 沒有回覆" start muted
caption 依 Base 2.4 §9.1 整理。
```

**為什麼多數錯誤可以不管其他命令？** controller 把每筆命令當成獨立的工作，一筆的欄位填錯，不會讓別筆變成錯的。CQE 能正常送到，也證明 queue 還在運作。因為一筆錯誤就重設，反而會讓其他正常的命令全部中斷。

**什麼時候 queue 也不能用？** 當雙方對 queue 的狀況已經認知不同時。規格舉的例子是命令指定了無效的 CQ，相關的 queue 可能就不能正常運作。另一個例子是 Doorbell 寫了不合理的位置，controller 不會再從這個 SQ 取命令。這時繼續送也沒有用，要把 queue 刪除再建立。刪除 SQ 會中止裡面所有的命令，所以同一個 SQ 的其他命令也會受影響。

**為什麼刪除 queue 沒有回覆就要重設？** 刪除和建立 queue 都要靠 Admin Queue。Admin Queue 已經不回應，就沒有更小範圍的工具可以用了。
--- confuse
命令失敗，就要重設 controller | 多數錯誤只要處理那一筆
後面的命令成功了，前面的錯誤就不重要 | 每一筆是獨立的，失敗的那一筆仍然沒有做成
重建 queue 不會影響其他命令 | 同一個 SQ 裡還沒完成的命令都會被中止
controller 會自動重試失敗的命令 | 要不要重送由 Host 決定，先看 DNR（[[Q35]]）

=== 99 103 301
zh: 命令失敗了，Error Information log 一定會多一筆紀錄嗎？
en: Does every failed command add an entry to the Error Information log?
--- zh
不一定，要看 CQE 的 More。1 表示這筆命令還有更多說明，可以到 Error Information log 找；0 表示沒有額外的說明，找不到紀錄是正常的。

這份 log 是用來補充 CQE 寫不下的內容，不是所有失敗命令的清單。

More 是 1 卻找不到，也不能馬上說是韌體的錯。先排除重設後清空、被新的紀錄擠掉，以及問錯 controller。
--- en
No. It depends on More in the CQE. A 1 says that this command has more information in the Error Information log. A 0 says there is none, so finding no entry is normal.

The log adds what does not fit in a CQE. It is not a list of every failed command.

Even with More at 1 and nothing found, do not blame the firmware at once. First rule out a reset that emptied the log, newer entries that pushed it out, and asking the wrong controller.
--- figures
B §4.2.3 F101 145 | M 欄位 | 0 和 1 各代表什麼
B §5.2.13.1.2 218 | 開頭兩段 | 什麼情況會提供紀錄，這份 log 屬於誰
B §5.2.13.1.2 218 | Figure 212 前面的最後一句 | 斷電和重設時建議清空
--- explain
CQE 只有一點點空間，能說的只有「哪一類、哪一種錯誤」。如果 controller 還知道更多，例如是哪個欄位填錯，就寫進 Error Information log，再把 More 設為 1，提醒 Host 去看。

所以判斷時要同時看兩件事：

| More | log 裡有沒有這筆 | 怎麼判斷 |
|---|---|---|
| 0 | 沒有 | 正常。controller 已經說了沒有更多資訊 |
| 1 | 有 | 正常，用它找出原因（[[Q100]]） |
| 1 | 沒有 | 先排除下面的原因，都不是，才是前後不一致 |
| 0 | 有 | 先確認是不是同一筆命令。確定是，兩邊的說法就不一致 |

More 是 1 卻沒有紀錄，常見的原因有三個：

- **清空了**：規格建議在斷電和 controller 重設時清空這份 log。先重設再讀，自然看不到。
- **擠掉了**：能保留的筆數有上限，滿了之後會丟掉最舊的（[[Q78]]）。
- **問錯對象**：每個 controller 有自己的一份。命令送給哪個 controller，就要向哪個 controller 讀。

這份 log 還會記另一種內容：和特定命令無關的錯誤。這種錯誤沒有 CQE 可以帶消息，controller 會用 Error 類的非同步事件通知 Host。所以 log 裡也可能出現找不到對應命令的紀錄，這並不奇怪。

驗證韌體時，合理的測試方法是：製造一個錯誤，看 More 是 0 還是 1，再檢查 log 的內容和它說的是否一致。只檢查「有沒有多一筆」，會把合格的裝置判成不合格。
--- confuse
每個失敗的命令都要有紀錄 | 規格只把 More 和額外資訊連在一起，沒有要求每次都記
More 是 1 表示錯誤比較嚴重 | 只表示有更多資料可以看
沒有紀錄，就是命令沒有失敗 | 命令的結果看 CQE，log 只是補充
log 裡的每一筆都對得到一筆命令 | 也會記和命令無關的錯誤

=== 100 101 102
zh: 怎麼把一筆錯誤紀錄，對回出錯的命令和欄位？
en: How is an error entry traced back to the command and the field?
--- zh
用 SQID 和 CID 找到是哪一筆命令，用 Parameter Error Location 找到是命令裡的哪個位置。Error Count 是每筆錯誤自己的編號，用來分辨新舊。

CQE 只說錯誤的種類，這裡會指出位置，少了很多猜測。

CID 用完會再分配給別的命令，所以只比對編號可能認錯，還要看 Error Count 和時間。
--- en
SQID and CID identify the command. Parameter Error Location points to the place inside it. Error Count is the number of the error itself and tells new from old.

A CQE only names the kind of error. The entry points to the place, which saves much guessing.

A CID is reused once its command is finished. Matching the number alone can pick the wrong command, so use Error Count and the time as well.
--- figures
B §5.2.13.1.2 F212 218 | ECNT、SQID、CID | 每筆錯誤的編號，以及對應的命令
B §5.2.13.1.2 F212 219 | STS 和 Parameter Error Location | 當時的 Status，以及出錯的位置
B §5.2.13.1.2 F212 219 | CSI、OPC、CSINFO | 是哪一種命令，有沒有命令專屬的補充
B §4.1.1 F92 139 | CID 欄位 | 為什麼 CID 不要用最大的那個值
--- explain
一筆紀錄可以和三個地方對照：

```draw 760 260 | 錯誤紀錄的 SQID 和 CID 對應到 CQE 和命令；STS 對應 CQE 的 Status；Parameter Error Location 指向命令裡出錯的位置；Error Count 用來和上次讀到的編號比較。
box e 270 20 220 220 "" soft
text 380 44 "一筆錯誤紀錄" middle strong
box e1 285 58 190 36 "Error Count"
box e2 285 102 190 36 "SQID、CID"
box e3 285 146 190 36 "STS"
box e4 285 190 190 36 "Parameter Error Location"
box q 10 102 180 80 "CQE\nSQID、CID、Status"
line 285 120 194 120 arrow accent
line 285 164 194 164 arrow accent
box c 570 146 180 80 "原來的命令\n（Host 自己留的內容）"
line 475 208 566 208 arrow accent
line 475 120 660 120 accent
line 660 120 660 142 arrow accent
box o 570 40 180 44 "上次讀到的編號" dash
line 475 76 566 66 arrow accent
caption 依 Base 2.4 Figure 212 整理。
```

1. **先確認是新的。** 把 Error Count 和上次讀到的比較，比較大的才是之後發生的。編號在斷電之後仍然往上加，0 表示這一格沒有內容。
2. **找到命令。** SQID 加 CID 才能指到一筆命令。只看 CID 不夠，不同的 SQ 可以用同樣的 CID。紀錄裡也有 Opcode 和 NSID，可以再確認一次。
3. **找到欄位。** Parameter Error Location 說出錯的是命令的第幾個 byte、第幾個 bit。如果出錯的欄位跨了好幾個 byte 或 bit，它指的是其中最低的 byte 和 bit，也就是欄位開始的地方。所以要對照命令格式，看從那裡開始的是哪個欄位。
4. **對照原來的內容。** controller 不會把整筆命令還給 Host，要用 Host 自己留的內容，才能知道當時填了什麼。

**STS 和 CQE 的 Status 要一樣嗎？** Status 的部分應該一樣，因為它就是從那筆 CQE 來的。Phase Tag 例外：規格只說「可以」放，所以比對時不要算進去。

**不屬於任何命令的錯誤**，SQID、CID 和 Parameter Error Location 都會填最大值。規格建議 Host 不要用最大值當 CID，就是為了不和這個記號混淆。這種紀錄的 Status 是 controller 挑一個最接近的，不是某筆 CQE 的內容。
--- confuse
CID 一樣，就是同一筆命令 | 還要 SQID 一樣，而且 CID 之後會重複使用
Error Count 是累計錯了幾次，數字大表示裝置有問題 | 它是紀錄的編號，用來分辨先後和有沒有漏掉
STS 和 CQE 要每個 bit 都一樣 | Phase Tag 不一定一樣
指到的那一個 bit 就是唯一的錯誤 | 它是整個欄位的最低位置

=== 106 302 320
zh: 幾種紀錄對不起來時，怎麼判斷是不是韌體有問題？
en: When different records disagree, how do you judge whether the firmware is wrong?
--- zh
先確認它們說的是同一件事。CQE 是一筆命令的結果，Error Information 補充某些錯誤，Persistent Event Log 記的是整個 subsystem 的重大事件，本來就不會一一對應。

真正的矛盾，是兩邊都應該有紀錄，卻說得不一樣。

規格的用字也要看：shall 沒做到才是不符合規格，should 只是建議。
--- en
First make sure they describe the same thing. A CQE is the result of one command, Error Information adds to some errors, and the Persistent Event Log keeps major events of the whole subsystem. They were never meant to match one to one.

A real contradiction is when both should hold a record and the records say different things.

The wording of the specification matters too. Only a missed shall fails the specification, while should is a recommendation.
--- figures
B §4.2.3 F101 145-146 | 整張表 | 一筆命令的結果有哪些內容
B §5.2.13.1.2 218 | 開頭兩段 | Error Information 記什麼，屬於哪個 controller
B §5.2.13.1.14 244 | 整頁 | Persistent Event Log 記什麼，順序、省略和刪除的規則
B §1.4.1 3 | shall 和 should 的定義 | 哪些是必須做到的，哪些是建議
--- explain
三種紀錄的用途不同，先記住各自的範圍：

| | CQE | Error Information | Persistent Event Log |
|---|---|---|---|
| 記什麼 | 一筆命令的結果 | 某些錯誤的詳細資料 | 不屬於特定命令的重大事件 |
| 屬於誰 | 送出那筆命令的 queue | 一個 controller | 整個 subsystem |
| 重設之後 | 沒完成的可能沒有 | 建議清空 | 必須保留 |

看到對不起來時，照下面的順序排除：

```draw 760 310 | 依序問四個問題：是不是同一個對象、時間中間有沒有重設、這種紀錄有沒有支援、規格用的是 shall 還是 should。都排除後仍然不一致，才是問題。
box a 10 20 330 48 "說的是同一個 controller、同一件事嗎？"
line 175 68 175 88 arrow accent
box b 10 92 330 48 "中間有沒有重設、被擠掉、被省略？"
line 175 140 175 160 arrow accent
box c 10 164 330 48 "這種紀錄有支援嗎？"
line 175 212 175 232 arrow accent
box d 10 236 330 48 "規格寫的是 shall 還是 should？"
line 340 260 416 260 arrow accent
text 378 250 "shall" middle
box e 420 232 330 56 "真的不一致，值得深入查" accent
line 340 44 412 44 arrow muted
line 340 116 412 116 arrow muted
line 340 188 412 188 arrow muted
text 420 40 "不是：本來就不用相同" start muted
text 420 62 "例如向另一個 controller 讀 log" start muted
text 420 120 "有：缺少紀錄是合理的" start muted
text 420 192 "沒有：不能要求它出現" start muted
caption 整理自 Base 2.4 §5.2.13.1.2、§5.2.13.1.14 和 §1.4.1。
```

用這個順序看幾個實際的情況：

| 看到的情況 | 判斷 |
|---|---|
| 命令失敗，但 Persistent Event Log 沒有紀錄 | 正常。它記的不是每一筆命令 |
| 同一筆命令，CQE 和 Error Information 的 Status 不同 | 矛盾。紀錄裡的 Status 就是那筆 CQE 的 Status |
| Format 的完成事件說成功，但 Host 沒收到 CQE | 合理。中間重設過，CQE 就沒有了 |
| 兩個事件的前後順序，和記錄的時間不一致 | 不能直接下結論。順序怎麼決定，由廠商自己選 |
| 影響兩個 controller 的重設，只有一筆事件 | 合理。規格建議只由其中一個記錄 |

**要驗證一整項功能時**，也可以把這些介面串起來看，四個部分缺一不可：

1. 支援：Identify 和 Log 宣告了哪些能力。
2. 結果：命令的 CQE 怎麼說。
3. 狀態：做完之後，重新讀到的設定或進度是不是真的改變了。
4. 紀錄：該有的通知和事件有沒有出現。

每一項先找出規格的原文，再寫成檢查的條件，並且記下它是 shall 還是 should。這樣發現不一致時，才知道那是缺陷，還是規格允許的選擇。
--- confuse
三種紀錄應該互相對得上 | 記的範圍不同，缺少不等於矛盾
Persistent Event Log 裡排在前面的一定比較新 | 規格只說建議較新的排前面，先後怎麼決定由廠商選
沒照 should 做，就是不符合規格 | should 是強烈建議，shall 才是必須
Log 是選配的，所以內容怎麼寫都可以 | 選配的功能一旦做了，就要照規格定義的方式做
