slug: format-sanitize
zh: Format 與 Sanitize：改格式和清除資料
en: Format and Sanitize: changing the format and erasing data
intro-zh: 兩個命令都會讓原來的資料不見，目的卻不同：Format 用來改變資料的格式，Sanitize 用來把資料徹底清掉。這一冊先比較兩者，再分別說明它們能做什麼、會被什麼擋住、進行中不能做什麼，以及怎麼確認結果。最後幾題處理失敗、重設和只清除一個 namespace 的情況。
intro-en: Both commands make the existing data disappear, but for different reasons. Format changes how data is laid out, and Sanitize removes data thoroughly. This volume compares the two, then explains what each can do, what blocks it, what is not allowed while it runs, and how to confirm the result. The last questions deal with failure, resets, and erasing a single namespace.

=== 119
zh: Format、Secure Erase 和 Sanitize 差在哪裡？
en: How do Format, Secure Erase and Sanitize differ?
--- zh
Format 用來改變 namespace 的資料格式，例如 LBA 大小。Secure Erase 是 Format 的一個選項，改格式時順便清除資料。Sanitize 是另一個命令，專門用來清除。

Sanitize 清得比較廣，連快取和已經釋放的空間都要處理，而且開始之後不能取消，重設也會繼續。

完成的時間也不同：Format 的 CQE 表示已經做完，Sanitize 的 CQE 只表示已經開始。
--- en
Format changes the data format of a namespace, such as the LBA size. Secure Erase is an option of Format that also erases the data. Sanitize is a separate command made for erasing.

Sanitize reaches further, including caches and space already deallocated. Once started it cannot be cancelled, and it continues through a reset.

They also finish differently. The CQE of Format means the work is done, while the CQE of Sanitize means only that it has started.
--- figures
B §5.2.11 206 | 前兩段 | Format 的用途，以及兩種 Secure Erase
B §5.2.11 F195 208 | SES 欄位 | Secure Erase 有哪些選項，涵蓋哪些資料
B §8.1.27 F770 711-712 | 整張表 | Sanitize 會處理哪些地方，哪些不受影響
B §8.1.27 712 | 表格後第三段的後半 | 開始後不能中止，重設和斷電後也會繼續
--- explain
先看目的，再看做法：

| | Format | Format 加上 Secure Erase | Sanitize |
|---|---|---|---|
| 主要目的 | 改變資料格式 | 改格式，同時清除 | 清除資料 |
| 影響範圍 | 一個或全部的 namespace，看裝置支援 | 同左，另外有自己的範圍設定 | 整個 subsystem；另一個命令可以只清一個 namespace |
| 清除方法 | 不指定 | User Data Erase、Cryptographic Erase | Block Erase、Crypto Erase、Overwrite |
| CQE 的意思 | 做完了 | 做完了 | 開始了 |
| 中途重設 | 可能沒有做完 | 可能沒有做完 | 會繼續做 |

**沒有選 Secure Erase，舊資料還讀得到嗎？** 讀不到。規格要求 Format 成功之後，controller 不可以再回傳原本的使用者資料。差別在於資料有沒有真的被抹掉：沒有要求清除時，舊資料可能還留在晶片裡，只是從介面讀不到。

**Sanitize 為什麼更徹底？** 一顆 SSD 的資料不只在看得到的 LBA 裡：

```draw 760 250 | 使用者資料可能在四個地方：目前使用中的空間、已經釋放但還沒抹掉的空間、快取和內部緩衝、壞掉或不能寫的區塊。Sanitize 四個地方都要處理。
box o 10 20 740 130 ""
box a 30 46 160 80 "目前使用中的\n空間" soft
box b 208 46 160 80 "已經釋放、\n還沒抹掉的空間"
box c 386 46 160 80 "快取和\n內部緩衝"
box d 564 46 166 80 "壞掉或不能寫的\n區塊" dash
line 30 182 730 182 accent
text 380 208 "Sanitize：四個地方都要清掉，或讓資料永遠讀不出來" middle accent
text 380 234 "開機分割區、韌體、HMB 和安全憑證不會改變" middle muted
caption 依 Base 2.4 Figure 770 簡化。
```

Secure Erase 也規定要清除所有使用者資料，不管放在哪裡。Sanitize 多出來的，是更完整的流程：有明確的狀態、失敗時的限制，以及可以要求達到更高的標準。

這個標準分成兩級。**Clear** 是從介面讀不出來，**Purge** 是用先進的實驗室方法也救不回來。Host 可以要求一定要達到 purge，做不到就算失敗，前提是裝置支援這個選項。

選擇的方式很簡單：要換 LBA 大小或保護資訊，用 Format；裝置要報廢、轉手，或規定必須清除，用 Sanitize。
--- confuse
Format 就是清除資料的標準做法 | 它的主要目的是改格式，清除是附加的選項
Format 沒有選 Secure Erase，還能讀到舊資料 | 成功之後不可以再回傳舊資料，只是晶片裡不一定抹掉了
Sanitize 的命令成功，就是清完了 | 只表示開始了，要看進度（[[Q128]]）
Sanitize 會把裝置恢復成出廠的樣子 | 韌體、開機分割區和安全憑證都不變

=== 118 126
zh: 怎麼知道裝置支援哪些清除方法？
en: How do you find out which erase methods a device supports?
--- zh
Format 看 OACS 和 FNA。Sanitize 看 SANICAP，不是 0 就有支援，CES、BES、OWS 說明有哪些方法。Sanitize Namespace 查 Commands Supported and Effects log。

支援命令、支援某種方法、現在能不能執行，是三件事。

裝置支援 Overwrite，不表示可以用它清除單一 namespace。
--- en
Each of the three commands has its own place. For Format, OACS tells whether it is supported and FNA gives the details. For Sanitize, a SANICAP other than 0 means support, and CES, BES and OWS inside it name the methods. For Sanitize Namespace, look in the Commands Supported and Effects log.

Supporting a command, supporting a method, and being able to run it now are three separate things.

Support for Overwrite does not mean that one namespace can be erased with it.
--- figures
B §5.2.14.2.1 F338 352-353 | OACS 欄位的 FNVMS | 支不支援 Format
B §5.2.14.2.1 F338 373 | FNA 欄位 | Format 的範圍，以及支不支援 Cryptographic Erase
B §5.2.14.2.1 F338 361-362 | SANICAP 欄位 | Sanitize 的方法、驗證和其他能力
B §5.2.13.1.6 F217 228-229 | CSUPP 位元 | 支不支援 Sanitize Namespace 這個命令
B §5.2.27 452 | 第一段 | 清除單一 namespace 只有一種方法
--- explain
要回答「能不能用某種方法清除」，依序問三個問題：

```draw 760 230 | 三個問題依序：命令有沒有支援，方法有沒有支援，現在能不能執行。前兩個查 Identify 和 Log，第三個看目前的狀態，最後由命令的 Status 決定。
box a 10 30 220 70 "1. 支援這個命令嗎？" soft
line 230 65 266 65 arrow accent
box b 270 30 220 70 "2. 支援這種方法嗎？" soft
line 490 65 526 65 arrow accent
box c 530 30 220 70 "3. 現在可以執行嗎？" accent
text 120 130 "OACS、SANICAP、" middle
text 120 152 "Commands Supported log" middle
text 380 130 "FNA、SANICAP" middle
text 380 152 "（CES、BES、OWS）" middle muted
text 640 130 "寫入保護、等待啟用的韌體、" middle
text 640 152 "正在進行的清除" middle
text 380 200 "前兩題的答案不會常常變動，第三題每次都要看當時的狀況" middle muted
caption 整理自 Base 2.4 Figure 217、338 和 §8.1.27.1。
```

SANICAP 裡三個方法的意思：

| 欄位 | 方法 | 怎麼清除 |
|---|---|---|
| CES | Crypto Erase | 換掉加密金鑰，原來的資料就解不開了 |
| BES | Block Erase | 用儲存媒體自己的抹除方式 |
| OWS | Overwrite | 用指定的內容寫過一次或很多次 |

規格要求：支援 Sanitize，就至少要支援其中一種；同一個 subsystem 的所有 controller，支援的方法要相同。

另外兩個能力也在 SANICAP 裡。VERS 和 NVERS 說明清除之後能不能進入驗證階段，讓 Host 讀取儲存媒體來檢查，前者用在整個 subsystem，後者用在單一 namespace。SPRRS 說明能不能要求並回報 purge。

**FNA 要一起看範圍。** 有的裝置一次只能全部 Format，指定一個 namespace 也會影響其他的。FNA 用兩個位元分開說明：一般 Format 的範圍，以及 Secure Erase 的範圍。兩者可以不一樣，所以加了 Secure Erase 之後，受影響的 namespace 可能不同。
--- confuse
SANICAP 不是 0，所有的方法都能用 | 只表示支援 Sanitize，方法要看 CES、BES、OWS
有支援 Sanitize，就能清除單一 namespace | 那是另一個命令，要另外查
Format 只影響我指定的 namespace | 要看 FNA，有的裝置會影響全部
查到有支援，送出命令就會成功 | 還要看當時的狀態，例如有沒有寫入保護

=== 120 124
zh: Format 會改變什麼？做完之後要重新讀哪些資料？
en: What does Format change, and what must be read again afterwards?
--- zh
它改變 LBA 資料的大小、metadata 的大小和傳送方式，以及要不要用保護資訊。原來的資料也會不見。

做完之後，要重新讀 Identify Namespace。FLBAS 和 DPS 會是新的設定，NSZE 和 NCAP 也可能不同，因為它們用邏輯區塊的數量計算。

如果裝置的 Format 影響所有 namespace，每一個都要重新讀，不能只看指定的那個。
--- en
It changes the LBA data size, the size and transfer method of metadata, and whether protection information is used. The existing data is also gone.

Afterwards, read Identify Namespace again. FLBAS and DPS hold the new settings, and NSZE and NCAP may differ too because they count logical blocks.

If Format on this device affects every namespace, read all of them again, not just the one named in the command.
--- figures
B §5.2.11 F195 208-209 | 每個欄位 | 命令裡可以選哪些東西
N §4.1.2 F91 63 | PI、MSET | 保護資訊和 metadata 的選擇
N §4.1.2 62 | 最後一段 | 為什麼 NSZE 和 NCAP 可能改變
B §5.2.11 208 | After successful completion 那一段 | 新的設定會回報在哪裡
N §5.6 F123 85-87 | NSZE、NCAP、FLBAS、DPS | 做完之後要重新讀的欄位
--- explain
裝置先在 Identify Namespace 裡列出它支援的 LBA 格式，每一種格式是一組「資料大小加 metadata 大小」。Host 選其中一種的編號，再加上另外三個選擇：

| 選擇 | 決定什麼 | 選錯的後果 |
|---|---|---|
| LBA 格式的編號 | 每個邏輯區塊的資料和 metadata 各多大 | 之後每一筆讀寫的長度都會算錯 |
| MSET | metadata 接在資料後面，還是放在另一塊記憶體 | 讀寫時資料和 metadata 會錯位 |
| PI | 要不要保護資訊、用哪一種 | 檢查失敗，或少了應有的保護 |
| SES | 要不要同時清除 | 不影響格式 |

metadata 要有足夠的空間，才能放保護資訊。選了保護資訊，格式裡的 metadata 卻不夠大，命令會被拒絕。

**為什麼 NSZE 可能變？** 它是邏輯區塊的「數量」，不是容量。區塊變大，同樣的容量能放的數量就變少：

```draw 760 200 | 同樣的容量，用小的邏輯區塊可以切成八塊，用大的邏輯區塊只能切成一塊。容量沒有變，數量變了。
text 10 48 "小的區塊" start strong
box a 130 26 70 36 "" soft
box b 204 26 70 36 "" soft
box c 278 26 70 36 "" soft
box d 352 26 70 36 "" soft
box e 426 26 70 36 "" soft
box f 500 26 70 36 "" soft
box g 574 26 70 36 "" soft
box h 648 26 70 36 "" soft
text 10 128 "大的區塊" start strong
box i 130 106 588 36 "" accent
text 424 88 "數量：8" middle muted
text 424 168 "數量：1，容量相同" middle muted
caption 示意圖，假設大區塊是小區塊的 8 倍。
```

所以舊的 NSZE 不能繼續用，否則 Host 會以為還有那麼多 LBA，存取超出範圍。

Format 完成後，Host 要把記在自己這邊的舊資料都換掉：區塊大小、metadata 的位置、保護設定，還有快取裡的舊內容。如果 namespace 同時給好幾個 Host 使用，其他 Host 並不知道發生了 Format。controller 會用 Attached Namespace Attribute Changed 事件通知，前提是 Host 先啟用了這種通知。
--- confuse
Format 之後容量不變，所以 NSZE 也不變 | NSZE 是區塊的數量，區塊大小改了就會變
只要重新讀指定的那個 namespace | 先看 FNA，影響的可能是全部
選了保護資訊，就一定能用 | metadata 要夠大，而且 namespace 要支援
Format 成功後，Host 快取的舊資料還能用 | 那些資料已經不存在了

=== 121
zh: Format 被拒絕，通常是什麼原因？
en: Why is a Format command usually rejected?
--- zh
三類原因：選的格式不行、namespace 現在不能改，或時機不對。從 Status 可以分辨。

Invalid Format 是格式不支援。Namespace is Write Protected 是有寫入保護。Command Sequence Error 是還有其他命令正在使用這個 namespace。

這些都是規格允許的保護。時機不對的那一種，等其他命令做完再送就可以，不用改命令的內容。
--- en
For three kinds of reason: the chosen format will not do, the namespace may not be changed now, or the timing is wrong. The status tells them apart.

Invalid Format means the format is not supported. Namespace is Write Protected means a write protection is in force. Command Sequence Error means other commands are still using the namespace.

All of these are protections the specification allows. For the timing case, wait until the other commands finish and send it again without changing it.
--- figures
B §5.2.11 207-208 | 表格後面的各段 | 每一種拒絕的條件和對應的 Status
B §5.2.11 F196 209 | Invalid Format | 這個 Status 包括哪三種情況
B §5.1.1 178 | 第三段 | 有 Admin 命令在處理時，可能怎麼拒絕
N §4.1.2 63 | 開頭兩段 | 沒有啟用延伸格式時的 Status
--- explain
對照下表，就能知道要改什麼：

| Status | 原因 | Host 要做什麼 |
|---|---|---|
| Invalid Format | 格式編號不存在、metadata 放不下保護資訊，或目前的設定不能用這種格式 | 重新選格式 |
| Invalid Namespace or Format | 選了延伸的格式，但 Host 還沒表示自己支援 | 先設定 Host Behavior Support，再重送 |
| Namespace is Write Protected | 範圍裡有任何一個 namespace 在寫入保護 | 先解除保護 |
| Command Sequence Error | 還有讀寫或管理命令正在處理 | 等它們做完 |
| Invalid Field in Command | 裝置不支援一次指定全部 namespace | 改成指定一個 |
| Sanitize In Progress | 整個 subsystem 正在清除 | 等清除結束 |

**兩個名稱很像的 Status。** Invalid Format 是「這個格式不行」。Invalid Namespace or Format 在這裡的意思是「這個格式需要 Host 先同意」。有些較新的格式用了更長的保護資訊，舊的 Host 看不懂，所以要 Host 先在 Host Behavior Support 裡表示自己看得懂，controller 才會開放。

**寫入保護看的是範圍。** 如果裝置的 Format 一次影響全部 namespace，只要其中一個有保護，整個命令就會被拒絕，就算指定的那一個沒有保護。

**「可以」拒絕，不是「一定」拒絕。** 還有讀寫命令時，規格說 controller 可以中止 Format，並規定中止的話要用哪個 Status。所以有的裝置會拒絕，有的會等命令做完再開始，兩種都合規格。反過來也一樣：Format 進行中送來的讀寫命令可能被中止，這時的 Status 是 Format In Progress。
--- confuse
Command Sequence Error 表示 Host 順序寫錯了 | 在這裡多半是還有命令沒做完，等一下再送
有命令在處理時，Format 一定會被拒絕 | 規格只說可以拒絕
指定的 namespace 沒有寫入保護，就可以 Format | 要看 Format 的範圍裡有沒有其他受保護的
Invalid Namespace or Format 就是 NSID 錯了 | 也可能是格式需要先啟用

=== 122 129
zh: Format 或清除進行中，還能送哪些命令？
en: Which commands may be sent while a Format or sanitize is running?
--- zh
查詢、通知和管理 queue 的命令大多可以，例如 Identify、Get Features、Abort、非同步事件，以及指定的幾種 Log。會讀寫使用者資料的不行。

整個 subsystem 在清除時最嚴格，所有 controller 都受影響，讀寫命令得到 Sanitize In Progress。

允許的範圍要細看。例如 Get Log Page 可以用，但清除時不能讀 Persistent Event Log。
--- en
Commands for queries, notices and queue management mostly may, such as Identify, Get Features, Abort, asynchronous events and certain logs. Commands that read or write user data may not.

A sanitize of the whole subsystem is the strictest. It affects every controller, and reads and writes get Sanitize In Progress.

Check the details of what is allowed. Get Log Page may be used, for example, but not to read the Persistent Event Log during a sanitize.
--- figures
B §5.1.1 F144 178-179 | 三欄對照著看 | 允許的 Admin 命令，以及各自的限制
B §5.1.2 F145 179-180 | 整張表 | 只清一個 namespace 時，哪些命令會被擋
B §8.1.27.5 730-732 | 進行中和失敗時的兩份清單 | 讀寫命令的 Status，哪些功能要停用
B §7.2 567 | 最後的 a 和 b | 為什麼 Flush 是例外
--- explain
規格的想法是：不讓使用者資料在這段時間被讀出來，也不讓新的資料寫進去，但要保留查看進度和恢復的能力。

三種情況的限制不同：

| | Format | 清除整個 subsystem | 清除一個 namespace |
|---|---|---|---|
| 影響誰 | 被 Format 的 namespace | 所有 controller、所有 namespace | 主要是那個 namespace |
| 讀寫命令 | 可能中止，Status 是 Format In Progress | 中止，Status 是 Sanitize In Progress | 對那個 namespace 的中止，Status 是 Sanitize Namespace In Progress |
| 其他 namespace | 不在範圍內的照常 | 全部不能讀寫 | 照常 |
| 不在清單上的 Admin 命令 | 可能中止 | 中止 | 會影響那個 namespace 的才中止 |

注意「可能」和「中止」的差別。清除時是必須中止；Format 時，規格只說可以中止。

幾個常用的命令，清除整個 subsystem 時的情況：

- **可以用**：Identify、Keep Alive、建立和刪除 I/O queue、Abort。
- **可以用，但有條件**：Get Log Page 只能讀清單上的 Log。Error Information 可以讀，但裡面的 LBA 會填成 0，免得透露使用者資料的位置。Set Features 不能改寫入保護。
- **不能用**：自我檢測、Persistent Event Log、啟用新的韌體、再開始一次清除。

**Flush 是例外。** 其他 I/O 命令都要中止，規格卻把 Flush 排除在外。可以這樣理解：它不傳送使用者資料，所以不會讀出或寫入什麼。沒有揮發性快取的裝置，這時可以讓它直接成功。

**失敗之後也有限制。** 清除失敗，不會馬上恢復正常。讀寫命令仍然會被擋，只是 Status 從 Sanitize In Progress 變成 Sanitize Failed，直到恢復為止（[[Q131]]）。不在清單上的 Admin 命令，規格兩處寫的不一樣：§8.1.27.3 說是 Sanitize Failed，§8.1.27.5 說是 Sanitize In Progress。驗證韌體時，這裡不能只認其中一個。

查看進度也不要太頻繁。規格建議大約幾分鐘一次，避免影響清除本身。
--- confuse
清除進行中，什麼命令都不能送 | 查詢和管理 queue 的命令大多可以
在另一個 controller 上就可以繼續讀寫 | 清除整個 subsystem 時，所有 controller 都受限
Format 和 Sanitize 的限制一樣 | 清除比較嚴格，例如不能讀 Persistent Event Log
可以用 Get Log Page，就能讀任何 Log | 只有清單上的 Log 可以

=== 123 125
zh: Format 中途斷電或重設，怎麼知道有沒有做完？
en: Power was lost or a reset came during Format. How do you tell whether it finished?
--- zh
不能靠 CQE，因為可能根本沒有收到。要從現在的狀態和紀錄判斷：FPI 說明還剩多少，FLBAS 說明現在是哪種格式，Persistent Event Log 的完成事件說明結果。

規格沒有保證 Format 會在重設後繼續，這點和 Sanitize 不同。

沒有做完時，資料可能已經改了一部分。不能當成沒發生過，通常要重新 Format。
--- en
The CQE is no help, since it may never have arrived. Judge by the present state and the records: FPI shows how much remains, FLBAS which format is in use, and the completion event in the Persistent Event Log what the result was.

The specification does not promise that Format continues after a reset. In this it differs from Sanitize.

If it did not finish, part of the data may already have changed. Do not treat it as if nothing happened; usually Format has to be run again.
--- figures
B §5.2.11 209 | Command Completion 那一段 | Format 做完才會有 CQE
B §5.2.14.2.8 F346 393 | FPI 欄位 | 還剩多少沒有做完，0 代表什麼
B §5.2.13.1.14 F248 260 | 整張表和前面的說明 | 什麼時候會記錄開始
B §5.2.13.1.14 F249 260-261 | FNVMS、INFO | 有沒有成功、有沒有只做一半、當時有沒有 CQE
B §3.7.2 122 | 列出的第一個動作 | 重設時，還沒完成的命令會停止處理
--- explain
Format 的命令要等全部做完才會有 CQE。中間重設，Host 就失去了唯一的直接答案，只能拼湊其他證據：

| 證據 | 看到什麼 | 可以知道 |
|---|---|---|
| FPI（有支援時） | 剩餘是 0 | 已經是目前回報的格式，沒有 Format 在進行 |
| FPI（有支援時） | 剩餘不是 0 | 還沒有做完 |
| 兩個事件 | 都沒有 | 命令可能根本沒開始，或裝置不支援這種紀錄 |
| 兩個事件 | 只有開始 | 結果不明，當作沒有做完來處理 |
| 完成事件 | 沒有錯誤 | 做完了，就算 Host 沒收到 CQE |
| 完成事件 | INCPLTF 是 1 | 改了一部分，但沒有成功 |

兩個事件之間的關係可以這樣看：

```draw 760 210 | 時間由左到右：檢查命令，記錄開始事件，改變儲存媒體，記錄完成事件，回覆 CQE。斷電可能發生在任何一點，之後的事件和 CQE 就不會出現。
line 20 90 740 90 muted arrow
box a 20 60 120 60 "檢查命令"
box b 160 60 120 60 "開始事件" soft
box c 300 60 180 60 "改變儲存媒體" accent
box d 500 60 120 60 "完成事件" soft
box e 636 60 90 60 "CQE"
text 390 154 "在這裡斷電，後面兩項可能都沒有" middle accent
line 390 136 390 124 arrow accent
text 80 32 "在這裡被拒絕，兩個事件都沒有" start muted
caption 依 Base 2.4 Figure 248、249 前的說明整理。
```

命令因為參數不對被拒絕時，什麼都還沒改變，也不會有這兩個事件。所以「有開始事件」這件事本身就很有用：表示資料可能已經不完整了。

看完成事件時要看兩個地方。FNVMS 說明 Format 有沒有成功，INFO 則記下當時 CQE 的 Status。如果當時沒有回報 CQE，INFO 會是 0，看起來像「成功」。所以要先看 FNVMS，不能只看 INFO。

恢復的做法很單純：先重新讀 Identify Namespace，了解現在是什麼格式；不能確定做完，就再 Format 一次。原來的資料不會因為重設而回來。
--- confuse
沒收到 CQE，就是沒有執行 | 可能做了一部分，甚至全部做完
重設之後 Format 會自己接著做 | 規格沒有這樣保證，Sanitize 才會
INFO 是 0，表示成功 | 沒有 CQE 時也是 0，要看 FNVMS
格式沒有做完，舊資料就還在 | 可能已經破壞了一部分，不能再相信

=== 128 306
zh: Sanitize 的命令已經成功，為什麼還在進行中？怎麼看進度？
en: The Sanitize command succeeded, so why is it still in progress, and how is progress read?
--- zh
命令成功只表示清除已經開始，真正的清除在背景進行。要看 Sanitize Status log：SOS 說明結果，SPROG 說明進度，SANS 說明走到哪個階段。

清除可能要很久，不適合讓一筆命令一直等著，所以分成「啟動」和「查詢」。

不要只看 SPROG。它在沒有清除時也是滿的，看起來像已經做完。先看 SOS。
--- en
Success means only that the sanitize has started. The real work runs in the background. Look at the Sanitize Status log: SOS gives the result, SPROG the progress, and SANS the stage reached.

A sanitize can take a long time, too long to keep one command waiting, so starting and checking are separate.

Do not rely on SPROG alone. It also reads full when nothing is running, which looks like done. Read SOS first.
--- figures
B §8.1.27.1 712 | Common Requirements 的第三段 | 命令完成不表示清除完成
B §5.2.13.1.38 F312 314 | SPROG | 什麼時候有意義，什麼時候固定是滿的
B §5.2.13.1.38 F312 315-316 | SOS、GDE、NDE | 最近一次的結果，以及現在有沒有使用者資料
B §5.2.13.1.38 F312 319 | SANS、FAILS | 目前的階段，失敗時停在哪個階段
B §8.1.27.4 F772 720 | 整張圖 | 各個階段怎麼轉換
--- explain
四個欄位回答四個不同的問題：

| 欄位 | 回答什麼 | 注意 |
|---|---|---|
| SOS | 最近一次清除的結果：沒做過、成功、進行中、失敗 | 最先看這個 |
| SPROG | 現在這個階段做了多少 | 只有進行中才有意義 |
| SANS | 走到狀態圖的哪一格 | 支援驗證的裝置才有 |
| GDE、NDE | 清除之後，有沒有再寫入使用者資料 | 清除成功後，一寫入就會變 0 |

SANS 的各個階段連起來是這樣（省略了細節）：

```draw 760 290 | 狀態圖：Idle 開始清除進入 Processing；成功而且不驗證就回到 Idle；要求驗證就進入 Media Verification，再到 Post-Verification Deallocation，然後回到 Idle；失敗進入 Failure，再清一次就回到 Processing。
box i 10 30 130 60 "Idle\n沒有在清除" soft
box p 240 30 150 60 "Processing\n正在清除" accent
box v 560 30 180 60 "Media Verification\n讓 Host 檢查"
box d 560 150 180 60 "Post-Verification\nDeallocation"
box f 240 150 150 60 "Failure\n失敗" dash
line 140 48 236 48 arrow accent
text 188 40 "開始" middle
line 240 74 144 74 arrow accent
text 192 94 "成功" middle
line 390 60 556 60 arrow
text 473 50 "成功，而且要求驗證" middle muted
line 650 90 650 146 arrow
text 662 124 "驗證結束" start muted
line 290 90 290 146 arrow
text 280 124 "失敗" end muted
line 340 150 340 94 arrow
text 350 124 "再清一次" start muted
line 650 210 650 246
line 650 246 75 246
line 75 246 75 94 arrow
text 362 268 "釋放空間後回到 Idle" middle muted
caption 依 Base 2.4 Figure 772 簡化。Processing 和 Failure 各有 Restricted 和 Unrestricted 兩種。
```

**SPROG 為什麼不能單獨看？** 只有在清除資料或最後釋放空間的階段，它才是真的進度。其他時候，也就是沒有在清除，或停在驗證階段，規格規定它固定是最大值。所以從來沒有清除過的裝置，讀到的也是滿的。另外，進入下一個階段時會重新從 0 算起，看到數字變小不是異常。

**GDE 和 SOS 也不同。** SOS 說最近一次清除成功了，之後就算寫了新資料，它還是成功。GDE 說的是現在：清除之後有沒有再寫入。所以要確認「現在是不是乾淨的」，看 GDE。清除單一 namespace 的對應欄位是 NDE。

讀取時，NSID 決定看的是誰的結果。填 0 或全部，是整個 subsystem；填某個 namespace，是那一個。兩份要分開看，查錯對象就會得到錯的結論。
--- confuse
命令成功就可以拔掉裝置 | 清除還在背景進行，要等到 SOS 顯示結果
SPROG 是滿的，表示清完了 | 沒有清除時也是滿的，先看 SOS
進度變小，表示清除重來了 | 可能是進入下一個階段，重新計算
SOS 是成功，表示裡面沒有資料 | 之後可能又寫入了，要看 GDE 或 NDE

=== 127
zh: 清除之後，讀出來會是什麼？NDAS 有什麼用？
en: What is read after a sanitize, and what is NDAS for?
--- zh
看清除的方法，以及空間有沒有釋放。一般清除後會把空間釋放，讀到的就是「沒有寫過的區塊」的內容，看不出清除的效果。

NDAS 是要求不要釋放，讓 Host 讀到清除後真正留在儲存媒體上的內容，用來檢查。

Host 要求了，不一定能照做。NDI 為 1 的裝置不支援，會拒絕命令，或照樣清除但仍然釋放空間，並在結果裡說明。
--- en
It depends on the method and on whether the space was deallocated. Normally it is, so reads return what an unwritten block returns and show nothing of the sanitize itself.

NDAS asks the controller not to deallocate, so that the host can read and check what was really left on the media.

The request may not be honoured. A device with NDI of 1 does not support it. It either rejects the command or sanitizes and deallocates anyway, and says so in the result.
--- figures
B §5.2.26 F451 450-451 | NDAS 和 Overwrite 的欄位 | 可以要求什麼
B §5.2.14.2.1 F338 361-362 | NODMMAS、NDI | 裝置支不支援，會不會多寫一次
N §5.12 F201 174 | 整張表 | 三種方法各自留下什麼內容
N §3.3.3.2.1 48 | 開頭三段 | 釋放後的區塊會讀到什麼
B §8.1.27.3 719 | Sanitize Config feature 那一段 | 不支援 NDAS 時的兩種反應
--- explain
先分清楚兩個動作。「清除」是破壞原來的內容，「釋放」是告訴裝置這些位置不再使用。清除之後預設會釋放，這對裝置比較好，因為空間可以重新分配。

讀到的內容因此有兩種可能：

```draw 760 230 | 清除完成後分兩路。空間有釋放：讀到沒寫過的區塊的固定內容。沒有釋放：讀到清除方法留下的內容，Block Erase 由廠商決定，Crypto Erase 不固定，Overwrite 是指定的內容。
box a 10 80 170 64 "清除完成" soft
line 180 98 256 60 arrow accent
line 180 126 256 170 arrow accent
box b 260 30 190 60 "空間有釋放\n（一般情況）"
box c 260 140 190 60 "沒有釋放\n（NDAS 有效）" accent
line 450 60 486 60 arrow
line 450 170 486 170 arrow
text 496 56 "沒寫過的區塊的內容" start strong
text 496 78 "通常全部是 0 或全部是 1" start muted
text 496 150 "Block Erase：廠商決定" start
text 496 174 "Crypto Erase：不固定" start
text 496 198 "Overwrite：指定的內容" start
caption 依 NVM Command Set 1.3 §5.12 和 §3.3.3.2.1 整理。
```

如果 Host 啟用了「讀到沒寫過的區塊就報錯」的功能，釋放之後讀取會失敗，這也是正常的。

**沒有釋放時，讀取也可能出錯。** Block Erase 和 Crypto Erase 會讓裝置內部的檢查碼對不上，讀取就可能失敗。有的裝置會在清除後再多寫一次，讓每個位置都能正常讀取，NODMMAS 說明它會不會這樣做。代價是多一次寫入的損耗，而且看到的已經是後來寫的內容，不是清除留下的痕跡。

想檢查清除的效果，比較好的方法是要求進入驗證階段（[[Q118]] 提到的 VERS）。在這個階段，讀取會忽略檢查碼的錯誤，直接回傳儲存媒體上的內容。

**不支援 NDAS 時**，裝置的反應由 Sanitize Config 這個 Feature 決定：

| 設定 | 反應 |
|---|---|
| 錯誤模式（沒有這個 Feature 時也一樣） | 拒絕命令，Status 是 Invalid Field in Command |
| 警告模式 | 照樣清除並釋放，SOS 會顯示「成功，但有非預期的釋放」 |

**Overwrite 的三個選項**是寫什麼內容、寫幾次，以及每一次要不要把內容反過來。規格提醒，這個方法不一定適合所有的儲存媒體，例如對 NAND 寫很多次，可能影響壽命。
--- confuse
清除後一定會讀到全部是 0 | 要看方法、有沒有釋放，以及裝置怎麼回報沒寫過的區塊
Overwrite 之後一定讀得到指定的內容 | 空間釋放之後就看不到了
NDAS 設成 1，就一定不會釋放 | 裝置可能不支援，先看 NDI
清除後讀取失敗，表示清除失敗 | 可能只是內部檢查碼不符，結果要看 SOS

=== 130
zh: 清除到一半重設或斷電，會停下來嗎？
en: Does a sanitize stop when a reset or power loss comes halfway?
--- zh
不會取消。規格要求清除在重設和斷電之後繼續進行，恢復之後用 Sanitize Status log 查進度。

可以這樣理解：如果重設就能停止清除，有人只要拔電，就能把資料留下來。

重設可能取消的是「驗證階段」，不是清除。MVCNCLD 為 1，只表示 Host 失去了檢查的機會，清除本身仍然要做完。
--- en
It is not cancelled. The specification requires a sanitize to continue after resets and power cycles, and the Sanitize Status log shows the progress afterwards.

One way to see why: if a reset could stop it, pulling the power would be enough to keep the data.

What a reset may cancel is the verification stage, not the erasing. MVCNCLD of 1 means only that the host lost its chance to inspect. The sanitize itself still has to finish.
--- figures
B §8.1.27 712 | 表格後第三段的後半 | 哪些狀態不能中止，重設和斷電後繼續
B §5.2.13.1.38 F312 314-315 | MVCNCLD 位元 | 哪幾種重設會取消驗證階段
B §5.2.13.1.38 313 | 第二段 | 這份 log 在重設和斷電後都保留
B §8.1.27.4.6 F778 728 | 轉換條件 | 驗證中遇到重設，接著去哪裡
--- explain
清除由整個裝置負責，不屬於送出命令的那個 controller 或那一條 queue。所以重設清掉的是 queue 和命令，清不掉這件工作：

```draw 760 210 | 時間由左到右：送出命令，開始清除，斷電，恢復供電，繼續清除，完成。上排是命令和 queue，斷電後消失；下排是清除，跨過斷電繼續。
text 10 48 "命令和 queue" start strong
line 150 44 330 44 accent
text 240 34 "存在" middle
line 470 44 730 44 accent
text 600 34 "重新建立" middle
text 10 128 "清除的工作" start strong
line 170 124 330 124 accent
text 250 114 "進行中" middle
line 330 124 470 124 dash
line 470 124 690 124 accent
text 580 114 "繼續進行" middle
box o 330 16 140 136 "" dash
text 400 88 "斷電" middle muted
text 400 180 "斷電時沒有進度，但不會忘記還沒做完" middle muted
caption 示意圖，依 Base 2.4 §8.1.27。
```

恢復供電之後，裝置仍然受到清除中的限制，讀寫命令會得到 Sanitize In Progress。這時不要以為是重設沒有成功，先去讀 Sanitize Status log。這份 log 會保留過重設和斷電，所以查得到。

也不用再送一次 Sanitize。清除還在進行時，再次啟動會被拒絕，這個拒絕不表示裝置有問題。

**驗證階段是例外。** 支援的裝置可以在清除之後先停一下，讓 Host 讀取儲存媒體來檢查，檢查完才釋放空間。Host 要求了這個階段，中間卻發生 PCIe 重設或 NVM Subsystem Reset，驗證就會取消，MVCNCLD 設為 1，接著直接釋放空間。單純由 Host 清除 CC.EN 的 Controller Reset，不在取消的條件裡。

看到 MVCNCLD 為 1，表示這次清除沒有經過檢查。如果流程規定一定要驗證，就要重新清除一次。
--- confuse
重設可以停止清除 | 不行，會繼續做到完成或失敗
斷電後重新開機，就能正常讀寫 | 清除還沒結束，限制仍然有效
MVCNCLD 是 1，表示清除取消了 | 取消的是驗證階段，清除仍然會做完
恢復之後要重送 Sanitize | 不用，先查 log，還在進行時再送會被拒絕

=== 131 132
zh: 清除失敗之後，要怎麼恢復？
en: How do you recover from a failed sanitize?
--- zh
再清除一次，成功就恢復。另一個方法是 Exit Failure Mode，它只解除限制，不會把資料清掉，而且只有在當初允許時才能用。

能不能用 Exit Failure Mode，由啟動時的 AUSE 決定。設為 1，失敗後可以直接離開；設為 0，一定要清除成功才行。

離開之後 SANS 回到 Idle，但 SOS 仍然顯示失敗。Idle 不代表清除成功。
--- en
Sanitize again; success restores normal use. The other way is Exit Failure Mode. It only lifts the restrictions, erases nothing, and works only if it was allowed at the start.

That is decided by AUSE when the sanitize was started. With 1, the host may simply leave after a failure. With 0, only a successful sanitize will do.

After leaving, SANS returns to Idle while SOS still shows a failure. Idle does not mean that the data was erased.
--- figures
B §5.2.26 F451 451 | AUSE 和 SANACT | 啟動時怎麼選擇模式，離開失敗用哪個動作
B §8.1.27.4.3 723-724 | 失敗狀態的 b 到 d | Restricted 失敗後只能做什麼
B §8.1.27.4.5 F777 727 | 三個轉換 | Unrestricted 失敗後有哪些出路
B §5.2.13.1.38 F312 316 | SOS 的 Sanitize Failed | 為什麼在 Idle 也可能顯示失敗
--- explain
失敗後，資料可能只清了一部分，所以裝置不會馬上恢復正常，讀寫命令會得到 Sanitize Failed。這可以避免有人把沒清乾淨的裝置拿去用。

出路有幾條，在啟動清除時就決定了：

```draw 760 270 | 上排：AUSE 為 0，失敗後進入 Restricted Failure，只能用同樣的模式再清一次。下排：AUSE 為 1，失敗後進入 Unrestricted Failure，可以再清一次，也可以用 Exit Failure Mode 回到 Idle。
text 10 58 "AUSE 為 0" start strong
box a 110 30 180 56 "Restricted Failure" accent
line 290 58 396 58 arrow accent
text 343 48 "唯一的路" middle muted
box b 400 30 200 56 "再清一次\n（AUSE 仍然要是 0）"
text 10 168 "AUSE 為 1" start strong
box c 110 140 180 56 "Unrestricted Failure" soft
line 290 158 396 158 arrow accent
box d 400 130 200 50 "再清一次"
line 290 182 350 182 accent
line 350 182 350 226 accent
line 350 226 396 226 arrow accent
box e 400 200 200 52 "Exit Failure Mode"
line 600 226 626 226 arrow
text 636 222 "回到 Idle" start
text 636 244 "資料沒有清掉" start muted
caption 依 Base 2.4 Figure 772、775、777 整理。
```

**為什麼要有兩種模式？** 因為對資料的要求不同。很重要的資料，寧願裝置不能用，也不能讓沒清乾淨的裝置流出去，就選 Restricted。只是想重新使用裝置，清不掉也可以接受，就選 Unrestricted。

Restricted 失敗後，有兩件事不能做：用 Exit Failure Mode 離開，或改用 AUSE 為 1 再清一次。兩種都會得到 Sanitize Failed。等於失敗之後不能再降低標準。

判斷現在的情況，要同時看兩個欄位：

| SOS | SANS | 意思 |
|---|---|---|
| 成功 | Idle | 清除成功 |
| 失敗 | Restricted 或 Unrestricted Failure | 失敗，還在限制中 |
| 失敗 | Idle | 失敗後用 Exit Failure Mode 離開了，資料沒有清乾淨 |

第三種最容易看錯。裝置能正常讀寫，SANS 也是 Idle，但最近一次的清除是失敗的。不支援驗證的裝置，SANS 固定是 0，看起來永遠像 Idle。這時只能看 SOS，並從讀寫命令會不會被擋來判斷。

清除單一 namespace 失敗時，規則相同，只是影響範圍是那個 namespace，Status 的名稱是 Sanitize Namespace Failed。
--- confuse
Exit Failure Mode 會把剩下的清完 | 它只解除限制，不會清除任何資料
SANS 回到 Idle，表示清除成功 | 要看 SOS，可能仍然是失敗
清除失敗，重設就能恢復 | 重設不會改變失敗的狀態
失敗後都可以選擇直接離開 | 當初 AUSE 設為 0 就不行

=== 133
zh: 清除結束時，Host 會怎麼知道？
en: How does the host learn that a sanitize has ended?
--- zh
controller 會用非同步事件通知，Host 再去讀 Sanitize Status log。事件有三種：清除結束、結束但有非預期的釋放、進入驗證階段。

名稱裡的 Completed 只表示「結束了」，失敗也是用這個事件。結果要看 SOS。

通知只從收到命令的那個 controller 發出。其他 controller 的 Host 不會收到，要自己查 log。
--- en
The controller sends an asynchronous event and the host then reads the Sanitize Status log. There are three events: the sanitize ended, it ended with an unexpected deallocation, and it entered the verification stage.

Completed in the name only means ended. A failure uses the same event, so the result must be read from SOS.

Only the controller that received the command sends the notice. Hosts on other controllers get nothing and must read the log themselves.
--- figures
B §5.2.2 F156 189-190 | 三個 Sanitize 的事件 | 各在什麼時候發生，怎麼清除
B §8.1.27.1 712-713 | 列出事件的那一段和後面一段 | 事件怎麼指出對象，由哪個 controller 發出
B §8.1.27.4.2 723 | 轉到失敗狀態時的動作 | 失敗時用的也是 Completed 事件
B §5.2.13.1.14 F250 261 | 整張表 | 開始時記下哪些參數
B §5.2.13.1.14 F251 261-262 | SSTAT 欄位 | 結束時記下的結果
--- explain
清除在背景進行，命令的 CQE 早就回覆了，所以結束時需要另一種通知。整個過程會留下三種訊息：

```draw 760 220 | 時間由左到右：命令的 CQE 表示開始；清除在背景進行；結束時有非同步事件。下方是 Persistent Event Log，在開始和結束各記一筆。
line 20 80 740 80 muted arrow
box a 30 50 160 60 "命令的 CQE\n表示已經開始" soft
text 380 70 "背景清除" middle muted
box b 560 50 170 60 "非同步事件\n表示已經結束" accent
line 110 114 110 146 arrow
line 645 114 645 146 arrow
box c 30 150 160 50 "Persistent Event：\n開始"
box d 560 150 170 50 "Persistent Event：\n結束"
text 380 180 "事後查歷史用" middle muted
caption 整理自 Base 2.4 §8.1.27.1 和 §5.2.13.1.14。
```

收到事件後，除了看類別，還要看 CQE 的 Dword 1。它在這裡用來說明清除的對象：0 是整個 subsystem，其他數字是那個 namespace 的編號。讀 log 時要用同一個 NSID，才不會查錯對象。

**為什麼失敗也叫 Completed？** 這個事件的意思是「背景工作不再進行」，成功和失敗都算。所以收到之後一定要讀 SOS，不能直接告訴使用者清除成功。

**沒有收到通知時**，可能的原因有：

- 沒有先送非同步事件的請求，controller 沒有辦法通知（[[Q82]]）。
- 命令是從另一個 controller 送的，通知只會出現在那裡。
- 中間重設過，等待中的請求被取消了。

這些情況都可以直接讀 Sanitize Status log，結果不會因為沒收到通知而改變。

**事後要查證時**，Persistent Event Log 會有一筆開始和一筆結束。開始的那筆記下用了哪種方法和選項，結束的那筆記下當時的狀態。不過清除整個 subsystem 時不能讀這份 log，而且清除本身可能會移除裡面的一些舊事件，以免洩漏使用者資料。
--- confuse
收到 Sanitize Operation Completed，就是清除成功 | 失敗也用同一個事件，要看 SOS
所有 controller 都會收到通知 | 只有收到命令的那一個
沒有收到事件，表示還沒清完 | 可能沒有送請求或中間重設過，直接讀 log
Persistent Event Log 可以看清除的進度 | 它只有開始和結束。進度在 Sanitize Status log

=== 134 135
zh: 怎麼只清除一個 namespace？會影響其他的嗎？
en: How is a single namespace sanitized, and does it affect the others?
--- zh
用 Sanitize Namespace 命令，指定一個使用中的 NSID。它只有 Crypto Erase 一種方法，其他 namespace 可以照常讀寫。

範圍較小，所以可以同時清除好幾個，上限寫在 MNSOIP。超過上限會被拒絕。

每個 namespace 都清一遍，不等於清除整個 subsystem。CMB、PMR 這些地方不在範圍內，GDE 也不會變成 1。
--- en
With the Sanitize Namespace command and one active NSID. Crypto Erase is its only method, and the other namespaces can still be read and written.

Because the scope is small, several may run at once up to the limit in MNSOIP. A request beyond it is rejected.

Sanitizing every namespace in turn is not the same as sanitizing the whole subsystem. Places such as the CMB and the PMR are outside its scope, and GDE does not become 1.
--- figures
B §5.2.27 452-453 | 整節 | 什麼時候會被拒絕，各用哪個 Status
B §5.2.27 F454 453 | SANACT、AUSE、EMVS | 可以選的動作和選項
B §8.1.27 F770 711-712 | 右邊兩欄比較 | 兩種範圍處理的地方有什麼不同
B §8.1.27 711 | 表格前面那一段 | 全部清過一遍，為什麼 GDE 仍然不是 1
B §5.2.13.1.38 F312 319 | MNSOIP、STNSID | 同時可以清幾個，這份結果是哪一個的
--- explain
只有 Crypto Erase，是因為它剛好適合小範圍。一顆 SSD 裡，不同 namespace 的資料可能混在同一個抹除單位裡，用 Block Erase 會連別人的資料一起抹掉。每個 namespace 有自己的加密金鑰時，只要換掉那一把，別的就不受影響。這是依據做法推論的原因，規格只規定可以用哪種方法。

和清除整個 subsystem 比較：

| | Sanitize Namespace | Sanitize |
|---|---|---|
| 對象 | 一個 namespace | 整個 subsystem |
| 方法 | Crypto Erase | Block Erase、Crypto Erase、Overwrite |
| 其他 namespace | 照常使用 | 全部不能讀寫 |
| 可以同時進行幾個 | 上限是 MNSOIP，要讀整個 subsystem 的那份 log；0 表示沒有說明 | 一個 |
| CMB、PMR | 不影響 | 一部分會處理 |
| 清乾淨的標記 | 那個 namespace 的 NDE | GDE |

命令被拒絕時，從 Status 可以看出原因：

| Status | 原因 |
|---|---|
| Invalid Command Opcode | 裝置不支援這個命令 |
| Invalid Namespace or Format | NSID 是 0、指定了全部、不在使用中，或正在刪除 |
| Invalid Field in Command | 選了 Crypto Erase 以外的清除方法 |
| Namespace is Write Protected | 有寫入保護 |
| Request Exceeds Maximum Namespace Sanitize Operations In Progress | 同時清除的數量到了上限 |
| Sanitize Failed | 整個 subsystem 上次清除失敗，還沒恢復 |

不管是哪一種拒絕，規格都保證沒有開始清除、沒有改變使用者資料，也不會更新 Sanitize Status log。

驗證時有個地方要小心：超過同時數量的那個 Status，規格在總表（Figure 104，152 頁）和這個命令自己的表（Figure 455，454 頁）裡寫了不同的代碼。這是規格本身的不一致，看到裝置回其中任何一個，都不能直接判定錯誤。

要確認只影響一個 namespace，可以在清除前後讀另一個 namespace 的同一段資料，並分別查看兩個 namespace 的 NDE。
--- confuse
把每個 namespace 都清一次，就等於清除整顆裝置 | 有些地方不在範圍內，GDE 也不會變成 1
清除 namespace 也能選 Overwrite | 只有 Crypto Erase
清除 namespace 會刪掉它 | namespace 還在，只是資料清掉了
NSID 可以填全部，一次清完 | 會被拒絕，要一個一個指定
