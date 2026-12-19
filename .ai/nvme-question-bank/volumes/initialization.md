slug: initialization
zh: Controller 初始化與停用
en: Controller initialization and disable
intro-zh: controller 剛上電時還不能處理命令。Host 要先了解它的能力、告訴它管理用的 queue 放在哪裡，再請它啟用，等它回報就緒。這一冊從這裡講起，接著說明怎麼停用、出了嚴重錯誤怎麼辦，最後比較幾種重設。
intro-en: A controller cannot process commands right after power-on. The host first learns what it can do, tells it where the management queue is, asks it to start, and waits until it reports ready. This volume begins there, then covers disabling, serious errors, and how the resets differ.

=== 1
zh: 從 CAP 和 VS 可以知道 controller 的哪些能力？
en: What do CAP and VS tell the host about a controller?
--- zh
VS 說明 controller 照哪一版規格做，CAP 說明它的介面支援什麼，例如 queue 最長多長、可以用哪些 page size、有哪些命令集。

Host 必須先知道對方做得到什麼，才能在 CC 裡選出合法的設定，所以這兩個暫存器要最先讀。

CAP 是 controller 的能力，CC 是 Host 的選擇。兩邊即使有同名的欄位，編碼方式也不一定相同。
--- en
VS says which version of the specification the controller follows. CAP says what its interface supports, such as the longest queue, the page sizes and the command sets.

The host has to know what is possible before it can choose legal settings in CC, so these two registers are read first.

CAP is what the controller can do; CC is what the host picks. Fields with the same name in both may still be encoded differently.
--- figures
B §3.1.4 F36 55-58 | CAP 的各個欄位 | controller 支援什麼、上限在哪裡
B §3.1.4 F37-38 58-59 | VS 的主版本、次版本和第三碼 | 它照哪一版規格做
B §3.1.4 F41 60-63 | CC 裡對應的欄位 | Host 能選哪些值，要受 CAP 限制
B §3.5.1 105-106 | 初始化步驟中的第 3 步 | CAP.CSS 和 CC.CSS 怎麼對應
--- explain
Host 和 controller 第一次見面時，彼此都不了解對方。NVMe 的做法是讓 controller 先自我介紹，再由 Host 決定怎麼合作。四個暫存器剛好分擔這件事：

```draw 760 250 | controller 用 VS 和 CAP 說明自己，Host 看過之後把選擇寫進 CC，controller 再用 CSTS 回報目前的狀態。
box h 10 20 170 210 "" soft
text 95 130 "Host" middle strong
box c 580 20 170 210 "" soft
text 665 130 "controller" middle strong
line 576 60 184 60 arrow accent
text 380 50 "VS、CAP：我照哪一版做、支援什麼" middle
line 184 130 576 130 arrow accent
text 380 120 "CC：我選這些設定，請啟用" middle
line 576 200 184 200 arrow accent
text 380 190 "CSTS：我現在的狀態" middle
caption 依 Base 2.4 §3.1.4 整理。VS、CAP、CSTS 由 controller 提供，CC 由 Host 寫入。
```

CAP 的欄位很多，可以先分成三類來記：

- **大小和範圍**：I/O queue 最長多長（MQES）、page size 的上下限（MPSMIN、MPSMAX）、相鄰 Doorbell 隔多遠（DSTRD）。
- **支援哪些選項**：命令集（CSS）、仲裁方式（AMS）、就緒模式（CRMS）、能不能做 NVM Subsystem Reset（NSSRS）。
- **時間**：狀態切換最久要等多久（TO）。

讀到這些值之後，Host 才去填 CC。例如 page size 要落在 MPSMIN 和 MPSMAX 之間；仲裁方式只能選 CAP.AMS 宣告過的，或每個 controller 都支援的 Round Robin。

VS 回答的是另一個問題。版本決定了規則寫在哪一本規格裡，卻不能代替逐項查詢，因為許多功能在同一版規格裡也是選配的。
--- confuse
版本新，功能就一定齊全 | 選配功能要看 CAP 和 Identify。版本相同的兩台 controller，支援的功能可以不同
CAP.CSS 的值可以直接填進 CC.CSS | CAP.CSS 用一個位元代表一種能力，CC.CSS 是選項代碼。§3.5.1 有對照方法
MQES 就是 queue 的長度上限 | MQES 填的是數量減 1。而且它管的是 I/O queue，Admin Queue 的上限寫在 AQA
從 VS 可以分出 2.3 和 2.4 | Figure 38 把這兩版印成相同的值，所以照這張表分不出來

=== 2 10
zh: Admin Queue 為什麼用暫存器設定？設定順序有什麼道理？
en: Why is the Admin Queue set up through registers, and why does the order matter?
--- zh
建立一般的 queue 要送命令，可是第一個 queue 出現之前沒有地方送命令，所以 Admin Queue 的位置和長度改用 AQA、ASQ、ACQ 三個暫存器告訴 controller。

這些設定和 CC 的主要選項要在 controller 停用時寫好，最後才啟用。controller 一啟用就會照著它們工作，中途更換的結果沒有保證。

寫暫存器不會產生 CQE，所以設定錯誤通常收不到錯誤回報。
--- en
Creating an ordinary queue takes a command, but before the first queue exists there is nowhere to send one. The controller learns the place and size of the Admin Queue from three registers instead: AQA, ASQ and ACQ.

These values and the main choices in CC are written while the controller is disabled, and enabling comes last. The controller works from them as soon as it starts, and changing them midway has no guaranteed result.

Writing a register produces no CQE, so a wrong setting usually brings no error report.
--- figures
B §3.1.4 F44 66 | 兩個長度欄位 | Admin SQ 和 Admin CQ 各有多長
B §3.1.4 F45-46 66-67 | 位址欄位和對齊要求 | 兩塊記憶體從哪裡開始
B §3.1.4 F41 59-63 | EN、MPS、AMS、CSS 的說明 | 哪些設定只能在停用時改，選錯會怎樣
B §3.5.1 105-106 | 第 1 步到第 6 步 | 建議的先後順序
B §3.7.4 124 | 最後一段對 Phase Tag 的要求 | 為什麼 Admin CQ 要先清乾淨
--- explain
NVMe 的命令都從 SQ（Submission Queue，提交佇列）送出，結果放在 CQ（Completion Queue，完成佇列）。I/O 用的 queue 也是靠命令建立的，這就出現先有雞還是先有蛋的問題：第一筆建立命令要從哪裡送？

答案是準備一對特別的 queue，叫做 Admin Queue。它不靠命令建立，Host 直接把三件事寫進暫存器：多長（AQA）、提交佇列在哪裡（ASQ）、完成佇列在哪裡（ACQ）。有了它，之後的 queue 才能用命令建立。

```draw 760 150 | 設定的先後順序：先確認 controller 已停用，再準備 Admin Queue 的記憶體，接著寫入位置、長度和 CC 的選項，然後啟用，最後等待就緒。
box a 6 40 136 66 "確認已停用\nRDY=0"
line 142 73 158 73 arrow accent
box b 162 40 136 66 "準備記憶體\n清乾淨 CQ"
line 298 73 314 73 arrow accent
box c 318 40 136 66 "寫 AQA、ASQ、\nACQ 和 CC"
line 454 73 470 73 arrow accent
box d 474 40 136 66 "啟用\nEN=1" soft
line 610 73 626 73 arrow accent
box e 630 40 124 66 "等就緒\nRDY=1"
text 230 26 "以下三步都在停用時完成" middle muted
caption 依 Base 2.4 §3.5.1 的建議流程整理。
```

順序的道理在於「啟用」是一條分界線。啟用之前，controller 不會碰這些記憶體，Host 可以慢慢準備；啟用之後，controller 隨時可能去讀命令、寫完成結果，這時位置或 page size 還在變動，兩邊看到的就不是同一份資料。因此規格只允許在 EN=0 時修改 AQA、ASQ、ACQ，也要求啟用前就選好 page size、仲裁方式和命令集。

完成佇列要先清乾淨，是因為 Host 靠每一格的 Phase Tag 判斷「這格是不是新的」。如果記憶體裡留著舊內容，Host 可能把它當成新的完成結果，[[Q9]] 會再說明。
--- confuse
Admin Queue 也是用命令建立的 | 只有 I/O queue 用命令建立。Admin Queue 的位置和長度寫在暫存器裡
長度填 0 表示不使用 Admin Queue | 欄位填的是數量減 1，填 0 代表只有一格，不符合最少兩格的要求，啟用的結果是 undefined
設錯了會收到錯誤 Status | 寫暫存器沒有 CQE。規格對多數設定錯誤只寫 undefined，沒有規定 controller 要怎麼回應
暫存器讀回來正確，Admin Queue 就能用 | 那只表示值寫進去了。第一筆 Admin 命令能正常完成，才表示 controller 真的用得到那塊記憶體

=== 3 7
zh: EN 設為 1 之後要等多久才算就緒？兩種 ready mode 差在哪？
en: How long after setting EN is the controller ready, and how do the two ready modes differ?
--- zh
從 EN 變成 1 開始計時，等 CSTS.RDY 變成 1。最久等多久，要看選的是哪一種 ready mode。

With Media 模式要等儲存媒體也準備好，才回報就緒，期限是 CRWMT。Independent of Media 模式讓 controller 先回報就緒，期限是較短的 CRIMT，媒體則最晚在 CRWMT 之前準備好。

兩個期限都從 EN 變成 1 算起，CRWMT 不會等 RDY=1 之後才重新計時。
--- en
Count from the moment EN becomes 1 and wait for CSTS.RDY to become 1. The longest wait depends on the ready mode.

In With Media mode the controller reports ready only when the storage media is ready too, within CRWMT. In Independent of Media mode it may report ready earlier, within the shorter CRIMT, and the media follows no later than CRWMT.

Both limits count from the moment EN becomes 1. CRWMT does not start over when RDY becomes 1.
--- figures
B §3.5.3 109-110 | 兩種模式的定義 | RDY=1 時，各自保證了什麼
B §3.1.4 F57 73 | CRIMT 和 CRWMT | 兩個期限各在等什麼
B §3.1.4 F36 57 | TO 欄位 | 它和 CRTO 的關係，以及為什麼可能不夠用
B §3.5.3 F84 110-111 | Admin 命令清單 | 哪些 Admin 命令可以回報媒體還沒好
B §3.5.4 111-112 | 期限的用法和失敗時的處理 | 超過期限時 controller 該做什麼
--- explain
SSD 上電之後，有兩件事要準備：一是 controller 本身，二是存放資料的媒體。controller 通常很快就能回應，媒體可能要久一點，例如上次突然斷電，需要整理內部資料。

兩種 ready mode 的差別，就在要不要讓 Host 等媒體：

```draw 760 270 | 兩種 ready mode 的時間軸。With Media 模式在媒體準備好之後才讓 RDY 變成 1，期限是 CRWMT。Independent of Media 模式先讓 RDY 變成 1，期限是 CRIMT，之後媒體最晚在 CRWMT 準備好。
text 10 62 "With Media" start strong
box a1 180 36 440 42 "controller 和媒體都在準備" dash
box a2 620 36 130 42 "全部可用" soft
text 10 152 "Independent\nof Media" start strong
box b1 180 136 150 42 "controller 準備" dash
box b2 330 136 290 42 "不需媒體的命令可用" 
box b3 620 136 130 42 "全部可用" soft
line 180 216 750 216 arrow
text 180 244 "EN=1" middle
text 330 244 "CRIMT 期限" middle accent
text 620 244 "CRWMT 期限" middle accent
line 330 182 330 212 dash muted
line 620 82 620 212 dash muted
caption 依 Base 2.4 §3.5.3 和 Figure 57 繪製。圖中畫的是剛好用滿期限的情況，實際通常更快。
```

With Media 比較單純：看到 RDY=1，就表示什麼都準備好了。Independent of Media 則讓 Host 早一點開始做不需要媒體的事，例如查詢 controller 的基本資料。代價是 RDY=1 之後的一段時間裡，有些命令可能得到「還沒準備好」的回覆。

這種回覆有兩種。namespace 還沒好，回 Namespace Not Ready；Admin 命令需要的媒體還沒好，回 Admin Command Media Not Ready，而且只有 Figure 84 列出的命令可以這樣回。過了 CRWMT，controller 就不能再用這兩個理由請 Host 稍後重試。

CAP.TO 是較早就有的期限欄位，能表示的時間有限。CRTO 是後來加上的，可以表示更長的時間，所以支援 CRTO 的 controller，規格建議 Host 改看 CRTO。
--- confuse
RDY=1 就表示可以讀寫資料 | With Media 模式才是。Independent of Media 模式下，媒體可能還在準備
CRWMT 從 RDY=1 開始算 | 兩個期限都從 EN 變成 1 開始算
RDY=1 就表示初始化成功 | 發生某些故障時，controller 仍然必須在 CRWMT 內把 RDY 設為 1，所以還要看命令能不能正常完成
CSTS.PP 是第三種 ready mode | PP 表示 controller 暫停處理命令，例如正在啟用韌體，和啟用時選的模式無關

=== 4 177
zh: 清除 CC.EN 之後，什麼時候才能重新啟用？
en: After clearing CC.EN, when may the host enable the controller again?
--- zh
等 CSTS.RDY 從 1 變成 0，才能再把 EN 設為 1。最久等多久，看 CAP.TO。

EN 是 Host 提出的要求，RDY 是 controller 的回報。controller 收到停用要求後需要時間收尾，RDY 變成 0 才表示它收完了。

停用和重新啟用都要等 RDY 跟上。RDY 還沒變，就反過來改 EN，結果是 undefined。
--- en
Wait until CSTS.RDY changes from 1 to 0, then EN may be set to 1 again. CAP.TO gives the longest wait.

EN is the host's request and RDY is the controller's report. The controller needs time to wind down after a request to disable, and RDY=0 means it has finished.

Both directions have to wait for RDY to catch up. Reversing EN before RDY has changed is undefined.
--- figures
B §3.1.4 F41 63 | EN 欄位 | 清除 EN 會發生什麼，以及哪兩種改法的結果是 undefined
B §3.1.4 F42 65 | RDY 欄位 | RDY 什麼時候會變成 0
B §3.1.4 F36 57 | TO 欄位 | 等 RDY 改變的最長時間
B §3.7.2 122-123 | Controller Level Reset 的動作 | 停用時 controller 清掉哪些東西
B §3.4.5 105 | outstanding 的條件 | RDY=0 之後，舊命令怎麼看待
--- explain
可以把 EN 和 RDY 想成一問一答。Host 改變 EN，等於提出要求；controller 做完之後，用 RDY 回答。兩個值相同，表示雙方已經同步；兩個值不同，表示 controller 還在處理中。

```draw 760 300 | 四個狀態：停用、啟用中、就緒、停用中。Host 改 EN，controller 改 RDY。還沒就緒就清除 EN，或還沒停用完就設定 EN，結果都是 undefined。
box off 10 20 190 70 "停用\nEN=0，RDY=0"
box up 560 20 190 70 "啟用中\nEN=1，RDY=0"
box on 560 210 190 70 "就緒\nEN=1，RDY=1" soft
box down 10 210 190 70 "停用中\nEN=0，RDY=1"
line 200 38 556 38 arrow accent
text 380 30 "Host 把 EN 設為 1" middle
line 560 74 204 74 arrow dash muted
text 380 94 "還沒就緒就清除 EN：undefined" middle muted
line 655 90 655 206 arrow accent
text 645 148 "controller 把 RDY 設為 1" end
line 560 228 204 228 arrow accent
text 380 220 "Host 把 EN 清成 0" middle
line 200 264 556 264 arrow dash muted
text 380 284 "還沒停用完就設定 EN：undefined" middle muted
line 105 210 105 94 arrow accent
text 115 148 "controller 把 RDY 清成 0" start
caption 依 Base 2.4 Figure 41 和 Figure 42 繪製。實線是正常的轉換，虛線是結果沒有保證的操作。
```

停用在規格裡就是 Controller Reset。controller 會停止處理還沒完成的命令、刪除所有 I/O queue，再讓自己回到閒置狀態，這些都做完才把 RDY 清成 0。

所以 RDY=0 也是一條分界線。Host 讀到它之後，之前沒有收到結果的命令就不再算 outstanding，controller 也不會再處理它們。Host 不必逐筆等結果，但也不能認定那些命令都沒有執行，因為有些可能已經做了一部分。重送之前要想什麼，見 [[Q115]]。
--- confuse
EN 讀到 0，就表示已經停用 | 那只表示 Host 提出了要求。要看 RDY 是不是變成 0
要等所有命令都收到 CQE，才能重新啟用 | 停用時 controller 會停止處理未完成的命令，不保證每一筆都有 CQE。該等的是 RDY=0
停用的等待時間看 CRTO | CRTO 只用在啟用。停用看 CAP.TO
任何時候都可以重新啟用 | NVM Subsystem Shutdown 進行中或完成後，把 EN 設為 1 也不會就緒，要先做 NVM Subsystem Reset

=== 5
zh: RDY=0 時，可以送命令或寫 Doorbell 嗎？
en: May the host send commands or write doorbells while RDY=0?
--- zh
不應該。規格建議等 RDY=1 才提交命令，提早送的結果是 undefined。

在 PCIe 上，命令寫進記憶體還不算提交，寫了 SQ Tail Doorbell 才算。所以 Host 可以先把命令放好，等就緒之後再寫 Doorbell。

命令送得太早而沒有回應，不代表 controller 不支援那個命令。
--- en
It should not. The specification says to wait for RDY=1 before submitting commands, and sending them earlier has undefined results.

On PCIe, placing a command in memory does not submit it; writing the SQ Tail Doorbell does. The host may therefore prepare commands first and write the doorbell once the controller is ready.

No response to a command sent too early does not mean the controller lacks that command.
--- figures
B §3.1.4 F42 65 | RDY 欄位 | RDY=1 之前不應該提交命令
B §3.1.4 F41 63 | EN 欄位 | EN=0 時，controller 不處理命令，也不寫 CQE
B §1.5.19 7 | command submission 的定義 | 什麼動作才算提交
P §3.1.2 F5 10 | SQ Tail Doorbell 的說明 | Doorbell 用來通知有新命令；寫到不存在的 queue，結果是 undefined
--- explain
送命令可以拆成兩個動作。第一個動作是把命令寫進 SQ 的記憶體，這時只有 Host 知道。第二個動作是寫 Doorbell，通知 controller 有新命令。規格把「提交」定義在第二個動作完成時。

```draw 760 190 | Host 先把命令寫進記憶體，這一步在就緒前就可以做。等 RDY=1 之後再寫 Doorbell，命令才算提交，controller 才會來取。
box a 10 50 220 70 "把命令寫進 SQ 記憶體\n只有 Host 知道"
line 230 85 266 85 arrow accent
box b 270 50 220 70 "寫 SQ Tail Doorbell\n通知 controller" accent
line 490 85 526 85 arrow accent
box c 530 50 220 70 "controller 取出命令\n開始處理" soft
text 120 148 "RDY=1 之前就可以做" middle muted
text 380 148 "等 RDY=1 才做，\n這時才算提交" middle accent
caption 依 Base 2.4 §1.5.19 和 PCIe Transport 1.4 Figure 5 整理。
```

這樣分開看，就知道 RDY=0 時哪些事不能做：問題出在通知，不在準備。controller 停用時不處理命令，也不會寫回完成結果，所以提早通知它，Host 很可能等不到任何回應。

I/O queue 的 Doorbell 更不能寫。重設之後，I/O queue 都已經刪除，要等就緒並重新建立之後，它們的 Doorbell 才有意義。
--- confuse
命令寫進記憶體就算送出了 | 寫了 Doorbell 才算提交
太早送，controller 會回一個錯誤 | 停用中的 controller 不寫 CQE，所以可能完全沒有回應
RDY=0 時什麼都不能做 | 可以讀狀態，也可以準備記憶體。EN=0 時還可以寫 Admin Queue 的設定

=== 6 105 181 311
zh: CSTS.CFS=1 表示什麼？Host 要怎麼恢復？
en: What does CSTS.CFS=1 mean, and how does the host recover?
--- zh
CFS=1 表示 controller 發生嚴重錯誤，而且無法用一般的完成結果告訴 Host。Host 應該先做 Controller Reset；如果 CFS 還是 1，再考慮 NVM Subsystem Reset。

平常的錯誤寫在 CQE 裡，但嚴重錯誤可能讓 CQE 也寫不出來，所以規格另外留了這個狀態位元，讓 Host 直接讀取。

CFS 不會觸發中斷。Host 遇到命令逾時或錯誤一再發生時，要自己去讀。
--- en
CFS=1 means a serious error that the controller could not report through an ordinary completion. The host tries a Controller Reset first; if CFS is still 1, it considers an NVM Subsystem Reset.

Ordinary errors are written in a CQE, but a serious one may keep the controller from writing any CQE. The specification therefore keeps this status bit, which the host can read directly.

CFS raises no interrupt. The host has to read it when commands time out or errors keep coming back.
--- figures
B §9.5 825-826 | 整節 | 什麼情況會設定 CFS，以及建議的恢復順序
B §3.1.4 F42 65 | CFS 欄位 | 這個位元的意思，以及初始化失敗時的值
B §3.9.5 134 | Keep Alive Timeout 的動作 | 逾時後 controller 必須設定 CFS
B §5.2.2 F153 185 | Persistent Internal Error | 回報這個事件時，也可能設定 CFS
B §8.2.7 757 | Offline 狀態的說明 | 為什麼 Offline 的 secondary controller 也是 CFS=1
B §5.2.13.1.14 F243 255-256 | 和 CFS、就緒逾時有關的事件 | 事後可以從哪裡找到紀錄
--- explain
正常情況下，controller 處理完命令，就在 CQE 裡寫成功或失敗，Host 看 CQE 就夠了。可是如果故障嚴重到連 CQE 都寫不出來，Host 只會看到命令一直沒有回應，分不出是還在忙，還是已經壞了。CFS 就是為了回答這個問題。

恢復的原則是從影響小的做起，沒有用再擴大範圍：

```draw 760 330 | CFS=1 時先做 Controller Reset。CFS 變回 0 就重新初始化；如果還是 1，而且有支援、平台也能承受，才做 NVM Subsystem Reset，再重新初始化。
box a 10 30 200 60 "CFS=1"
line 210 60 266 60 arrow accent
box b 270 30 220 60 "Controller Reset\n只影響這個 controller" soft
line 490 60 566 60 arrow accent
text 528 50 "CFS=0" middle
box c 570 30 180 60 "重新初始化"
line 380 90 380 166 arrow accent
text 392 132 "還是 1" start
box d 270 170 220 60 "NVM Subsystem Reset\n影響範圍更大" accent
line 490 200 660 200 accent
line 660 200 660 94 arrow accent
text 380 262 "要有支援，而且平台能承受\nPCIe link 中斷" middle muted
caption 依 Base 2.4 §9.5 整理。
```

第二步要考慮平台，是因為 NVM Subsystem Reset 可能讓 PCIe link 中斷。有些作業系統遇到 link 中斷會當機，§9.5 建議這類 Host 不要用這個方法。

CFS=1 卻找不到錯誤紀錄，其實很合理：它原本就用在「無法正常回報」的時候。恢復之後，如果 controller 支援 Persistent Event Log，可以到那裡查當時留下的事件。
--- confuse
CFS=1 一定是硬體壞了 | Offline 的 secondary controller 依規定也會是 CFS=1，這是正常狀態
命令失敗就會設定 CFS | 一般的命令錯誤寫在 CQE 裡。CFS 用在無法用 CQE 回報的嚴重錯誤
發生嚴重錯誤時會有中斷通知 | CFS 沒有對應的中斷，Host 要主動讀 CSTS
CFS 變回 0 就全部恢復了 | 那只表示嚴重狀態解除。queue 要重新建立，之前沒收到結果的命令也還不確定

=== 8 174 318
zh: 停用、各種重設和關機，差在哪裡？
en: How do disable, the resets and shutdown differ?
--- zh
停用就是 Controller Reset，只影響一個 controller。NVM Subsystem Reset 影響整個 subsystem 或一個 domain，Queue Level Reset 只影響一個 queue。關機（Shutdown）不屬於重設，它是斷電前的準備。

重設的目的是清掉目前的狀態重新開始，關機的目的是讓資料安全地停下來。目的不同，所以不能互相代替。

關機完成後，controller 不會自己回到可用狀態，要經過重設和重新啟用。
--- en
Disabling is a Controller Reset and affects one controller. An NVM Subsystem Reset affects the whole subsystem or a domain, and a Queue Level Reset affects a single queue. Shutdown is not a reset; it prepares for power removal.

A reset clears the current state to start again, while a shutdown brings data safely to rest. The purposes differ, so one cannot replace the other.

After a shutdown the controller does not become usable by itself. It takes a reset and a new enable.
--- figures
B §3.7.3 124 | 整節 | 只重設一個 queue 的做法
B §3.7.2 122-123 | 觸發方式、動作和例外 | Controller Level Reset 有哪些觸發方式，各保留什麼
B §3.7.1 120-122 | 觸發條件和範圍 | NVM Subsystem Reset 影響到哪裡
B §3.6.1 114-115 | 正常和緊急關機的步驟 | 關機和重設的關係
B §3.1.4 F42 64-65 | SHST 欄位 | 關機完成後，要做什麼才能再送命令
P §3.3 11 | PCIe 專有的重設 | 哪些 PCIe 重設也會重設 controller
--- explain
先看範圍。三種重設像一層包一層的盒子，選哪一層，就只動到那一層裡面的東西：

```draw 760 320 | 重設範圍：Queue Level Reset 只影響一個 I/O queue；Controller Reset 影響一個 controller 的所有 queue；NVM Subsystem Reset 影響整個 subsystem，有多個 domain 時至少是一個 domain。
box s 10 10 740 300 ""
text 28 38 "NVM subsystem" start strong
text 732 38 "NVM Subsystem Reset 的範圍" end accent
box c1 34 60 440 228 "" soft
text 52 88 "Controller 1" start strong
text 456 88 "Controller Reset 的範圍" end accent
box q0 54 112 120 60 "Admin Queue"
box q1 190 112 120 60 "I/O queue 1"
box q2 326 112 130 60 "I/O queue 2" accent
line 391 208 391 178 arrow accent
text 456 230 "Queue Level Reset 的範圍" end accent
box c2 498 60 230 228 ""
text 516 88 "Controller 2" start strong
text 516 124 "Controller 1 重設時，\n這裡照常運作" start muted
caption 依 Base 2.4 §3.7 整理。有多個 domain 時，NVM Subsystem Reset 影響一個 domain 或全部 domain，由實作決定。
```

再看名稱。規格用 Controller Level Reset 統稱「會重設整個 controller 的動作」，Controller Reset 是其中一種，也就是 Host 清除 CC.EN。NVM Subsystem Reset，以及 PCIe 的 Conventional Reset 和 Function Level Reset，也都會引發 Controller Level Reset。它們的差別在於還會一起清掉哪些東西，[[Q9]] 有整理。

最後看關機。寫資料時，controller 可能還有一些內容沒有整理到媒體上。關機通知讓它有時間收尾，做完再用 CSTS.SHST 告訴 Host 可以斷電。重設沒有這層意思，它只要求 controller 趕快回到初始狀態。

Host 該選哪一個，可以從目的想起：一個 I/O queue 出問題，就重設那個 queue（如果是 CQ，用到它的 SQ 也要先刪除再重建）；整個 controller 沒有回應，就重設 controller；準備斷電，就用關機。
--- confuse
Controller Reset 和 Controller Level Reset 是同一件事 | 前者是 Host 清除 CC.EN，後者是所有「重設 controller」動作的總稱
斷電前做一次重設就夠安全 | 重設不保證 controller 已經準備好斷電，要用關機流程
關機完成後可以直接再送命令 | 要先重設並重新啟用。直接送命令的行為是 undefined
NVM Subsystem Reset 一定影響整個 subsystem | 有多個 domain 時，可能只影響其中一個 domain

=== 9 21 178 314
zh: Controller Reset 之後，什麼還在、什麼不見了？
en: What survives a Controller Reset, and what is gone?
--- zh
Admin Queue 的位置和長度設定還在，但裡面的內容作廢；I/O queue 全部刪除，CC 的設定也會重設，要重新來過。

Controller Reset 的用意是讓 controller 回到乾淨的狀態，同時保留 Host 找得到它的最少資訊，所以只留下少數暫存器和 PCIe 的設定。

位置還在，不代表舊的完成結果還有效。Host 要先把 Admin CQ 清乾淨，才不會把舊結果當成新的。
--- en
The place and size of the Admin Queue survive, but its contents are void. All I/O queues are deleted and the settings in CC are reset, so they have to be set up again.

A Controller Reset returns the controller to a clean state while keeping the little that lets the host reach it, so only a few registers and the PCIe configuration survive.

A surviving address does not make old completions valid. The host clears the Admin CQ first so that it does not take an old result for a new one.
--- figures
B §3.7.2 122-123 | 重設的動作和例外清單 | 哪些被清掉，哪些保留
B §3.7.4 124 | Admin Queue 的重設 | 指標歸零，以及為什麼要清 Phase Tag
B §4.2.4 156-157 | Phase Tag 的規則 | Host 怎麼分辨新舊 CQE
B §4.4 F126-127 167-168 | 重設後的目前值 | Feature 會恢復成什麼
B §5.2.30 F466 458-459 | 持續性欄位 | 各個 Feature 屬於哪一種
P §3.3 11 | 最後一句 | Controller Reset 不會重設 PCI 暫存器
--- explain
重設之後，可以把東西分成三堆：

| 還在 | 不見了 | 要看規則 |
|---|---|---|
| AQA、ASQ、ACQ | 所有 I/O queue | 各個 Feature 的值 |
| PCIe 設定和 MSI-X 暫存器 | CC 裡的設定 | |
| PMR 的暫存器、CMBMSC | 還沒完成的命令，包括等待事件的 AER | |

Admin Queue 比較特別：位置和長度保留，內容卻要當成全新的。controller 會從第一格重新開始，Host 則靠 Phase Tag 分辨哪些完成結果是新的。麻煩在於，重設不會清除 Host 的記憶體，上一輪的結果還留在那裡：

```draw 760 220 | 比較重設後的 Admin CQ。沒有清乾淨時，第一格留著 Phase 1 的舊結果，Host 會誤認為新的完成。清乾淨之後，Phase 是 0，等它變成 1 才是新的完成。
text 8 56 "沒有清" start strong
box a0 112 20 100 60 "舊結果\nPhase=1" accent
box a1 216 20 100 60 "舊結果\nPhase=1"
box a2 320 20 100 60 "舊結果\nPhase=1"
text 440 46 "新結果也是用 Phase=1 表示，\nHost 會把第一格當成新的完成" start accent
text 8 156 "清乾淨" start strong
box b0 112 120 100 60 "空\nPhase=0" soft
box b1 216 120 100 60 "空\nPhase=0"
box b2 320 120 100 60 "空\nPhase=0"
text 440 146 "第一格變成 Phase=1，\n才是真正的新完成" start
caption 依 Base 2.4 §3.7.4 和 §4.2.4 繪製。
```

Feature 沒有統一的答案。可以保存的，恢復成保存過的值，沒保存過就用預設值；不能保存的，有些回到預設值，有些會持續保留目前的值。Figure 466 列出每個 Feature 屬於哪一種，[[Q67]] 有更多說明。

換一種重設，保留的範圍也會變。例如 AQA、ASQ、ACQ 只在 Controller Reset 時保留；PCIe 的重設和 NVM Subsystem Reset 會把它們一起清掉。
--- confuse
ASQ、ACQ 還在，Admin Queue 就可以接著用 | 保留的是位置。頭尾位置已經歸零，Admin CQ 也要先清乾淨
I/O queue 的編號和記憶體沒變，就不用重建 | 重設已經刪除所有 I/O queue，要重新建立才能使用
Feature 會全部回到預設值 | 要看它能不能保存、是否標示為持續，以及影響範圍
所有重設保留的東西都一樣 | Controller Reset 保留得最多，其他重設會多清掉 AQA、ASQ、ACQ 和 PCI 暫存器
