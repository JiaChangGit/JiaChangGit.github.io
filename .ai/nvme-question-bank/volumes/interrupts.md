slug: interrupts
zh: 中斷：controller 怎麼提醒 Host 來看結果
en: Interrupts: how the controller calls the host to look
intro-zh: controller 寫好 CQE 之後，用中斷提醒 Host 來看。中斷只是提醒，結果永遠在 CQ 裡。這一冊每題用一張圖，說明提醒怎麼送、怎麼擋住，以及提醒和結果對不起來時要看哪裡。
intro-en: After writing a CQE, the controller uses an interrupt to call the host. The interrupt is only a reminder; the result is always in the CQ. Each question here has one figure, showing how the reminder is sent, how it is held back, and where to look when reminder and result do not match.

=== 286 287
zh: 每個 CQ 一定要有自己的中斷嗎？可以共用嗎？
en: Must every CQ have its own interrupt, or can one be shared?
--- zh
可以共用。建立 CQ 時用 IV 指定它用哪一個 vector，好幾個 CQ 可以指定同一個。使用 MSI-X 時，規格建議每個 CQ 各用一個。

共用時，中斷只說明「這幾個 CQ 裡可能有新結果」，Host 要每個都看一遍。

IV 說明用哪一個，IEN 說明要不要用。IEN 是 0 時，這個 CQ 有新結果也不會發中斷。
--- en
It can be shared. When a CQ is created, IV names its vector, and several CQs may name the same one. With MSI-X the specification recommends one vector per CQ.

When shared, an interrupt says only that one of these CQs may have something new, so the host looks at all of them.

IV says which vector, and IEN says whether to use it. With IEN at 0, new results in this CQ raise no interrupt.
--- answer
可以共用。建立 CQ 時用 IV 指定它用哪一個 vector，好幾個 CQ 可以指定同一個。使用 MSI-X 時，規格建議每個 CQ 各用一個。共用時，中斷只說明「這幾個 CQ 裡可能有新結果」，Host 要每個都看一遍。

IV 說明用哪一個，IEN 說明要不要用。IEN 是 0 時，這個 CQ 有新結果也不會發中斷。
--- figures
B §5.3.1 F573 528 | IV 和 IEN 欄位 | 建立 CQ 時，怎麼指定中斷
P §3.2 F7 11 | IV 欄位 | 可以填的範圍，不同中斷方式的限制
P §3.5 13 | 第二段 | 四種中斷方式，建議用 MSI-X
P §3.8.4 24 | 表格下面的 Note | 建議每個 CQ 各用一個 vector
--- explain
系統有 64 個 CPU 核心、64 個 CQ，中斷卻全部落在同一個核心上，那個核心一直滿載。先看這些 CQ 指定了哪個 vector。把 vector 想成門鈴，每個 CQ 是一間房間，按哪一個門鈴，在建立 CQ 的時候就決定了：

```draw 760 296 | 左邊各用一個 vector，三個 CQ 對應三個 vector，中斷一到就知道是哪個 CQ。右邊共用，三個 CQ 都用同一個 vector，Host 收到中斷後要檢查三個 CQ。
text 180 24 "① 各用一個" middle
box a1 10 44 100 46 "CQ 1"
box a2 10 114 100 46 "CQ 2" accent
box a3 10 184 100 46 "CQ 3"
box v1 160 44 90 46 "vector 1"
box v2 160 114 90 46 "vector 2" soft
box v3 160 184 90 46 "vector 3"
line 110 67 156 67 arrow muted
line 110 137 156 137 arrow accent
line 110 207 156 207 arrow muted
line 250 137 280 137 arrow accent
text 286 132 "直接知道\n是 CQ 2" start accent
line 390 20 390 270 dash muted
text 570 24 "② 共用一個" middle
box b1 410 44 100 46 "CQ 1"
box b2 410 114 100 46 "CQ 2" accent
box b3 410 184 100 46 "CQ 3"
box w 560 114 90 46 "vector 1" soft
line 510 67 556 122 arrow muted
line 510 137 556 137 arrow accent
line 510 207 556 152 arrow muted
text 650 196 "三個都看一遍，\n才知道是 CQ 2" middle accent
text 180 270 "看一個 CQ 就好" middle muted
text 570 270 "多花時間檢查" middle muted
caption 依 PCIe Transport 1.4 §3.5 的說明繪製。
```

① 各用一個時，門鈴一響就知道是哪一間。每個 vector 還可以交給不同的 CPU 處理，多個 queue 才能真的同時工作。

② 共用時，門鈴只說「有人找」。Host 要逐一檢查所有使用這個 vector 的 CQ，才不會漏掉。CQ 越多，白看的次數也越多。

選哪一種，要看 vector 夠不夠。MSI-X 最多可以有兩千多個，通常夠用。MSI 最多 32 個。舊式的接腳中斷和單一 MSI 只有一個，這時 IV 必須填 0，所有 CQ 都共用。

Admin CQ 沒有建立命令可以指定，規格直接規定它用 vector 0。I/O CQ 也可以指定 vector 0，只是這樣管理命令和資料讀寫的提醒就混在一起了。
--- confuse
中斷會告訴 Host 哪一筆命令完成 | 它最多說明是哪個 vector，要看 CQE 才知道是哪一筆
IV 超過 controller 支援的數量，會自動改用別的 | controller 應該用 Invalid Interrupt Vector 拒絕
每個 SQ 可以指定自己的 vector | 中斷跟著 CQ，共用 CQ 的 SQ 就共用中斷
IEN 是 0，controller 就不寫 CQE | 照樣會寫，只是不提醒

=== 291 292
zh: 把中斷遮起來的時候，有新結果會漏掉嗎？
en: While an interrupt is masked, can new results be missed?
--- zh
不會。遮蔽只擋住提醒，controller 照樣把 CQE 寫進 CQ。MSI-X 會把欠著的提醒記在 Pending 位元，解除遮蔽後再送出。

遮蔽的用意是讓 Host 專心處理，不要一直被打斷。

欠著的只有一個位元，不是次數。遮蔽期間完成十筆，解除後也可能只有一次中斷，所以 Host 要把 CQ 看到沒有新結果為止。
--- en
No. Masking holds back only the reminder. The controller still writes each CQE to the CQ. With MSI-X it records the owed reminder in a pending bit and sends it once the mask is removed.

Masking lets the host work without being interrupted again and again.

What is owed is one bit, not a count. Ten completions while masked may bring a single interrupt afterwards, so the host reads the CQ until nothing new is left.
--- answer
不會。遮蔽只擋住提醒，controller 照樣把 CQE 寫進 CQ。MSI-X 會把欠著的提醒記在 Pending 位元，解除遮蔽後再送出。

欠著的只有一個位元，不是次數。遮蔽期間完成十筆，解除後也可能只有一次中斷，所以 Host 要把 CQ 看到沒有新結果為止。
--- figures
P §3.5.2 15 | When generating an MSI-X message 開頭的那段 | 發中斷前檢查哪兩個遮蔽，以及欠著時怎麼記
P §3.5.2 16 | 第一段 | 建議處理 CQ 時先遮蔽
P §3.8.4.2 F44 24-25 | FM 欄位 | 一次遮蔽全部和逐一遮蔽的關係
B §4.2.4 156 | 第一段 | Host 怎麼判斷 CQE 是不是新的
--- explain
程式在解除遮蔽之後，每收到一次中斷只處理一筆結果，跑久了就有命令一直等不到完成。問題不在遮蔽，而在處理的方式。看一段時間裡發生的事，上面是 CQ 的內容，下面是提醒：

```draw 760 306 | 時間由左到右。Host 遮蔽中斷後，controller 仍然寫入三筆 CQE，並把 Pending 設為 1。Host 解除遮蔽，controller 送出一次中斷，Host 讀完三筆。
text 10 64 "CQ 的內容" start
text 10 154 "Pending" start
text 10 234 "中斷" start
line 110 270 744 270 arrow muted
text 430 294 "時間" middle muted
line 170 26 170 266 dash accent
text 170 18 "① 遮蔽" middle
line 560 26 560 266 dash accent
text 560 18 "③ 解除遮蔽" middle
box c1 210 42 90 34 "CQE"
box c2 320 42 90 34 "CQE"
box c3 430 42 90 34 "CQE"
text 365 100 "② 照樣寫入" middle
box p0 114 134 130 30 "0"
box p1 248 134 308 30 "1，欠一次提醒" soft
box p2 564 134 178 30 "0"
text 365 234 "被擋住，沒有送出" middle muted
box i 570 214 80 34 "送出一次" accent
line 650 231 668 231 arrow accent
text 674 236 "④ 讀三筆" start accent
caption 依 PCIe Transport 1.4 §3.5.2 的 MSI-X 行為繪製。
```

① Host 開始處理一個 CQ 時，先遮蔽它的 vector。規格建議這樣做，避免收到多餘的中斷，或漏掉中斷。

② controller 不管遮蔽與否，命令完成就寫 CQE。它想發中斷卻被擋住，就把 Pending 設成 1。後面再完成幾筆，Pending 還是 1。

③ 解除遮蔽之後，Pending 是 1，controller 就把欠的那一次送出去。

④ Host 收到後，要把新的 CQE 全部讀完，不能只讀一筆。靠 Phase Tag 就能判斷讀到哪裡為止。

還有一個細節。MSI-X 有兩層遮蔽，一層管單一 vector，一層管整個 function。兩層都放開，中斷才會送出。改變整個 function 的遮蔽，不會動到單一 vector 的設定。

使用 MSI 時，擋的位置不一樣。INTM 在更前面就把中斷擋下來，所以 MSI 自己的 Pending 位元不會變成 1，不過解除之後 controller 仍然會補送。
--- confuse
遮蔽之後，controller 會停止完成命令 | 命令照常執行，CQE 照常寫入
遮蔽期間完成幾筆，解除後就有幾次中斷 | 可能只有一次
解除遮蔽後，欠的中斷已經沒有用處 | 它提醒 Host 再看一次 CQ，避免漏掉剛寫入的結果
看到 Pending 是 0，CQ 裡就沒有新結果 | 提醒可能還在合併等待，或這個 CQ 根本不用中斷

=== 290
zh: Interrupt Vector Configuration 可以用來關掉中斷嗎？
en: Can Interrupt Vector Configuration switch an interrupt off?
--- zh
不行。它的 CD 位元只決定這個 vector 要不要參加合併。設成 1 之後，中斷反而可能來得更多、更快。

想讓中斷不要來，有兩個地方。暫時擋住用 MSI-X 的遮蔽；完全不用中斷，在建立 CQ 時把 IEN 設成 0。

名稱裡有 Vector Configuration，容易以為什麼都能設，其實只有合併這一項。
--- en
No. Its CD bit decides only whether this vector takes part in coalescing. Setting it to 1 may even bring more and earlier interrupts.

There are two places to keep an interrupt away. To hold it back for a while, use the MSI-X mask. To do without it, set IEN to 0 when the CQ is created.

The name Vector Configuration suggests more than it offers. Coalescing is the only thing it sets.
--- answer
不行。它的 CD 位元只決定這個 vector 要不要參加合併，設成 1 之後，中斷反而可能來得更多、更快。

想讓中斷不要來，有兩個地方。暫時擋住用 MSI-X 的遮蔽；完全不用中斷，在建立 CQ 時把 IEN 設成 0，改成自己定期讀 CQ。
--- figures
B §5.2.30.2.2 F544 515 | CD 和 IV 欄位 | 這個 Feature 只有一個設定
B §5.2.30.2.1 F543 514-515 | TIME 和 THR 欄位 | 合併的條件在另一個 Feature
P §3.5.2 15-16 | MSI-X 的遮蔽 | 真正擋住中斷的地方
B §5.3.1 F573 528 | IEN 欄位 | 整個 CQ 要不要使用中斷
--- explain
想讓某個 queue 安靜一點，把它的 CD 設成 1，中斷反而變多了。CD 關掉的是合併，不是中斷。一個中斷從產生到送達，會經過三個開關，每個開關由不同的地方控制：

```draw 760 300 | CQE 寫入後依序經過三個開關。IEN 決定這個 CQ 用不用中斷；合併決定要不要等幾筆再一起發，CD 可以讓某個 vector 跳過等待；遮蔽決定現在能不能送出。全部通過才到達 Host。
box q 10 110 90 60 "寫入\nCQE"
line 100 140 126 140 arrow
box a 130 90 160 100 "① IEN\n這個 CQ\n用不用中斷"
line 290 140 316 140 arrow
box b 320 90 170 100 "② 合併\n要不要等幾筆\n再一起發" accent
line 490 140 516 140 arrow
box c 520 90 130 100 "③ 遮蔽\n現在能不能送"
line 650 140 676 140 arrow
box h 680 110 70 60 "Host" soft
line 305 140 305 50 accent
line 305 50 505 50 accent
line 505 50 505 134 arrow accent
text 405 40 "CD=1，跳過等待" middle accent
text 210 216 "建立 CQ 時決定" middle muted
text 405 216 "Feature 設定" middle muted
text 585 216 "MSI-X 的表" middle muted
text 405 268 "Interrupt Vector Configuration 只管中間這一格" middle
caption 依 Base 2.4 §5.2.30.2、§5.3.1 和 PCIe Transport 1.4 §3.5 整理。順序是為了方便說明。
```

① IEN 在建立 CQ 時就定了，之後不能改。設成 0 的 CQ 從來不發中斷，Host 要自己定期去看，這種做法叫 polling。

② 合併要等多久、等幾筆，由 Interrupt Coalescing 設定，整個 controller 共用。Interrupt Vector Configuration 只做一件事，就是用 CD 讓某個 vector 不參加。對延遲要求高的 CQ 適合這樣設。

③ 遮蔽隨時可以開關，適合處理 CQ 的那一小段時間（[[Q291]]）。

設定 CD 之前，這個 vector 必須已經有 I/O CQ 在使用，否則 controller 應該回 Invalid Field in Command。Admin CQ 的中斷本來就不合併，所以不需要設定。
--- confuse
CD 的 D 是 Disable，所以是關閉中斷 | 關閉的是合併，全名是 Coalescing Disable
CD 設成 1 可以減少中斷次數 | 剛好相反，不合併通常會更多次
中斷太多，就把 vector 遮起來不管 | 遮蔽期間要自己讀 CQ，否則結果會一直放著
不使用中斷的 CQ 沒有用處 | 用 polling 的 Host 會刻意這樣設，換取較低的延遲

=== 364
zh: 不用中斷、改用 polling，什麼時候比較好？
en: When is polling better than interrupts?
--- zh
命令很快就完成、而且一直有新命令的時候。Host 自己不停地看 CQ，省掉等待中斷和切換工作的時間。

代價是 CPU 一直在忙，就算沒有新結果也一樣。命令不多的時候，用中斷比較划算。

做法是建立 CQ 時把 IEN 設成 0。controller 照常寫 CQE，只是不會提醒。
--- en
When commands finish very quickly and keep coming. The host looks at the CQ itself and saves the time of waiting for an interrupt and switching tasks.

The price is a CPU that is always busy, even when nothing is new. With few commands, interrupts are the better deal.

To do it, create the CQ with IEN set to 0. The controller writes each CQE as usual but sends no reminder.
--- answer
命令很快就完成、而且一直有新命令的時候，polling 的延遲比較低，因為省掉了中斷送達和切換工作的時間。代價是 CPU 要一直看 CQ，沒有新結果時也在忙，所以命令不多時用中斷比較划算。

做法是建立 CQ 時把 IEN 設成 0。controller 照常寫 CQE，Host 靠 Phase Tag 判斷有沒有新結果。什麼時候該用哪一種，規格沒有規定，這是實務上的選擇。
--- figures
B §5.3.1 F573 528 | IEN 欄位 | 建立 CQ 時決定要不要用中斷
B §4.2.4 155-156 | Phase Tag 的規則 | 沒有中斷時，怎麼知道有新結果
P §3.5 13 | 第二、三段 | 中斷和合併各自的取捨
--- explain
一張交易系統的 SSD，讀取本身只要十幾微秒，應用程式量到的延遲卻多了一倍。多出來的時間花在「被叫醒」。把兩種做法放在同一條時間軸上：

```draw 760 250 | 兩條時間軸。用中斷：命令完成後，經過中斷送達、切換工作，Host 才處理。用 polling：Host 一直在看，命令完成就立刻處理。
text 10 52 "① 用中斷" start strong
box a1 110 30 220 40 "CPU 去做別的事" dash
line 330 20 330 180 dash accent
text 330 204 "寫好 CQE" middle accent
box a2 334 30 100 40 "中斷送達"
box a3 438 30 110 40 "切換工作"
box a4 552 30 100 40 "處理結果" soft
text 10 142 "② polling" start strong
box b1 110 120 220 40 "CPU 一直看 CQ"
box b2 334 120 100 40 "處理結果" soft
text 450 146 "省下中間的時間，\nCPU 卻一直不能休息" start muted
caption 示意圖，長度不代表實際時間。
```

① 的 CPU 在等待時可以做別的事，命令少的時候最省。② 沒有等待的時間，但 CPU 完全被占住，命令少的時候就是浪費。

所以常見的做法是混合使用。延遲要求高的 queue 用 ②，其他的 queue 用 ①；這也是 IEN 放在每個 CQ 裡、而不是整個 controller 共用的好處。

用 ② 時有兩件事要注意。Host 仍然要更新 CQ Head Doorbell，不然 CQ 會滿（[[Q28]]）。Admin Queue 的命令不多，還有等待事件的 AER，通常維持用中斷。
--- confuse
IEN 是 0，命令就不會完成 | CQE 照樣會寫進 CQ，只是沒有提醒
polling 一定比較快 | 命令很少或本身就很慢時，省下的時間不明顯，CPU 卻一直在忙
一個 controller 只能選一種 | 每個 CQ 分開設定，可以混用
polling 就不用寫 CQ Doorbell | 還是要寫，controller 才知道哪些格子可以再用

=== 293 294 295
zh: 想換 vector、刪除 CQ，或重設之後，中斷要怎麼處理？
en: What happens to interrupts when a vector is changed, a CQ deleted or the controller reset?
--- zh
CQ 用哪個 vector，建立之後就不能改，要換就得刪掉重建。沒有其他 CQ 使用這個 vector 了，才可以收回它。

Controller Reset 會刪除所有 I/O CQ，但 MSI-X 的表屬於 PCI 暫存器，會保留。FLR 和 Conventional Reset 則兩邊都要重新設定。

合併的設定也不能忘。它的預設是不合併，沒有保存的話，重設後要再設一次。
--- en
The vector of a CQ is fixed at creation. To change it, delete the CQ and create it again. A vector may be taken back once no other CQ uses it.

A Controller Reset deletes every I/O CQ, but the MSI-X table belongs to the PCI registers and stays. After an FLR or a Conventional Reset both sides have to be set up again.

Do not forget coalescing. It is off by default and, unless saved, has to be set again after a reset.
--- answer
CQ 用哪個 vector，建立之後就不能改，要換就得刪掉重建。沒有其他 CQ 使用這個 vector 了，才可以收回它。

Controller Reset 會刪除所有 I/O CQ，但 MSI-X 的表屬於 PCI 暫存器，會保留；FLR 和 Conventional Reset 則兩邊都要重新設定。合併的預設是關閉，沒有保存的話，重設後要再設一次。
--- figures
B §5.3.1 F573 528 | IV 和 IEN 欄位 | 中斷的設定只在建立 CQ 時指定
P §3.3 11 | 第二段 | 哪些重設會清掉 PCI 暫存器
B §3.7.2 122-123 | 動作清單 | 所有 I/O CQ 都會刪除
B §5.2.30.2.1 514 | 最後一段 | 換了中斷方式，合併要重新設定
B §5.2.30.2.1 F543 515 | TIME 和 THR 的重設值 | 重設後回到不合併
--- explain
重設之後重新初始化，Admin 命令都正常，I/O 卻一個中斷都沒有。中斷的設定分在三個地方，發生同一件事，三個地方的結果各不相同：

```draw 760 296 | 三個地方的設定在不同事件後的結果。CQ 的 IV 和 IEN：刪除 CQ、Controller Reset、FLR 都會消失。MSI-X 的表：刪除 CQ 和 Controller Reset 後保留，FLR 後要重新設定。合併設定：刪除 CQ 後保留，兩種重設後都回到預設。
text 100 40 "設定在哪裡" middle muted
text 285 40 "① 刪除 CQ" middle
text 455 40 "② Controller Reset" middle
text 645 40 "③ FLR" middle
box r1 10 60 180 60 "CQ 的 IV 和 IEN"
box r2 10 140 180 60 "MSI-X 的表"
box r3 10 220 180 60 "合併的設定"
box a1 210 60 150 60 "跟著消失" dash
box a2 210 140 150 60 "還在" soft
box a3 210 220 150 60 "還在" soft
box b1 380 60 150 60 "跟著消失" dash
box b2 380 140 150 60 "還在" accent
box b3 380 220 150 60 "回到預設" dash
box c1 560 60 170 60 "跟著消失" dash
box c2 560 140 170 60 "重新設定" dash
box c3 560 220 170 60 "回到預設" dash
caption 依 Base 2.4 §3.7.2、§5.2.30.2 和 PCIe Transport 1.4 §3.3 整理。合併如果支援保存而且存過，會回到存過的值。
```

① 先刪 CQ，再處理 vector。順序反過來的話，CQ 還可能發中斷，卻沒有人接。共用 vector 的時候，要等最後一個 CQ 也刪掉，才能收回。

② Controller Reset 之後，MSI-X 的表還在，看起來像不用重做。可是 I/O CQ 全部不見了，重新建立時要再寫一次 IV，兩邊才會接起來。**表還在、CQ 沒有重建，就不會有任何 I/O 中斷。**

③ FLR 和 Conventional Reset 會連 PCI 暫存器一起重設，包括 MSI-X 有沒有啟用。只重做 NVMe 的初始化，中斷還是不會來。

如果中途換了中斷方式，例如從 MSI 換成 MSI-X，規格沒有要求 controller 記住合併的設定，建議 Host 再送一次。
--- confuse
用 Set Features 可以改 CQ 的 vector | 要刪除 CQ 再建立
刪除 SQ 就可以收回 vector | vector 跟著 CQ，CQ 還在就不能收回
Controller Reset 之後，中斷設定都還在 | MSI-X 的表還在，CQ 要重建，合併沒有保存就要重設
重設後 CQ 的編號沒變，就不用再填 IV | CQ 是重新建立的，IV 和 IEN 都要再寫一次

=== 296
zh: 有結果卻沒有中斷，或有中斷卻沒有結果，問題在哪裡？
en: A result without an interrupt, or an interrupt without a result: where is the fault?
--- zh
兩種都可能是正常的。有結果沒中斷，先查 IEN、遮蔽和合併。有中斷沒結果，多半是 Host 在前一次已經順手讀完了。

中斷和 CQE 不是一對一。中斷說「可能有新的」，有沒有要看 Phase Tag。

要說是 controller 的問題，得先確認三個開關都打開，CQ 裡有還沒讀過的 CQE，而且等夠久了仍然沒有提醒。
--- en
Either can be normal. For a result without an interrupt, check IEN, masking and coalescing first. An interrupt without a result usually means that the host already read it the time before.

Interrupts and CQEs do not pair up one to one. An interrupt says that something may be new, and the Phase Tag tells whether it is.

Before calling it a controller fault, make sure that all three switches are open, that an unread CQE is in the CQ, and that no reminder came after a long enough wait.
--- answer
兩種都可能是正常的，因為中斷和 CQE 不是一對一。有結果沒中斷，先查 IEN、遮蔽和合併；有中斷沒結果，多半是 Host 在前一次已經順手讀完了。

要說是 controller 的問題，得先確認三個開關都打開，CQ 裡有還沒讀過的 CQE，而且等夠久了仍然沒有提醒。
--- figures
P §3.5.1 14 | IS 位元的三個條件 | 舊式中斷和 MSI 在什麼條件下會發
P §3.5.2 15-16 | 發送前的檢查和 Pending | MSI-X 什麼時候會先欠著
B §5.2.30.2.1 514 | 第二段 | 合併可能讓中斷一直延後
B §4.2.4 156-157 | Phase Tag 的規則 | 怎麼確認 CQ 裡有沒有新結果
--- explain
記錄顯示收到一百次中斷，卻處理了一百二十筆結果；另一次剛好相反，收到中斷卻找不到新的 CQE。遇到兩邊對不起來，先別猜，從左上角開始，跟著圖走一遍：

```draw 760 384 | 判斷流程。先看 CQ 有沒有新的 CQE。沒有，那是多餘的中斷，正常。有，依序檢查 IEN 是不是 0、vector 有沒有被遮蔽、是否在合併等待。都不是，才往 controller 或平台查。
box s 20 30 220 60 "① CQ 裡有新的 CQE 嗎？\n看 Phase Tag" accent
line 240 60 306 60 arrow
text 273 50 "沒有" middle
box n 310 30 430 60 "多餘的中斷，通常是上一次已經讀完\n正常，直接結束" soft
line 130 90 130 126 arrow
text 140 114 "有" start
box a 20 130 220 50 "② IEN 是 0 嗎？"
line 240 155 306 155 arrow
text 273 145 "是" middle
box a2 310 130 430 50 "這個 CQ 本來就不發中斷，要自己讀" soft
line 130 180 130 206 arrow
box b 20 210 220 50 "③ 被遮蔽了嗎？"
line 240 235 306 235 arrow
text 273 225 "是" middle
box b2 310 210 430 50 "MSI-X 的 Pending 會記住，解除後補送" soft
line 130 260 130 286 arrow
box c 20 290 220 50 "④ 正在合併嗎？"
line 240 315 306 315 arrow
text 273 305 "是" middle
box c2 310 290 430 50 "可能還在等，條件只是建議值" soft
line 130 340 130 364
line 130 364 306 364 arrow accent
text 316 369 "⑤ 都不是，才往 controller 或平台的中斷路徑查" start accent
caption 依 PCIe Transport 1.4 §3.5 和 Base 2.4 §5.2.30.2.1 整理。
```

① 多餘的中斷很常見。Host 讀 CQ 的時候，controller 又寫了一筆並發出中斷，Host 卻在同一次就一起讀走了。下一個中斷來的時候，自然找不到新東西。

④ 合併時要多想一步。Host 正在更新 CQ 的 Doorbell 時，controller 知道它在忙，可以把計時和計數重新開始。在某些工作型態下，中斷會一直往後延，規格明白提到這種可能。

⑤ 走到這裡，才開始懷疑硬體。除了 controller，也要看平台的中斷設定，例如 MSI-X 有沒有啟用、訊息要送去的位址對不對。

不管原因是什麼，結果都沒有不見。CQE 早就寫在 CQ 裡，Host 主動去讀就拿得到。所以命令逾時的時候，可以先自己讀一次 CQ，再決定要不要 Abort。
--- confuse
收到中斷卻沒有新結果，是 controller 的錯 | 多半是 Host 已經提早讀走
一次中斷對應一筆命令 | 一次可能對應很多筆，也可能沒有
沒有中斷，表示命令還沒做完 | 先看 CQ，CQE 可能已經在那裡
等 TIME 到了還沒有中斷，就是違規 | TIME 是建議值，controller 可以不照做
