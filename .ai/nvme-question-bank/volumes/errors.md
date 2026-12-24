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
--- answer
看兩件事：它說的是哪個東西，以及是哪個命令回的。同樣是「容量不夠」，Insufficient Capacity、Namespace Insufficient Capacity 和 Capacity Exceeded 指的是不同層的容量，要處理的地方也不同。

Command Specific 類的 Status 要和命令一起解讀。像失敗的也不一定是失敗：Firmware Commit 回 Firmware Activation Requires Controller Level Reset，表示韌體已經存好，只差重設。
--- figures
B §4.2.3.2 F104 151-152 | 兩欄對照著看 | 每個 Status 屬於哪個命令
B §5.2.25 F449 448 | Namespace Insufficient Capacity | 建立 namespace 時缺的是哪種容量
B §5.2.3 F165 195 | Insufficient Capacity | 建立 Endurance Group 或 NVM Set 時缺的是哪種容量
B §4.2.3.1 F103 150 | Capacity Exceeded | 超過的是 namespace 本身的容量
B §5.2.9 F189 204 | 三個 Firmware Activation Requires 的說明 | 開頭都寫著 firmware commit 已經成功
--- explain
SSD 明明還有一半是空的，建立 namespace 卻說容量不夠。「容量」在 NVMe 裡是一層一層分下去的，三個很像的 Status 各自管其中一層：

```draw 760 250 | 容量由外到內分三層：整個裝置或 domain 的容量、Endurance Group 和 NVM Set、namespace。在外層建立群組時不夠，是 Insufficient Capacity；建立 namespace 時不夠，是 Namespace Insufficient Capacity；存取超過 namespace 時，是 Capacity Exceeded。
box a 10 20 390 216 ""
text 26 44 "整個裝置的容量" start muted
box b 34 60 342 160 ""
text 50 84 "Endurance Group、NVM Set" start muted
box c 64 104 282 96 "namespace" soft
line 400 44 444 44 arrow accent
text 454 40 "① 建立群組時不夠" start
text 454 60 "Insufficient Capacity" start accent
line 376 130 444 130 arrow accent
text 454 126 "② 建立 namespace 時不夠" start
text 454 146 "Namespace Insufficient Capacity" start accent
line 346 190 444 206 arrow accent
text 454 204 "③ 存取超過 namespace 的容量" start
text 454 224 "Capacity Exceeded" start accent
caption 依 Base 2.4 Figure 103、165、449 整理，省略 domain 這一層。
```

① 是還沒分給任何群組的容量不夠。② 是群組裡剩下的不夠分給新的 namespace，開頭那個例子就是這一種，刪除 namespace 裡的檔案沒有用，因為那些空間早就分配出去了。③ 是讀寫超過 namespace 本身的大小，和裝置還剩多少無關。

① 和 ② 有個方便的地方：controller 可以在 Error Information log 說明總共需要多少容量，Host 不用自己猜還差多少。

其他常見的 Status，也用「哪個命令回的、說的是哪個東西」來分：

| Status | 哪個命令會回 | 問題在哪裡 |
|---|---|---|
| Invalid Namespace or Format | 指定 namespace 的命令 | namespace 或它的格式不能用 |
| Invalid Log Page | Get Log Page | 這份 Log 不存在或不支援 |
| Invalid Queue Identifier | 建立或刪除 I/O queue | 編號是 Admin Queue 的、超出範圍，或新 queue 的編號已經有人用 |
| Completion Queue Invalid | 建立 I/O SQ | 要配對的 CQ 編號合理，但還沒建立 |
| Invalid Queue Size | 建立 I/O queue | 項目數量不合法 |
| Invalid Interrupt Vector | 建立 I/O CQ | 指定的中斷不能用 |

Completion Queue Invalid 和 Invalid Queue Identifier 的差別，見 [[Q15]]。

韌體的 Status 要分成兩群。Invalid Firmware Slot 和 Invalid Firmware Image 是真的沒有做成。Firmware Activation Requires 開頭、後面寫著某種 Reset 的三個，意思是韌體已經存好，但要經過那種重設才會開始使用；做了範圍比較小的重設，裝置會繼續用原來的韌體。還有一個 Requires Maximum Time Violation，韌體也存好了，但是啟用要花的時間超過 controller 公布的上限（MTFA），所以沒有啟用；接著可以再送一次 Commit，動作選 010b。換成 Sanitize 回這種 Status，說的又是「有韌體在等重設，所以清除沒有開始」。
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
--- answer
Data Transfer Error 是資料在 Host 和 controller 之間沒有傳好。Internal Error 是 controller 自己內部出錯。Namespace Not Ready 是 namespace 現在還不能存取。

前兩種表示這次沒有做成，收到的資料不能用。最後一種可能只要等，DNR 會說明重送有沒有機會成功。CSTS.RDY 為 1，只表示 controller 準備好了，不保證 namespace 也好了。
--- figures
B §4.2.3.1 F103 147 | Data Transfer Error、Internal Error | 兩種錯誤各自的定義
B §4.2.3.1 F103 150 | Namespace Not Ready | 不包括 ANA 造成的情況，DNR 怎麼看
B §9.3 825 | 第二段 | Host 給了不存在的記憶體位址，會得到哪個 Status
B §9.4 825 | 整節 | 內部錯誤時，已經傳來的資料能不能用
B §3.5.3 110 | 兩種 ready 模式的說明 | 為什麼 RDY 為 1 時，namespace 可能還沒好
--- explain
開機後的前幾秒，有三筆讀取失敗，Status 各不相同。該查 Host、查 controller，還是等一下再試？一筆讀取要經過三個地方，三個 Status 剛好各指一處：

```draw 760 170 | 由左到右是 Host 記憶體、controller、namespace。Host 記憶體和 controller 之間傳輸出錯是 Data Transfer Error；controller 內部出錯是 Internal Error；namespace 還不能用是 Namespace Not Ready。
box a 10 40 180 64 "Host 記憶體"
box b 290 40 180 64 "controller" soft
box c 570 40 180 64 "namespace"
line 290 72 194 72 arrow accent
line 570 72 474 72 arrow
text 222 130 "① Data Transfer Error" middle accent
text 222 152 "資料沒有傳好" middle muted
text 380 130 "② Internal Error" middle accent
text 380 152 "內部出錯" middle muted
text 660 130 "③ Namespace Not Ready" middle accent
text 660 152 "現在還不能存取" middle muted
caption 以讀取為例，箭頭是資料的方向。依 Base 2.4 Figure 103 整理。
```

① 常見的原因在 Host 這一邊，例如命令裡的記憶體位址根本不存在。規格把這類記憶體存取錯誤列為嚴重錯誤，沒有 Host 介入就無法恢復。所以要檢查的是 Host 給的位址，不是儲存媒體。

② 是 controller 處理這筆命令時內部故障。規格提醒，這時就算有資料傳過來，也只能用來回報或診斷，不能當成正確的資料。Host 可以選擇重送，或把錯誤往上回報。

③ 最常出現在剛啟用的時候。Host 選了不等媒體的 ready mode，controller 會先說自己準備好，namespace 隨後才好。這段期間收到它、而且 DNR 是 0，是規格允許的，等一下再試就好。過了 CRTO 宣告的時間，就不能再用這個理由（[[Q3]]）。

還有一個很像的 Status，Admin Command Media Not Ready。它只用在需要讀寫媒體的 Admin 命令，同樣只有不等媒體的 ready mode 才會出現。
--- confuse
Internal Error 就是 controller 壞了，CFS 會變成 1 | 它只說這一筆命令失敗。CFS 是連 CQE 都寫不出來時才用（[[Q6]]）
命令失敗了，但資料看起來是對的，可以用 | 失敗時 Host 必須忽略讀到的資料
RDY 是 1，所有 namespace 就能讀寫 | 要看 ready 模式，namespace 可能比較晚才好
Namespace Not Ready 也用來表示 ANA 路徑不能用 | ANA 的情況另外有自己的 Status

=== 346
zh: 命令讀到有錯的資料，哪些 Status 表示資料不能用？
en: Which statuses mean that the data read cannot be used?
--- zh
看 Media and Data Integrity Errors 這一類。Unrecovered Read Error 是媒體上的資料救不回來；名稱裡有 Check Error 的，是資料讀得出來，但和保護資訊對不上。

兩種都不能使用讀到的資料。前者要從別的備份找，後者還要查資料在哪一段被改壞。

同一類裡的 Compare Failure 和 Deallocated or Unwritten Logical Block 不是資料壞掉。
--- en
Look at the Media and Data Integrity Errors. Unrecovered Read Error means the data on the media could not be recovered. The ones named Check Error mean the data could be read but does not match its protection information.

Neither kind of data may be used. The first needs another copy; the second also raises the question of where the data was altered.

Compare Failure and Deallocated or Unwritten Logical Block belong to the same type but do not mean damaged data.
--- answer
看 Media and Data Integrity Errors 這一類（SCT 2）。Unrecovered Read Error 是媒體上的資料救不回來；Guard、Application Tag、Reference Tag、Storage Tag 的 Check Error，是資料讀得出來，但和保護資訊對不上。這些都不能使用讀到的資料。

同一類裡也有不是資料壞掉的：Compare Failure 是和 Host 給的內容不同，Deallocated or Unwritten Logical Block 是那裡沒有有效的資料，Access Denied 是沒有權限。
--- figures
B §4.2.3.3 F107 154-155 | 整張表 | 這一類有哪些 Status，各代表什麼
B §9.4 825 | 整節 | 命令失敗時，已經傳來的資料能不能用
N §5.9 165 | 整節 | 寫入出錯之後，再讀會得到哪一份資料
--- explain
備份軟體讀到一個錯誤就停下來，問使用者「磁碟壞了嗎？」不一定。這一類的 Status 雖然都和資料有關，意思可以分成三種：

```draw 760 250 | 媒體和資料完整性錯誤分三種：媒體讀不出來，例如 Unrecovered Read Error；資料和保護資訊不符，例如各種 Check Error；資料沒有壞，例如 Compare Failure。
box a 10 30 236 100 "① 媒體讀不出來\nUnrecovered Read Error\n（寫入時是 Write Fault）" accent
box b 262 30 236 100 "② 和保護資訊不符\nGuard、Application Tag、\nReference Tag Check Error" soft
box c 514 30 236 100 "③ 資料沒有壞\nCompare Failure、\nAccess Denied 等" dash
text 128 158 "從備份還原，\n並留意這個位置" middle
text 380 158 "查資料在哪一段被改壞，\n或標籤設錯了" middle
text 632 158 "檢查比對的內容、\n權限，或有沒有寫過" middle
text 254 220 "讀到的資料不能使用" middle accent
line 10 198 498 198 accent
caption 依 Base 2.4 Figure 107 整理。
```

① 是儲存媒體的問題。controller 已經用盡允許的方法，還是救不回來。重讀可能得到相同的結果，要從別的備份找資料。

② 的媒體讀得出來，但內容和一起存的保護資訊對不上。可能是傳輸途中被改壞，也可能是 Host 給的標籤和寫入時不同。哪一種檢查失敗，名稱會直接說，見 [[Q326]]。

③ 不要當成損壞。Compare Failure 只是兩份內容不同；Deallocated or Unwritten Logical Block 是讀到沒寫過或已經解除配置的位置，而且 Host 要求這種情況要回報錯誤（[[Q325]]）。

寫入失敗也要留意。大小在斷電原子單位之內的寫入失敗了，之後讀到的是上一次成功寫入的資料；超過的話，可能是舊的，也可能是這一次的。
--- confuse
命令失敗了，但讀到的資料看起來是對的，可以用 | 失敗時不能使用，controller 可能只傳了一部分
這一類的 Status 都表示 SSD 壞了 | Compare Failure、Access Denied 和沒寫過的區塊都不是損壞
Check Error 一定是媒體的問題 | 也可能是傳輸途中改壞，或 Host 給的標籤不對
出現一次讀取錯誤，整顆碟都不能用 | 錯誤屬於那一筆命令的範圍，整體狀況要看 SMART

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
--- answer
被中止的命令，Status 會直接說明原因：Host 要求中止、SQ 被刪除、同組的另一筆命令失敗，或即將斷電。這些不是命令本身填錯，要回頭看當時發生了什麼事。

不是每一筆被中止的命令都有 CQE。重設或刪除 SQ 時，可能完全沒有回覆。中止也不代表什麼都沒做，可能已經做了一部分。
--- figures
B §4.2.3.1 F103 147-148 | 名稱裡有 Abort 的幾個 Status | 每一種中止的原因
B §3.4.2 102 | 列出的各項要求 | 一組 fused 命令要怎麼放，其中一筆失敗時怎麼辦
B §3.7.3 124 | 最後一段 | 刪除 queue 時，被中止的命令不一定有 CQE
B §3.7.2 123 | Note that all CLRs 那一段 | 哪些重設會讓 controller 立刻無法回報
--- explain
記錄檔裡有一批命令被中止，欄位怎麼檢查都沒有錯。問題本來就不在命令裡，Status 的名稱已經說出是誰造成的：

| Status | 誰造成的 | 接下來看哪裡 |
|---|---|---|
| Command Abort Requested | Host 送了 Abort 或 Cancel | 是哪一段程式決定中止的 |
| Command Aborted due to SQ Deletion | Host 刪除了這個 SQ | 為什麼在還有命令時刪除 queue |
| Command Aborted due to Failed Fused Command | 同組的另一筆命令失敗 | 看另一筆命令的 Status |
| Command Aborted due to Missing Fused Command | 找不到同組的另一筆 | 兩筆是否相鄰、有沒有一起送出 |
| Commands Aborted due to Power Loss Notification | 收到即將斷電的通知 | 電源方面的事件 |
| Command Aborted due to Preempt and Abort | 另一個 Host 用 reservation 的命令中止它 | reservation 現在由誰持有 |

中間兩個和 fused 命令有關，名稱只差一個字。Fused 是把兩筆命令綁成一組，中間不能插入別的：

```draw 760 210 | 上排：兩筆命令相鄰，第一筆失敗，第二筆得到 Failed Fused Command。下排：兩筆中間夾了別的命令，綁在一起的條件不成立，得到 Missing Fused Command。
text 10 50 "① 有配成一組" start strong
box a 130 22 180 44 "第一筆：失敗" dash
box b 316 22 180 44 "第二筆" soft
line 500 44 540 44 arrow accent
text 550 40 "Failed Fused Command" start accent
text 550 60 "去看第一筆為什麼失敗" start muted
text 10 140 "② 沒有配成" start strong
box c 130 112 118 44 "第一筆" soft
box d 254 112 118 44 "別的命令" dash
box e 378 112 118 44 "第二筆" soft
line 500 134 540 134 arrow accent
text 550 130 "Missing Fused Command" start accent
text 550 150 "兩筆要放在相鄰的位置" start muted
caption 依 Base 2.4 §3.4.2 整理。
```

① 兩筆有配成一組，第一筆失敗，第二筆就跟著中止，要去看第一筆的 Status。② 根本沒有配成一組，多半是兩筆中間夾了別的命令，要改的是送出命令的方式。怎麼使用見 [[Q337]]。

沒有 CQE 的情況也要算進去。controller 要有辦法寫 CQE，才能告訴 Host 原因。突然斷電或 PCIe 重設時，它會立刻失去和 Host 的聯繫，還沒完成的命令就沒有任何回覆。所以 Host 不能把「等到 CQE」當成命令結束的唯一依據，重設之後的處理方式見 [[Q115]]。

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
--- answer
通常不會。多數錯誤只和那一筆命令有關，queue 還是好的，其他命令應該繼續處理。

錯誤影響多大，要看壞掉的是什麼：只有命令，就只處理那一筆；整個 queue 不能用，就刪除並重建；連 Admin Queue 都有問題，才重設整個 controller。要不要重送由 Host 決定，controller 不會自己重做。
--- figures
B §9.1 825 | 三個段落 | 三種影響範圍，各自建議怎麼處理
B §3.3.1.2 89 | 寫入無效 Doorbell 值的那一段 | 什麼時候整個 queue 要刪掉重建
B §9.5 825-826 | 整節 | controller 已經無法回報時怎麼辦
--- explain
一筆讀取失敗之後，驅動程式把整個 controller 重設了，結果幾百筆正常的命令也跟著中斷。處理的範圍，應該和壞掉的範圍一樣大：

```draw 760 270 | 三層由小到大：只有一筆命令出錯，其他照常；一個 queue 出問題，刪除並重建它；Admin 命令嚴重錯誤或刪除 queue 沒有回覆，重設整個 controller。
box a 10 20 230 60 "① 只有這一筆命令" soft
line 240 50 296 50 arrow accent
text 306 46 "其他命令照常處理" start strong
text 306 68 "例如欄位不合法、媒體讀取錯誤" start muted
box b 10 105 230 60 "② 這個 queue 不能再用"
line 240 135 296 135 arrow accent
text 306 131 "刪除並重建相關的 queue" start strong
text 306 153 "例如命令指定了無效的 CQ、Doorbell 寫錯" start muted
box c 10 190 230 60 "③ 連 Admin Queue 都有問題" accent
line 240 220 296 220 arrow accent
text 306 216 "重設整個 controller" start strong
text 306 238 "例如 Admin 命令嚴重錯誤，或刪除 queue 沒有回覆" start muted
caption 依 Base 2.4 §9.1 整理。
```

① 多數錯誤屬於這一層。controller 把每筆命令當成獨立的工作，一筆的欄位填錯，不會讓別筆變成錯的。CQE 能正常送到，也證明 queue 還在運作。

② 是雙方對 queue 的狀況已經認知不同。例如 Doorbell 寫了不合理的位置，controller 不會再從這個 SQ 取命令，繼續送也沒有用。刪除 SQ 會中止裡面所有的命令，所以同一個 SQ 的其他命令也會受影響。

③ 為什麼刪除 queue 沒有回覆就要重設？因為刪除和建立 queue 都要靠 Admin Queue。它已經不回應，就沒有更小範圍的工具可以用了。

所以開頭那個例子只要處理失敗的那一筆。先看 DNR 決定要不要重送（[[Q35]]），不需要動到 queue。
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
--- answer
不一定，要看 CQE 的 More。1 表示這筆命令還有更多說明，可以到 Error Information log 找；0 表示沒有額外的說明，找不到紀錄是正常的。這份 log 用來補充 CQE 寫不下的內容，不是所有失敗命令的清單。

More 是 1 卻找不到，也不能馬上說是韌體的錯。先排除重設後清空、被新的紀錄擠掉，以及問錯 controller。
--- figures
B §4.2.3 F101 145 | M 欄位 | 0 和 1 各代表什麼
B §5.2.13.1.2 218 | 開頭兩段 | 什麼情況會提供紀錄，這份 log 屬於誰
B §5.2.13.1.2 218 | Figure 212 前面的最後一句 | 斷電和重設時建議清空
--- explain
測試程式規定「每個失敗的命令都要多一筆錯誤紀錄」，結果合格的裝置被判成不合格。規格沒有這樣要求，正確的判斷要先看 More：

```draw 760 260 | 判斷流程。命令失敗後看 More：0 表示沒有更多說明，找不到紀錄是正常的。1 再看 log 裡有沒有：有就用它找原因，沒有就先排除清空、擠掉和問錯 controller。
box a 10 30 190 66 "① CQE 的 More\n是多少？" soft
line 200 63 276 63 arrow accent
text 238 53 "0" middle
box b 280 30 470 66 "沒有更多說明，找不到紀錄是正常的"
line 105 96 105 156 arrow accent
text 117 132 "1" start
box c 10 160 190 66 "② log 裡\n有這一筆嗎？" soft
line 200 180 276 180 arrow accent
text 238 170 "有" middle
text 290 185 "用它找出原因" start strong
line 200 210 276 236 arrow accent
text 226 244 "沒有" middle
text 290 241 "③ 先排除：清空了、擠掉了、問錯 controller" start strong
caption 依 Base 2.4 Figure 101 和 §5.2.13.1.2 整理。
```

① CQE 只有一點點空間，能說的只有「哪一類、哪一種錯誤」。controller 還知道更多，例如是哪個欄位填錯，才寫進 log，並把 More 設為 1。② 找到之後怎麼讀，見 [[Q100]]。

③ 的三個原因都很常見。規格建議在斷電和 controller 重設時清空這份 log，先重設再讀自然看不到；能保留的筆數有上限，滿了會丟掉最舊的（[[Q78]]）；每個 controller 各有自己的一份，命令送給誰，就要向誰讀。都排除了還是沒有，才是前後不一致。

這份 log 還會記和特定命令無關的錯誤。這種錯誤沒有 CQE 可以帶消息，controller 會用 Error 類的非同步事件通知 Host。所以出現找不到對應命令的紀錄，並不奇怪。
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
--- answer
用 SQID 和 CID 找到是哪一筆命令，用 Parameter Error Location 找到是命令裡的哪個位置。Error Count 是每筆錯誤自己的編號，用來分辨新舊。

CID 用完會再分配給別的命令，所以只比對編號可能認錯，還要看 Error Count、Opcode 和 NSID。SQID 和 CID 都是最大值時，表示這個錯誤不屬於任何命令。
--- figures
B §5.2.13.1.2 F212 218 | ECNT、SQID、CID | 每筆錯誤的編號，以及對應的命令
B §5.2.13.1.2 F212 219 | STS 和 Parameter Error Location | 當時的 Status，以及出錯的位置
B §5.2.13.1.2 F212 219 | CSI、OPC、CSINFO | 是哪一種命令，有沒有命令專屬的補充
B §4.1.1 F92 139 | CID 欄位 | 為什麼 CID 不要用最大的那個值
--- explain
CQE 只說 Invalid Field in Command，命令裡有幾十個欄位，是哪一個填錯？錯誤紀錄裡有四個線索，依序對照就找得到：

```draw 760 260 | 錯誤紀錄的 SQID 和 CID 對應到 CQE 和命令；STS 對應 CQE 的 Status；Parameter Error Location 指向命令裡出錯的位置；Error Count 用來和上次讀到的編號比較。
box e 270 20 220 220 "" soft
text 380 44 "一筆錯誤紀錄" middle strong
box e1 285 58 190 36 "① Error Count"
box e2 285 102 190 36 "② SQID、CID"
box e3 285 146 190 36 "③ STS"
box e4 285 190 190 36 "④ 出錯的位置"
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

① 先確認是新的。把 Error Count 和上次讀到的比較，比較大的才是之後發生的；0 表示這一格沒有內容。

② 找到命令。SQID 加 CID 才能指到一筆命令，不同的 SQ 可以用同樣的 CID。

③ 核對 Status。它就是從那筆 CQE 來的，所以應該一樣。Phase Tag 例外，比對時不要算進去。

④ 找到欄位。Parameter Error Location 說出錯的是命令的第幾個 byte、第幾個 bit。出錯的欄位跨了好幾個 byte 時，它指的是欄位開始的地方，所以要對照命令格式，看從那裡開始的是哪個欄位。

controller 不會把整筆命令還給 Host。Host 要自己留一份送出的內容，才能知道當時在 ④ 那個位置填了什麼。

不屬於任何命令的錯誤，② 和 ④ 都會填最大值。這種紀錄的 Status 是 controller 挑一個最接近的，不是某筆 CQE 的內容。
--- confuse
CID 一樣，就是同一筆命令 | 還要 SQID 一樣，而且 CID 之後會重複使用
Error Count 是累計錯了幾次，數字大表示裝置有問題 | 它是紀錄的編號，用來分辨先後和有沒有漏掉
STS 和 CQE 要每個 bit 都一樣 | Phase Tag 不一定一樣
指到的那一個 bit 就是唯一的錯誤 | 它是整個欄位的最低位置

=== 106 204 302 320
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
--- answer
先確認它們說的是同一件事。CQE 是一筆命令的結果，Error Information 補充某些錯誤，Persistent Event Log 記的是整個 subsystem 的重大事件，本來就不會一一對應。真正的矛盾，是兩邊都應該有紀錄，卻說得不一樣。

規格的用字也要看：shall 沒做到才是不符合規格，should 只是建議。
--- figures
B §4.2.3 F101 145-146 | 整張表 | 一筆命令的結果有哪些內容
B §5.2.13.1.2 218 | 開頭兩段 | Error Information 記什麼，屬於哪個 controller
B §5.2.13.1.14 244 | 整頁 | Persistent Event Log 記什麼，順序、省略和刪除的規則
B §1.4.1 3 | shall 和 should 的定義 | 哪些是必須做到的，哪些是建議
--- explain
命令的 CQE 說失敗，Persistent Event Log 裡卻什麼都沒有。是韌體漏記了嗎？下結論之前，先照順序排除四件事：

```draw 760 310 | 依序問四個問題：是不是同一個對象、時間中間有沒有重設、這種紀錄有沒有支援、規格用的是 shall 還是 should。都排除後仍然不一致，才是問題。
box a 10 20 330 48 "① 是同一個 controller、同一件事嗎？"
line 175 68 175 88 arrow accent
box b 10 92 330 48 "② 中間有沒有重設、被擠掉、被省略？"
line 175 140 175 160 arrow accent
box c 10 164 330 48 "③ 這種紀錄有支援嗎？"
line 175 212 175 232 arrow accent
box d 10 236 330 48 "④ 規格寫的是 shall 還是 should？"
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

①～③ 只要有一項不成立，缺少紀錄就可能是合理的。④ 決定嚴不嚴重：沒做到 shall 是缺陷，沒做到 should 只是沒有採用建議。

① 最常出錯，因為三種紀錄的範圍本來就不同：

| | CQE | Error Information | Persistent Event Log |
|---|---|---|---|
| 記什麼 | 一筆命令的結果 | 某些錯誤的詳細資料 | 不屬於特定命令的重大事件 |
| 屬於誰 | 送出那筆命令的 queue | 一個 controller | 整個 subsystem |
| 重設之後 | 沒完成的可能沒有 | 建議清空 | 必須保留 |

開頭的例子在 ① 就有答案：Persistent Event Log 不記每一筆命令的失敗。其他實際的情況：

| 看到的情況 | 判斷 |
|---|---|
| 命令失敗，但 Persistent Event Log 沒有紀錄 | 正常。它記的不是每一筆命令 |
| 同一筆命令，CQE 和 Error Information 的 Status 不同 | 矛盾。紀錄裡的 Status 就是那筆 CQE 的 Status |
| Format 的完成事件說成功，但 Host 沒收到 CQE | 合理。中間重設過，CQE 就沒有了 |
| 兩個事件的前後順序，和記錄的時間不一致 | 不能直接下結論。順序怎麼決定，由廠商自己選 |
| 影響兩個 controller 的重設，只有一筆事件 | 合理。規格建議只由其中一個記錄 |

要驗證一整項功能時，也可以把這些介面串起來看：Identify 和 Log 宣告了哪些能力、命令的 CQE 怎麼說、做完之後讀到的狀態是不是真的改變了、該有的通知和事件有沒有出現。每一項先找出規格的原文，再寫成檢查的條件，並記下它是 shall 還是 should。
--- confuse
三種紀錄應該互相對得上 | 記的範圍不同，缺少不等於矛盾
Persistent Event Log 裡排在前面的一定比較新 | 規格只說建議較新的排前面，先後怎麼決定由廠商選
沒照 should 做，就是不符合規格 | should 是強烈建議，shall 才是必須
Log 是選配的，所以內容怎麼寫都可以 | 選配的功能一旦做了，就要照規格定義的方式做
