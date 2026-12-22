slug: firmware-and-os
number: 15
old: 13 35
title: 韌體和作業系統怎麼分工
title-en: How firmware and the operating system share the work

--- before
第 3 章說「軟體」找出所有裝置、分配位址。第 12 到 14 章說「軟體」處理錯誤、重設和熱插拔。這一章把「軟體」拆開：有些是韌體做的，有些是作業系統做的。

韌體（firmware）是主機板上最早執行的程式，也就是很多人說的 BIOS 或 UEFI。它和 SSD 裡面的韌體是兩回事。

--- story
一台伺服器的 SSD 偶爾出錯。你在作業系統裡找了半天，錯誤記錄是空的。管理伺服器的同事卻說，他的管理畫面上，這顆 SSD 這星期已經有好幾筆錯誤。

硬體沒有騙人，兩邊也都沒壞。只是這台機器的錯誤由韌體先處理，作業系統從頭到尾都不知道。

```draw 760 270 | 韌體先找到裝置並開機，交接時給作業系統一張地圖並談好誰管什麼，之後作業系統接手，有些功能仍由韌體管
box a 10 50 200 120 "1 韌體\n找裝置、分位址\n從 SSD 開機" soft
box b 280 50 200 120 "2 交接\n設定空間在哪裡\n哪些位址可以用\n誰管哪個功能" accent
box c 550 50 200 120 "3 作業系統\n自己再找一遍\n載入驅動程式"
line 212 110 278 110 arrow
line 482 110 548 110 arrow
text 10 28 "開機" strong
text 750 28 "平常工作" end strong
line 110 172 110 222 550 222 dash muted
line 550 222 740 222 arrow dash muted
text 380 246 "談好由韌體管的功能，開機之後它還是繼續管" middle muted
caption 圖 1：韌體做完第 1 步並沒有消失。情境裡的錯誤，就是走下面那條虛線。
```

=== 開機：韌體先做一部分
通電之後，作業系統還躺在 SSD 裡，沒有人能執行它。所以韌體要先把路走通：訓練連線、找到裝置、分配位址，再用自己的 NVMe 驅動程式把作業系統讀出來。

它只需要做到能開機，不保證每一個裝置都設定好。所以作業系統接手之後，通常會自己再走一遍整棵樹（第 1 章），沒有位址的就補上。

這也解釋了一種狀況：韌體的設定畫面看得到 SSD，作業系統卻看不到，或是反過來。兩邊是各找各的，用的驅動程式也不同。

@ B §7.2.2 907 | 韌體要告訴作業系統設定空間在哪
@ B §5.4.1 624 | 韌體設好的，作業系統可以保留或改掉

=== 交接：先給一張地圖
作業系統不可能自己猜出主機板怎麼接。韌體用一組表格告訴它，其中和 PCIe 有關的有兩件事：

| 地圖上的 | 用來做什麼 | 寫錯會看到什麼 |
|---|---|---|
| 設定空間從哪個位址開始、包括哪些 Bus | 讀寫每個裝置的設定空間（第 3 章） | 某些 Bus 上的裝置全部不見 |
| 哪些位址可以分給裝置 | 分配 BAR 和橋的視窗（第 3 章） | 有裝置，但是分不到位址 |

這兩個範圍用途不同，不能混用。設定空間的那一段，不能拿來分給裝置當 BAR。

所以一整群裝置一起不見時，不要先懷疑每個裝置。先看它們是不是在同一段 Bus，再看韌體有沒有更新。

@ B §7.2.2 907 | 大小和起點由誰決定

=== 誰管哪個功能，要先談
熱插拔、錯誤記錄、DPC、省電，都是兩邊都會做的事。兩邊同時做就會打架。例如韌體把錯誤記號清掉了，作業系統來看時什麼都沒有。

所以作業系統要先問，得到同意才接手。這個對話的名字叫 _OSC：

```draw 760 250 | 作業系統先說自己會什麼、想管什麼，韌體回答可以管哪些，作業系統只接手答應的部分
text 170 22 "作業系統" middle strong
text 590 22 "韌體" middle strong
line 170 34 170 236 muted
line 590 34 590 236 muted
line 170 60 590 84 arrow
text 380 58 "1 我會這些，想管這些。可以嗎？" middle
line 590 104 170 128 arrow
text 380 138 "2 這幾項可以，其他的不行" middle
line 170 166 590 190 arrow accent
text 380 162 "3 那我正式接手這幾項" middle accent
text 158 216 "只碰答應的" end
text 602 216 "放手，不再改這幾項"
caption 圖 2：先試問，再正式接手。沒有答應的，作業系統不能碰。
```

有三點容易誤會：

- 沒有答應，不表示硬體沒有這個功能。暫存器還在，也讀得到，只是輪不到作業系統去改。
- 答應了，也不表示每個裝置都有。作業系統還是要一個一個查。
- 有些功能要一起給。例如 DPC 切斷連線的條件，用的是錯誤記錄的設定。韌體留著 DPC，就要連錯誤記錄一起留著。

每台機器談的結果可能不同，同一台機器更新韌體之後也可能不同。

這一節講 _OSC 的規則，出自 PCI Firmware Specification 3.3，沿用這門課舊版的核對紀錄，這次沒有重新對原文。下面列的是 PCIe 規格裡能對到的部分。

@ B §I.1 1589 | 熱插拔和錯誤記錄都要先問
@ B §6.7.5 741 | 作業系統會做，韌體就要停手
@ B §5.4.1 624 | 省電也可能不給

=== 韌體先處理：為什麼作業系統不知道
伺服器常常選擇由韌體先處理錯誤，叫 firmware first。它有好處：韌體知道是主機板上的哪一格，能點亮那一格的燈，也能通知管理畫面，作業系統當掉了也照樣記錄。

代價是作業系統知道得比較少。韌體處理完，可能轉告，也可能只留在自己的記錄裡。

DPC 也可以這樣分。連線切斷之後，埠可以用一種特別的訊息先叫韌體，讓它記錄，再交給作業系統收拾。熱插拔也有類似的做法：韌體先把新的裝置設定好，才讓作業系統看到它。

所以情境裡的兩個人都對。要查這台機器的錯誤，兩邊的記錄都要看。

@ B §6.2.11.2 698 | DPC 可以先通知韌體
@ B §6.7.4.2 738 | 熱插拔也可以由韌體先設定

=== 卡片可以自己帶程式：Expansion ROM
韌體不可能認識每一種卡。所以卡片可以自己帶一段開機時用的程式，放在 Expansion ROM 裡。韌體把它讀出來執行，就會用這張卡了。一般的 NVMe SSD 不需要，因為現在的韌體大多自己會。

讀 ROM 要注意兩件事：

- 它有自己的位址和開關，而且還要打開裝置的 Memory Space Enable，兩個都開才讀得到。
- 有些裝置讓 ROM 和其他暫存器共用一組解碼的電路。ROM 開著的時候，不能去碰那些暫存器。所以讀完就要關掉。

ROM 是會被執行的程式，所以要問能不能相信。有的裝置會自己檢查，再回報結果。**「內容完整」和「可以信任」是兩個不同的結果。** 只看到完整，表示沒有壞，不表示是原廠的。

@ B §7.5.1.2.4 932 | 為什麼卡片要帶 ROM
@ B §7.5.1.2.4 T7-10 933-934 | 兩個開關都要打開
@ B §7.5.1.2.4 T7-10 933-934 | 完整和信任分開回報

=== 查問題之前，先問是誰在管
| 看到什麼 | 先問 | 去哪裡看 |
|---|---|---|
| 作業系統沒有錯誤記錄 | 錯誤是不是韌體先處理 | 開機紀錄裡的 _OSC 結果，還有管理畫面 |
| 拔插 SSD 沒有反應 | 熱插拔有沒有交給作業系統 | 同上 |
| 改了省電設定，下次開機又回來 | 是不是韌體又設了一次 | 韌體的設定畫面 |
| 一整群裝置不見 | 地圖有沒有包括那段 Bus | 韌體給的表格 |
| 更新韌體之後行為變了 | 談的結果是不是不同 | 比較前後兩次的開機紀錄 |

作業系統沒有權限時，不要自己去改暫存器。改了也許暫時有用，但是韌體不知道，下一次處理時就會用錯的狀態。

@ B §6.7.5 741 | 交接要有明確的方法

--- confuse
開機完成，韌體就沒事了 | 談好由它管的功能，它會一直管
讀得到暫存器，就可以改 | 要先談到控制權
作業系統沒有錯誤記錄，就是沒有錯 | 可能由韌體處理了，要看兩邊
韌體的設定畫面看得到 SSD，作業系統就一定看得到 | 兩邊各找各的，驅動程式也不同
ROM 檢查結果是「內容有效」，就可以信任 | 有效只表示完整，信任要另外檢查

--- check
作業系統問能不能管 DPC，韌體說不行。這台機器有沒有 DPC？ | 不知道。韌體只說了誰來管。硬體有沒有，要看那個埠的功能清單。
伺服器換了新的韌體之後，SSD 出錯時作業系統不再有記錄。先查什麼？ | 比較更新前後 _OSC 談的結果，再看管理畫面有沒有記錄。
SSD 在韌體的畫面裡看得到，開機也正常，作業系統裝好之後卻看不到另一顆。是不是韌體沒有分位址？ | 有可能，韌體只保證能開機的那條路。但是作業系統應該會自己補。要接著查地圖上的位址夠不夠。

--- next
交接的項目裡有省電。省電時連線會慢下來甚至停下來，是正常還是故障？第 16 章接著看。

--- zh
韌體先把路走通，讓機器能開機；作業系統接手之後，自己再找一遍裝置。

- 交接時，韌體給一張地圖：設定空間在哪裡、哪些位址可以分給裝置。一整群裝置不見，先查地圖。
- 熱插拔、錯誤記錄、DPC、省電，要先談好誰管。作業系統先問，只碰答應的部分。
- 沒有答應，不表示硬體沒有；答應了，也不表示每個裝置都有。
- 有些伺服器由韌體先處理錯誤。作業系統的記錄是空的，不等於沒有錯，管理畫面也要看。
- 卡片可以在 Expansion ROM 裡帶開機用的程式。讀完要關掉。內容完整不等於可以信任。

更新韌體之後行為變了，先比較前後兩次談的結果。

--- en
Firmware clears the way so that the machine can boot. The operating system then takes over and looks for the devices again on its own.

- At the hand-over, firmware provides a map: where configuration space is, and which addresses may be given to devices. When a whole group of devices is missing, check the map first.
- Hot-plug, error records, DPC and power saving need an agreement on who is in charge. The operating system asks first and touches only what was granted.
- A refusal does not mean that the hardware lacks the feature. A grant does not mean that every device has it.
- On some servers firmware handles errors first. An empty record in the operating system does not mean that there was no error; look at the management console too.
- A card can bring its own boot program in an Expansion ROM. Switch the ROM off after reading it. Complete content is not the same as trusted content.

When behaviour changes after a firmware update, compare the results of the two agreements first.
