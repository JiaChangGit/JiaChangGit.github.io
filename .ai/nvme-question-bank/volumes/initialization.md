slug: initialization
zh: Controller 初始化與停用
en: Controller initialization and disable
intro-zh: Host 要先把 controller 從停用帶到就緒，才能送命令；出錯或要重來時，再把它停用、重設。這一冊照這個順序走：讀能力、設定 Admin Queue、啟用並等就緒、停用、處理嚴重錯誤，最後比較各種重設，整理重設後要重建什麼。
intro-en: A host brings a controller from disabled to ready before sending commands, and disables or resets it when something goes wrong. This volume follows that order: read the capabilities, set up the Admin Queue, enable and wait for ready, disable, handle fatal errors, then compare the resets and list what to rebuild.

=== 1
zh: 從 CAP 和 VS 可以知道 controller 的哪些能力？
en: What do CAP and VS tell the host about a controller?
src: B §3.1.4 F36 55-58; B §3.1.4 F37-38 58-59; B §3.5.1 105-106
--- zh
**VS 說明照哪一版規格做，CAP 說明介面做得到什麼**；CC 才是 Host 選定的設定，不能把 CAP 的位元直接抄過去。

常用換算：單一 I/O queue 最多 MQES+1 個 entry；TO 的單位是 500 ms；Doorbell 間距是 2^(2+DSTRD) bytes；page size 可選 2^(12+MPSMIN) 到 2^(12+MPSMAX) bytes。例如 MQES=03FFh 是 1024 個 entry。

版本相同，選配功能仍可能不同，要逐項查。
--- en
**VS gives the specification version; CAP gives what the interface can do.** CC holds the host's choices, so CAP bits are never copied into it.

Common conversions: an I/O queue holds at most MQES+1 entries; TO counts 500 ms units; doorbells are 2^(2+DSTRD) bytes apart; page sizes run from 2^(12+MPSMIN) to 2^(12+MPSMAX) bytes. MQES=03FFh means 1024 entries.

Two controllers with the same version can still differ in optional features, so check each one.
--- detail
VS（Version，版本）回答「照哪一版規格做的」，CAP（Controller Capabilities，控制器能力）回答「介面做得到什麼」。Host 讀完這兩個唯讀暫存器，才知道 CC（Controller Configuration，控制器設定）可以填哪些值。

### 拆一個 CAP 來看

假設讀到 `CAP = 18400030_1E0303FFh`。CAP 有 64 位元，底線只是方便閱讀。先看低 32 位元：

```bits CAP 的低 32 位元，讀值 1E0303FFh
31:24 TO 1Eh
23:19 保留 0
18:17 AMS 01b
16 CQR 1
15:0 MQES 03FFh
```

再看高 32 位元：

```bits CAP 的高 32 位元，讀值 18400030h；沒有用到的功能位元合併成「其他」
63:61 其他 0
60:59 CRMS 11b
58:56 其他 0
55:52 MPSMAX 4h
51:48 MPSMIN 0h
47:45 其他 0
44:37 CSS 01h
36 NSSRS 1
35:32 DSTRD 0h
```

| 欄位 | 怎麼換算 | Host 拿來做什麼 |
|---|---|---|
| MQES=03FFh | 0's based，1023+1=1024 個 entry | 建立 I/O queue 時，長度不能超過這個值。Admin Queue 另外受 AQA 限制，最多 4096 個 |
| CQR=1 | I/O queue 必須放在實體連續的記憶體 | Create I/O CQ／SQ 命令的 PC 位元必須設為 1 |
| AMS=01b | 除了一定要支援的 Round Robin，還支援 Weighted Round Robin with Urgent | CC.AMS 可以填 000b 或 001b |
| TO=1Eh | 30×500 ms=15 s | 停用時的等待上限。啟用時要改看 CRTO，見 [[Q3]] |
| DSTRD=0h | 2^(2+0)=4 bytes | 相鄰 Doorbell 的間距，位址算法見 [[Q24]] |
| NSSRS=1 | 支援 NVM Subsystem Reset | 決定能不能用 NSSR 觸發，見 [[Q8]] |
| CSS=01h | 只有 NCSS=1，也就是支援 NVM Command Set | CC.CSS 填 000b |
| MPSMIN=0h、MPSMAX=4h | 2^12 到 2^16 bytes，也就是 4 KiB 到 64 KiB | CC.MPS 只能填 0 到 4 |
| CRMS=11b | 兩種 ready mode 都支援 | Host 可以用 CC.CRIME 選，見 [[Q3]] |

「0's based」表示欄位填的是「數量減 1」。讀到 MQES=1023 卻只當成 1023 個 entry，就少算了一個。

### CAP.CSS 和 CC.CSS 的編碼不一樣

上面的 CAP.CSS 讀到 01h，CC.CSS 卻要填 000b。前者每個位元代表一種支援能力，後者是一個選項代碼，§3.5.1 建議這樣對應：

| CAP.CSS 的內容 | CC.CSS 填入 | 意思 |
|---|---|---|
| NOIOCSS=1 | 111b | 只用 Admin Command Set |
| IOCSS=1 | 110b | 使用 controller 支援的所有 I/O Command Set；啟用後再用 Identify CNS 1Ch 查組合，用 Feature 19h 選定 |
| IOCSS=0 而且 NCSS=1 | 000b | 使用 NVM Command Set |

### 只看 VS，分不出 2.3 和 2.4

VS 的 MJR、MNR、TER 分別放在 bits 31:16、15:8、7:0。讀到 `00020300h`，就是 MJR=2、MNR=3、TER=0。

查 Figure 38 會發現，2.3 和 2.4 兩列印的都是 2h、3h、0h。所以照這張表，只看 VS 分不出這兩版。手上的規格沒有附勘誤，這裡照原表說明，不自行推測 2.4 應該是多少。

=== 2 10
zh: Admin Queue 和 CC 要怎麼設定？順序有什麼要求？
en: How are the Admin Queue and CC programmed, and in what order?
src: B §3.5.1 105-106; B §3.1.4 F41 59-63; B §3.1.4 F44-46 66-67; B §3.7.4 124; B §5.2.14 F338 370; B §4.2.3 F104 151
--- zh
**先等 RDY=0，在 EN=0 時寫好 AQA、ASQ、ACQ 和 CC，最後才把 EN 設為 1。** Admin Queue 用暫存器設定，是因為這時還沒有任何 queue 能送命令。

AQA 的兩個長度都填「數量減 1」，最少 2、最多 4096 個 entry；ASQ、ACQ 要對齊 CC.MPS 選的 page size；Admin CQ 的 Phase Tag（辨認新完成用的位元）要先清成 0。例如兩個 queue 都是 32 個 entry，AQA=001F001Fh。

填錯多半是 undefined，不會收到錯誤 CQE。
--- en
**Wait for RDY=0, write AQA, ASQ, ACQ and CC while EN=0, and set EN=1 last.** The Admin Queue is set up through registers because no queue exists yet to carry commands.

Both AQA sizes hold the number of entries minus one, from 2 to 4096 entries. ASQ and ACQ are aligned to the page size chosen in CC.MPS, and every Phase Tag in the Admin CQ starts at 0. With 32 entries in each queue, AQA=001F001Fh.

Most mistakes here are undefined behavior, not an error CQE.
--- detail
先等 CSTS.RDY=0（CSTS 是 Controller Status，RDY 是其中的就緒位元），在 CC.EN=0 的狀態下寫好 AQA、ASQ、ACQ 和 CC，最後才把 EN 設為 1。

命令要放在 SQ（Submission Queue，提交佇列）裡送出，完成結果 CQE 則放在 CQ（Completion Queue，完成佇列）裡。建立 I/O queue 要靠 Admin 命令，但第一個 Admin Queue 沒有命令可用，所以它的位置和長度直接寫在暫存器裡。

### 照順序做

1. 等 CSTS.RDY=0，確認上一次重設已經做完。
2. 準備 Admin SQ 和 Admin CQ 的記憶體。兩塊都要實體連續，起點對齊 CC.MPS 選的 page size。Admin CQ 每個 entry 的 Phase Tag（Host 用來辨認新 CQE 的位元）都要清成 0，最簡單的做法是把整塊記憶體清成 0。
3. 寫 AQA（兩個 queue 的長度）、ASQ 和 ACQ（兩塊記憶體的實體位址）。
4. 寫 CC 的 CSS、AMS、MPS。兩種 ready mode 都支援時，也在這裡用 CRIME 選一種。
5. 把 CC.EN 設為 1，等 RDY=1。要等多久見 [[Q3]]。
6. 送 Identify Controller（CNS 01h）讀出 SQES、CQES，在建立第一個 I/O queue 之前，把 CC.IOSQES、CC.IOCQES 設好。

這是 §3.5 建議的流程。其中兩件事是強制要求：EN 設為 1 之前，AMS、MPS、CSS 必須是有效值；AQA、ASQ、ACQ 只能在 EN=0 時修改。

### 算一組實際的值

假設兩個 Admin queue 都要 32 個 entry，page size 用 4 KiB，使用 NVM Command Set：

| 要決定的值 | 計算 | 結果 |
|---|---|---|
| Admin SQ 記憶體 | 32 個 × 64 bytes | 2048 bytes |
| Admin CQ 記憶體 | 32 個 × 16 bytes | 512 bytes |
| AQA | ACQS（bits 27:16）和 ASQS（bits 11:0）都填 32−1=31，也就是 1Fh | `001F001Fh` |
| ASQ、ACQ | 對齊 4 KiB，所以低 12 位元都是 0 | 例如 `1_00000000h`、`1_00001000h` |
| CC，還沒啟用 | IOCQES=4（2^4=16 bytes）、IOSQES=6（2^6=64 bytes），其餘填 0 | `00460000h` |
| CC，啟用 | 只把 EN 改成 1 | `00460001h` |

NVM Command Set 必須支援的 entry 大小固定是 64 和 16 bytes，所以這個例子把 IOSQES、IOCQES 提早一起寫好。

```bits CC 的讀值 00460001h
31:25 保留 0
24 CRIME 0
23:20 IOCQES 4
19:16 IOSQES 6
15:14 SHN 00b
13:11 AMS 000b
10:7 MPS 0
6:4 CSS 000b
3:1 保留 0
0 EN 1
```

### 設錯會怎樣

| 錯在哪裡 | 規格怎麼寫 |
|---|---|
| ASQS 或 ACQS 是 0 就啟用 | 結果 undefined。填 0 等於只有 1 個 entry，而最少要 2 個 |
| MPS 超出 MPSMIN 到 MPSMAX，或 EN=1 時才改 MPS | controller 的行為 undefined |
| AMS 選了 CAP.AMS 沒有宣告的機制 | controller 的行為 undefined |
| 已經有 I/O queue，才改對應的 IOSQES 或 IOCQES | 結果 undefined |
| 還沒設 IOSQES、IOCQES，就送 Create I/O CQ 或 SQ | controller 必須中止命令，回報 Invalid Queue Size（1/02h） |

只有最後一列會收到錯誤 CQE，因為它是一筆命令。其他都是寫暫存器，規格沒有規定固定的回應，所以測試時不能寫「應該回某個 Status」。

要確認設定真的有效，就看第一筆 Identify 能不能在 Admin CQ 收到 CID 相符的完成。暫存器讀回來的值正確，只證明有寫進去，不證明 controller 讀得到那塊記憶體。

=== 3 7
zh: EN 設為 1 之後要等多久，才算就緒？兩種 ready mode 差在哪？
en: How long does the host wait after setting EN, and how do the two ready modes differ?
src: B §3.5.3 F84 109-111; B §3.5.4 111-112; B §3.1.4 F57 73; B §3.1.4 F36 57; B §3.1.4 F42 64-65; B §4.2.3 F103 149-150; B §5.2.13.1.14 F243 256
--- zh
**從 EN 由 0 變 1 起算，等 CSTS.RDY 變成 1；期限看選了哪種 ready mode。**

With Media（CC.CRIME=0）看 CRTO.CRWMT，RDY=1 時媒體也要就緒。Independent of Media（CC.CRIME=1）看 CRTO.CRIMT，RDY=1 時媒體可能還沒好，最晚到 CRWMT 才必須就緒。兩個期限的單位都是 500 ms，也都從 EN 變成 1 起算。

例如 CRIMT=4、CRWMT=20，就是 2 s 內介面就緒、10 s 內媒體就緒。只看 CAP.TO 可能太早放棄，因為它最多只能表示 127.5 s。
--- en
**Count from the moment EN goes from 0 to 1 and wait for CSTS.RDY=1. The deadline depends on the ready mode.**

With Media (CC.CRIME=0) uses CRTO.CRWMT, and media must be ready when RDY=1. Independent of Media (CC.CRIME=1) uses CRTO.CRIMT; media may still be unready at RDY=1 but must be ready by CRWMT. Both fields count 500 ms units from the same starting point.

CRIMT=4 and CRWMT=20 mean the interface is ready within 2 s and media within 10 s. CAP.TO alone can make the host give up early, because it tops out at 127.5 s.
--- detail
從 EN 由 0 變 1 的那一刻起算，等 CSTS.RDY 變成 1。期限寫在 CRTO（Controller Ready Timeouts，就緒期限）裡，要看選了哪種 ready mode：With Media 看 CRWMT 欄位，Independent of Media 看 CRIMT 欄位。只有 CAP.CRMS=00b 的舊 controller，才用 CAP.TO 判斷。

### 兩種 ready mode 差在媒體

| | Controller Ready With Media | Controller Ready Independent of Media |
|---|---|---|
| 怎麼選 | CC.CRIME=0 | CC.CRIME=1，只有 CAP.CRMS=11b 時可以選 |
| RDY=1 代表什麼 | 所有命令都能處理，已 attach 的 namespace 和 Admin 命令需要的媒體也都就緒 | 不碰這些 namespace 的命令、不需要媒體的 Admin 命令可以處理；媒體可能還沒好 |
| 等 RDY=1 的期限 | CRWMT | CRIMT |
| 等媒體就緒的期限 | 同一個 CRWMT | CRWMT，一樣從 EN 變成 1 起算 |

CC.CRIME 要在啟用前選好，啟用的當下才決定模式。

### 一條時間軸，兩個期限

假設選了 Independent of Media，CRIMT=4、CRWMT=20。單位都是 500 ms，所以兩個期限是 2 s 和 10 s。這台 controller 在 1.2 s 時把 RDY 設為 1：

```draw 760 268 | Independent of Media 的時間軸：EN 在 0 秒變成 1，RDY 在 1.2 秒變成 1，CRIMT 期限是 2 秒，CRWMT 期限是 10 秒。RDY=1 之後，不需要媒體的 Admin 命令要能處理；需要媒體的命令在 10 秒前可以暫時回報未就緒，10 秒後必須就緒。
line 60 92 745 92 arrow
line 70 84 70 100
line 142 84 142 100 accent
line 190 84 190 100
line 670 84 670 100
text 70 46 "EN 0→1\n0 s" middle
text 142 46 "RDY=1\n1.2 s" middle accent
text 190 124 "CRIMT 期限\n2 s" middle muted
text 670 46 "CRWMT 期限\n10 s" middle
box a 142 170 598 34 "不需要媒體的 Admin 命令：必須能正常處理" soft
box b 142 216 524 34 "需要媒體的命令：可以暫時回 0/82h 或 0/24h，DNR=0" dash
box c 670 216 70 34 "必須就緒" soft
text 70 192 "命令種類" middle muted
caption 時間軸依 Figure 57 和 §3.5.3 繪製；1.2 s 是教學假設。
```

在 1.2 s 到 10 s 之間：

- Identify Controller 這類命令不指定 namespace，也不在 Figure 84 的清單裡，controller 必須能正常處理。
- 讀寫 namespace 的命令，可能收到 Namespace Not Ready（0/82h）。
- Figure 84 列出的 Admin 命令，例如 Format NVM 和 Firmware Commit，可能收到 Admin Command Media Not Ready（0/24h）。

這兩種 Status 都可以帶 DNR=0。DNR（Do Not Retry）是 CQE 裡的「不要重試」位元，0 表示晚一點重試可能成功。過了 10 s 還這樣回，就不符合規格。

### 為什麼不能只看 CAP.TO

CAP.TO 只有 8 位元，最大值 FFh 是 255×500 ms=127.5 s。假設 CRWMT=012Ch，也就是 300×500 ms=150 s，CAP.TO 只能填 FFh。Host 如果等 127.5 s 就放棄，會把正常的 controller 當成故障。

停用時剛好相反：CRTO 只管啟用，等 RDY 從 1 變 0 仍然看 CAP.TO，見 [[Q4]]。

### RDY=1，也可能是初始化失敗

如果故障讓命令、namespace 或媒體沒辦法在期限內就緒，controller 還是必須在 CRWMT 之內把 RDY 設為 1。支援 Persistent Event Log 時，它還必須記一筆 NVM Subsystem Hardware Error Event，代碼是 0Bh（Controller Ready Timeout Exceeded）。這條規定適用於 CAP.CRMS 不是 0 的 controller。

所以看到 RDY=1 之後，還要用命令的實際結果確認，不能直接當成一切正常。

CSTS.PP（Processing Paused，暫停處理）也不是第三種 ready mode。PP=1 表示 controller 正在處理某個事件，例如啟用韌體，所以暫時不處理命令；只有 EN 和 RDY 都是 1 時，這個位元才有意義。

=== 4 177
zh: 清除 CC.EN 之後，什麼時候才能重新啟用？
en: After clearing CC.EN, when may the host enable the controller again?
src: B §3.1.4 F41 63; B §3.1.4 F42 63-65; B §3.1.4 F36 57; B §3.7.2 122-123; B §3.4.5 105
--- zh
**等 CSTS.RDY 從 1 變成 0，才算停用完成，才能再把 EN 設為 1。** 最多等 CAP.TO×500 ms。

```draw 760 300 | 四個狀態：停用、啟用中、就緒、停用中。Host 改 EN，controller 改 RDY。還沒就緒就清 EN，或還沒停用完就設 EN，結果都是 undefined。
box off 10 20 190 70 "停用\nEN=0，RDY=0"
box up 560 20 190 70 "啟用中\nEN=1，RDY=0"
box on 560 210 190 70 "就緒\nEN=1，RDY=1" soft
box down 10 210 190 70 "停用中\nEN=0，RDY=1"
line 200 38 556 38 arrow accent
text 380 30 "Host 把 EN 設為 1" middle
line 560 74 204 74 arrow dash muted
text 380 94 "還沒就緒就清 EN：undefined" middle muted
line 655 90 655 206 arrow accent
text 645 144 "controller 把 RDY 設為 1\n期限看 CRTO" end
line 560 228 204 228 arrow accent
text 380 220 "Host 把 EN 清成 0" middle
line 200 264 556 264 arrow dash muted
text 380 284 "還沒停用完就設 EN：undefined" middle muted
line 105 210 105 94 arrow accent
text 115 144 "controller 把 RDY 清成 0\n期限看 CAP.TO" start
```

停用就是 Controller Reset：I/O queue 會全部刪除，沒完成的命令也不會再有 CQE，不必一筆一筆等。
--- en
**Wait until CSTS.RDY changes from 1 to 0; only then may EN be set to 1 again.** The wait is at most CAP.TO × 500 ms.

```draw 760 300 | Four states: disabled, enabling, ready, disabling. The host changes EN and the controller changes RDY. Clearing EN before ready, or setting EN before disable completes, is undefined.
box off 10 20 190 70 "Disabled\nEN=0, RDY=0"
box up 560 20 190 70 "Enabling\nEN=1, RDY=0"
box on 560 210 190 70 "Ready\nEN=1, RDY=1" soft
box down 10 210 190 70 "Disabling\nEN=0, RDY=1"
line 200 38 556 38 arrow accent
text 380 30 "Host sets EN to 1" middle
line 560 74 204 74 arrow dash muted
text 380 94 "EN cleared before ready: undefined" middle muted
line 655 90 655 206 arrow accent
text 645 144 "Controller sets RDY\ndeadline: CRTO" end
line 560 228 204 228 arrow accent
text 380 220 "Host clears EN to 0" middle
line 200 264 556 264 arrow dash muted
text 380 284 "EN set before disable completes: undefined" middle muted
line 105 210 105 94 arrow accent
text 115 144 "Controller clears RDY\ndeadline: CAP.TO" start
```

Disabling is a Controller Reset: all I/O queues are deleted and unfinished commands get no CQE, so there is no need to wait for each one.
--- detail
清除 CC.EN 後，要等 CSTS.RDY 變成 0 才算停用完成，等待上限看 CAP.TO。RDY 還是 1 的時候，不能把 EN 設回 1。

### EN 由 Host 改，RDY 由 controller 改

```draw 760 300 | 四個狀態：停用、啟用中、就緒、停用中。Host 改 EN，controller 改 RDY。還沒就緒就清 EN，或還沒停用完就設 EN，結果都是 undefined。
box off 10 20 190 70 "停用\nEN=0，RDY=0"
box up 560 20 190 70 "啟用中\nEN=1，RDY=0"
box on 560 210 190 70 "就緒\nEN=1，RDY=1" soft
box down 10 210 190 70 "停用中\nEN=0，RDY=1"
line 200 38 556 38 arrow accent
text 380 30 "Host 把 EN 設為 1" middle
line 560 74 204 74 arrow dash muted
text 380 94 "還沒就緒就清 EN：undefined" middle muted
line 655 90 655 206 arrow accent
text 645 144 "controller 把 RDY 設為 1\n期限看 CRTO" end
line 560 228 204 228 arrow accent
text 380 220 "Host 把 EN 清成 0" middle
line 200 264 556 264 arrow dash muted
text 380 284 "還沒停用完就設 EN：undefined" middle muted
line 105 210 105 94 arrow accent
text 115 144 "controller 把 RDY 清成 0\n期限看 CAP.TO" start
caption 實線是正常的轉移，虛線是 Figure 41 列為 undefined 的兩種操作。
```

EN 是要求，RDY 是回報。Host 寫了 EN 之後，要等 RDY 跟上，才能做下一步。假設 CAP.TO=1Eh，停用最多等 30×500 ms=15 s；超過還沒變成 0，就去看 CFS，見 [[Q6]]。

### RDY=0 之後，舊命令怎麼算

EN 從 1 變成 0，就是 Controller Reset。controller 會停止處理還沒完成的命令、刪除所有 I/O queue，並把 Admin Queue 的指標歸零。

- **還沒收到 CQE 的命令**：Host 讀到 RDY=0，這些命令就不再算 outstanding，controller 也不可能再處理它們（§3.4.5）。不必一筆一筆等 CQE，但也不能當成「完全沒執行」。重送之前要考慮什麼，見 [[Q115]]。
- **重設前已經在 I/O CQ 貼出 CQE 的命令**：controller 必須確保結果不受這次重設影響，例如不能遺失資料。

### 兩種特殊情況

- **啟用一直沒完成**：這時 EN=1、RDY=0，正好落在圖中上方的虛線，直接清 EN 的結果沒有保證。先讀 CFS，再決定用哪一種重設。
- **NVM Subsystem Shutdown 正在進行或已經完成**（CSTS.ST=1，SHST=01b 或 10b）：把 EN 設為 1 只會改變欄位的值，RDY 不會變成 1。要先做 NVM Subsystem Reset。

重設期間，CSTS 的其他欄位可能短暫出現別的值，最後才停在重設後的值（Figure 42 的註 1）。所以要持續讀到 RDY 真的變成 0，不要用中途的一次讀值下結論。

=== 5
zh: RDY=0 時，可以送命令或寫 Doorbell 嗎？
en: May the host send commands or write doorbells while RDY=0?
src: B §3.1.4 F41 63; B §3.1.4 F42 65; B §1.5.19 7; P §3.1.2 F5-6 10-11
--- zh
**不要。規格建議等 RDY=1 才提交命令，沒照做的結果是 undefined。**

可以先把命令寫進 SQ 的記憶體，因為在 PCIe 上，要寫了 SQ Tail Doorbell 才算提交。所以正確的做法是：記憶體先準備好，等 RDY=1，再寫 Doorbell。

太早送的命令可能完全沒有回應。這只表示送的時機不對，不能推論成 controller 不支援那個命令。
--- en
**No. The specification says commands should not be submitted until RDY=1; doing so anyway has undefined results.**

The host may fill the SQ slot in memory first, because on PCIe a command is submitted only when the SQ Tail Doorbell is written. Prepare memory, wait for RDY=1, then write the doorbell.

A command sent too early may get no response at all. That shows bad timing, not an unsupported command.
--- detail
不要。規格建議等 RDY=1 才提交命令，沒照做的結果是 undefined。可以先把命令寫進記憶體，但 SQ Tail Doorbell 要等到 RDY=1 才能寫。

### 寫了 Doorbell 才算提交

在 PCIe 這種用記憶體放 queue 的傳輸方式，§1.5.19 把「提交」定義為：寫 SQ Tail Doorbell，讓 Tail 越過放命令的那一格。照這個定義，RDY=0 時能做的事可以分開看：

| 動作 | RDY=0 時可以做嗎？ |
|---|---|
| 配置 queue 記憶體，把命令寫進 SQ 的格子 | 可以，這只是在寫 Host 自己的記憶體 |
| 讀 CAP、VS、CSTS | 可以，等 RDY 本來就要一直讀 CSTS |
| 寫 AQA、ASQ、ACQ 和 CC | 可以，但 AQA、ASQ、ACQ 要在 EN=0 時寫 |
| 寫 Admin SQ 的 Tail Doorbell | 不要，等於提前提交命令 |
| 寫 I/O queue 的 Doorbell | 不要。I/O queue 還沒建立，寫不存在的 Doorbell 結果也是 undefined |

### 為什麼收不到錯誤回覆

EN=0 時，controller 不處理命令，也不會貼 CQE。寫 Doorbell 又只是寫暫存器，本身沒有完成回報。所以太早送的命令可能石沉大海，Host 看不到任何錯誤。

除錯時，如果第一筆 Identify 沒有回應，先比對兩個時間：寫 Doorbell 是在 RDY 變成 1 之前還是之後。順序錯了，就先修順序，不要急著判定 controller 不支援 Identify。

=== 6 105 181 311
zh: CSTS.CFS=1 表示什麼？Host 要怎麼恢復？
en: What does CSTS.CFS=1 mean, and how does the host recover?
src: B §9.5 825-826; B §3.1.4 F42 65; B §3.9.5 134; B §5.2.2 F153 185; B §8.2.7 757; B §5.2.13.1.14 F243 255-256
--- zh
**CFS=1 表示 controller 發生嚴重錯誤，而且沒辦法用 CQE（完成項目）告訴 Host。** 它不會觸發中斷，所以命令逾時或錯誤一再發生時，Host 要主動讀 CSTS。

恢復順序：先做 Controller Reset；CFS 還是 1，才考慮 NVM Subsystem Reset（要 CAP.NSSRS=1，而且平台承受得了 PCIe link 中斷）。清掉之後，要重新初始化。

例外：Offline 的 secondary controller 本來就會 CFS=1，不是故障。
--- en
**CFS=1 means a serious controller error that could not be reported through a CQE.** It raises no interrupt, so the host reads CSTS when commands time out or errors keep repeating.

Recover with a Controller Reset first. If CFS stays 1, consider an NVM Subsystem Reset, provided CAP.NSSRS=1 and the platform can tolerate PCIe links going down. Then initialize the controller again.

One exception: an Offline secondary controller always reports CFS=1 and is not faulty.
--- detail
CFS（Controller Fatal Status）=1 表示 controller 發生嚴重錯誤，而且沒辦法用 CQE 告訴 Host。它不會觸發中斷，所以遇到命令逾時或錯誤一再發生時，Host 要主動讀 CSTS。

### 恢復的順序

```draw 760 560 | 恢復流程：命令逾時或錯誤重複發生時讀 CFS。CFS=0 照一般逾時處理；CFS=1 先做 Controller Reset。清掉就重新初始化；清不掉，而且支援 NVM Subsystem Reset、平台也承受得了，才做 NVM Subsystem Reset，否則交給平台處理。
box a 240 14 280 46 "命令逾時，或錯誤一再發生"
line 380 60 380 96 arrow
box b 240 100 280 46 "讀 CSTS.CFS"
line 520 123 576 123 arrow
text 548 114 "0" middle
box b2 580 94 170 58 "照一般逾時處理\n見 Q113"
line 380 146 380 196 arrow
text 392 176 "1" start
box c 240 200 280 60 "Controller Reset\n清除 CC.EN，等 RDY=0" soft
line 380 260 380 296 arrow
box d 240 300 280 46 "CFS 清掉了嗎？"
line 520 323 576 323 arrow
text 548 314 "清掉" middle
box d2 580 294 170 58 "重新初始化\n見 Q9"
line 380 346 380 396 arrow
text 392 376 "還是 1" start
box e 240 400 280 60 "CAP.NSSRS=1，而且平台\n承受得了 link 中斷？"
line 520 430 576 430 arrow
text 548 421 "是" middle
box e2 580 400 170 60 "NVM Subsystem Reset\n再重新初始化" soft
line 380 460 380 504 arrow
text 392 487 "否" start
box f 240 508 280 40 "交給平台或人工處理"
text 8 200 "先排除 Offline 的\nsecondary controller：\n它的 CFS 一定是 1，\n不是故障" start muted
caption 依 Base 2.4 §9.5 整理。最後一步「交給平台」是規格沒有再往下規定的部分。
```

NVM Subsystem Reset 可能讓 PCIe link 中斷，有些作業系統或 hypervisor 會因此當機。§9.5 明確建議，會受這種影響的 Host 不要用它來處理 CFS，包括採用 Firmware First 錯誤處理的作業系統。

### 哪些情況會看到 CFS=1

| 情況 | 規格的要求 | 來源 |
|---|---|---|
| 嚴重錯誤，無法透過 CQE 和 Host 溝通 | 可以設定（may） | §9.5 |
| 初始化期間偵測到嚴重錯誤 | CFS 的重設值就是 1 | Figure 42 |
| 回報了 Persistent Internal Error 事件 | 可以設定（may） | Figure 153 |
| 偵測到 Keep Alive Timeout | 必須設定（shall），同時要記一筆 Error Information | §3.9.5 |
| Secondary controller 處於 Offline | 必須設定（shall），這不是故障 | §8.2.7 |

最後一種要先排除。Offline 的 secondary controller 不能使用，除了 CSTS，其他暫存器的內容都沒有定義。

### CFS=1，卻找不到錯誤紀錄

這並不矛盾：CFS 就是用在「沒辦法正常回報」的時候。可以這樣收集線索：

1. 重設之前，先存下 CSTS、CC 的讀值，以及已經收到的 CQE。
2. 如果讀取本身失敗，拿到的值（例如全部是 1）不是真正的 CSTS，不能照位元解讀。
3. 恢復之後，支援 Persistent Event Log 的話，找 NVM Subsystem Hardware Error Event：代碼 09h 表示 CFS 曾經被設為 1，0Bh 表示就緒逾時。
4. 懷疑是 Keep Alive Timeout，就查 Error Information Log 有沒有 Keep Alive Timeout Expired。

CFS 變回 0，只表示這個嚴重狀態解除了。還要確認 RDY、Identify 和新建的 queue 都正常；之前沒收到 CQE 的命令，結果仍然不確定。

=== 8 174
zh: 停用、各種重設和關機，差在哪裡？
en: How do disable, the resets and shutdown differ?
src: B §3.7.1 120-122; B §3.7.2 122-123; B §3.7.3 124; B §3.6.1 114-115; B §9.1 825; B §3.1.4 F43 66; P §3.3 11
--- zh
**停用和 Controller Reset 是同一個動作，都是把 CC.EN 從 1 清成 0。Shutdown 則不是重設，而是斷電前的準備。**

| 動作 | 怎麼觸發 | 影響範圍 | 完成看什麼 |
|---|---|---|---|
| Queue Level Reset | Delete 後再 Create | 一個 I/O queue | 命令的 CQE |
| Controller Reset | CC.EN 1→0 | 一個 controller 的所有 queue | RDY=0 |
| NVM Subsystem Reset | NSSR 寫 4E564D65h | 整個 subsystem 或 domain | 恢復連線後看 NSSRO |
| Controller Shutdown | CC.SHN=01b 或 10b | 一個 controller | SHST=10b |
--- en
**Disabling and Controller Reset are the same action: clearing CC.EN from 1 to 0. Shutdown is not a reset; it prepares for power removal.**

| Action | Trigger | Scope | Done when |
|---|---|---|---|
| Queue Level Reset | Delete, then Create | One I/O queue | The commands' CQEs |
| Controller Reset | CC.EN 1→0 | All queues of one controller | RDY=0 |
| NVM Subsystem Reset | Write 4E564D65h to NSSR | The whole subsystem or a domain | NSSRO after reconnecting |
| Controller Shutdown | CC.SHN=01b or 10b | One controller | SHST=10b |
--- detail
停用和 Controller Reset 是同一個動作，都是把 CC.EN 從 1 清成 0。NVM Subsystem Reset 的範圍更大；Shutdown 則不是重設，而是斷電前的準備。

### 範圍一層包一層

```draw 760 336 | 重設範圍：Queue Level Reset 只影響一個 I/O queue；Controller Reset 影響一個 controller 的所有 queue；NVM Subsystem Reset 影響整個 subsystem，多 domain 時至少是一個 domain。
box s 10 10 740 316 "" 
text 28 38 "NVM subsystem" start strong
text 732 38 "NVM Subsystem Reset：這一整塊" end accent
box c1 34 60 440 244 "" soft
text 52 88 "Controller 1" start strong
text 456 88 "Controller Reset：這一塊" end accent
box q0 54 112 120 60 "Admin\nSQ／CQ"
box q1 190 112 120 60 "I/O queue 1"
box q2 326 112 130 60 "I/O queue 2" accent
line 391 206 391 178 arrow accent
text 456 226 "Queue Level Reset：只有這一個" end accent
text 52 272 "PCIe 設定和 AQA、ASQ、ACQ 不受 Controller Reset 影響" start muted
box c2 498 60 230 244 ""
text 516 88 "Controller 2" start strong
text 516 124 "Controller 1 做\nController Reset 時，\n這裡照常運作" start muted
caption 有多個 domain 時，NVM Subsystem Reset 的範圍由實作決定：一個 domain，或全部 domain（§3.7.1）。
```

Controller Reset 只是 Controller Level Reset（CLR）的一種觸發方式。PCIe 的 Function Level Reset、Conventional Reset，以及 NVM Subsystem Reset，也會引發 CLR，而且清掉的東西更多，見 [[Q9]]。

### 一張表看完

| 動作 | 怎麼觸發 | 影響範圍 | 完成看什麼 | 接下來 |
|---|---|---|---|---|
| Queue Level Reset | 對同一個 I/O queue 先 Delete 再 Create | 指定的 queue | 每筆命令的 CQE | 重設 CQ 之前，先刪除使用它的 SQ |
| Controller Reset（停用） | CC.EN 從 1 清成 0 | 這個 controller 的所有 queue | RDY=0 | 重新設定並啟用 |
| PCIe 的 FLR、Conventional Reset | PCIe 機制 | 同上，再加上 PCI 暫存器和 AQA、ASQ、ACQ | 恢復存取後看 RDY | 從 PCI 設定重新來過 |
| NVM Subsystem Reset | NSSR 寫入 4E564D65h，也就是 ASCII 的「NVMe」 | 整個 subsystem，或至少一個 domain | 恢復連線後看 CSTS.NSSRO | 每個 controller 都要重新初始化 |
| Controller Shutdown | CC.SHN 寫 01b（正常）或 10b（緊急） | 這個 controller | SHST=10b 而且 ST=0 | 可以斷電；要再使用，見下面的說明 |

### 該用哪一個

- 只有一個 I/O queue 出問題：Queue Level Reset，其他 queue 可以繼續工作。
- Admin 命令嚴重出錯、刪除 queue 沒有回應，或 CFS=1：Controller Reset。
- Controller Reset 清不掉 CFS：評估 NVM Subsystem Reset，見 [[Q6]]。
- 準備斷電或進入 D3：走正常的 Shutdown 流程，不要用重設代替。

### 容易弄錯的三件事

- **關機完成後，不能直接送命令。** SHST=10b 之後要再用這個 controller，如果 EN 還是 1，必須先重設，再重新啟用；沒有重設就送命令，行為是 undefined。
- **SHN 和 EN 可以在同一次寫入裡改變。** 如果這次寫入把 SHN 設成 01b，又把 EN 從 1 清成 0，重設和關機兩件事都會發生。
- **NVM Subsystem Shutdown 期間，清除 EN 不一定會重設。** 它正在進行或已經完成，而且 CAP.NSSES=0 時，清除 EN 不會引發 CLR。

=== 9 21 178
zh: Controller Reset 之後，什麼還在、什麼要重做？
en: What survives a Controller Reset, and what must be rebuilt?
src: B §3.7.2 122-123; B §3.7.4 124; B §3.1.4 F41 63; B §4.2.4 156-157; B §4.4 F126-127 167-168; B §5.2.30 F466 458-459; P §3.3 11
--- zh
**AQA、ASQ、ACQ 的值還在，但 Admin Queue 已經清空，I/O queue 全部刪除，CC 也要重寫。**

重建順序：把 Admin CQ 的 Phase Tag 全部清成 0 → 重寫 CC → EN 設為 1、等 RDY=1 → 重設需要的 Feature → 先建 CQ，再建 SQ → 重新送出 AER（等待事件通知的命令）。

位址還在，不代表裡面的舊 CQE 有效。沒清 Phase Tag，Host 會把上一輪留下的 CQE 當成新命令的完成。
--- en
**AQA, ASQ and ACQ keep their values, but the Admin Queue is empty, every I/O queue is deleted and CC must be written again.**

Rebuild in this order: clear every Phase Tag in the Admin CQ → write CC → set EN=1 and wait for RDY=1 → set the features you need → create CQs, then SQs → submit the Asynchronous Event Requests again.

A preserved address does not make old CQEs valid. If the Phase Tags are not cleared, the host takes leftovers from before the reset for new completions.
--- detail
AQA、ASQ、ACQ 的值還在，但 Admin Queue 已經清空，I/O queue 全部刪除，CC 和多數 Feature 也回到重設後的值。位址還在，不代表裡面的舊 CQE 還有效。

### 逐項對照

| 項目 | Controller Reset 之後 | Host 要做什麼 |
|---|---|---|
| AQA、ASQ、ACQ | 保留 | 記憶體沒換的話，不必重寫 |
| Admin Queue 的頭尾指標 | 歸零，queue 是空的 | 把 Admin CQ 每個 entry 的 Phase Tag 清成 0 |
| CC | 不在保留清單裡，會重設 | 重新填 CSS、AMS、MPS、CRIME、IOSQES、IOCQES |
| I/O SQ、CQ | 全部刪除 | 重新建立，先 CQ 後 SQ |
| 沒完成的命令 | 停止處理，不會再有 CQE | 清掉追蹤紀錄；AER（事先送出、等事件發生才完成的命令）也要重新送 |
| Feature | 依各自的規則恢復，見下方 | 重設需要的 Feature，例如 Number of Queues |
| PCI 設定、MSI-X 暫存器 | 不受影響 | 不必重設 |
| PMR 暫存器、CMBMSC | 保留 | 不必重設 |

### 舊 CQE 為什麼會騙到 Host

假設 Admin CQ 有 4 格，重設前剛好寫滿一輪，每一格的 Phase Tag 都是 1。重設之後，controller 又從第 0 格開始，用 Phase Tag=1 表示新的完成：

```draw 760 232 | 比較重設後的 Admin CQ。沒清記憶體時，四格都是 Phase Tag 1 的舊 CQE，Host 立刻誤認第 0 格是新完成。全部清成 0 時，Host 會等到第 0 格變成 1。
text 8 66 "沒清記憶體" start strong
box a0 112 30 100 62 "舊 CQE\nPhase=1" accent
box a1 216 30 100 62 "舊 CQE\nPhase=1"
box a2 320 30 100 62 "舊 CQE\nPhase=1"
box a3 424 30 100 62 "舊 CQE\nPhase=1"
text 540 58 "第 0 格已經是 1，\nHost 誤以為新命令完成了" start accent
text 8 176 "全部清成 0" start strong
box b0 112 140 100 62 "空\nPhase=0" soft
box b1 216 140 100 62 "空\nPhase=0"
box b2 320 140 100 62 "空\nPhase=0"
box b3 424 140 100 62 "空\nPhase=0"
text 540 168 "第 0 格變成 1，\n才是真正的新完成" start
text 162 22 "第 0 格" middle muted
text 266 22 "第 1 格" middle muted
text 370 22 "第 2 格" middle muted
text 474 22 "第 3 格" middle muted
caption 4 格只是為了好畫。§3.7.4 要求 Host 在啟用前，把每個 entry 的 Phase Tag 初始化為 0。
```

### Feature 不是全部回到預設值

規則分三種，Figure 466 列出每個 Feature 屬於哪一種：

- **可以保存**（saveable）：恢復成保存過的值；沒有保存過，就用預設值。
- **不能保存，也不持續**：回到預設值。Number of Queues（07h）、Asynchronous Event Configuration（0Bh）和 Host Memory Buffer（0Dh）若不能保存，都屬於這一種。
- **不能保存，但標示為持續**：維持目前的值。

有多個 controller 的 subsystem 還要看範圍：只重設其中一個 controller，scope 比 controller 更大的 Feature（例如整個 namespace 或 NVM Set）不會跟著變，見 Figure 127。個別 Feature 另有規定時，以個別規定為準，更多例子見 [[Q67]]。

### 換一種重設，保留的東西就不同

| 項目 | Controller Reset | Function Level Reset | Conventional Reset、NVM Subsystem Reset |
|---|---|---|---|
| AQA、ASQ、ACQ | 保留 | 重設 | 重設 |
| PMR 暫存器 | 保留 | 重設 | 重設 |
| CMBMSC | 保留 | 保留 | 重設 |
| PCI 暫存器 | 不受影響 | 依 PCIe 規則重設 | 依 PCIe 規則重設 |

所以寫測試前，要先記錄這次用哪一種重設。只寫「reset 之後 ASQ 應該還在」，換成 FLR 就不成立。
