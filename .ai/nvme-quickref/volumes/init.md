slug: init
zh: 初始化、佇列與 PCIe
en: Initialization, Queues and PCIe
intro-zh: 開機後找不到碟、Doorbell 寫錯地方、沒有中斷，線索散在兩份規格的好幾張暫存器圖裡。這一冊練習先認出「這張圖是哪個介面的」，再看該看的欄位。
intro-en: A drive that does not come up, a doorbell written to the wrong place, an interrupt that never arrives: the clues are spread over register figures in two specifications. This volume practises telling which interface a figure belongs to before reading its fields.

=== init-01
zh: 已經看得到 PCIe 裝置，為什麼還不能開始讀寫？
en: The PCIe device is visible, so why can I/O not start yet?
--- zh
看得到裝置，只證明設定空間讀得到。要開始讀寫，還要打開記憶體存取、啟用 controller，再建好 queue。

照順序看三層：PCIe 的 CMD 和 BAR，NVMe 的 CAP、CC 和 CSTS，最後是 Identify 的回覆。前一層沒過，後一層的值就不能當真。

PCIe 的 CMD 和 NVMe 的 CC 都有「啟用」的意思，但不是同一個開關。
--- en
Seeing the device proves only that its configuration space can be read. Memory access, the controller and the queues still have to be set up.

Go through three layers in order: PCIe CMD and the BARs, then NVMe CAP, CC and CSTS, then an Identify reply. Until one layer is right, the next cannot be trusted.

PCIe CMD and NVMe CC both enable something, but they are different switches.
--- figures
P12 | MSE、BME | 能不能存取裝置的記憶體空間、裝置能不能主動存取 Host
P20 | BAR0 的位址 | NVMe 的暫存器放在哪裡
B36 | CAP 的各個能力欄位 | 設定之前，要先知道的限制
B41 63 | EN 和 queue 格式的欄位 | Host 選了什麼、有沒有要求啟用
B42 65 | RDY、CFS | controller 回報的狀態
--- explain
新的主機板上，工具已經列出這顆碟的廠商和型號，驅動卻停在「沒有裝置」。能讀到編號，到底代表走到哪一步？

```draw 760 240 | 三層由左到右。第一層是 PCIe 設定空間，看 CMD 和 BAR。第二層是 NVMe 暫存器，看 CAP、CC、CSTS。第三層是命令，看 Identify 的回覆和 queue。每一層都要前一層先完成。
box a 10 50 220 110 "① PCIe 設定空間\nCMD：MSE、BME\nBAR：暫存器在哪裡" soft
line 230 105 266 105 arrow
box b 270 50 220 110 "② NVMe 暫存器\nCAP → CC.EN\n→ CSTS.RDY" accent
line 490 105 526 105 arrow
box c 530 50 220 110 "③ NVMe 命令\nIdentify，\n再建立 I/O queue" soft
text 120 190 "PCIe Transport 的圖" middle muted
text 380 190 "Base 第 3 章的圖" middle muted
text 640 190 "Base 第 5 章的圖" middle muted
caption 依 PCIe Transport 1.4 §3.8 和 Base 2.4 §3.1.4 整理。
```

讀到廠商和型號，只用到 ① 的設定空間。打開 PCIe Transport 的 Figure 12，看 MSE：沒有設定，Host 就不能存取 BAR 指到的那塊空間，② 的暫存器讀出來就沒有意義。BME 也要設，不然裝置不能自己去 Host 的記憶體拿命令。

到了 ②，先從 Figure 36 知道能力，再看 Figure 41 裡 Host 寫了什麼，最後用 Figure 42 看 controller 的回應。CC 是 Host 的要求，CSTS 才是結果。

③ 才看得到 namespace 和容量。所以「看不到 namespace」要回頭查 ① 和 ②，不要先懷疑媒體。整個初始化的順序，見 [[Q2]] 和 [[Q334]]。
--- confuse
工具列得出型號，就表示 NVMe 已經啟用 | 那只用到 PCIe 設定空間
MSE 和 CC.EN 是同一件事 | 一個開記憶體存取，一個啟用 controller
CC.EN 設成 1，就是啟用完成 | 那是要求，要看 CSTS.RDY
暫存器全部讀出同一個怪值，是裝置壞了 | 先確認 MSE 和 BAR，可能根本沒有讀到裝置

=== init-02
zh: 要找某個 queue 的 Doorbell，得湊齊哪幾張圖？
en: Which figures are needed to find one queue's doorbell?
--- zh
要三個東西：BAR 給的起點、CAP.DSTRD 給的間隔，以及 queue 的編號。少一個，位址就是猜的。

BAR 看 PCIe Transport 的 Figure 20 和 21，間隔看 Base 的 Figure 36，排法看 PCIe Transport 的 Figure 5 和 6。

Figure 5 和 6 標題裡的 y 是 queue 的編號，不是 queue 裡第幾格。
--- en
Three things are needed: the start from the BARs, the spacing from CAP.DSTRD and the queue's number. Without one of them the address is a guess.

The BARs are in Figures 20 and 21 of the PCIe Transport, the spacing in Base Figure 36, and the arrangement in Figures 5 and 6 of the PCIe Transport.

The y in the titles of Figures 5 and 6 is the queue's number, not an entry inside the queue.
--- figures
P20 | 位址欄位，和最低幾個 bit | 起點的低半部；最低幾個 bit 是屬性，不是位址
P21 | 整個欄位 | 起點的高半部，只看 BAR0 會漏掉
B36 57 | DSTRD | 兩個 Doorbell 隔多遠
P5 | 標題的公式和 SQT | SQ 的 Doorbell 在哪裡、寫什麼
P6 11 | 標題的公式和 CQH | CQ 的 Doorbell 在哪裡、寫什麼
--- explain
追蹤紀錄裡有一筆寫入，想知道它是不是 queue 3 的 Doorbell。手上只有位址，沒有說明：

```draw 760 260 | 三個來源合成一個位址。BAR0 和 BAR1 給起點，DSTRD 給間隔，queue 編號決定第幾個。Doorbell 依 SQ0、CQ0、SQ1、CQ1 的順序交錯排列。
box a 10 20 200 60 "① BAR0、BAR1\n起點" soft
box b 280 20 200 60 "② CAP.DSTRD\n間隔多遠" soft
box c 550 20 200 60 "③ queue 編號 y\n第幾個" soft
line 110 80 110 126 arrow
line 380 80 380 126 arrow
line 650 80 650 126 arrow
box d0 10 130 110 50 "SQ0 tail"
box d1 124 130 110 50 "CQ0 head"
box d2 238 130 110 50 "SQ1 tail"
box d3 352 130 110 50 "CQ1 head"
box d4 466 130 110 50 "……"
box d5 580 130 170 50 "SQy tail、CQy head" accent
text 380 214 "SQ 和 CQ 交錯排列，queue 0 是 Admin queue" middle muted
caption 依 PCIe Transport 1.4 Figure 5、Figure 6 和 Base 2.4 Figure 36 整理。
```

① 要把兩張圖一起看。Figure 20 的低位幾個 bit 說明這個 BAR 的類型，不能當成位址的一部分；Figure 21 補上高半部。只保存 BAR0 的工具，會把 Doorbell 算到完全不同的地方。

② 的 DSTRD 是 controller 回報的，不能假設間隔固定。③ 用在 Figure 5 和 6 的標題上，公式裡 SQ 和 CQ 只差一格，所以算錯一格，就會寫到另一個 Doorbell。

位址對了，再看欄位：SQT 是 SQ 的新 tail，CQH 是 CQ 的新 head，兩個都是編號，不是位址。什麼時候該寫，見 [[Q22]] 和 [[Q24]]。
--- confuse
BAR0 的內容就是起始位址 | 最低幾個 bit 是屬性，而且還要 BAR1
Doorbell 的間隔都一樣 | 要看 DSTRD，不同裝置可能不同
y 是 queue 裡的第幾格 | y 是 queue 的編號
Doorbell 讀回來可以檢查上次寫了什麼 | Host 不該讀它，讀到的值由廠商決定

=== init-03
zh: CSTS.RDY 已經是 1，為什麼還是不能說媒體準備好了？
en: CSTS.RDY is 1, so why is the media not necessarily ready?
--- zh
要看 CC.CRIME 選了哪一種模式。選了「不等媒體」的那一種，RDY=1 只代表可以處理不需要媒體的命令。

先看 CC 的 CRIME，再看 CSTS 的 RDY，等待時間看 CRTO 的兩個欄位。某個 namespace 好了沒有，看 Identify 的 NRDY。

CFS=0 只表示沒有嚴重錯誤，不能拿來證明媒體已經好了。
--- en
It depends on the mode chosen in CC.CRIME. In the mode that does not wait for media, RDY=1 means only that commands without media access can run.

Read CRIME in CC first, then RDY in CSTS, and the two waiting times in CRTO. Whether one namespace is ready is in NRDY of Identify.

CFS=0 says only that there is no fatal error. It does not prove that the media is ready.
--- figures
B41 | CRIME、EN | Host 選了哪一種 ready 模式
B42 65 | RDY、CFS | controller 的狀態，意思要配合 CRIME
B57 | CRIMT、CRWMT | 兩種模式各要等多久
B346 394 | NSTAT 的 NRDY | 這一個 namespace 好了沒有
--- explain
自動測試在 RDY 變成 1 的那一刻開始讀寫，有時成功，有時得到 Namespace Not Ready。測試人員說裝置不穩定。問題可能只是少看了一張圖：

```draw 760 250 | 時間軸。EN 設為 1 之後，CRIME 為 1 時，RDY 較早變成 1，這時只能執行不需要媒體的命令；之後媒體才準備好。CRIME 為 0 時，RDY 等到媒體準備好才變成 1。
text 10 64 "① CRIME=1" start strong
line 130 60 740 60 arrow
box a1 250 36 240 48 "③ 不需要媒體的命令可以送" soft
box a2 494 36 236 48 "④ 需要媒體的命令也可以送" accent
text 250 24 "RDY=1" middle accent
line 250 30 250 90 accent
text 10 164 "② CRIME=0" start strong
line 130 160 740 160 arrow
box b1 494 136 236 48 "兩種命令都可以送" accent
text 494 124 "RDY=1" middle accent
line 494 130 494 190 accent
text 136 110 "EN 設成 1" start muted
text 250 214 "CRIMT 管這一段" middle muted
text 494 214 "CRWMT 管這一段" middle muted
caption 依 Base 2.4 Figure 41、Figure 42 和 Figure 57 整理，時間只是示意。
```

同樣是 RDY=1，① 和 ② 的意思不同。所以讀 Figure 42 之前，要先回 Figure 41 看 CRIME。

Figure 57 有兩個時間。CRIMT 說明最久多久可以到 ③，CRWMT 說明最久多久可以到 ④。測試要用需要媒體的命令，就要等到 ④，不能用 CRIMT 當作期限。

想確認單一 namespace，看 Figure 346 的 NSTAT。NRDY 是 1，這個 namespace 才準備好。兩種模式的差別，見 [[Q3]]。
--- confuse
RDY=1 就是全部都好了 | 要先看 CRIME
CRIMT 和 CRWMT 是實際花的時間 | 是最久要等多久
CFS=0 表示一切正常 | 只表示沒有回報嚴重錯誤
一個 namespace 好了，其他的也好了 | NRDY 是每個 namespace 各自的

=== init-04
zh: 裝置支援四個 lane，現在為什麼只跑兩個？
en: The device supports four lanes. Why is it running on two?
--- zh
「支援幾個」和「現在用幾個」是兩張不同的表。目前的寬度和速度要看 PCI Express Link Status。

打開 PCIe Transport 的 Figure 55：NLW 是目前的寬度，CLS 是目前的速度。能力的上限在 Link Capabilities。

這兩個欄位能說明現況，不能說明原因。插槽、主機板或上游的連接埠都可能是限制。
--- en
What is supported and what is in use are two different tables. The present width and speed are in PCI Express Link Status.

In Figure 55 of the PCIe Transport, NLW is the present width and CLS the present speed. The limits are in Link Capabilities.

These fields describe the state, not its cause. The slot, the board or the upstream port may be the limit.
--- figures
P §3.8.5.6 28-29 | 最大速度和最大寬度 | 這個裝置最多可以做到什麼
P55 | NLW | 現在協商出來的寬度
P55 | CLS | 現在的速度，是代碼，要對照速度表
--- explain
新批次的碟循序讀取只有一半的速度。型錄寫四個 lane，能力欄位也說支援四個。先別懷疑韌體，看看 link 現在的樣子：

```draw 760 220 | 兩張表的對照。能力表說最多四個 lane。狀態表說現在兩個 lane。兩者不矛盾，原因要到整條路徑上去找。
box a 10 40 230 80 "① Link Capabilities\n最多可以四個 lane" soft
box b 270 40 230 80 "② Link Status\n現在是兩個 lane" accent
box c 530 40 220 80 "③ 另一端和插槽\n能力是多少？"
line 240 80 266 80 muted
line 500 80 526 80 arrow
text 125 152 "不會變" middle muted
text 385 152 "每次協商可能不同" middle muted
text 640 152 "原因要到這裡找" middle muted
caption 依 PCIe Transport 1.4 §3.8.5 整理。
```

① 和 ② 不同，並不矛盾：一個是上限，一個是結果。看到 ② 比較小，就知道傳輸的上限已經變低，效能減半有了合理的解釋。

可是 ② 說不出是誰造成的。要到 ③，比對另一端的能力、插槽的接線，或換一個插槽再看一次。

CLS 是代碼，不是速度的數值，要對照規格裡的速度表才知道意思。**寬度和速度都正常，效能還是不好，才往 NVMe 這一層找。**
--- confuse
能力欄位說支援，就一定會用到 | 實際結果要看 Link Status
NLW 變小，就是裝置壞了 | 插槽、主機板或上游都可能是限制
CLS 的數字就是速度 | 它是代碼，要查表
這些欄位可以用 Identify 讀到 | 它們在 PCIe 設定空間

=== init-05
zh: 命令已經完成了，為什麼沒有中斷？
en: The command has completed, so why is there no interrupt?
--- zh
完成和通知是兩件事。CQE 已經在記憶體裡，就表示命令做完了；中斷沒來，要查 MSI-X 的設定。

順序是：CQ 用哪一個 vector，Figure 44 的整體開關，table 裡那個 vector 的遮罩，最後看 PBA 有沒有等著送的中斷。

整體的遮罩解除，不代表每個 vector 的遮罩也解除。
--- en
Completion and notification are two things. A CQE in memory means that the command is done. A missing interrupt is a matter of the MSI-X settings.

The order is: which vector the CQ uses, the function-wide switches in Figure 44, the mask of that vector in the table, and then the pending bits in the PBA.

Clearing the function mask does not clear the masks of the single vectors.
--- figures
P44 | MXE、FM、TS | MSI-X 有沒有啟用、是不是整個被遮住、有幾個 vector
P45 | TO、TBIR | vector 的表格放在哪一個 BAR 的哪裡
P46 | PBAO、PBIR | 等著送的中斷記在哪裡
B543 | TIME、THR | 中斷會不會被合併，晚一點才送
--- explain
Host 自己去看 CQ，發現新的 CQE，Status 也是成功，中斷處理程式卻沒有執行。該查媒體、命令，還是中斷？

```draw 760 250 | 從 CQE 到中斷處理程式要過四關：CQ 有沒有啟用中斷和用哪個 vector，MSI-X 整體有沒有啟用或被遮住，該 vector 有沒有被遮住，是否被合併延後。任何一關擋住都不會有中斷。
box a 10 50 150 90 "CQE 已經\n寫好" soft
line 160 95 186 95 arrow
box b 190 50 130 90 "① CQ 用\n哪個 vector"
line 320 95 346 95 arrow
box c 350 50 130 90 "② MXE、FM\n整體開關"
line 480 95 506 95 arrow
box d 510 50 110 90 "③ 這個\nvector\n的遮罩" accent
line 620 95 646 95 arrow
box e 650 50 100 90 "中斷\n處理程式" soft
text 415 176 "被 ② 或 ③ 遮住時，PBA 會記下還沒送的中斷" middle muted
text 415 204 "都沒有遮住，再看是不是合併（Interrupt Coalescing）" middle muted
caption 依 PCIe Transport 1.4 §3.8.4 和 Base 2.4 Figure 543 整理。
```

命令成功，就不用查媒體。從 ① 開始：建立 CQ 的時候指定了哪一個 vector？再看 Figure 44，TS 說明 vector 有幾個，指定的編號有沒有超出範圍。

② 的 FM 管全部，③ 的遮罩在 table 裡，每個 vector 各有一個。**只看 Figure 44 會漏掉 ③**，因為它不在這張圖上，要先用 Figure 45 找到 table。

被遮住的中斷會記在 PBA，用 Figure 46 找到它的位置。遮罩都沒有問題，才考慮中斷合併。觀念見 [[Q291]] 和 [[Q296]]。
--- confuse
沒有中斷，就是命令沒有完成 | 先看 CQ，CQE 可能早就寫好了
FM 是 0，每個 vector 就都打開了 | 每個 vector 還有自己的遮罩
TS 就是 queue 的數量 | 是 MSI-X table 的大小，幾個 queue 可以共用 vector
中斷被遮住就永遠不見了 | PBA 會記住，解除遮罩後可以再送

=== init-06
zh: 紀錄寫著 AER，是 PCIe 的錯誤，還是 NVMe 的事件？
en: The trace says AER. Is it a PCIe error or an NVMe event?
--- zh
兩個都有可能，縮寫剛好一樣。PCIe 的 AER 是錯誤回報的暫存器，NVMe 的 AER 是等待事件的命令。

看資料來自哪裡：PCIe Transport 的 Figure 60 和 63 是狀態位元，Base 的 CQE 才會帶著命令編號。

PCIe 的狀態位元沒有人清除，就會一直是 1。讀到兩次 1，不代表發生了兩次。
--- en
It may be either, since the abbreviation is the same. In PCIe, AER is a set of error registers. In NVMe, it is a command that waits for an event.

See where the data comes from. Figures 60 and 63 of the PCIe Transport hold status bits, while a CQE in the Base specification carries a command identifier.

A PCIe status bit stays at 1 until it is cleared. Reading 1 twice does not mean that it happened twice.
--- figures
P60 | 各個錯誤的狀態位元 | 不能自動更正的錯誤
P63 | 各個錯誤的狀態位元 | 已經更正的錯誤，例如重送逾時
B99 | CID 和 Status | NVMe 的 AER 完成時，也是一筆普通的 CQE
B §5.2.2 183-190 | 完成時的 Dword 0 | 事件的種類，和要讀哪一份 log
--- explain
兩個團隊看同一份紀錄開會。硬體的人說「AER 兩次，link 有問題」，韌體的人說「AER 本來就會一直在」。他們講的不是同一個東西：

```draw 760 240 | 左邊是 PCIe Advanced Error Reporting，是暫存器的狀態位元，描述 link 和封包的錯誤。右邊是 NVMe Asynchronous Event Request，是一筆命令，完成時帶事件種類。兩者沒有對應關係。
box a 10 30 350 100 "① PCIe Advanced Error Reporting\n設定空間的狀態位元\n說明 link 和封包的錯誤" soft
box b 400 30 350 100 "② NVMe Asynchronous Event Request\n一筆 Admin 命令\n完成時說明發生什麼事件" accent
text 185 162 "沒有次數，也沒有 CID" middle muted
text 575 162 "有 SQID、CID 和事件種類" middle muted
line 364 80 396 80 dash
text 380 206 "時間接近可以互相參考，但一邊不能證明另一邊" middle
caption 依 PCIe Transport 1.4 §3.8.6 和 Base 2.4 §5.2.2 整理。
```

① 的 Figure 60 和 63 長得很像，差別在嚴重程度：一張是不能自動更正的，一張是已經更正的。每個 bit 是一種錯誤，只說「發生過」，沒有說幾次，也沒有說是哪一筆命令。

② 是 Host 先送出去等著的命令，有事件才會完成。它完成時，看 Dword 0 的事件種類，再去讀對應的 log，見 [[Q82]] 和 [[Q83]]。

要把兩邊連起來，需要各自的時間和完整紀錄。寫報告時，把全名寫出來，就不會再吵一次。
--- confuse
AER 在兩份規格裡是同一件事 | 一個是錯誤暫存器，一個是等事件的命令
狀態位元兩次都是 1，就是發生兩次 | 沒有清除就會一直是 1
PCIe 的錯誤可以查出是哪一筆命令 | 它沒有 SQID 和 CID
NVMe 的 AER 一直沒有完成，是逾時 | 沒有事件時，它本來就會一直等

=== figures
B34 | 整塊記憶體映射的總覽：每個暫存器在哪裡、多大，Doorbell 從哪裡開始。迷路時先看這一張。 | The overview of the memory map: where each property is, how large it is and where the doorbells begin. Start here when lost.
B43 | 看寫入什麼值才會觸發整個 NVM subsystem 的重設。讀回來固定是 0，不能用來確認有沒有寫過。 | Shows which value triggers an NVM subsystem reset. It always reads as 0, so it cannot confirm an earlier write.
B44 | Admin queue 的兩個長度。兩個都要填，留著 0 去啟用，結果沒有定義。 | The two sizes of the Admin queue. Both have to be set. Enabling with 0 in either has an undefined result.
B45 | Admin SQ 放在 Host 記憶體的哪裡。看對齊的要求，它跟 CC 選的頁大小有關。 | Where the Admin SQ lies in host memory. Check the alignment, which depends on the page size chosen in CC.
B46 | Admin CQ 放在哪裡。旁邊的文字也說明它固定使用第一個中斷 vector。 | Where the Admin CQ lies. The text also says that it always uses the first interrupt vector.
