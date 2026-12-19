slug: features
zh: Feature：讀取和修改 controller 的設定
en: Features: reading and changing controller settings
intro-zh: Feature 是 controller 可以調整的設定，用 Get Features 讀、用 Set Features 改。前半冊講所有 Feature 共通的規則：一個設定有哪幾種值、作用在誰身上、什麼時候改不了、重設之後會變成什麼。後半冊挑幾個容易混在一起的 Feature 來比較。
intro-en: Features are the settings a controller lets the host adjust, read with Get Features and changed with Set Features. The first half covers rules shared by all features, which are the values each one has, whom it affects, when it cannot be changed and what a reset does to it. The second half compares features that are easily mixed up.

=== 54
zh: 同一個 Feature，為什麼可以讀出四種不同的內容？
en: Why can one Feature return four different things?
--- zh
Get Features 的 SEL 欄位決定要讀哪一種：Current 是正在使用的值，Default 是出廠的預設值，Saved 是存起來的值，Supported Capabilities 則說明這個 Feature 能不能改、能不能存。

分成這幾種，Host 才能先試用一個設定，再決定要不要讓它在重設後繼續有效。

前三種是設定的值，第四種是能力，不能拿來互相比較。
--- en
The SEL field of Get Features chooses. Current is the value in use, Default is the one set by the manufacturer, Saved is the stored one, and Supported Capabilities says whether the Feature can be changed and saved.

Keeping them apart lets the host try a setting first and decide later whether it should survive a reset.

The first three are values. The fourth describes abilities, so comparing it with them means nothing.
--- figures
B §5.2.12 F198 209-210 | SEL 欄位 | 四種內容怎麼選，沒有存過時會讀到什麼
B §5.2.12 F201 212 | CHANG、NSSPEC、SVBL | 能不能改、是不是跟著 namespace、能不能存
B §4.4 166-167 | Default、Current、Saved 的說明 | 三種值的定義
B §5.2.14.2.1 F338 372-373 | ONCS 的 SSFS 位元 | controller 有沒有提供 Saved 和 SEL
B §5.2.13.1.18 F271 277-278 | FSUPP 位元 | 這個 Feature 到底支不支援
--- explain
可以用鬧鐘來想。現在設定的時間是 Current，買來時的時間是 Default，按下「記住」存起來的是 Saved。說明書上寫的「時間可以調、可以記住」則是 Supported Capabilities。

```draw 760 250 | Set Features 一定會改 Current；要求保存時也會改 Saved。重設時，有 Saved 就把它放回 Current，沒有就用 Default。
box s 10 80 170 70 "Set Features"
box c 300 20 200 70 "Current\n正在使用的值" accent
box v 300 140 200 70 "Saved\n存起來的值" soft
box d 570 140 180 70 "Default\n出廠預設，不能改" dash
line 180 104 296 62 arrow accent
text 236 62 "一定會改" middle
line 180 126 296 168 arrow
text 224 180 "要求保存才改" middle
line 400 140 400 94 arrow dash
text 412 122 "重設時放回來" start muted
line 660 140 504 70 arrow dash
text 610 92 "沒有存過時使用" start muted
caption 依 Base 2.4 §4.4 整理。有些 Feature 有自己的例外，見 Q55。
```

Saved 不是每個 controller 都有。SSFS 為 0 時，只有 Current 和 Default 兩種，SEL 也不能選別的。就算支援，某個 Feature 也可能不能保存，或者還沒有人存過；這時去讀 Saved，得到的是 Default，不會是錯誤。

要了解一個陌生的 Feature，可以照這個順序查：

1. 先看 FSUPP，確認 controller 支援這個 Feature。
2. 再讀 Supported Capabilities，看 CHANG 和 SVBL，知道能不能改、能不能存。
3. 最後讀 Current，知道現在的值。

每一步回答不同的問題。FSUPP、SVBL 和某些 Feature 的開關剛好都放在最低的位元，只記下「讀到 1」而沒記下是讀哪一種，事後就無法判斷它的意思。
--- confuse
Supported Capabilities 列出可以填的值 | 它只說能不能改、能不能存，可以填什麼要看各個 Feature 的說明
讀 Saved 得到一個值，就表示有人存過 | 沒有存過時，讀到的是 Default
NSSPEC 是 0，就是 controller 的設定 | 0 只表示這個位元沒有說明範圍，要另外查 Figure 466 或 FSP
Default 一定是 0 | 除非規格另有指定，預設值由廠商決定

=== 57
zh: 設定 Feature 時，什麼時候要填 NSID？
en: When does a Feature need an NSID?
--- zh
看 Feature 作用在誰身上。屬於 namespace 的，要用 NSID 指定是哪一個；屬於 controller 的，NSID 填 0 就好。屬於 NVM Set 或 Endurance Group 的，NSID 也填 0，另外用那個 Feature 自己的欄位指定。

每個 Feature 的範圍寫在規格的表裡，controller 也會在 log 裡回報。

NSID 填錯時，Set 和 Get 的反應不一定相同。
--- en
It depends on whom the Feature affects. One that belongs to a namespace needs the NSID to name it, and one that belongs to the controller uses an NSID of 0. One that belongs to an NVM Set or Endurance Group also uses 0 and names the target in a field of its own.

A table in the specification lists the scope of each Feature, and the controller reports it in a log.

With a wrong NSID, Set and Get do not always react alike.
--- figures
B §5.2.30 F466 457-459 | Scope 那一欄 | 每個 Feature 作用在誰身上
B §4.4 168-169 | 依範圍分開列出的 NSID 規則 | 填 0、有效編號或廣播值時各會怎樣
B §5.2.13.1.18 F271 277 | FSP 欄位 | controller 自己回報的範圍
N §4.1.3 F92 64 | Scope 那一欄 | NVM 命令集專用 Feature 的範圍
--- explain
Scope 就是「改了這個設定，誰會受影響」。常見的有三種：

| 範圍 | 例子 | NSID 怎麼填 |
|---|---|---|
| controller | Arbitration、Power Management | 填 0 或廣播值 |
| namespace | Error Recovery、Namespace Write Protection | 填要設定的 namespace |
| 更大的共用資源，例如 NVM Set、Endurance Group、整個 subsystem | Predictable Latency Mode、Sanitize Config | 填 0，目標寫在 Feature 自己的欄位 |

填了不合適的 NSID，結果如下：

| 情況 | Set Features | Get Features |
|---|---|---|
| controller 的設定，卻指定了某個 namespace | 失敗，Feature Not Namespace Specific | 照樣回傳 controller 的值 |
| namespace 的設定，用了廣播值 | 套用到接在這個 controller 上的所有 namespace | 失敗，Invalid Namespace or Format |

第二列的差別其實很合理。「把大家都設成一樣」說得通，所以 Set 可以用廣播值；「大家現在的值是多少」卻可能有好幾個答案，沒辦法用一個回覆說清楚，所以 Get 不行。這是一般規則，個別 Feature 可以另外規定。支援多個 domain 的 subsystem 也不接受用廣播值來 Set。

範圍比 controller 大的設定，別的 Host 也可能在改。規格只說 Host 之間要自己協調，沒有規定方法。
--- confuse
填了 NSID，設定就只影響那個 namespace | 範圍由 Feature 決定，不是由 NSID 決定
廣播值等於整個 subsystem 的 namespace | 只包含接在這個 controller 上的
Get 成功，就表示 NSID 填對了 | controller 的設定就算指定了 namespace，Get 還是會成功

=== 56
zh: Set Features 被拒絕，可能是哪幾種原因？
en: Why might Set Features be refused?
--- zh
常見的有五種：不支援這個 Feature、值不合法、不能保存、目前不能改、NSID 用錯。另外，有些 Feature 只能在特定時機設定，太晚送也會失敗。

Status 大多能直接分辨：不支援和值不合法都是 Invalid Field in Command，其他幾種各有自己的名稱。

「不能保存」不等於「不能改」。只改目前的值，可能就會成功。
--- en
Five reasons are common. The Feature is not supported, the value is illegal, it cannot be saved, it cannot be changed at present, or the NSID is wrong. Some Features may also be set only at a certain time and fail when sent too late.

The status usually tells them apart. An unsupported Feature and an illegal value both give Invalid Field in Command, and the others have their own names.

Not saveable is different from not changeable. Changing only the current value may still succeed.
--- figures
B §5.2.30.4 F554 519 | 前三個代碼 | 不能保存、不能改、NSID 用錯各是哪個 Status
B §5.2.30 F464 457 | SV 欄位 | 要求保存，但 Feature 不能保存時的規則
B §5.2.30.1 460 | 最上面兩點 | 不能改的 Feature，填入相同的值會怎樣
B §4.4 169 | 最後一段 | 不支援的 Feature 回哪個 Status
B §4.2.3 F103 147 | Command Sequence Error | 時機不對的 Status
--- explain
把原因和 Status 對起來，就知道該改哪裡：

| 原因 | Status | Host 可以怎麼做 |
|---|---|---|
| 不支援這個 Feature | Invalid Field in Command | 先查 FSUPP，不要再送 |
| 支援，但填的值不合法 | 多半是 Invalid Field in Command | 查這個 Feature 的欄位說明 |
| 要求保存，但不能保存 | Feature Identifier Not Saveable | 只改目前的值，每次重設後再設一次 |
| 這個值現在不能改 | Feature Not Changeable | 看是永遠不能改，還是目前的狀態不允許 |
| controller 的設定，卻指定了 namespace | Feature Not Namespace Specific | NSID 改填 0 |
| 時機不對 | Command Sequence Error | 例如 I/O queue 建立之後，才設定 queue 的數量（[[Q58]]） |

前兩種的 Status 相同，只看 Status 分不出來，所以要先確認 controller 支援這個 Feature，再去檢查值。

「不能改」還有一個特別的情況：填入的值和現在相同。這時沒有東西要改，規格允許 controller 回成功，也允許回 Feature Not Changeable，兩種都合規。

有些 Feature 大部分的值可以改，但進入某個值之後就鎖住了。永久寫入保護就是這樣：從別的狀態可以改成永久保護，之後就改不回來（[[Q65]]）。所以 Supported Capabilities 回報「可以改」，不保證這一次改得動。
--- confuse
不能保存，這個 Feature 就沒有用 | 還是可以改目前的值，只是重設後不會留著
Feature Not Changeable 表示 controller 不支援這個 Feature | 支援，只是這個值不能改，或現在不能改
寫入和現在相同的值，一定會成功 | 對不能改的 Feature，controller 可以接受，也可以拒絕
值不合法時，controller 會自己換成最接近的值 | 一般會直接拒絕。只有少數 Feature 規定自動調整，例如 Keep Alive 的時間

=== 66 63 68 299
zh: Set Features 成功了，讀回來的值為什麼可能不一樣？
en: Set Features succeeded, so why might the value read back differ?
--- zh
有三種正常的原因：controller 把值調整成它能做到的，例如 Keep Alive 的時間會進位；值自己會變，例如 Timestamp 一直往前走；實際給的和要求的不同，例如 queue 的數量。

成功只表示設定已經套用，不保證和要求的數字完全相同。

比較之前，先確認兩次用的是同一個 Feature、同一個對象，而且讀的是 Current。
--- en
There are three normal reasons. The controller adjusts the value to one it can provide, as with the Keep Alive time, which is rounded up. The value moves by itself, as with Timestamp. Or the amount granted differs from the request, as with the number of queues.

Success means that the setting was applied, not that it equals the requested number.

Before comparing, check that both commands used the same Feature and target, and that Current was read.
--- figures
B §5.2.30.4 519 | Command Completion 那一段 | 回報成功時，設定已經完成
B §5.2.30.1 459 | 最後一段 | 新設定從哪些命令開始適用
B §5.2.30.1.9 F481 471 | KATO 欄位 | 時間會往上取整
B §5.2.30.1.8 F480 470-471 | TSTMP、TSTMPO、SYNC | 讀到的是設定值加上經過的時間
B §5.2.30.1.5 F473 466 | NCQA 和 NSQA | 實際配置的數量可能和要求不同
--- explain
先看這幾個 Feature，它們各代表一種「不一樣」：

| Feature | 讀回來的是 | 為什麼和設定值不同 |
|---|---|---|
| Keep Alive Timer | 取整之後的時間 | controller 的計時有固定單位，會往上取整 |
| Number of Queues | 配置到的數量 | controller 可能給得比較少，也可能比較多 |
| Timestamp | 設定值加上經過的時間 | 設定之後會一直往前走 |
| Power Management | 現在的 power state | 開啟自動轉換後，controller 可能已經換到別的狀態 |
| Host Memory Buffer | 狀態在 CQE，大小和位置在資料 buffer | 只看 CQE，就不知道大小和位置 |

如果不屬於這些情況，再檢查是不是讀錯了：

1. SEL 選的是 Current 嗎？讀到 Supported Capabilities 的話，內容完全不同（[[Q54]]）。
2. 兩次的 NSID 或其他選擇欄位相同嗎？
3. 中間有沒有重設？有沒有別的 Host 改過共用的設定？

還有一種情況是「讀回來正確，行為卻不像」。這時要想兩件事：

- **命令送出的時間**：設定改變時，已經送出的命令可能用舊的，也可能用新的。只有在 Set 成功之後才送出的命令，保證使用新設定。
- **規格給了多少彈性**：有些設定只是建議。例如中斷合併的時間和數量，controller 可以不照做（[[Q59]]），讀回來的值正確，也看不到效果。
--- confuse
讀回來不同，就是 controller 沒有照做 | 取整、重新配置和隨時間改變，都是規格允許的
Set 成功之後，所有命令都用新設定 | 之前送出、還沒完成的命令不一定
Get 失敗，代表 Set 也失敗了 | 兩筆命令各有自己的結果。先看 Get 為什麼失敗
Timestamp 是準確的時鐘 | controller 可能在省電時停止計時，SYNC 會說明有沒有這種可能

=== 55 67 303
zh: 重設或斷電之後，Feature 會變成什麼值？
en: What value does a Feature have after a reset or power loss?
--- zh
可以保存的 Feature 回到 Saved，沒存過就回到 Default。不能保存的，要看 Figure 466 的 Persists 欄：標示會保留的維持原值，其他回到 Default。

Set Features 沒有要求保存時，只改了 Current，所以重設後會消失。

好幾個 controller 共用的設定，不會因為其中一個重設就改變。另外，有些 Feature 有自己的規則，例如 Host Memory Buffer。
--- en
A saveable Feature returns to Saved, or to Default if nothing was saved. For one that cannot be saved, a table in the specification decides. Those marked persistent keep their value and the others return to Default.

A Set Features that did not ask for saving changed only Current, so its effect is gone after a reset.

A setting shared by several controllers does not change because one of them is reset. Some Features also have rules of their own, such as Host Memory Buffer.
--- figures
B §4.4 F126 167 | 整張表 | 整個 subsystem 都重設時，各種 Feature 變成什麼
B §4.4 F127 168 | 左右兩邊的差別 | 只有一部分重設時，共用的設定不變
B §5.2.30 F466 457-459 | Persists 那一欄，加上附註 2、3、8 | 不能保存的 Feature 會不會保留
B §5.2.30 F464 457 | SV 欄位 | 有沒有要求保存
B §4.4 167 | Figure 126 前面的說明 | 什麼情況看哪一張表
--- explain
只要問三個問題，就能推出重設後的值：

```draw 760 330 | 判斷流程：Feature 能不能保存？能，再看有沒有存過，有就回到 Saved，沒有就回到 Default。不能保存，再看表上是否標示會保留，是就維持原值，否就回到 Default。
box a 270 10 220 60 "這個 Feature\n能保存嗎？"
line 270 40 170 40 accent
line 170 40 170 106 arrow accent
text 220 32 "能" middle
line 490 40 590 40 accent
line 590 40 590 106 arrow accent
text 540 32 "不能" middle
box b 70 110 200 60 "以前存過嗎？"
box c 490 110 200 60 "Figure 466 標示\n會保留嗎？"
line 110 170 90 236 arrow accent
text 82 208 "有" end
line 230 170 300 236 arrow accent
text 282 208 "沒有" start
line 530 170 440 236 arrow accent
text 466 200 "不會" end
line 650 170 670 236 arrow accent
text 674 208 "會" start
box d 10 240 180 60 "回到 Saved" soft
box e 270 240 220 60 "回到 Default"
box f 570 240 180 60 "維持原來的值" soft
caption 依 Base 2.4 §4.4、Figure 126 和 Figure 466 整理，個別 Feature 的例外不在圖中。
```

**注意那張表的適用範圍**：Figure 466 的「會不會保留」只對不能保存的 Feature 有意義。能保存的，要看有沒有存過，和那一欄無關。

**共用的設定要多想一步**。如果 subsystem 有好幾個 controller，其中一個重設，屬於整個 subsystem 或 namespace 的設定不會跟著變，因為其他 controller 還在用。只有屬於這個 controller 的設定才會回到 Saved 或 Default。

幾個有自己規則的例子：

| Feature | 重設後 |
|---|---|
| Host Memory Buffer | 不保留。Host 要重新提供記憶體，也可以把原來那塊原封不動交回去 |
| Timestamp | 存過就回到存的時間，所以時間可能倒退；沒有存過，controller 也沒有繼續計時，就從 0 開始 |
| Namespace Write Protection | 大部分的狀態會保留，只有「保護到斷電為止」在斷電後解除（[[Q65]]） |

更新韌體通常也要經過重設才會啟用，所以同樣適用這些規則。換了韌體之後，支援哪些 Feature 也可能不同，要重新查一次（[[Q52]]）。
--- confuse
不能保存，就是重設後一定消失 | 有些不能保存的 Feature 標示為會保留
Figure 466 寫「不會保留」，存過也沒用 | 那一欄只管不能保存的 Feature
重設 controller，所有設定都會重來 | 別的 controller 也在用的設定不會變
斷電和重設的結果不同 | 一般規則相同，少數 Feature 才有差別，例如寫入保護

=== 58
zh: 為什麼有些 Feature 要在初始化時就設定好？
en: Why should some Features be set during initialization?
--- zh
因為後面的步驟要靠它們決定。Number of Queues 決定能建立幾個 queue；I/O Command Set Profile 決定能用哪幾種命令集。

Number of Queues 有嚴格的順序：建立任何 I/O queue 之後才設定，會得到 Command Sequence Error。

Arbitration 沒有這種限制，但命令已經在跑的時候才改，新舊設定會混在一起，所以也適合先設好。
--- en
Later steps depend on them. Number of Queues decides how many queues can be created, and I/O Command Set Profile decides which command sets can be used.

Number of Queues has a strict order. Setting it after any I/O queue exists gives Command Sequence Error.

Arbitration has no such restriction. Changing it while commands are running mixes the old and new settings, so it too is best set early.
--- figures
B §3.5.1 106 | 第 8 到第 12 步 | 各個設定在初始化流程的哪裡
B §5.2.30.1.5 465 | Number of Queues 的說明文字 | 為什麼只能在建立 queue 之前設定
B §5.2.30.1.18 478-479 | I/O Command Set Profile 的說明文字 | 什麼情況下有作用，什麼情況會被拒絕
B §5.2.30.1.1 F467 460 | HPW、MPW、LPW、AB | Arbitration 可以調整什麼
--- explain
三個設定放在初始化流程裡，位置是這樣：

```draw 760 170 | 初始化的順序：controller 準備好，選擇命令集組合，查詢 namespace，決定 queue 的數量，建立 I/O queue，開始讀寫。
box a 10 40 130 70 "controller\n準備好"
line 140 75 152 75 arrow accent
box b 156 40 140 70 "選擇\n命令集組合" accent
line 296 75 308 75 arrow accent
box c 312 40 130 70 "查詢\nnamespace"
line 442 75 454 75 arrow accent
box d 458 40 140 70 "決定\nqueue 的數量" accent
line 598 75 610 75 arrow accent
box e 614 40 136 70 "建立\nI/O queue"
text 226 136 "I/O Command Set Profile" middle muted
text 528 136 "Number of Queues" middle muted
caption 依 Base 2.4 §3.5.1 整理，只列出和這三個 Feature 有關的步驟。Arbitration 可以在開始讀寫之前設定。
```

**I/O Command Set Profile** 排在前面，因為命令集決定了哪些 namespace 可以用。它只在 Host 啟用 controller 時選了「使用所有支援的命令集」才有作用；選了別的，Set 會成功，但什麼都不會改變。如果已經接上的 namespace 需要某個命令集，而選的組合裡沒有，controller 會拒絕，Status 是 I/O Command Set Combination Rejected。

**Number of Queues** 是 Host 和 controller 商量數量。CQE 回報的是實際配置的數量，可能和要求的不同（[[Q12]]）。重設之後第一次成功的設定就定案了，之後到下次重設前都不會再變。

**Arbitration** 調整 controller 從各個 SQ 取命令的方式。AB 是一次最多從同一個 SQ 取幾筆；三個權重只在啟用時選了加權輪流的方式才有意義（[[Q41]]）。
--- confuse
Number of Queues 成功，queue 就建立好了 | 只是決定了數量，還要一個一個建立
設定 I/O Command Set Profile 成功，命令集就換了 | 如果啟用 controller 時選的不是「所有支援的命令集」，這個設定沒有作用
三個權重一定有用 | 預設的輪流方式不看權重
queue 的數量之後可以再調整 | 要先重設 controller

=== 59 288 289
zh: 中斷合併是什麼？設定了就一定會照做嗎？
en: What is interrupt coalescing, and is the setting always followed?
--- zh
多筆命令完成後，controller 可以累積幾筆再發一次中斷，減少 Host 被打斷的次數。代價是 Host 可能晚一點才知道。

Interrupt Coalescing 設定「累積幾筆」和「最多等多久」；Interrupt Vector Configuration 決定某個 vector 要不要合併。

兩個數字只是建議，controller 可以不照做。延後的只有中斷，CQE 還是會照常寫入。
--- en
After several commands finish, the controller may gather them and send one interrupt, so the host is interrupted less often. The cost is that the host may learn of them a little later.

Interrupt Coalescing sets how many to gather and how long to wait. Interrupt Vector Configuration decides whether one vector takes part.

Both numbers are recommendations, and the controller may ignore them. Only the interrupt is delayed. The CQE is written as usual.
--- figures
B §5.2.30.2.1 F543 514-515 | TIME 和 THR | 建議的等待時間和累積筆數，任何一個是 0 就等於關閉
B §5.2.30.2.2 F544 515 | CD 和 IV | 單獨關閉某個 vector 的合併
P §3.5 13-14 | 講 aggregation 的四段 | 為什麼只是建議，controller 可以怎麼做
--- explain
每筆命令完成都發中斷，Host 就要一直停下手邊的工作。命令很多時，合併起來處理比較省力，就像信箱累積幾封信再去拿：

```draw 760 260 | 上排沒有合併，四筆 CQE 各發一次中斷。下排合併，四筆 CQE 寫入後只發一次中斷。
text 10 30 "沒有合併" start strong
line 110 60 750 60 muted
box a1 140 44 60 32 "CQE" soft
box a2 280 44 60 32 "CQE" soft
box a3 420 44 60 32 "CQE" soft
box a4 560 44 60 32 "CQE" soft
line 170 76 170 106 arrow accent
line 310 76 310 106 arrow accent
line 450 76 450 106 arrow accent
line 590 76 590 106 arrow accent
text 380 124 "每筆各發一次中斷" middle
text 10 160 "合併" start strong
line 110 190 750 190 muted
box b1 140 174 60 32 "CQE" soft
box b2 280 174 60 32 "CQE" soft
box b3 420 174 60 32 "CQE" soft
box b4 560 174 60 32 "CQE" soft
line 600 206 600 232 arrow accent
text 590 248 "四筆一起，只發一次" end
caption 示意圖。CQE 寫入的時間沒有改變，改變的只有中斷。
```

兩個條件互相搭配。只看筆數的話，最後幾筆湊不滿就會一直等，所以還要一個時間上限。

要關掉合併，有兩種做法：把 TIME 或 THR 設成 0，等於整個 controller 都不合併；或是用 CD 只關掉某個 vector，其他的照舊。後者適合讓比較急的 queue 單獨用一個 vector。

這個 Feature 有兩個限制：

- Admin Queue 不參加合併。規格也建議，以錯誤結束的命令不要合併。
- 設定某個 vector 之前，要先有 I/O CQ 使用它，否則 controller 應該回報 Invalid Field in Command。

**為什麼說是建議？** 規格刻意不規定合併的演算法，交給廠商決定。PCIe Transport 明白寫了，controller 可以在達到數字之前或之後發中斷，也可以完全不做。所以設定成功、也讀得回來，卻看不到效果，仍然合規。
--- confuse
CD 設為 1 就是關閉這個中斷 | 只是不合併。要擋住中斷，用的是遮蔽，見 [[Q290]]
TIME 是中斷最晚一定會到的時間 | 它是建議值，不是保證
還沒有中斷，就是命令還沒完成 | CQE 可能早就寫好了，Host 可以直接看 CQ
筆數設得越大，效能越好 | 命令不多時，只會讓每筆都晚一點被發現

=== 60
zh: 關掉寫入快取，和寫入的原子性有什麼關係？
en: Is turning off the write cache related to write atomicity?
--- zh
沒有關係，它們回答兩個不同的問題。Volatile Write Cache 管的是「回報完成時，資料斷電後還在不在」。Write Atomicity Normal 管的是「兩筆寫入重疊時，會不會混在一起」。

快取關掉之後，完成的寫入就不怕斷電，但比較大的寫入仍然可能和別筆交錯。

有快取不等於正在使用，要看目前的 WCE。
--- en
No. They answer two different questions. Volatile Write Cache concerns whether data reported as complete survives a power loss. Write Atomicity Normal concerns whether two overlapping writes can end up mixed.

With the cache off, a completed write is safe from power loss, but a large write may still interleave with another.

Having a cache is different from using it. The current WCE tells which.
--- figures
B §5.2.30.1.4 F471 464-465 | WCE，加上前面的說明文字 | 快取關閉時，完成的資料必須能保存
B §5.2.14.2.1 F338 374 | VWC 的 VWCP 位元 | controller 有沒有這種快取
N §4.1.3.4 F98 66-67 | DN 位元 | Host 可以放棄哪一種原子性
N §2.1.4.2 F5 17 | 合法和不合法的結果 | 兩筆寫入重疊時，什麼叫做沒有混在一起
--- explain
兩個名詞先用一句話分清楚：

| | 持久性 | 原子性 |
|---|---|---|
| 擔心的事 | 斷電後資料不見 | 兩筆寫入的內容混在一起 |
| 管它的 Feature | Volatile Write Cache | Write Atomicity Normal |
| 看哪個位元 | WCE | DN |
| 關係到誰 | 一筆命令和儲存媒體 | 同時進行的好幾筆命令 |

**快取**讓 controller 先把資料放在比較快的暫存空間，就回報完成，之後再寫進媒體。這樣比較快，但還沒寫進去就斷電，資料會不見。把 WCE 關掉之後，controller 回報完成時，資料必須已經不怕斷電。想保留快取，又要某些資料確定寫入，可以用 Flush 或 FUA（[[Q322]]）。

如果 controller 有備用電力，保證斷電時能把快取寫完，規格就不把它當成揮發性的快取，這個 Feature 也不適用。controller 沒有這種快取時，讀或寫這個 Feature 都會得到 Invalid Field in Command。

**原子性**看的是重疊的寫入。假設 A 和 B 同時寫到一段重疊的位置：

```draw 760 210 | 命令 A 寫第 0 到 3 格，命令 B 寫第 1 到 4 格。合法的結果是 A 的四格完整或 B 的四格完整；不合法的結果是重疊的部分一半 A、一半 B。
text 10 46 "合法：B 蓋過 A" start
box a0 230 20 70 40 "A"
box a1 304 20 70 40 "B" soft
box a2 378 20 70 40 "B" soft
box a3 452 20 70 40 "B" soft
box a4 526 20 70 40 "B" soft
text 10 102 "合法：A 蓋過 B" start
box b0 230 76 70 40 "A"
box b1 304 76 70 40 "A"
box b2 378 76 70 40 "A"
box b3 452 76 70 40 "A"
box b4 526 76 70 40 "B" soft
text 10 158 "不合法：混在一起" start accent
box c0 230 132 70 40 "A"
box c1 304 132 70 40 "B" soft
box c2 378 132 70 40 "A" accent
box c3 452 132 70 40 "A" accent
box c4 526 132 70 40 "B" soft
text 265 196 "第 0 格" middle muted
text 561 196 "第 4 格" middle muted
caption 依 NVM Command Set 1.3 Figure 5 的例子改畫。A 寫第 0～3 格，B 寫第 1～4 格。
```

controller 只保證一定大小以內的寫入不會混在一起，超過就沒有保證（[[Q323]]）。如果 Host 自己會避免重疊的寫入，可以用 DN 告訴 controller 不必維持這項保證，有些實作會因此比較快。斷電時的原子性是另一項保證，DN 不會關掉它。
--- confuse
WCE 關掉之後，每筆寫入都是原子的 | 快取管斷電，和會不會交錯無關
DN 設為 1，就完全沒有原子性 | 斷電時的原子性仍然要維持
controller 有快取，資料就一定有風險 | 要看 WCE 現在開不開。有斷電保護的快取，也不算揮發性
寫入完成，就是已經寫進媒體 | 快取開啟時不一定

=== 62
zh: 三種省電和控溫的 Feature，差別在哪裡？
en: How do the three power and thermal Features differ?
--- zh
差在誰決定、看什麼決定。Power Management 由 Host 直接指定 power state。Autonomous Power State Transition（APST）由 controller 依閒置時間，自己換到更省電的狀態。Host Controlled Thermal Management（HCTM）在溫度超過 Host 設定的門檻時，讓 controller 採取降溫的措施。

三個可以同時使用，所以看到狀態改變時，不一定是 Host 下的命令。

HCTM 是為了降溫，不是為了省電。
--- en
They differ in who decides and on what basis. With Power Management the host names the power state. With Autonomous Power State Transition (APST) the controller moves to a lower one by itself after an idle time. Host Controlled Thermal Management (HCTM) slows the controller down according to temperature.

All three can be active at once, so a change of state does not always come from a host command.

HCTM exists to lower the temperature, not to save power.
--- figures
B §5.2.30.1.2 F468 460-461 | PS 欄位，加上前面的說明文字 | Host 指定的狀態，命令成功時已經進入
B §5.2.30.1.7 F475-477 468-469 | APSTE、ITPT、ITPS | 閒置多久，換到哪個狀態
B §5.2.30.1.10 F482 472 | TMT1 和 TMT2 | 兩個溫度門檻各會怎樣
B §8.1.19.5 F741 670-671 | 溫度曲線和兩個門檻 | 什麼時候開始，什麼時候停止
--- explain
把三個放在一起比較：

| | Power Management | APST | HCTM |
|---|---|---|---|
| 誰發動 | Host 送命令 | controller 自己 | controller 自己 |
| 依據 | Host 的判斷 | 閒置了多久 | 溫度 |
| 會換到哪裡 | Host 指定的狀態 | 事先設定好的省電狀態，不能處理 I/O | 比較慢但仍能處理 I/O 的狀態，或廠商自己的降速方法 |
| 什麼時候恢復 | Host 再下命令；在不處理 I/O 的狀態時，收到 I/O 命令也會恢復 | 有 I/O 命令進來時 | 溫度降下來之後 |

它們其實是同一個 controller 的三個控制來源：

```draw 760 240 | Host 用 Power Management 指定狀態；閒置時間觸發 APST；溫度觸發 HCTM。三者都會影響 controller 目前的狀態。
box a 10 20 220 56 "Host 直接指定\nPower Management"
box b 10 92 220 56 "閒置夠久\nAPST"
box c 10 164 220 56 "溫度超過門檻\nHCTM" accent
line 230 48 456 104 arrow accent
line 230 120 456 120 arrow accent
line 230 192 456 136 arrow accent
box d 460 80 290 80 "controller 目前的\npower state 和速度" soft
caption 依 Base 2.4 §8.1.19 整理。
```

**APST 的規則**：閒置的意思是所有 I/O SQ 都沒有未完成的命令。每個狀態可以各設一組「閒置多久、換到哪裡」，所以可以一層一層往更省電的狀態走。目的地必須是不處理 I/O 的狀態。有 I/O 命令進來時，controller 會自己回到最近一個能處理 I/O 的狀態，這一點不管有沒有開啟 APST 都一樣。

**HCTM 的兩個門檻**：超過 TMT1 時，盡量在不影響效能的前提下降溫；超過 TMT2 時，不管效能，先降溫再說。所以 TMT1 必須比 TMT2 低。設成 0 表示不使用那一個門檻。

多個 controller 在同一個 domain 裡時，它們共用電力。各自設定不同的 power state，規格沒有規定整體會變成什麼狀態。
--- confuse
Host 設定了 power state，controller 就會一直停在那裡 | 開啟 APST 後，閒置時還會繼續換
速度變慢，一定是 power state 設錯了 | 也可能是溫度超過 HCTM 的門檻
controller 在省電狀態時，什麼命令都不能處理 | Admin 命令可以處理，I/O 命令會讓它回到能工作的狀態
閒置夠久，就一定會換到省電狀態 | 正在進行的工作耗電太高時，例如自我測試，controller 不應該自動換過去

=== 64
zh: 遇到讀寫錯誤時，Host 可以先交代 controller 怎麼做嗎？
en: Can the host tell the controller in advance how to handle errors?
--- zh
可以，用三個 Feature。Error Recovery 設定重試最多花多久。Read Recovery Level 決定要多努力把資料救回來。Host Behavior Support 告訴 controller，Host 看得懂哪些比較新的回應。

有備份的系統，通常寧可早點收到失敗，改讀另一份；只有一份資料時，則希望 controller 盡力救。

時間限制從開始救資料時算起，不是從送出命令算起。
--- en
Yes, with three Features. Error Recovery limits the time spent on retries. Read Recovery Level sets how hard to try to recover the data. Host Behavior Support tells the controller which newer responses the host understands.

A system with another copy usually prefers an early failure so that it can read the copy. With only one copy, it wants every effort made.

The time limit starts when recovery begins, not when the command is submitted.
--- figures
N §4.1.3.3 F97 66 | TLER 和 DULBE | 重試的時間上限，讀到沒寫過的區塊要不要報錯
B §8.1.23 F755 689-690 | 各個等級的排列 | 編號越大，救資料的力氣越少
B §5.2.30.1.12 F484-485 473 | NVMSETID 和 RRL | 等級設定在哪個 NVM Set
B §5.2.30.1.15 F491 475-476 | ACRE 欄位，加上前面的說明文字 | Host 要先表示看得懂，controller 才能用
--- explain
讀取失敗時，controller 通常會用各種方法再試幾次。試得越久，救回來的機會越大，但 Host 也等得越久。這就是前兩個 Feature 要取捨的事：

| 情況 | 希望 controller 怎麼做 | 可以怎麼設定 |
|---|---|---|
| 資料有另一份備份 | 早點放棄，讓 Host 去讀備份 | 時間上限設短，或選最不花力氣的 Fast Fail |
| 只有這一份資料 | 盡力救回來 | 不設時間上限，選比較努力的等級 |

兩個 Feature 的範圍不同。**Error Recovery** 屬於 namespace，而且只對支援 Limited Retry 的命令有效。**Read Recovery Level** 屬於 NVM Set，同一個 Set 裡的 namespace 用相同的等級；沒有 NVM Set 的裝置，就是整個 subsystem 共用。

Error Recovery 裡還有一個開關 DULBE，管的是另一件事：讀到沒有寫過、或已經解除配置的區塊時，要回傳資料，還是回報錯誤。

**Host Behavior Support** 的方向剛好相反，它是 Host 介紹自己。規格後來新增了一些回應，例如 Command Interrupted，意思是「這次先中斷，請你再送一次」。舊的 Host 看不懂，可能當成一般錯誤處理。所以 controller 必須等 Host 打開 ACRE，表示會重送，才可以這樣回應。

這個 Feature 不能保存，預設是全部關閉，因此每次重設之後，Host 都要重新說一次。
--- confuse
TLER 是命令的逾時時間 | 它從開始救資料時計時，沒有遇到錯誤就不會用到
Fast Fail 保證很快回應 | 它只表示救資料的力氣最少，沒有保證時間
等級的編號越大，救得越仔細 | 相反，編號越大，花的力氣越少
打開 ACRE，controller 就會自動重送命令 | 重送的是 Host。ACRE 只表示 Host 願意這麼做

=== 65 171 172 173
zh: Namespace 的寫入保護有哪幾種？重設後還在嗎？
en: What kinds of namespace write protection exist, and do they survive a reset?
--- zh
有三種保護：可以解除的、到斷電為止的，以及永久的。重設 controller 都不會解除；斷電只會解除「到斷電為止」那一種。

保護跟著 namespace 走。所有接上它的 controller 都要遵守，不只是設定的那一個。

保護期間仍然可以讀取。會改變內容的命令會失敗，就算命令指定的是別的 namespace，只要會影響到它，一樣會被擋下。
--- en
There are three kinds, one that can be lifted, one that lasts until a power cycle, and one that is permanent. A controller reset lifts none of them, and a power cycle lifts only the second.

Protection belongs to the namespace. Every controller attached to it must enforce it, not only the one that set it.

Reading still works. Commands that would change the contents fail, even if they name another namespace but would also affect this one.
--- figures
B §8.1.18 F735 664 | Persistent 的兩欄 | 斷電和重設後，各種狀態還在不在
B §8.1.18 F736 664 | 狀態之間的箭頭 | 可以從哪一種換到哪一種
B §8.1.18.2 F737 665-666 | 列出的命令和後面的規則 | 保護期間哪些命令可以執行
B §5.2.30.1.38 F541 512-513 | WPS，加上後面的說明文字 | 什麼情況會得到 Feature Not Changeable
B §5.2.14.2.1 F338 375 | NWPC 的三個位元 | controller 支援哪幾種
--- explain
先看三種保護加上「沒有保護」的差別：

| 狀態 | 能不能用 Set Features 解除 | 重設後 | 斷電後 |
|---|---|---|---|
| No Write Protect | 沒有保護 | 不變 | 不變 |
| Write Protect | 可以 | 還在 | 還在 |
| Write Protect Until Power Cycle | 不可以 | 還在 | 解除 |
| Permanent Write Protect | 不可以 | 還在 | 還在 |

第三種適合開機流程：開機時先保護好系統資料，之後作業系統就不能用 Set Features 解除，要真的斷電才行。

後兩種一旦設定就不能反悔，所以規格多加了一道關卡：要先在 RPMB 裡允許，Host 才能進入這兩種狀態。沒有允許，或想離開這兩種狀態，都會得到 Feature Not Changeable。

**保護期間會發生什麼事？**

| 命令 | 結果 |
|---|---|
| Read、Compare、Verify、Identify | 正常執行 |
| Flush | 成功，但沒有作用。進入保護時，快取裡的資料已經寫好了 |
| Write、Format、刪除 namespace | 失敗，Namespace is Write Protected |
| Sanitize 整個 subsystem | 失敗。它沒有指定 namespace，但會清掉受保護的內容 |
| 把 namespace 接上或移除 | 正常執行，因為沒有改變內容 |

判斷的原則是「會不會改變受保護的資料」，不是「有沒有指定這個 namespace」。

這個 Feature 沒有 Default，也不能保存，但它不照 [[Q55]] 的一般規則走。重設後的值，就是重設前的保護狀態。
--- confuse
不能保存，所以重設後保護就沒了 | 這個 Feature 有自己的規則，保護狀態會保留
重設 controller 可以解除「到斷電為止」的保護 | 要真的斷電再上電才行
受保護的 namespace 不能讀 | 可以讀，擋的是會改變內容的命令
SMART 會顯示媒體變成唯讀 | 因為寫入保護而不能寫時，規格不允許設定那個警告
