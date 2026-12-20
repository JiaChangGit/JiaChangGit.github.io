slug: commands
zh: 命令、CQE 與執行順序
en: Commands, completions and ordering
intro-zh: Admin 命令和 I/O 命令都用同一種格式送出，也用同一種格式回報。這一冊先看一筆命令和一筆 CQE 各寫了什麼，再看 Status 怎麼讀、欄位填錯時會怎樣。最後兩題談很多命令同時存在的情況：誰先開始、誰先完成。
intro-en: Every NVMe command is sent in one format and reported in another. This volume looks at what a command and a CQE contain, how to read the status, and what wrong fields lead to. The last two questions cover many commands at once, which starts first and which finishes first.

=== 31
zh: 一筆命令裡寫了哪些事？
en: What does one command contain?
--- zh
要做什麼（Opcode）、對哪個 namespace 做（NSID）、資料在記憶體的哪裡（Data Pointer）、這次的細節（Command Dword 10～15），還有這一筆的編號（CID）。

所有命令共用一種格式，controller 就能先用同樣的方式讀懂開頭，再依 Opcode 解讀後面的細節。

命令裡放的是資料的位置，不是資料本身。
--- en
What to do (Opcode), which namespace it concerns (NSID), where the data is in memory (Data Pointer), the details of this request (Command Dwords 10 to 15), and an identifier for this command (CID).

All commands share one format, so the controller reads the beginning the same way every time and then uses the Opcode to interpret the rest.

A command carries the location of the data, not the data itself.
--- answer
一筆命令寫著五件事：要做什麼（Opcode）、對哪個 namespace 做（NSID）、資料在記憶體的哪裡（Data Pointer）、這次的細節（Command Dword 10～15），還有這一筆的編號（CID）。

所有命令共用這個格式，controller 就能先用同樣的方式讀懂開頭，再依 Opcode 解讀後面的細節。命令裡放的是資料的位置，不是資料本身。
--- figures
B §4.1.1 F92 139-140 | OPC、FUSE、PSDT、CID | 命令開頭的四件事
B §4.1.1 F93 140-142 | NSID、MPTR、DPTR、CDW10～15 | 命令作用的對象、資料位置和細節
--- explain
分析儀抓到一筆命令，畫面上只有一串數字，要看懂它想做什麼。可以把命令想成一張固定格式的申請單，前半部每張都一樣，後半部依申請的項目填寫：

```draw 760 210 | 一筆命令由前到後分成五個部分：Command Dword 0 含 Opcode 和 CID、NSID、Metadata Pointer、Data Pointer，以及 Command Dword 10 到 15。
box a 10 40 160 70 "Command Dword 0\nOpcode、CID" soft
box b 178 40 110 70 "NSID" soft
box c 296 40 130 70 "Metadata\nPointer"
box d 434 40 130 70 "Data\nPointer"
box e 572 40 178 70 "Command Dword\n10～15" accent
text 90 140 "① 做什麼、第幾筆" middle muted
text 233 140 "② 對誰做" middle muted
text 430 140 "③ 資料在記憶體的哪裡" middle muted
text 661 140 "④ 這個命令專用的參數" middle muted
caption 依 Base 2.4 Figure 92 和 Figure 93 繪製，省略 Command Dword 2、3，方塊大小不代表欄位長度。
```

① 先看 Opcode，後面的內容都要靠它解讀。它最低的兩個位元還固定表示資料往哪裡走：沒有資料、Host 到 controller、controller 到 Host，或兩個方向都有。規格要求所有命令都遵守，連廠商自訂的命令也一樣。同一區還有 CID，由 Host 自己取；controller 完成命令時會把它放進 CQE，Host 才知道是哪一筆做完了（[[Q13]]）。

② NSID 說明對哪個 namespace 做。和 namespace 無關的命令要填 0。

③ 資料通常太大，放不進命令裡，所以只寫位置。PSDT 說明位置用哪一種方式描述，PRP 還是 SGL，見 [[Q276]]。

④ 這一段沒有共同的意思。讀取命令用它放起始位置和長度，別的命令可能用它放選項，所以一定要先看 ①。
--- confuse
CID 由 controller 分配 | 由 Host 決定，只要不和同一個 SQ 裡未完成的命令重複
Data Pointer 裡就是資料 | 裡面是資料的位址，或一張位址清單的位置
Command Dword 10 在每個命令裡意思相同 | 由各個命令自己定義
每個命令都要填 NSID | 有些命令和 namespace 無關，這時 NSID 要填 0

=== 34 37
zh: CQE 告訴 Host 哪些事？
en: What does a CQE tell the host?
--- zh
哪一筆命令結束了（SQID 加 CID）、結果如何（Status）、SQ 被取走到哪裡（SQHD），以及這筆結果是不是新的（Phase Tag）。

命令不一定照順序完成，所以每筆結果都要自己說明是誰的。

CQE 放進 CQ，不代表 Host 已經看到。中斷只是提醒，沒有中斷時，CQE 還是在那裡。
--- en
Which command ended (SQID plus CID), how it went (Status), how far the SQ has been consumed (SQHD), and whether this entry is new (Phase Tag).

Commands do not necessarily finish in order, so every result has to say which command it belongs to.

A CQE placed in the CQ has not necessarily been seen by the host. An interrupt is only a reminder, and the CQE is there without it.
--- answer
CQE 說明哪一筆命令結束了（SQID 加 CID）、結果如何（Status）、SQ 被取走到哪裡（SQHD），以及這筆結果是不是新的（Phase Tag）。有些命令還會在 Dword 0 或 Dword 1 放回傳值。

CQE 放進 CQ，命令就算完成，但不代表 Host 已經看到。中斷只是提醒，沒有中斷時，CQE 還是在那裡。
--- figures
B §4.2.1 F97 144 | 四個 Dword 的配置 | CQE 裡有哪些欄位
B §4.2.1 F98 144 | SQID 和 SQHD | 來自哪個 SQ，那個 SQ 的進度
B §4.2.1 F99 145 | Status、P 和 CID | 結果、是不是新的、哪一筆
B §3.3.1 90 | CQE posted 和 consumed 的說明 | 放進 CQ 和 Host 處理完是兩件事
--- explain
Host 說命令沒有回應，韌體說早就做完了。兩邊可能都沒說錯，因為從 controller 放入 CQE，到 Host 處理完，中間還有幾步：

```draw 760 180 | CQE 的處理過程：controller 放入 CQE，可能發出中斷，Host 依 Phase Tag 讀取新的 CQE，最後寫 CQ Head Doorbell。
box a 10 40 160 70 "① controller\n放入 CQE" soft
line 170 75 196 75 arrow accent
box b 200 40 160 70 "② 可能發出中斷\n提醒 Host" dash
line 360 75 386 75 arrow accent
box c 390 40 160 70 "③ Host 看 Phase Tag\n讀取新的 CQE"
line 550 75 576 75 arrow accent
box d 580 40 170 70 "④ 寫 CQ Head\nDoorbell"
text 90 146 "命令到這裡就完成了" middle accent
text 570 146 "Host 到這裡才處理完" middle muted
caption 依 Base 2.4 §3.3.1 整理。
```

① 放入 CQE，命令就完成了。② 中斷只是提醒，可能合併、延後，或根本沒有開啟。③ Host 靠 Phase Tag 找到新的 CQE，看錯位置或期待錯了值，就會以為沒有結果。④ 寫了 Doorbell，這一格才能再用。

四步裡任何一步出問題，Host 看到的都是「沒有回應」。所以先查 CQ 裡有沒有新的結果，再判斷是不是 controller 的問題。

CQE 本身很短，每個欄位各回答一個問題：

| 欄位 | 回答的問題 | 延伸說明 |
|---|---|---|
| SQID 加 CID | 是哪一筆命令？ | [[Q13]] |
| Status | 成功還是失敗？為什麼？ | [[Q35]] |
| SQHD | SQ 的哪些格子可以再用？ | [[Q22]] |
| Phase Tag | 這筆是新的，還是上一圈留下的？ | [[Q26]] |
| Dword 0、Dword 1 | 命令有沒有額外的回傳值？ | 由各個命令定義 |
--- confuse
沒收到中斷，就是命令還沒完成 | 命令是否完成要看 CQE，和中斷無關
SQHD 是 SQ 現在的位置 | 它是 CQE 產生當時的位置，Host 讀到時 controller 可能已經往前走了
Dword 0 一定有內容 | 只有部分命令使用，沒用到時是保留欄位
收到 CQE 就表示成功 | 失敗也會有 CQE，成敗要看 Status

=== 35 36 98
zh: Status 怎麼讀？失敗後可以直接重送嗎？
en: How is the status read, and may a failed command simply be sent again?
--- zh
先看 SCT 是哪一類，再看 SC 是哪一種，兩個都是 0 才是成功。能不能重送先看 DNR：1 表示同樣的命令再送仍會失敗，0 只表示有可能成功。

同一個 SC 在不同的 SCT 裡意思不同，所以不能只看代碼。

More=1 是說 Error Information log 裡有更多說明，不是說錯誤更嚴重。
--- en
Read SCT for the category and then SC for the specific code; only both being 0 means success. For a retry, look at DNR first. 1 means the same command is expected to fail again, and 0 only means it may succeed.

The same SC means different things under different SCT values, so the code alone is not enough.

More=1 says that the Error Information log holds further details, not that the error is more serious.
--- answer
先看 SCT 是哪一類，再看 SC 是哪一種，兩個都是 0 才是成功。同一個 SC 在不同的 SCT 裡意思不同，不能只看代碼。

能不能重送先看 DNR：1 表示同樣的命令再送仍預期會失敗，應該改內容；0 只表示有可能成功。重送寫入類的命令之前，還要先想清楚前一次可能已經做了一部分。
--- figures
B §4.2.3 F101 145-146 | DNR、M、CRD、SCT、SC | Status 分成哪五個部分
B §4.2.3 F102 146 | SCT 的各個值 | 錯誤分成哪幾類
B §4.2.3 F103 147 | Generic 類的 SC | 常見代碼的意思
--- explain
備份軟體收到一筆失敗的命令，要決定重送還是放棄。Status 已經寫好了判斷的依據：

```draw 760 270 | 判斷流程：SCT 和 SC 都是 0 表示成功。否則看 DNR：1 表示不要原樣重送；0 表示可能成功，CRD 有指定時間就先等。
box a 10 30 200 64 "① SCT 和 SC 都是 0？"
line 210 62 276 62 arrow accent
text 243 52 "是" middle
box b 280 30 160 64 "成功" soft
line 110 94 110 156 arrow accent
text 122 130 "否" start
box c 10 160 200 64 "② DNR 是多少？"
line 210 192 276 192 arrow accent
text 243 182 "1" middle
box d 280 160 200 64 "③ 同樣的命令\n不要再送"
line 110 224 110 254 accent
line 110 254 620 254 accent
line 620 254 620 228 arrow accent
text 243 246 "0" middle
box e 510 160 240 64 "④ 可以考慮重送\nCRD 有指定時間就先等" accent
caption 依 Base 2.4 Figure 101 整理。
```

① 兩個欄位要一起看。SCT 是大類，SC 是那一類裡的細項：

| SCT | 類別 | 問題大致在哪裡 |
|---|---|---|
| 0 | Generic Command Status | 各種命令都可能遇到，例如欄位不合法 |
| 1 | Command Specific Status | 只對特定命令有意義，例如 queue 編號無效 |
| 2 | Media and Data Integrity Errors | 儲存媒體或資料完整性 |
| 3 | Path Related Status | Host 和 controller 之間的路徑，或 controller 和 namespace 的關係 |
| 7 | Vendor Specific | 廠商自己定義 |

② DNR 回答「再送一次有沒有用」。③ 是 1 的話，把同一個命令送給這個 NVM subsystem 裡的任何一個 controller，預期都會失敗，這時該改內容，而不是換一條路再試。

④ 是 0 的話，原因可能會過去，例如媒體還沒準備好。CRD 告訴 Host 建議等多久再重送，只有在 DNR=0，而且 Host 事先開啟這項功能時才有意義。

Status 沒有回答的是：失敗之前，命令做了多少？重送之前要先想清楚這一點，見 [[Q115]]。
--- confuse
SC=0 就是成功 | 還要 SCT 也是 0。別的類別裡，SC=0 可能是一種錯誤
DNR=0 就可以放心重送 | 它只說有可能成功，沒有保證重送不會造成影響
More=1 表示錯誤比較嚴重 | 它只表示 Error Information log 裡有更多說明
CRD 的時間沒到就重送，算違規 | 規格只說不應該，並註明提早重送不算錯誤

=== 32 93
zh: 命令的內容填錯時，會得到什麼 Status？
en: What status follows when a command is filled in wrongly?
--- zh
Opcode 不認得，是 Invalid Command Opcode。其他欄位的值不合法，通常是 Invalid Field in Command。CID 和未完成的命令重複，是 Command ID Conflict。

錯的地方不同，Host 要改的也不同。Invalid Field in Command 是通用的答案，有更明確的 Status 時就不會用它。

保留的「欄位」和保留的「值」不一樣：前者填了東西，controller 可以不檢查；後者一定要回報錯誤。
--- en
An unknown Opcode gives Invalid Command Opcode. An illegal value in another field usually gives Invalid Field in Command. A CID already used by an unfinished command gives Command ID Conflict.

Different mistakes need different corrections. Invalid Field in Command is the general answer and gives way to a more specific status when one exists.

A reserved field differs from a reserved value. The controller need not check the first, while the second must be reported as an error.
--- answer
Opcode 不認得，是 Invalid Command Opcode。其他欄位的值不合法，通常是 Invalid Field in Command，有更明確的 Status 時就不會用它。CID 和未完成的命令重複，是 Command ID Conflict。

不是每一種填錯都會有錯誤。保留的「欄位」填了東西，controller 可以不檢查；有用途的欄位填了保留的「值」，才一定要回報錯誤。
--- figures
B §4.2.3 F103 147 | 前四個代碼和 Command Sequence Error | 各種填錯的情況對應哪個 Status
B §1.4.1 3 | reserved 的定義 | 保留欄位和保留值的不同規則
B §4.1.1 F92 139-140 | CID 和 OPC | 編號和 Opcode 的規則
--- explain
測試工具故意把欄位填錯，預期每一次都會收到錯誤，結果有些命令竟然成功了。韌體不一定有問題，因為規格裡的「保留」有兩種，處理方式剛好相反：

```draw 760 220 | 保留的欄位：整個欄位沒有定義用途，Host 應填 0，controller 可以不檢查。保留的值：欄位有用途，但填了沒有定義的值，controller 必須回報錯誤。
box a 10 20 360 76 "① 保留的欄位\n整個欄位還沒有用途" dash
line 190 96 190 136 arrow accent
box b 10 140 360 60 "Host 要填 0\ncontroller 可以不檢查"
box c 390 20 360 76 "② 保留的值\n欄位有用途，但這個值沒有定義" soft
line 570 96 570 136 arrow accent
box d 390 140 360 60 "controller 必須回報錯誤" accent
caption 依 Base 2.4 §1.4.1 對 reserved 的定義整理。
```

① 整個欄位還沒有用途，是留給以後的規格用的。Host 要填 0，免得將來有了意義時被誤解；controller 沒有義務檢查，所以填錯了也可能毫無反應。

② 欄位有用途，只是填了沒有定義的值。這時 controller 看不懂 Host 想要什麼，必須回報錯誤。

收到錯誤時，Status 的名稱指出該改哪裡：

- Invalid Command Opcode：controller 不認得這個命令，或不支援它。
- Invalid Field in Command：命令認得，但某個欄位的值沒有定義或不支援。問題也可能在命令指向的資料結構裡。
- Command ID Conflict：CID 還有別的命令在用，見 [[Q338]]。
- Command Sequence Error：單看這一筆沒有錯，但順序不對，例如已經建立 I/O queue 才去設定 queue 的數量（[[Q16]]）。
--- confuse
沒有收到錯誤，表示欄位都填對了 | 保留欄位可以不檢查，CID 重複也不一定查得到
Invalid Field 指的是命令裡的欄位 | 也可能是命令指向的資料結構裡的欄位
不支援某個選項，會回 Invalid Command Opcode | Opcode 認得就不會。選項不支援，通常是 Invalid Field in Command
CID 只要和上一筆不同就好 | 要和同一個 SQ 裡所有未完成的命令都不同

=== 338
zh: 兩筆命令用了同一個 CID，會怎樣？
en: What happens when two commands use the same CID?
--- zh
同一個 SQ 裡，如果前一筆還沒完成，controller 可能回報 Command ID Conflict，也可能沒有發現。

CID 加上 SQ 的編號，才認得出一筆命令。重複之後，Host 收到 CQE 也分不出是哪一筆，可能放掉還在使用的記憶體。

不同 SQ 可以用相同的 CID；同一個 SQ 裡，前一筆完成之後也可以再用。
--- en
Within one SQ, while the earlier command is unfinished, the controller may report Command ID Conflict or may not notice.

A CID together with the SQ's identifier identifies a command. With a duplicate, a CQE no longer tells the host which command ended, and it may free memory still in use.

Different SQs may use the same CID, and a CID may be used again in one SQ once the earlier command has completed.
--- answer
要看是不是同一個 SQ。不同 SQ 用相同的 CID 完全沒問題，因為命令是用 CID 加上 SQ 的編號來辨認的。

同一個 SQ 裡，前一筆還沒完成就重複使用，controller 可能回報 Command ID Conflict。規格註明要查多少筆命令由實作決定，所以也可能沒有發現，這時 Host 收到 CQE 也分不出是哪一筆。
--- figures
B §4.1.1 F92 139 | CID 欄位 | 唯一性要和 SQ 的編號一起算，哪個值不應該使用
B §4.2.3 F103 147 | Command ID Conflict 和它的 Note | 重複時的 Status，以及不保證查得到
B §4.2.1 F99 145 | CID 欄位 | CQE 用什麼指出是哪一筆命令
--- explain
系統跑了幾天，偶爾有一塊記憶體被寫壞。追到最後，是驅動程式逾時之後把 CID 拿去給新命令用，舊的那一筆其實還沒完成：

```draw 760 240 | 同一個 SQ 裡有兩筆 CID 為 7 的命令，舊的還沒完成，新的又用了同一個編號。CQE 只寫 CID 7，Host 分不出是哪一筆完成。
box a 10 30 220 60 "① 舊命令 CID=7\n逾時，但還沒完成" dash
box b 10 130 220 60 "② 新命令\n也用了 CID=7" soft
line 230 60 306 100 arrow
line 230 160 306 120 arrow
box c 310 80 170 60 "controller"
line 480 110 546 110 arrow accent
box d 550 80 200 60 "③ CQE：CID=7\n是哪一筆？" accent
text 380 214 "兩筆在同一個 SQ" middle muted
caption 依 Base 2.4 Figure 92、Figure 99 和 Figure 103 整理。
```

① 逾時只是 Host 不想等了，不代表命令已經結束，它的 CID 仍然在使用中。② 這時拿同一個編號給新命令，controller 如果發現，會回報 Command ID Conflict。

③ 沒有發現才麻煩。先回來的 CQE 可能屬於舊命令，Host 卻當成新命令完成，把還在使用的記憶體放掉，接著就被 controller 寫入。

所以 CID 要等到命令真的有結論才能回收：收到它的 CQE，或刪除 SQ 成功、重設完成。逾時之後該做什麼，見 [[Q107]]。
--- confuse
整個 controller 的 CID 都不能重複 | 只要同一個 SQ 裡未完成的命令不重複就可以
重複一定會收到 Command ID Conflict | 查多少筆由實作決定，可能沒有發現
逾時的命令，CID 可以馬上再用 | 要等命令有結論。逾時不等於完成
CID 可以用任何值 | 全部位元都是 1 的值不應該使用，Error Information log 用它表示和任何命令都無關

=== 33
zh: NSID 填錯時，為什麼有兩種 Status？
en: Why does a wrong NSID give two different statuses?
--- zh
編號超出範圍，是 Invalid Namespace or Format。編號在範圍內，但沒有接到這個 controller，是 Invalid Field in Command。

規格把它們分別叫做 invalid 和 inactive。前者是編號本身不能用，後者是編號可以用，只是在這裡沒有對應的 namespace。

廣播值是另一回事。它代表所有 namespace，只有部分命令支援，不支援時也是 Invalid Field in Command。
--- en
An identifier outside the range gives Invalid Namespace or Format. One inside the range but not attached to this controller gives Invalid Field in Command.

The specification calls these invalid and inactive. In the first case the number itself cannot be used; in the second it can, but nothing is attached under it here.

The broadcast value is separate. It stands for all namespaces and only some commands support it. The others also return Invalid Field in Command.
--- answer
編號超出範圍，是 Invalid Namespace or Format；編號在範圍內，但沒有接到這個 controller，是 Invalid Field in Command。規格把它們分別叫做 invalid 和 inactive。

廣播值代表所有 namespace，只有部分命令支援，不支援時也會回報錯誤。
--- figures
B §3.2.1 78 | Valid 和 Invalid、Active 和 Inactive 的定義 | 四個名詞怎麼區分
B §3.2.1 F66 79 | 整張圖 | 編號的範圍怎麼切分
B §4.1.1 F93 140 | NSID 欄位 | 每種情況回哪個 Status
--- explain
同一支測試用了兩個錯的 NSID，收到的 Status 卻不一樣。Figure 66 把所有可能的編號切成幾段，把 Status 標上去就是答案：

```draw 760 270 | NSID 的範圍：0 和大於 NN 的編號（廣播值除外）是 invalid；1 到 NN 是 valid，其中接到這個 controller 的是 active，其他是 inactive；最後一個值是廣播值。
text 10 24 "NSID 由小到大" start muted
box a 10 40 60 70 "① 0" dash
box b 78 40 190 70 "② active\n接到這個 controller" soft
box c 276 40 190 70 "③ inactive\n沒有接到這個 controller"
box d 474 40 140 70 "④ 大於 NN" dash
box e 622 40 128 70 "⑤ 廣播值" accent
line 78 130 466 130 accent
line 78 124 78 136 accent
line 466 124 466 136 accent
text 272 154 "valid：1 到 NN" middle accent
text 40 188 "Invalid\nNamespace\nor Format" middle
text 173 188 "正常執行" middle
text 371 188 "Invalid Field\nin Command" middle
text 544 188 "Invalid Namespace\nor Format" middle
text 686 188 "看命令\n支不支援" middle
caption 依 Base 2.4 Figure 66 和 Figure 93 整理。NN 是 Identify Controller 回報的 namespace 編號上限。active 和 inactive 的編號不一定連續。
```

① 和 ④ 是編號本身不能用，稱為 invalid。② 可以正常執行。③ 的編號在範圍內，只是在這個 controller 上沒有對應的 namespace，稱為 inactive。⑤ 是廣播值，要看命令支不支援。

③ 又有兩種可能。一種是這個編號目前沒有任何 namespace；另一種是 namespace 確實存在，只是接到別的 controller。所以收到這個錯誤，不能直接判斷 namespace 被刪掉了。

反過來說，同一個 NSID 可能在 controller A 是 active，在 controller B 卻是 inactive。換一個 controller 存取之前，要先查它自己的 Active 清單，見 [[Q45]]。
--- confuse
inactive 表示 namespace 已經刪除 | 也可能還在，只是沒有接到這個 controller
編號存在，每個 controller 都能用 | active 或 inactive 是針對個別 controller 說的
和 namespace 無關的命令，NSID 可以隨便填 | 要填 0。填別的值，除非另有規定，會得到 Invalid Field in Command
廣播值一定會影響整個 subsystem | 範圍由各個命令定義，可能只包括接到這個 controller 的 namespace

=== 38 39
zh: 命令會照送出的順序完成嗎？
en: Do commands finish in the order they were sent?
--- zh
不一定。一般命令彼此獨立，controller 可以用任何順序處理，也可以用任何順序完成，同一個 SQ 裡也一樣。

同時處理很多命令，才能有效利用儲存媒體。如果一定要照順序，快的命令就得等慢的。

需要先後順序時，由 Host 負責：等前一筆的 CQE 回來，再送下一筆。
--- en
Not necessarily. Ordinary commands are independent, and the controller may process and complete them in any order, even within one SQ.

Handling many commands at once makes good use of the storage media. With a fixed order, quick commands would have to wait for slow ones.

When order matters, the host provides it by waiting for the first CQE before sending the next command.
--- answer
不一定。一般命令彼此獨立，controller 可以用任何順序處理，也可以用任何順序完成，同一個 SQ 裡也一樣。這樣才能同時處理很多命令，有效利用儲存媒體。

需要先後順序時，由 Host 負責：等前一筆的 CQE 回來，再送下一筆。少數例外是 fused 操作，兩筆命令會依序當成一個整體執行。
--- figures
B §3.4.1 101 | 整段 | 命令彼此獨立，以及讀寫同一個位置的例子
B §3.4.4 102-103 | completed 和 candidate command 的說明 | 開始的順序不代表完成的順序，完成後的修改誰看得到
B §3.4.2 102 | fused 命令的要求 | 少數有固定順序的情況
--- explain
程式先寫入，接著讀取同一個位置，讀到的卻是舊資料。兩筆命令都成功，controller 也沒有做錯，問題在於它們是同時送出的：

```draw 760 260 | 比較兩種做法。同時送出寫入和讀取，讀取可能拿到舊資料或新資料。等寫入的 CQE 回來再送讀取，就一定看得到新資料。
text 10 30 "① 同時送出" start strong
box a 150 14 200 40 "寫入 x"
box b 150 64 200 40 "讀取 x"
line 354 34 466 60 arrow accent
line 354 84 466 70 arrow accent
box c 470 40 280 50 "讀到舊資料或新資料都有可能" dash
text 10 180 "② 等完成再送" start strong
box d 150 155 160 50 "寫入 x"
line 310 180 346 180 arrow accent
box e 350 155 130 50 "收到 CQE"
line 480 180 516 180 arrow accent
box f 520 155 230 50 "讀取 x\n看得到剛才的寫入" soft
caption 依 Base 2.4 §3.4.1 和 §3.4.4 整理。
```

① 兩筆同時在處理時，哪一筆先完成沒有保證，讀到的可能是舊資料，也可能是新資料。controller 不負責檢查它們是不是碰到同一個位置。

② 等寫入的 CQE 回來再送讀取，就一定看得到新資料。§3.4.4 說，命令完成之後，它做的修改對之後送出的命令都看得見。所以 CQE 不只是通知，也是 Host 能用來排順序的依據。

如果需要的是「先比對、再寫入」，中間又不能被別人插隊，光靠等待還不夠，要用 fused 操作，見 [[Q337]]。
--- confuse
放在同一個 SQ，就會照順序做 | 同一個 SQ 裡也沒有保證
先開始的會先完成 | 開始和完成的順序是兩回事
CQE 的先後可以用來推論執行的先後 | 不行。它只告訴你完成結果放入的先後
controller 會發現兩筆命令碰到同一個位置 | 規格明說 controller 不負責檢查這件事

=== 337
zh: Compare and Write 怎麼做到「先比再寫」中間不被插隊？
en: How does Compare and Write keep others out between the check and the write?
--- zh
把 Compare 和 Write 兩筆命令標成一組（fused），controller 會依序執行，中間不會夾進其他命令。

比對相同才寫入。不同時 Write 會被中止，資料保持原樣，Host 就知道有人先改過了。

要防的如果是別台 Host，大小還不能超過 ACWU，也不能跨過原子邊界。
--- en
The Compare and the Write are marked as one pair (fused). The controller executes them in sequence with nothing in between.

The write happens only when the comparison matches. Otherwise the Write is aborted and the data stays as it was, which tells the host that someone changed it first.

To keep out other hosts as well, the size may not exceed ACWU and the range may not cross an atomic boundary.
--- answer
把 Compare 和 Write 兩筆命令標成一組（fused 操作），controller 會依序執行，表現得像中間沒有任何其他操作。比對相同才寫入；不同時 Write 會被中止，Status 是 Command Aborted due to Failed Fused Command，資料保持原樣。

fused 操作是選配，要先看 Identify Controller 的 FUSES。有多台 Host 時，規格建議大小不要超過 ACWU 或 NACWU，也不要跨過原子邊界。
--- figures
B §3.4.2 102 | fused 操作的各項要求 | 兩筆命令怎麼放、怎麼執行、怎麼中止
N §2.1.3.1 14-15 | 整節和最後的 Note | 比對不同時會怎樣，多台 Host 時要注意什麼
B §4.1.1 F92 139-140 | FUSE 欄位 | 哪一筆是第一個、哪一筆是第二個
B §4.2.3 F103 147 | 兩種和 Fused Command 有關的 Status | 另一半失敗，還是另一半不見了
--- explain
兩台 Host 共用一塊區域，用其中一個 LBA 當作鎖：寫著「空閒」才能拿走。Host A 讀到空閒，正要寫入自己的名字，Host B 在這一瞬間先寫了，兩邊都以為自己拿到鎖。把檢查和寫入變成一個整體，就沒有這個空隙：

```draw 760 250 | Compare 和 Write 組成一組，中間不會插入其他命令。Compare 相同就執行 Write；不同則 Write 被中止，資料不變。
box g 10 20 740 110 "" dash
text 380 46 "一組 fused 操作，中間不會插入其他命令" middle accent
box a 40 60 270 56 "① Compare\n還是「空閒」嗎？" soft
line 310 88 446 88 arrow accent
text 378 78 "相同" middle
box b 450 60 270 56 "② Write\n寫入自己的名字" accent
line 175 116 175 180 arrow
text 187 158 "不同" start
box c 40 184 270 50 "③ Write 中止，資料不變"
text 340 214 "表示有人先拿走了，等一下再試" start muted
caption 依 Base 2.4 §3.4.2 和 NVM Command Set 1.3 §2.1.3.1 繪製，以鎖為例。
```

① 和 ② 是兩筆命令，各有自己的 CQE。它們必須放在同一個 SQ 的相鄰位置，而且用同一次 Doorbell 通知 controller，不能先送一半。中間夾了別的命令，會得到 Command Aborted due to Missing Fused Command。

③ 發生時，Host 從兩個 CQE 就看得出原因：Compare 回報比對失敗，Write 被中止。

寫入的大小也有限制。超過 ACWU 或 NACWU，或跨過原子邊界，就不保證對其他 Host 也是一個整體，controller 也可以用 Atomic Write Unit Exceeded 中止它。原子邊界見 [[Q323]]。
--- confuse
先送 Compare，成功後再送 Write，效果一樣 | 兩筆之間別人仍然可能寫入，要標成 fused 才是一個整體
fused 的兩筆命令共用一個 CQE | 每一筆各有自己的 CQE
Write 失敗，Compare 也會變成失敗 | 不會。寫入沒有成功時，Compare 的結果不受影響
中止其中一筆，整組就取消 | 要取消時，Host 必須對兩筆命令各送一次 Abort

=== 41 42 43
zh: 很多個 SQ 都有命令時，controller 先處理哪一個？
en: When several SQs hold commands, which does the controller serve first?
--- zh
看 CC.AMS 選了哪一種仲裁。Round Robin 讓所有 SQ 平等輪流；加權的方式先處理 Admin，再處理 Urgent，最後由 High、Medium、Low 依權重分配。

加權的方式讓 Host 可以把重要的工作排在前面。每個 controller 都支援 Round Robin，加權是選配。

SQ 的優先等級只有在選了加權時才有作用，用 Round Robin 時會被忽略。
--- en
It depends on the arbitration chosen in CC.AMS. Round Robin gives every SQ an equal turn. The weighted scheme serves Admin first, then Urgent, and then shares the rest among High, Medium and Low by weight.

The weighted scheme lets the host put important work first. Every controller supports Round Robin, and the weighted scheme is optional.

An SQ's priority only matters under the weighted scheme. With Round Robin it is ignored.
--- answer
看 CC.AMS 選了哪一種仲裁。Round Robin 讓所有 SQ 平等輪流，每個 controller 都支援。加權的方式是選配，先處理 Admin，再處理 Urgent，最後由 High、Medium、Low 依權重分配。

SQ 的優先等級只有在選了加權時才有作用。仲裁只決定從哪個 SQ 拿命令，不決定誰先做完。
--- figures
B §3.4.4 F80 103 | 整張圖 | 所有 SQ 平等輪流，包括 Admin SQ
B §3.4.4 F81 104 | 由上到下的三個層次 | Admin、Urgent、加權三層的先後
B §3.1.4 F41 61 | AMS 欄位 | Host 選了哪一種
B §5.3.2 F577 530 | QPRIO 欄位 | SQ 的優先等級，以及什麼時候被忽略
B §5.2.30.1.1 F467 460 | 三個權重和 Arbitration Burst | 每一輪可以開始幾筆命令
--- explain
同一台機器跑資料庫和備份。管理者把資料庫的 SQ 設成 Urgent，資料庫變快了，備份卻幾乎停住。加權仲裁分成三層，上一層還有命令，就不會輪到下一層：

```draw 760 300 | 加權仲裁的三個層次：第一層是 Admin，第二層是 Urgent，第三層由 High、Medium、Low 依權重分配。上層有命令時先處理上層。
box a 10 20 480 54 "① 第一層：Admin SQ" accent
line 250 74 250 96 arrow accent
box b 10 100 480 54 "② 第二層：Urgent 的 SQ"
line 250 154 250 176 arrow accent
box c 10 180 480 100 "" soft
text 250 204 "③ 第三層：依權重分配" middle strong
box d 30 220 140 44 "High"
box e 180 220 140 44 "Medium"
box f 330 220 140 44 "Low"
text 510 52 "永遠最先" start muted
text 510 120 "Admin 沒有命令時才輪到，\n可能讓第三層一直等" start muted
text 510 224 "前兩層都沒有命令時，\n三個等級按比例輪流" start muted
caption 依 Base 2.4 Figure 81 整理。
```

① Admin 命令永遠最先。② Urgent 和第三層之間沒有公平機制，只要 Urgent 的 SQ 一直有命令，③ 就可能一直等不到，規格特別提醒了這一點。上面的例子改用 High 會比較合適，因為 ③ 裡的三個等級會按比例輪流，備份還是分得到機會。

輪到一個 SQ 時，可以一次拿好幾筆，上限由 Arbitration Burst 決定。一次拿多一點效率比較好，但其他 SQ 要等比較久。

如果選的是 Round Robin，就沒有這些層次，包括 Admin SQ 在內，所有 SQ 一個接一個輪流。

仲裁只決定從哪裡開始拿。所以看 CQE 的順序，或比較各個 SQ 的速度，都不能直接證明仲裁有沒有照設定運作。
--- confuse
Admin 命令一定最優先 | 加權的方式才是。Round Robin 裡，Admin SQ 和其他 SQ 平等輪流
Urgent 只是權重比較大 | 它是另一層，有命令就一定先處理，不看權重
權重兩倍，速度就兩倍 | 權重算的是每一輪可以開始幾筆命令，不是資料量，也不是時間
設定了 QPRIO 就會生效 | 還要 CC.AMS 選了加權的方式
