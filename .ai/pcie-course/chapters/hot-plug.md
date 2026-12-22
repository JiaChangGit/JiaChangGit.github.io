slug: hot-plug
number: 14
old: 11 34
title: 熱插拔與裝置就緒：不關機換一顆 SSD
title-en: Hot-plug and readiness: replacing an SSD without a shutdown

--- before
第 12 章看連線突然斷掉怎麼處理，第 13 章看重設之後要做什麼。這一章把兩件事接起來：機器不關，直接換一顆 SSD。

--- story
伺服器前面有一排 SSD，其中一顆壞了。機器正在服務客人，不能關。

有兩種換法。一種是先問：按下按鈕，等燈熄了再拔。另一種是直接拔：很多人就是這樣做，機器也得撐得住。

拔出來只是一半。新的 SSD 插進去之後，燈亮了，作業系統卻還看不到它。它還在忙什麼？

```draw 760 316 | 先問再拔：人按按鈕，作業系統先停止使用 SSD，再命令插槽關電，等一秒，燈熄了才能拔
text 90 22 "人" middle strong
text 380 22 "作業系統" middle strong
text 660 22 "SSD 上面的那個埠" middle strong
line 90 34 90 300 muted
line 380 34 380 300 muted
line 660 34 660 300 muted
line 90 50 660 74 arrow
text 210 48 "1 按按鈕" middle
line 660 82 380 100 arrow
text 540 82 "2 通知" middle
text 392 126 "燈開始閃。可以反悔的時間到了，"
text 392 146 "3 才停止使用這顆 SSD"
line 380 166 660 184 arrow accent
text 500 166 "4 關電" middle accent
line 660 194 380 212 arrow
text 560 220 "5 命令做完了" middle
text 392 242 "6 至少再等 1 秒"
line 380 258 660 272 arrow accent
text 560 256 "7 把燈關掉" middle accent
text 104 290 "8 看到燈熄，才拔"
caption 圖 1：按鈕只是提出要求。答應不答應、什麼時候可以拔，由作業系統決定。
```

=== 誰在管插槽
管插槽的不是 SSD，是它上面的那個埠：Root Port 或 Switch 的下行埠。道理很簡單，SSD 拔走之後，總要有人留下來回報。所以查插槽的狀態，要讀上面那個埠的 Slot 暫存器。

插槽能有的東西很多，每種外形規定不一樣。有的全都有，有的一樣都沒有：

| 東西 | 用來做什麼 |
|---|---|
| 電源燈（綠色） | 告訴人現在能不能拔 |
| 注意燈（黃色或琥珀色） | 亮著是有問題，閃著是「你要找的是這一格」 |
| 按鈕 | 提出要換卡的要求 |
| 固定片和它的感應器 | 固定住卡，打開時通知埠 |
| 電源控制 | 讓軟體開關這個插槽的電 |
| 有沒有卡的感應器 | 不靠連線，也知道卡在不在 |

看燈只要記得一件事：**電源燈熄了才能拔，亮著和閃著都不行。**

@ B §6.7.1 728 | 插槽可以有哪些東西
@ B §6.7.1.1.2 T6-9 729 | 電源燈的三種狀態
@ B §6.7.1.1.1 728 | 注意燈

=== 先問再拔：為什麼要等那麼多次
圖 1 有三個地方在等，各有各的原因：

- 第 2 步之後，燈開始閃，有 5 秒可以反悔。再按一次按鈕就取消。
- 第 3 步，要等 SSD 手上的工作做完。檔案系統要先停用，資料要先寫完，驅動程式才能放手（第 13 章）。
- 第 6 步，「命令做完了」只表示埠收到命令、也動作了，不表示電已經放完。規格要求軟體關電之後至少等 1 秒，才能做任何以為電已經沒了的事，包括把燈關掉。

如果第 3 步失敗，例如有程式還在用這顆 SSD，作業系統應該拒絕，並且說明原因。燈會回到亮著。

@ B §6.7.1.5 731 | 5 秒內可以取消
@ B §6.7.1.8 732 | 關電之後至少等 1 秒
@ B §6.7.3.2 735 | 命令和命令做完

=== 直接拔掉：看到錯誤是正常的
沒有先問就拔，規格叫 async removal。這時候埠和 SSD 可能正在講話，話講到一半斷掉。所以紀錄裡通常會有一些錯誤，都是正常的：

| 會看到 | 為什麼 |
|---|---|
| 幾個可修正的錯誤 | 接點分開的那一瞬間，信號是亂的 |
| Surprise Down | 連線沒有先說就斷了 |
| Completion Timeout | 問出去的問題，永遠等不到回答 |

真正要擔心的是後面。軟體還不知道 SSD 走了，會繼續讀寫。讀到的可能全部是 1，寫入則不見了，也沒有人告訴它。

所以建議用第 12 章的 DPC。連線一斷，埠就把後面的往來都擋住，再通知軟體。軟體因此知道是從哪裡開始不能算數。以前有另一個做法叫 Hot-Plug Surprise，它不擋，軟體很難分清楚哪些寫入成功了。規格已經不建議在這種情況用它。

拔掉之前還沒寫進去的資料，DPC 救不回來。能不能直接拔，不只看插槽，還要看上面的軟體有沒有準備，例如有沒有另一份資料。

@ B §6.7.6 741 | 沒有先通知就拔掉
@ B §6.7.6 742 | 會看到的錯誤
@ B §6.7.6 742 | 建議用 DPC

=== 插進去：有卡，不等於可以用
新的 SSD 插進去之後，要走過好幾關。每一關都有自己的記號，看到前面的，不能當成後面的：

```draw 760 210 | 插入之後依序是有卡、通電、連線通了、裝置就緒、分到位址、驅動程式可以用
box a 10 50 112 70 "1 有卡\n感應器看到" soft
box b 138 50 112 70 "2 通電"
box c 266 50 112 70 "3 連線通了\n第 8 章"
box d 394 50 112 70 "4 就緒\n可以回答" accent
box e 522 50 112 70 "5 有位址\n第 3 章"
box f 650 50 100 70 "6 可以用\n第 7 章"
line 123 85 136 85 arrow
line 251 85 264 85 arrow
line 379 85 392 85 arrow
line 507 85 520 85 arrow
line 635 85 648 85 arrow
line 322 124 322 150
line 322 150 450 150
line 450 150 450 124 arrow
text 386 172 "最容易漏掉的等待" middle strong
text 10 28 "作業系統看到的，要到第 5 關以後" muted
caption 圖 2：情境裡燈亮了卻看不到，是停在第 2 到第 5 關的其中一關。
```

第 3 關到第 4 關之間最容易出錯。連線通了，只表示兩端可以送封包。SSD 裡面的韌體可能還在啟動，還不能回答問題。所以軟體要先等，等多久和第 13 章重設之後一樣：至少 100 毫秒才能開始問；過了 1 秒還是不能正常回答，才可以說它壞了。

第 5 關也可能失敗。開機時，每座橋已經分好一段位址範圍（第 3 章）。如果當時沒有為空的插槽留下位址，新的 SSD 就沒有地方放。連線好好的，暫存器卻讀不到。供電也是一樣，插槽給的電不夠，裝置就不能全速工作（第 16 章）。

@ B §6.7.3.3 736 | 連線通了之後要等
@ B §6.7.3.3 736 | 多久才能說它壞了

=== 不要一直問，讓裝置自己說
固定等 100 毫秒，再每隔一段時間問一次，很浪費。快的裝置早就好了，慢的又要問好幾次。所以有一種選用的通知，讓裝置好了自己說：

| 通知 | 意思 | 什麼時候送 |
|---|---|---|
| DRS（Device Readiness Status） | 整個裝置可以回答設定空間的問題了 | 連線重新接通之後 |
| FRS（Function Readiness Status） | 某一個 Function 可以了 | 單獨重設、從睡眠醒來，或虛擬功能打開之後 |

DRS 只送到上面那個埠，留在那裡讓軟體看。FRS 會一直送到 Root Port，排進一個佇列。佇列滿了，後來的會丟掉，只留下「有漏掉」的記號。所以看到這個記號，軟體不能再只靠佇列，要自己去問每一個 Function。

用 Flit 傳輸的連線，兩端一定支援 DRS。其他的要先查。沒有 DRS，就照原本的時間等。

這兩個通知說的都是「可以問了」，不是「可以用了」。NVMe 控制器還要另外打開，等它自己的 Ready（第 13 章）。

@ B §6.22 805 | 為什麼要有這些通知
@ B §6.22.1 808 | DRS 什麼時候送
@ B §6.22.2 809 | FRS 什麼時候送
@ B §6.22.3 810 | 佇列滿了

=== 通知收不到第二次
插槽的事件有兩個部分：一個記號，表示「發生過」；一個開關，表示「發生時要不要叫我」。

記號沒有清掉之前，同一種事件再發生，埠會當作沒看到。所以軟體的順序很重要：先清掉記號，再去看現在的狀態。反過來做，中間發生的變化可能就漏了。

常見的例子是拔掉又馬上插回去。軟體收到「有變化」，看一眼有卡，以為什麼事都沒發生。其實那可能是另一顆 SSD。所以只要變化過，就要當成新的裝置重新認識，不能沿用舊的設定。

@ B §6.7.3.1 735 | 沒清掉之前不會再記

--- confuse
電源燈在閃，表示可以拔了 | 正在通電或關電，不能拔
按了按鈕就可以拔 | 按鈕只是提出要求，要等燈熄
插槽的狀態要問 SSD | 要讀上面那個埠的 Slot 暫存器
連線通了，就可以讀設定空間 | 還要等裝置就緒
直接拔掉之後有錯誤紀錄，表示機器壞了 | 拔的那一瞬間本來就可能有。要看的是後面有沒有擋住、有沒有恢復

--- check
按下按鈕之後，燈開始閃，你發現按錯了一格。怎麼辦？ | 5 秒內再按一次，取消這次的要求。
新的 SSD 插進去，連線的速度和寬度都對，作業系統卻看不到它。接著查什麼？ | 先看等的時間夠不夠、裝置就緒了沒有；再看上面的橋有沒有留位址給它。
軟體收到 DRS，可以馬上送 NVMe 命令嗎？ | 不行。DRS 只表示可以讀設定空間。還要分配位址、打開控制器，等它的 Ready。

--- next
插槽的事件，可能是韌體在處理，也可能是作業系統在處理。兩個都動手就會打架。第 15 章看它們怎麼分工。

--- zh
不關機換 SSD，有兩種做法。管插槽的是上面的那個埠，不是 SSD。

- 先問再拔：按按鈕，5 秒內可以反悔；作業系統停止使用 SSD，關電，至少再等 1 秒，把電源燈關掉。燈熄了才能拔。
- 直接拔：紀錄裡通常會有錯誤，這是正常的。建議用 DPC 擋住後面的往來，軟體才知道從哪裡開始不算數。還沒寫進去的資料救不回來。
- 插進去：有卡、通電、連線通了、裝置就緒、有位址、可以用，是六件事。連線通了之後至少等 100 毫秒才能問，過了 1 秒還不能回答才算壞。
- DRS 表示整個裝置可以問了，FRS 表示某個 Function 可以問了。都不表示 NVMe 已經可以用。
- 事件的記號沒清掉，同一種事件不會再記。先清掉，再看現在的狀態。

拔掉又插回去，要當成新的裝置，不能沿用舊的設定。

--- en
There are two ways to replace an SSD while the machine runs. The port above the slot is in charge, not the SSD.

- Ask first: press the button, and press it again within 5 seconds to cancel. The operating system stops using the SSD, turns the power off, waits at least 1 more second and switches the power light off. Pull the drive only when that light is off.
- Pull it out at once: some errors in the records are normal. DPC is the recommended way to stop later traffic, so that software knows from which point nothing counts. Data that was not written yet is lost.
- Put a new one in: present, powered, link up, ready, has addresses, usable: these are six different things. Wait at least 100 ms after the link is up before you ask; call the device broken only if it still cannot answer after 1 second.
- DRS says that the whole device can be asked, FRS says so for one function. Neither says that NVMe is ready for commands.
- While the mark of an event is not cleared, the same kind of event is not recorded again. Clear it first, then read the present state.

If a drive was pulled and put back, treat it as a new device and do not reuse the old settings.
