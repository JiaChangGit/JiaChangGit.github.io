slug: logs
zh: Log Page：查詢狀態、記錄和支援能力
en: Log pages: status, history and support
intro-zh: Log Page 是 controller 整理好的資料，用 Get Log Page 命令讀取。這一冊先講怎麼知道有哪些 Log、一件事該查哪一份，再講怎麼指定對象、怎麼把很大的 Log 分段讀完整。最後談記錄滿了或重設之後，還剩下什麼。
intro-en: A log page is data the controller keeps ready for the host, read with the Get Log Page command. This volume covers finding out which logs exist, choosing the right one, naming the target, and reading a large log completely in pieces. It ends with what remains once a log is full or the controller has been reset.

=== 69 80
zh: 怎麼知道 controller 有哪些 Log？讀不到代表不支援嗎？
en: Which logs does the controller have, and does a failed read mean no support?
--- zh
讀 Supported Log Pages。它逐一列出每種 Log，LSUPP 位元說明支不支援。

讀取失敗不一定是不支援，要看 Status：Invalid Log Page 是沒有這種 Log；Invalid Field in Command 是有這種 Log，但指定的方式不對，例如 NSID 或起始位置。

支援的清單不是固定的。從不同的介面讀，或選用不同的命令集，結果都可能不同。
--- en
Read Supported Log Pages. It has one entry for every kind of log, and the LSUPP bit says whether it is supported.

A failed read does not always mean no support, so check the status. Invalid Log Page means that there is no such log. Invalid Field in Command usually means that the log exists but was asked for wrongly, for example with the wrong NSID or starting position.

The list is not fixed. Another interface or another command set may give a different one.
--- answer
讀 Supported Log Pages。它逐一列出每種 Log，LSUPP 位元說明支不支援。現在的規格規定一定要有這份目錄；NVMe 1.4 版和更早的裝置可能沒有，那就看 Identify Controller 的 LPA。

讀取失敗不一定是不支援，要看 Status：Invalid Log Page 是沒有這種 Log；Invalid Field in Command 是有這種 Log，但指定的方式不對，例如 NSID 或起始位置。
--- figures
B §5.2.13.1.1 F210 217 | 每種 Log 各一筆 | 從哪裡找到某一種 Log 的說明
B §5.2.13.1.1 F211 217-218 | LSUPP 和 IOS | 支不支援，能不能用「第幾筆」來指定位置
B §5.2.13 213 | 開頭兩段 | 不支援時回哪個 Status
B §5.2.14.2.1 F338 355-356 | LPA 的各個位元 | Identify 裡和 Log 有關的支援能力
--- explain
工具讀某一種 Log 失敗，就在報告上寫「不支援」。實際上 controller 有這種 Log，只是讀法不對。兩種情況從 Status 就分得出來：

```draw 760 250 | 讀取 Log 失敗時，先看 Status 是不是 Invalid Log Page。是的話，這個介面沒有這種 Log。不是的話，檢查 NSID、起始位置等欄位，以及當時的狀態。
box a 10 30 220 70 "① Status 是\nInvalid Log Page？"
line 230 65 306 65 arrow accent
text 268 55 "是" middle
box b 310 30 440 70 "② 這個介面沒有這種 Log\n目錄卻說有的話，先確認介面和命令集相同" accent
line 120 100 120 156 arrow accent
text 132 134 "否" start
box c 10 160 220 70 "③ 有這種 Log，\n只是這次沒有讀成" soft
line 230 195 306 195 arrow accent
box d 310 160 440 70 "檢查 NSID、起始位置和讀取方式\n再看媒體是不是還沒準備好"
caption 依 Base 2.4 §5.2.13 和 Figure 211 整理。
```

① 先看 Status 的名稱。② 才是沒有這種 Log。如果目錄說有，這裡卻說沒有，先確認兩次的條件相同：一個 subsystem 可能有好幾個入口，例如 Admin Queue 和管理用的介面，每個入口支援的 Log 可以不同；有些 Log 還跟著命令集走，沒有啟用的命令集會被當成不支援。

③ 是有這種 Log，只是這次沒有讀成。改對欄位，或等媒體準備好，就讀得到。

Supported Log Pages 是一份目錄，它只說「哪些 Log 可以讀」，沒有那些 Log 的資料。讀到 Sanitize Status 有支援，只能說明查得到清除的狀態，不能說明裝置曾經清除過。
--- confuse
目錄列出某種 Log，表示裡面有資料 | 只表示可以讀，內容可能是空的
Invalid Field in Command 表示不支援這種 Log | 多半是有這種 Log，但欄位填得不對
每次讀 Log 之前都要先讀目錄 | 查一次就可以記住，更新韌體或改變設定後再重查
LSUPP 為 1，任何讀法都可以 | 用「第幾筆」指定位置，還要 IOS 也是 1

=== 71 72 73
zh: 想查一件事，該看哪一份 Log？
en: Which log answers a given question?
--- zh
先想清楚要查的是哪一種事：現在的狀態、過去的記錄、最近的變動，還是支援的能力。不同的 Log 各回答其中一種。

例如清除進行到哪裡，看 Sanitize Status；以前發生過什麼大事，看 Persistent Event；哪些 namespace 變了，看 Changed Attached Namespace List。

讀取 Log 成功，只表示資料拿到了。操作有沒有成功，要看 Log 的內容。
--- en
First decide what kind of question it is, whether about the present state, past records, recent changes or supported abilities. Each log answers one kind.

For the progress of a sanitize, read Sanitize Status. For major events in the past, read Persistent Event. For which namespaces changed, read the Changed Attached Namespace List.

A successful read only means that the data arrived. Whether the operation succeeded is found in the contents.
--- answer
先想清楚要查的是哪一種事：現在的狀態、過去的記錄、最近的變動，還是支援的能力。不同的 Log 各回答其中一種。例如清除進行到哪裡，看 Sanitize Status；以前發生過什麼大事，看 Persistent Event。

讀取 Log 成功，只表示資料拿到了。操作有沒有成功，要看 Log 的內容。
--- figures
B §5.2.13 F209 215-216 | Log Page Name 和 Scope 兩欄 | 有哪些 Log，各描述什麼範圍
B §5.2.13.1.4 F215 226 | CAFS 和 NAFS | 正在用的 slot，和下次重設要換的 slot
B §5.2.13.1.7 F218 230 | 目前的操作、完成百分比和結果清單 | 自我測試的進度和結果在同一份 Log
B §5.2.13.1.38 F312 314-316 | SPROG 和 SOS | 清除的進度和結果
B §5.2.13.1.5 226 | 整節 | 清單記錄的是上次讀取之後的變動
--- explain
客戶問：「這顆 SSD 昨天晚上發生過什麼事？」翻開規格，有幾十種 Log 可以讀。不用全部記住，先把問題歸到其中一類：

```draw 760 210 | 四類 Log：目前的狀態、過去的記錄、變動的清單、支援的能力，各回答不同的問題。
box a 10 40 176 90 "① 目前的狀態\nSMART / Health\nSanitize Status" soft
box b 198 40 176 90 "② 過去的記錄\nPersistent Event\nError Information" accent
box c 386 40 176 90 "③ 變動的清單\nChanged Attached\nNamespace List" soft
box d 574 40 176 90 "④ 支援的能力\nSupported Log Pages\nCommand Effects"
text 98 156 "現在怎麼樣？" middle muted
text 286 156 "發生過什麼？" middle muted
text 474 156 "哪些東西變了？" middle muted
text 662 156 "能做什麼？" middle muted
caption 依 Base 2.4 Figure 209 整理，每類只列兩個例子。
```

客戶問的是過去，屬於 ②。如果去查 ① 的 SMART，只會看到現在的狀態，昨晚的警告可能早就消失了。

常見的問題可以直接對照：

| 想知道 | 看哪一份 | 重點 |
|---|---|---|
| 這筆命令為什麼失敗 | Error Information | 用 SQID 和 CID 對回命令（[[Q70]]） |
| 裝置健不健康 | SMART / Health | 警告和累計的使用量 |
| 正在跑哪一版韌體 | Firmware Slot Information | 目前的 slot，和下次要換的 slot |
| 自我測試做完了沒、結果如何 | Device Self-test | 進度和最近 20 次的結果 |
| 清除做完了沒、結果如何 | Sanitize Status | 命令成功只表示開始了 |
| 這一群媒體還能用多久 | Endurance Group Information | 要指定是哪一群 |
| 回應時間是不是在可預測的時段 | Predictable Latency Per NVM Set | 要指定是哪一個 NVM Set |
| 哪些命令被禁止 | Command and Feature Lockdown | 列出禁止的項目，不是執行記錄 |
| 開機分割區的內容 | Boot Partition | 分割區的資訊和資料 |
| 各個媒體單元的配置和磨損 | Media Unit Status | 屬於哪個 Endurance Group 和 NVM Set |

很多操作會在背景繼續進行，例如清除和自我測試。命令的 CQE 只表示「已經開始」，所以要一直看 Log 才知道結果。反過來，Get Log Page 成功也只表示讀到資料，Log 裡面寫的可能是「上一次失敗了」。
--- confuse
Log 就是歷史記錄 | 有些是歷史，有些是現在的狀態，有些是支援清單
Sanitize 命令成功，資料就清除好了 | 那只表示開始了，要看 Sanitize Status
Firmware Slot Information 列出的新版本，就是正在跑的版本 | 正在跑的要看 CAFS 指到哪個 slot
自我測試失敗，讀 Log 的命令也會失敗 | 讀取會成功，失敗寫在 Log 的內容裡

=== 70 203
zh: Error Information 和 SMART 差在哪裡？
en: How do Error Information and SMART differ?
--- zh
Error Information 說明某一次錯誤：哪筆命令、哪個欄位、什麼 Status。SMART / Health 說明整個裝置：現在有沒有警告，到目前為止用了多少。

一個用來追查原因，一個用來判斷健康。命令填錯會留下錯誤記錄，裝置卻很健康；裝置快用完壽命，命令也可能全部成功。

SMART 的警告是讀取當時的狀態，不是曾經發生過的記錄。
--- en
Error Information explains a single error, naming the command, the field and the status. SMART / Health describes the whole device, with any present warnings and how much it has been used.

One serves to trace a cause and the other to judge health. A badly filled command leaves an error record on a healthy device, and a worn device may still complete every command.

SMART warnings show the state at the moment of reading, not what happened before.
--- answer
Error Information 說明某一次錯誤：哪筆命令、哪個欄位、什麼 Status。SMART / Health 說明整個裝置：現在有沒有警告，到目前為止用了多少。一個用來追查原因，一個用來判斷健康。

兩者不一定同時有異狀。命令填錯會留下錯誤記錄，裝置卻很健康；裝置快用完壽命，命令也可能全部成功。
--- figures
B §5.2.13.1.2 F212 218-219 | ECNT、SQID、CID、STS、PEL | 錯誤屬於哪筆命令，錯在哪個欄位
B §5.2.13.1.3 F213 221-223 | CW 和後面的累計欄位 | 目前的警告和累計的使用量
B §5.2.13.1.3 220 | 這一節開頭的幾段 | 指定 namespace 時會得到什麼
--- explain
SMART 一切正常，命令卻一直失敗，這兩件事並不矛盾。可以用看病來比喻：

```draw 760 260 | 左邊是 Error Information，像就診記錄，一筆一筆，最新的排最前面。右邊是 SMART，像健康檢查報告，有目前的警告和累計的數字。
text 170 26 "① Error Information：就診記錄" middle strong
box a 20 44 300 48 "編號 58：哪筆命令、什麼錯誤" accent
box b 20 98 300 48 "編號 57：哪筆命令、什麼錯誤"
box c 20 152 300 48 "編號 56：哪筆命令、什麼錯誤"
text 170 228 "一次一筆，最新的排最前面" middle muted
text 570 26 "② SMART：健康檢查報告" middle strong
box d 420 44 300 70 "現在的警告\n溫度、備用空間" soft
box e 420 130 300 70 "累計的數字\n用了多少、開機幾次" soft
text 570 228 "整個裝置一份" middle muted
caption 依 Base 2.4 Figure 212 和 Figure 213 整理，編號是舉例。
```

① 用來追查某一次失敗。CQE 的 More 是 1，或收到 Error 類的事件時，就去讀它。編號（ECNT）從 1 開始往上加，斷電也不會歸零；讀到 0 表示這一格沒有資料。

② 用來判斷裝置的狀況。警告是讀取當時的狀態，不是曾經發生過的記錄。

所以開頭那個例子，應該去看 ① 裡的 SQID 和 CID，找出是哪筆命令、哪個欄位填錯。

有的 controller 允許用 NSID 指定 namespace 來讀 SMART。不過這一版規格裡，SMART 沒有任何 namespace 專用的欄位，讀到的內容和整個 controller 的完全相同。
--- confuse
有錯誤記錄，裝置就壞了 | 可能只是命令填錯
SMART 沒有警告，就是從來沒出過問題 | 警告是讀取當時的狀態，例如溫度降回來之後，就看不到警告了
Percentage Used 到 100，裝置就不能用了 | 它是壽命的估計值，可以超過 100，不代表故障
每次命令失敗，都會多一筆錯誤記錄 | 不一定，More 是 1 才保證有更多資訊，見 [[Q103]]

=== 74 76
zh: 讀 Log 時，怎麼指定要看誰的資料？
en: How does the host say whose data it wants from a log?
--- zh
看 Log 描述的是誰。描述 controller 或整個 subsystem 的，NSID 填 0 或廣播值；描述 Endurance Group 這類資源的，用 LSI 欄位指定編號。

NSID 在每個命令裡都有，但多數 Log 和 namespace 無關。對這些 Log 指定 namespace，會得到 Invalid Field in Command。

廠商自訂的 Log，同一個編號可能有好幾種定義，這時用 UUID Index 選是哪一種。
--- en
It depends on what the log describes. For a controller or the whole subsystem, the NSID is 0 or the broadcast value. For a resource such as an Endurance Group, the LSI field holds its identifier.

Every command has an NSID, but most logs have nothing to do with a namespace. Naming one for such a log gives Invalid Field in Command.

One vendor-specific log number may have several definitions, and the UUID Index then selects among them.
--- answer
看 Log 描述的是誰。描述 controller 或整個 subsystem 的，NSID 填 0 或廣播值；描述 Endurance Group 這類資源的，用 LSI 欄位指定編號。對和 namespace 無關的 Log 指定 namespace，會得到 Invalid Field in Command。

廠商自訂的 Log，同一個編號可能有好幾種定義，這時用 UUID Index 選是哪一種。
--- figures
B §5.2.13 F209 215-216 | Scope 和 CSI 兩欄 | 每種 Log 描述誰，要不要指定命令集
B §5.2.13.1 216-217 | 兩頁交界的說明 | 範圍的意思，NSID 用錯時的結果
B §5.2.13 F205 214 | LSI 欄位 | 各種 Log 自己定義的編號放在這裡
B §5.2.13 F208 214-215 | CSI 和 UIDX | 選命令集，選廠商的定義
B §8.1.31 737-738 | 整節 | 為什麼同一個編號會有好幾種定義
--- explain
想看某個 namespace 的使用量，把 NSID 填進去，結果得到 Invalid Field in Command。Get Log Page 有好幾個「指定」用的欄位，各管一件事，NSID 只是其中一個：

```draw 760 190 | Get Log Page 的五個選擇欄位：LID 選哪一種 Log、NSID 選 namespace 或整體、LSI 選 Log 自己定義的對象、CSI 選命令集、UIDX 選廠商的定義。
box a 10 40 140 60 "① LID" accent
box b 160 40 140 60 "② NSID" soft
box c 310 40 140 60 "③ LSI" soft
box d 460 40 140 60 "④ CSI"
box e 610 40 140 60 "⑤ UIDX"
text 80 126 "哪一種 Log" middle muted
text 230 126 "哪個 namespace，\n或整體" middle muted
text 380 126 "哪一個資源，\n由 Log 定義" middle muted
text 530 126 "哪一種命令集" middle muted
text 680 126 "哪一家的定義" middle muted
caption 依 Base 2.4 Figure 204 到 Figure 208 整理。
```

① 每次都要填，再照那種 Log 的 Scope 決定後面怎麼填。② 只有 Scope 包含 namespace 時才能指定編號，例如 Sanitize Status。③ 用在 Endurance Group、NVM Set 這類資源。沒有用到的欄位是保留欄位，應該填 0。

⑤ 解決的是撞號的問題。規格留了一段編號讓廠商自己定義 Log，裝置廠和客戶可能都用了同一個編號。controller 把各家的 UUID 排成一份清單，Host 用「清單裡的第幾個」說明要哪一家的。清單可能隨韌體改變，更新之後要重新查（[[Q52]]）。

NSID 填的編號在範圍裡，也不代表資料就是那個 namespace 專用的。SMART 就是例子（[[Q70]]）。
--- confuse
填了 NSID，就會得到那個 namespace 的資料 | 要看 Scope。多數 Log 不接受指定 namespace
LSI 就是 Log 的編號 | LID 才是。LSI 是那種 Log 裡面的對象
UUID Index 填的是 UUID | 填的是它在清單裡的位置
Log 描述 subsystem，所以每個 controller 讀到的都一樣 | 其中的個別欄位可能另外規定了範圍，要看欄位說明

=== 75
zh: 很大的 Log 怎麼分段讀？
en: How is a large log read in pieces?
--- zh
每次指定「從哪裡開始」和「讀多長」，下一段從上一段的結尾接著讀，直到讀完整份。

Log 可能比一筆命令能傳的資料還大，Host 也不一定有那麼大的記憶體，所以要分段。

controller 不會檢查各段有沒有接好。每段都成功，也可能中間漏了一塊。讀的長度超過 Log 的結尾，多出來的內容沒有意義，不能當成資料。
--- en
Each command gives a starting position and a length. The next piece starts where the last one ended, until the whole log has been read.

A log may be larger than one command can transfer, or than the memory the host can spare, so it is read in pieces.

The controller does not check that the pieces join up. Every read can succeed and still leave a gap. Asking for more than the log holds returns undefined contents at the end, which must not be used as data.
--- answer
每次指定「從哪裡開始」和「讀多長」，下一段從上一段的結尾接著讀，直到讀完整份。從中間開始讀需要 controller 支援，要先看 LPEDS。

controller 不會檢查各段有沒有接好，每段都成功，也可能中間漏了一塊。讀的長度超過 Log 的結尾，命令會成功，但多出來的內容沒有定義，不能當成資料。
--- figures
B §5.2.13 F204 213 | NUMDL 欄位 | 要讀多長，超過結尾時會怎樣
B §5.2.13 F206 214 | LPOL 欄位裡 OT 的兩種情況 | 起始位置怎麼算，不合法時的結果
B §5.2.13 F208 215 | OT 位元 | 位置用 byte 算，還是用第幾筆算
B §5.2.14.2.1 F338 355-356 | LPA 的 LPEDS 位元 | 支不支援指定起始位置
--- explain
客戶傳來的記錄檔，韌體團隊一直解不開，最後發現中間少了一小段。讀取時每一筆命令都成功，所以沒有人注意到：

```draw 760 230 | 上排是三段剛好接上。下排第二段開始得太晚，第一段和第二段之間漏了一塊，而三筆命令都會成功。
text 10 52 "① 正確" start strong
box a1 120 24 200 48 "第一段" soft
box a2 320 24 200 48 "第二段" soft
box a3 520 24 200 48 "第三段" soft
text 10 142 "② 有缺口" start strong
box b1 120 114 180 48 "第一段" soft
box g 300 114 40 48 "" accent
box b2 340 114 180 48 "第二段" soft
box b3 520 114 200 48 "第三段" soft
line 320 196 320 168 arrow accent
text 320 216 "這一塊沒有讀到，但三筆命令都會成功" middle accent
caption 示意圖。
```

① 是理想的情況，各段剛好接上。② 的第二段開始得太晚，漏了一塊。controller 只照每筆命令做事，不知道 Host 想拼成一整份，所以 Host 要自己記下每一段的起點和長度，最後檢查有沒有缺口。

開始之前，先知道全長。有些 Log 大小固定；會變的通常把大小寫在開頭，例如遙測和 Persistent Event，所以先讀開頭，再算要分幾段。

位置有兩種算法，由 OT 位元選擇：

| OT | 位置的單位 | 什麼時候可以用 |
|---|---|---|
| 0 | byte | controller 支援指定起始位置時，每種 Log 都可以 |
| 1 | 第幾筆資料 | 這種 Log 的 IOS 也要是 1 |

兩種單位不能混用，同一個數字代表的位置差很多。起始位置超過 Log 的結尾，會得到 Invalid Field in Command；起點在範圍內，只是長度超過結尾，命令反而會成功。

個別的 Log 還可能有自己的限制，例如遙測的起點和長度都必須是固定區塊的整數倍。
--- confuse
每一段都成功，整份就是完整的 | 缺口要自己檢查，內容中途改變則看 [[Q77]]
多讀一點沒關係，後面會補 0 | 一般來說內容沒有定義，只有某些 Log 規定補 0
每個 controller 都能從中間開始讀 | 要先看 LPEDS 支不支援
起始位置是 Host 記憶體的位址 | 是 Log 裡面的位置。資料要放到哪裡，由 Data Pointer 決定

=== 77
zh: 讀到一半，Log 的內容變了怎麼辦？
en: What if a log changes while it is being read?
--- zh
有些 Log 附了一個版本編號。讀之前記下來，讀完再看一次，兩次相同才表示內容是同一份；不同就要重讀。

分段讀取需要好幾筆命令，controller 在這段時間可能更新了內容，前半和後半就會來自不同的時間。

內容改變時，命令不會失敗，所以看 Status 看不出來。沒有版本編號的 Log，不能假設各段屬於同一刻。
--- en
Some logs carry a version number. Note it before reading and check it again afterwards. The pieces belong together only if it is the same, and otherwise the log must be read again.

Reading in pieces takes several commands. The controller may update the contents in between, so the first and last parts can come from different moments.

The commands still succeed when this happens, so the status does not show it. For a log without a version number, do not assume that the pieces share one moment.
--- answer
有些 Log 附了一個版本編號。讀之前記下來，讀完再看一次，兩次相同才表示內容是同一份；不同就要整份重讀。

內容改變時，命令不會失敗，所以看 Status 看不出來。沒有版本編號的 Log，不能假設各段屬於同一刻。
--- figures
B §5.2.13.1.9 F223 237 | TCDGN 和 TCDA | 遙測資料換過沒有，有沒有新的還沒讀
B §8.1.30 734 | 第 5 步的 a 到 d | 讀取遙測資料的完整順序
B §5.2.13.1.14 245 | 下半頁 | Persistent Event 怎麼比對版本編號
B §5.2.13.1.14 F233 247 | GNUM 欄位 | 版本編號什麼時候會增加
B §5.2.13.1.14 F232 246 | ACT 欄位 | 怎麼建立和釋放讀取用的內容
--- explain
收回來的遙測檔案，前半是昨天的狀態，後半卻是今天的。分段讀取需要好幾筆命令，controller 在這段時間更新了內容。做法和檢查借來的書有沒有換版一樣，開頭看一次，結尾再看一次：

```draw 760 250 | 讀取步驟：先讀開頭，記下版本編號；分段讀完內容；再讀一次開頭。編號相同就可以使用，不同就重讀。
box a 10 30 170 64 "① 讀開頭\n記下版本編號"
line 180 62 206 62 arrow accent
box b 210 30 170 64 "② 分段讀完\n全部內容"
line 380 62 406 62 arrow accent
box c 410 30 170 64 "③ 再讀一次開頭"
line 580 62 606 62 arrow accent
box d 610 30 140 64 "④ 編號相同？" soft
line 710 94 710 160 arrow accent
text 702 146 "相同" end
box e 560 164 190 50 "可以使用" accent
line 640 94 640 120 muted
line 640 120 95 120 muted
line 95 120 95 98 arrow muted
text 420 142 "不同，重讀" middle muted
caption 依 Base 2.4 §8.1.30 和 §5.2.13.1.14 整理。
```

① 開頭記下版本編號。② 分段讀完全部內容。③ 再讀一次開頭。④ 相同才能使用；不同就整份重讀，因為不知道是哪一段變了。

兩份常用的 Log 都有版本編號，保護的方式不同。

- 遙測：controller 只有一組自己發起的資料，新的蓋掉舊的，編號就加 1。規格建議讀取期間用 RAE 保留事件，確認沒有換過之後，才告訴 controller「我讀完了」。
- Persistent Event：Host 先請 controller 建立一份讀取用的內容（reporting context），決定這次要報告哪些事件。之後新發生的事件還是會記錄，但不會出現在這一份裡。讀完再釋放它。

既然 Persistent Event 的內容已經固定，為什麼還要看編號？因為這一份可能在中途消失，例如發生重設，或隔得太久，controller 已經釋放。
--- confuse
命令全部成功，內容就一定是同一份 | 更新內容不會讓命令失敗
讀完只看一次版本編號就夠了 | 要有前後兩次才能比較
編號差 1，只有最後一段需要重讀 | 不知道是哪一段變了，要整份重讀
建立 reporting context 之後，新的事件會遺失 | 還是會記錄，下次建立時就看得到

=== 343
zh: 要交給廠商分析時，兩種 Telemetry 差在哪裡？
en: How do the two kinds of telemetry differ?
--- zh
差在由誰決定擷取。Host-Initiated 是 Host 覺得有問題，請 controller 當下拍一張快照；Controller-Initiated 是 controller 自己發現異常，先拍下來，再通知 Host。

內容都是 controller 的內部狀態，格式由廠商決定，Host 只負責完整收下來交給廠商。

Controller-Initiated 只有一組，新的會蓋掉舊的，所以收到通知後要盡快讀走。
--- en
They differ in who decides to capture. Host-initiated telemetry is a snapshot the host asks for when it sees a problem. Controller-initiated telemetry is taken by the controller when it notices something itself, and it then tells the host.

Both hold the controller's internal state in a vendor format. The host only collects it completely and passes it on.

There is only one set of controller-initiated data and a newer one replaces it, so read it soon after the notice.
--- answer
差在由誰決定擷取。Host-Initiated 是 Host 覺得有問題，送出讀取命令時要求 controller 當下擷取；Controller-Initiated 是 controller 自己發現異常，先擷取下來，再用非同步事件通知 Host。

兩種的內容都是 controller 的內部狀態，格式由廠商決定。Controller-Initiated 只有一組，controller 可以用新的取代舊的；Host-Initiated 則維持不變，直到 Host 再次要求、更新韌體或重新上電。
--- figures
B §8.1.30 733-735 | 用途和五個步驟 | 兩種怎麼觸發、怎麼收集
B §5.2.13.1.8 F220 232-233 | CTHID 位元 | Host 怎麼要求擷取，資料維持到什麼時候
B §5.2.13.1.9 F223 235-237 | TCDA 和 TCDGN | controller 有沒有新資料，換過幾次
B §5.2.2 F155 186 | Telemetry Log Changed | controller 怎麼通知 Host
--- explain
系統凌晨當機一次，重開後一切正常。廠商要求提供遙測資料，Host 現在去擷取，拿到的卻是正常的狀態。要選對種類，先看是誰在什麼時候按下快門：

```draw 760 280 | 上排 Host-Initiated：Host 發現問題，要求擷取，接著讀取。下排 Controller-Initiated：controller 發現異常，自己擷取，通知 Host，Host 再讀取。
text 10 28 "① Host-Initiated" start strong
box a1 10 46 170 60 "Host 發現問題"
line 180 76 206 76 arrow accent
box a2 210 46 170 60 "要求擷取" accent
line 380 76 406 76 arrow accent
box a3 410 46 170 60 "讀取"
text 600 72 "記下的是\n要求當時的狀態" start muted
text 10 154 "② Controller-Initiated" start strong
box b1 10 172 170 60 "controller 發現異常"
line 180 202 206 202 arrow accent
box b2 210 172 170 60 "自己擷取" accent
line 380 202 406 202 arrow accent
box b3 410 172 170 60 "通知 Host 來讀"
text 600 198 "記下的是\n異常當時的狀態" start muted
caption 依 Base 2.4 §8.1.30 整理。
```

① 適合問題正在發生，或當機處理程式還來得及執行的時候。規格提到，典型的時機就是系統當機時，所以希望 controller 很快完成這筆命令，免得使用者先重開機。

② 適合像開頭這種事後才要追查的情況。controller 在異常當下就擷取了，而且前三個資料區斷電後還在，重開機之後也讀得到。

沒有收到通知也可以主動查：兩種 Log 的開頭都有 TCDA，說明 controller 有沒有還沒讀走的資料。

讀取時要確認前後是同一份，見 [[Q77]]；要收多少，見 [[Q344]]。
--- confuse
兩種 Telemetry 的內容不同，所以要分別解讀 | 都由廠商定義。規格只規定怎麼擷取和讀取
讀 Host-Initiated 就會重新擷取 | 要把 CTHID 設為 1 才會。設為 0 是讀上次留下的那一份
Controller-Initiated 會留下每一次異常 | 只有一組，controller 決定留哪一份
支援其中一種，就能用事件收到通知 | 事件只用在 Controller-Initiated，而且要先開啟通知

=== 344
zh: Telemetry 分成好幾個資料區，要收哪一個？
en: Telemetry has several data areas. Which one should be collected?
--- zh
盡量收到最大的那一區。每一區都從同一個起點開始，大的包含小的，內容也比較完整。

分區是為了先用小的判斷是不是同一種問題，需要深入時再看大的，不必每次都傳一大份。

第四區最大，但 Host 要先用 Host Behavior Support 表示看得懂，controller 才會準備。
--- en
Collect up to the largest one where possible. Every area starts at the same point, so a larger one contains the smaller ones and tells more.

The split lets someone first judge from a small one whether the problem is already known, and look at a large one only when needed.

The fourth area is the largest, but the controller prepares it only after the host declares support through Host Behavior Support.
--- answer
盡量收到最大的那一區。所有資料區都從同一個起點開始，大的包含小的，內容也比較完整；規格也建議 Host 能收就全部收。

基本有三區。第四區要兩邊都支援：controller 在 LPA 宣告，Host 在 Host Behavior Support 設定。每一區的大小由廠商決定，每次擷取都可能不同，所以要先讀開頭才知道有多長。
--- figures
B §8.1.30 733-734 | 三個階段和資料區的說明 | 為什麼分區，各區的用途
B §5.2.13.1.8 F220 232 | MCDA 欄位 | Host 可以限制擷取到哪一區
B §5.2.30.1.15 F491 476 | ETDAS 欄位 | 第四區要 Host 先表示支援
--- explain
收一次遙測要花好幾分鐘，現場人員問能不能只收前面一小段。先看各區的關係，再決定：

```draw 760 250 | 四個資料區都從第 1 個區塊開始。第一區最小，第二區包含第一區，第三區包含前兩區，第四區最大。
line 110 20 110 206 dash muted
text 110 230 "都從同一個起點開始" middle muted
text 10 48 "① 第一區" start
box a 110 28 130 30 "" accent
text 260 48 "小，判斷是不是同一種問題" start muted
text 10 96 "② 第二區" start
box b 110 76 260 30 "" soft
text 390 96 "中，找出問題的來源" start muted
text 10 144 "③ 第三區" start
box c 110 124 400 30 "" soft
text 530 144 "大，最完整的資料" start muted
text 10 192 "④ 第四區" start
box d 110 172 520 30 "" dash
text 650 192 "特大，選配" start muted
caption 依 Base 2.4 §8.1.30 繪製，長度只表示大小關係。
```

① 先看最小的一區，廠商就能判斷這是不是已經知道的問題。② 數量多到值得調查時，再用中等大小的資料找原因。③ 還不夠，才看最完整的那一份。④ 是後來增加的，有第四區時，第三區也一定要有。

所以只收 ① 能判斷類型，不一定查得出原因。既然到了現場，收到 ③ 比較保險，免得再跑一次。

讀取時，起點和長度都要是資料區塊大小的整數倍，否則會得到 Invalid Field in Command。有些 controller 也讓 Host 在要求擷取時，先說好最多做到哪一區。
--- confuse
四個資料區要分別讀四次 | 它們的起點相同，讀到最大的那一區，就包含了前面的
資料區越大，一定越好用 | 內容比較完整，但判斷是不是同一種問題，小的就夠了
每次擷取的大小都相同 | 由廠商決定，而且每次都可能改變
controller 支援第四區，Host 就讀得到 | Host 還要先在 Host Behavior Support 打開 ETDAS

=== 78 210
zh: 記錄滿了，舊的會不會不見？
en: Do old entries disappear when a log is full?
--- zh
會，但每種 Log 丟掉的方式不同。Error Information 建議丟掉最舊的一筆。Persistent Event 由廠商決定，重要的事件可能留下來，反而丟掉比較新的。

所以找不到某筆記錄，不能證明事情沒發生。

累計的數字和記錄是分開的。記錄被擠掉之後，錯誤的編號仍然往上加，從編號可以看出少了幾筆。
--- en
Yes, though each log discards in its own way. For Error Information the recommendation is to drop the oldest entry. For Persistent Event the vendor decides, and an important event may stay while a newer one goes.

A missing record therefore does not prove that nothing happened.

The running count is separate from the records. The error count keeps rising after entries are pushed out, so a jump in the numbers shows how many are missing.
--- answer
會，但每種 Log 丟掉的方式不同。Error Information 建議丟掉最舊的一筆。Persistent Event 由廠商決定，重要的事件可能留下來，反而丟掉比較新的。所以找不到某筆記錄，不能證明事情沒發生。

累計的數字和記錄是分開的。記錄被擠掉之後，錯誤的編號仍然往上加，從編號可以看出少了幾筆。
--- figures
B §5.2.13.1.2 218 | Figure 212 前面的說明 | 滿了之後丟掉哪一筆，排列的順序
B §5.2.13.1.2 F212 218 | ECNT 欄位 | 每筆錯誤的編號，不會因為記錄減少而倒退
B §5.2.13.1.14 244 | 後半頁 | Persistent Event 滿了怎麼處理，太頻繁的事件可以不記
B §5.2.14.2.1 F338 356 | ELPE 欄位 | 最多保留幾筆錯誤
B §5.2.14.2.1 F338 364 | PELS 欄位 | Persistent Event 最大的容量
--- explain
客戶說上週出過很多次錯誤，記錄裡卻只有最近幾筆。空間有限，放不下就要捨棄，問題是捨棄哪一筆：

```draw 760 270 | 上排是 Error Information，新的一筆放進來，最舊的一筆被丟掉。下排是 Persistent Event，重要的舊事件留著，丟掉哪一筆由廠商決定。
text 10 30 "① Error Information：建議丟掉最舊的" start strong
box a0 10 46 110 50 "51" dash
box a1 150 46 110 50 "52"
box a2 264 46 110 50 "53"
box a3 378 46 110 50 "54"
box a4 518 46 110 50 "55" accent
line 514 71 492 71 arrow accent
line 146 71 124 71 arrow
text 65 116 "丟掉" middle muted
text 573 116 "新的" middle muted
text 10 166 "② Persistent Event：由廠商決定" start strong
box b0 10 182 130 50 "重要的舊事件" soft
box b1 144 182 130 50 "重要的舊事件" soft
box b2 278 182 130 50 "一般事件" dash
box b3 438 182 130 50 "新事件" accent
line 434 207 412 207 arrow accent
text 343 254 "可能先丟掉這種" middle muted
caption 依 Base 2.4 §5.2.13.1.2 和 §5.2.13.1.14 舉例，編號和事件是假設的。
```

① 可以用編號檢查有沒有遺漏。上次讀到的最新編號是 50，這次的最舊編號是 58，就知道中間有 7 筆已經看不到了，可能被擠掉，也可能在重設時清空。

② 不能用同樣的方法推測。規格希望容量大到在裝置的壽命內都不會滿；真的滿了，廠商可以選擇保留重要的事件。同一種事件發生得太頻繁時，controller 也可以不再一筆一筆記。

其他 Log 的做法：

| Log | 能放多少 | 放不下時 |
|---|---|---|
| Error Information | controller 在 Identify 裡說明 | 建議放入新的，丟掉最舊的 |
| Persistent Event | 廠商決定 | 丟掉哪些由廠商決定 |
| Device Self-test | 最近 20 次 | 只看得到最近 20 次的結果 |
| 遙測（controller 發起） | 一組 | controller 決定要不要用新的取代 |
| Changed Attached Namespace List | 1,024 個 | 放一個特殊值，表示列不完 |

寫報告時，最好分清楚三種說法：有記錄，所以確定發生過；沒有記錄，而且這段時間的記錄是完整的；沒有記錄，但可能已經被擠掉。
--- confuse
沒有記錄，就是沒有發生 | 可能被擠掉、太頻繁所以沒記，或不支援這種事件
錯誤記錄讀過就會刪除 | 不會。讀取清除的是事件通知
滿了之後，讀取會失敗 | 照樣成功，只是看不到被擠掉的部分
一定是最舊的先丟掉 | Error Information 是建議這樣做，Persistent Event 由廠商決定

=== 79
zh: 重設或斷電之後，哪些 Log 還在？
en: Which logs remain after a reset or power loss?
--- zh
壽命和歷史類的會保留：SMART 的累計值、Persistent Event。Error Information 的內容則建議在重設和斷電時清空，但錯誤的編號會接著往上加。

Log 的用途不同，保留的方式就不同。追蹤壽命的資料不能因為重開機就歸零。

目前狀態類的欄位不算保留或消失，它只反映讀取的那一刻。
--- en
Those about lifetime and history remain, such as the SMART totals and Persistent Event. The entries of Error Information should be cleared by a reset or power cycle, but its error count carries on.

How long a log is kept follows from its purpose. Lifetime data cannot return to zero at every restart.

Fields that show a present state are neither kept nor lost. They describe only the moment of reading.
--- answer
壽命和歷史類的會保留：SMART 的累計值、Persistent Event。Error Information 的內容則建議在重設和斷電時清空，但錯誤的編號會接著往上加。目前狀態類的欄位不算保留或消失，它只反映讀取的那一刻。

所以出問題時，要先讀 Error Information，再重設。
--- figures
B §5.2.13.1.2 F212 218 | 表格前的最後一句，和 ECNT 欄位 | 內容建議清空，編號會保留
B §5.2.13.1.3 220 | 第一段 | SMART 的資料跨越斷電
B §5.2.13.1.14 244-245 | 第一段，和讀取用內容的保留條件 | 事件會保留，讀到一半的狀態不會
B §5.2.13.1.9 F223 235-237 | 第一段，和 TCDA、TCDGN | 遙測資料哪些部分一定保留
--- explain
裝置出錯，工程師先重設讓它恢復，再回頭查原因，卻發現錯誤記錄是空的。順序反了：

```draw 760 250 | 出錯之後，先讀 Error Information 再重設，才保得住細節。重設之後，只剩下錯誤編號、SMART 累計值和 Persistent Event。
box a 10 40 150 66 "① 出錯"
line 160 73 196 73 arrow accent
box b 200 40 190 66 "② 先讀\nError Information" accent
line 390 73 426 73 arrow accent
box c 430 40 110 66 "③ 重設"
line 540 73 576 73 arrow accent
box d 580 40 170 66 "④ 再查其他記錄"
text 295 134 "哪筆命令、哪個欄位，\n重設後可能就沒有了" middle accent
text 665 134 "剩下錯誤的編號、\nSMART 累計值、\nPersistent Event" middle muted
caption 依 Base 2.4 §5.2.13.1.2、§5.2.13.1.3 和 §5.2.13.1.14 整理。
```

② 的內容有每筆命令的細節，規格卻建議在重設和斷電時清空，所以最急。④ 雖然沒有那麼細，但會留下比較大的事件和累計的次數。已經重設過，就從 ④ 找，並看錯誤的編號有沒有往前跳，跳了就表示中間有記錄不見了。

各種 Log 放在一起比較：

| Log | 重設後 | 斷電後 |
|---|---|---|
| SMART 的累計值 | 保留 | 保留 |
| SMART 的警告位元 | 反映當時的狀態 | 反映當時的狀態 |
| Error Information 的內容 | 建議清空 | 建議清空 |
| 錯誤的編號 ECNT | 繼續往上加 | 繼續往上加 |
| Persistent Event 的事件 | 保留 | 保留 |
| Persistent Event 讀到一半的內容 | 消失，要重新建立 | 消失 |
| 遙測（controller 發起）的前三區 | 保留 | 保留 |
| 遙測的第四區 | 可能保留 | 可能保留 |

重設也會中止正在讀取的命令。那筆 Get Log Page 沒有完成，只表示這次沒有讀到，不表示 Log 的內容被清掉了。
--- confuse
重設之後錯誤記錄是空的，表示沒有發生過錯誤 | 內容可能是重設時清掉的，要看編號有沒有往前跳
Persistent Event 會保留，所以讀到一半可以接著讀 | 事件會保留，但讀取用的內容要重新建立
SMART 的所有欄位都不會變 | 累計值保留，警告和溫度是當時的狀態
Error Information 一定會清空 | 規格用的是「應該」，不是強制

=== 81 319
zh: 執行命令之前，怎麼知道它會影響什麼？
en: How can the host tell what a command will affect before sending it?
--- zh
查 Commands Supported and Effects。每個 Opcode 有一筆，說明支不支援、會不會改變資料、會不會改變 namespace 或 controller 的能力，以及影響的範圍。

Host 可以先停下會受影響的工作，執行完再重新查詢改變的部分。

它描述的是「可能」的影響，包含所有選項在內，不代表每次執行都會發生。
--- en
Read Commands Supported and Effects. Each Opcode has an entry saying whether it is supported, whether it can change data, the abilities of a namespace or of the controller, and how wide its effects are.

The host can pause the work that would be affected and afterwards query again whatever may have changed.

The entry lists possible effects, covering every option of the command. It does not say that each one happens every time.
--- answer
查 Commands Supported and Effects。每個 Opcode 有一筆，說明支不支援、會不會改變資料、會不會改變 namespace 或 controller 的能力，以及影響的範圍。

它描述的是「可能」的影響，包含所有選項在內，不代表每次執行都會發生。Host 可以先停下會受影響的工作，執行完再重新查詢改變的部分。
--- figures
B §5.2.13.1.6 F216 227 | Admin 和 I/O 兩個區域 | 依 Opcode 找到自己的那一筆
B §5.2.13.1.6 F217 228-229 | CSP、CSE、CSER | 影響的範圍，能不能和別的命令同時進行
B §5.2.13.1.6 F217 229 | CCC、NIC、NCC、LBCC、CSUPP | 支不支援，可能改變什麼
B §5.2.13.1.6 227 | Figure 216 後面的說明文字 | 建議的四個步驟
--- explain
管理工具對一顆正在使用的 SSD 送出一個廠商自訂的命令，送完之後，另一個程式開始讀到錯的容量。送出之前，其實可以先查它會影響什麼：

```draw 760 170 | 四個步驟：先查命令的影響，暫停使用會受影響的 namespace，送出命令並等待完成，最後重新 Identify。
box a 10 40 160 70 "① 查命令的影響\nEffects log" accent
line 170 75 196 75 arrow accent
box b 200 40 160 70 "② 暫停使用\n受影響的 namespace"
line 360 75 386 75 arrow accent
box c 390 40 160 70 "③ 送出命令\n等它完成"
line 550 75 576 75 arrow accent
box d 580 40 170 70 "④ 重新 Identify\n再繼續使用" soft
caption 依 Base 2.4 §5.2.13.1.6 在 Figure 216 後面的說明整理。
```

① 每一筆資料用四個位元說明可能改變什麼，這也決定了 ④ 要重查哪裡：

| 位元 | 可能改變 | 例子 | 之後要重查 |
|---|---|---|---|
| LBCC | 使用者的資料 | 寫入、格式化 | 快取在 Host 的資料 |
| NCC | 單一 namespace 的能力 | 換一種格式 | 那個 namespace 的 Identify |
| NIC | namespace 的數量，或好幾個 namespace | 建立、刪除 | namespace 的清單 |
| CCC | controller 的能力 | 更新韌體 | CAP 和 Identify Controller |

② 要停哪些，看 CSP 說明的範圍，例如單一 namespace、某個 Endurance Group，或整個 subsystem。CSP 是 0 表示沒有說明，不是沒有影響。如果 namespace 同時接在好幾個 controller 上，其他 Host 也要一起配合，怎麼協調，規格沒有規定。

③ 能不能和別的命令一起跑，看 CSE 的建議。CSER 是後來加的欄位，條件比較寬鬆；它有填，而且 Host 支援那個值，就照 CSER，否則照 CSE。
--- confuse
標示會改變資料，執行後資料就一定變了 | 只是可能，要看這次用了什麼選項
CSE 的建議沒有遵守，命令會失敗 | 它是建議，controller 不一定會擋
標示為不支援時，其他位元還可以參考 | 不支援時，其他欄位都必須是 0
查到支援，這次就會成功 | 還要看欄位和當時的狀態，見 [[Q50]]
