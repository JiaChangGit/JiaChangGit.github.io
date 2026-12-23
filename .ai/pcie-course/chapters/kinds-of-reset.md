slug: kinds-of-reset
number: 13
old: 9
title: 各種重設差在哪裡
title-en: What each kind of reset clears and keeps

--- before
第 12 章最後說，把 SSD 接回來之後要「重新設定」。這一章說明重設有哪幾種、各自影響多大的範圍、清掉什麼，以及重設之後要等多久、重做哪些事。

先記得兩個詞：Function 是裝置裡一個可以單獨設定的功能（第 2 章）；設定空間裡放著它的位址、中斷和開關（第 3 章）。

--- story
SSD 的驅動程式卡住了：命令送出去，一直沒有完成。電腦上的其他工作都還在跑，你不想重新開機。

你可以只重設 SSD 裡的 NVMe 控制器，可以重設整個 Function，可以讓上面的埠把它下面的東西全部重設，也可以把電源關掉再開。越往後，清得越乾淨，受影響的東西也越多，要重做的設定也越多。

```draw 760 316 | 五種重設的範圍，從 NVMe 控制器到整台裝置斷電，一層包一層
box a 10 10 740 230 "" 
text 24 34 "5 Cold Reset：重新供電，全部從頭來" strong
box b 40 48 690 180 "" soft
text 54 72 "4 Warm Reset：不斷電，由平台的硬體線路重設" strong
box c 70 86 640 130 ""
text 84 110 "3 Hot Reset：一個埠下面的所有裝置，連線重新建立" strong
box d 100 124 590 80 "" soft
text 114 148 "2 Function Level Reset：一個 Function，連線不斷" strong
box e 330 158 345 36 "1 Controller Reset：只有 NVMe 控制器" accent over
text 10 270 "從最裡面開始試。解決不了，才用外面一層。" muted
caption 圖 1：編號是範圍由小到大。這是從 SSD 只有一個 Function 的情況看；裝置有好幾個 Function 時，1 和 2 都只影響其中一個。
```

=== 先看誰能發起、會影響誰
| 重設 | 怎麼發起 | 影響的範圍 | 連線會斷嗎 |
|---|---|---|---|
| 1 Controller Reset | 驅動程式關掉控制器的啟用位元 | 一個 NVMe 控制器 | 不會 |
| 2 Function Level Reset（FLR） | 軟體寫那個 Function 的設定空間 | 一個 Function | 不會 |
| 3 Hot Reset | 軟體寫上面那個埠的 Secondary Bus Reset | 那個埠下面的全部裝置 | 會，要重新建立 |
| 4 Warm Reset | 平台的硬體，不用斷電 | 由平台的線路決定 | 會 |
| 5 Cold Reset | 重新供電 | 重新供電的那些裝置 | 會 |

第 3 到第 5 種合稱 Conventional Reset。第 4 和第 5 種又叫 Fundamental Reset，靠一條專用的訊號線（PERST#）或裝置自己偵測供電來觸發。規格沒有規定軟體怎麼觸發 Warm Reset，所以不是每台電腦都做得到。

第 1 種是 NVMe 自己定義的，PCIe 不知道它發生過。後面四種都會讓 NVMe 控制器跟著重設。

@ B §6.6.1 721 | 三種 Conventional Reset
@ B §7.5.1.3.13 943-944 | 從上面的埠發起 Hot Reset
@ P §3.3 11 | PCIe 的重設也會重設控制器
@ V §3.7.2 122 | NVMe 自己的重設

=== 第 1 種：只重開 NVMe 控制器
驅動程式把控制器的啟用位元從 1 改成 0，控制器就停止處理命令，刪掉所有讀寫用的佇列。做完之後，它把自己的 Ready 位元變成 0，驅動程式看到才能往下走。

PCIe 這一層完全不動：位址、中斷設定、連線都還在。管理用佇列（Admin Queue）的位址和大小也保留。所以重新啟用最快，是驅動程式卡住時的第一個選擇。

如果控制器當掉的狀態（Controller Fatal Status）用這種方法清不掉，NVMe 建議改用 NVM Subsystem Reset，前提是 SSD 支援。它會重設整個 SSD 的所有控制器，連線也會跟著斷掉重來；有的作業系統碰到連線突然斷掉會當機，這種系統就不該用它。

@ V §3.7.2 122-123 | 清掉什麼，保留什麼
@ V §9.5 826 | 清不掉的時候怎麼辦
@ P §3.3 11 | 連線會跟著重來

=== 第 2 種：FLR，只還原一個 Function
FLR 把一個 Function 的設定還原成最初的樣子，但是不碰連線，也不影響同一個裝置裡的其他 Function。PCIe 規格沒有要求每個裝置都支援，NVMe 則要求 SSD 一定要支援。

它的三個用途，也說明了它要做到什麼：

- 控制這個 Function 的軟體壞掉了，要讓它停止一切動作。
- 把裝置交給另一個使用者之前，清掉前一個使用者留下的內容。
- 重新載入驅動程式之前，回到乾淨的狀態。

發起 FLR 之後，Bus Master 和中斷會一併關掉，SSD 不能再主動讀寫主機的記憶體。它必須在 100 毫秒之內完成。

最容易出錯的地方在 FLR 之前。SSD 向主機要的資料可能還在路上，FLR 會讓 SSD 忘記自己要過什麼。

```draw 760 270 | 舊的要求還沒收到回覆就重設，晚到的回覆可能被當成新要求的回覆
text 60 22 "SSD" middle strong
text 700 22 "主機" middle strong
line 60 34 60 250 muted
line 700 34 700 250 muted
line 60 50 698 72 arrow
text 380 48 "1 重設之前：請給我資料甲" middle
box r 10 90 100 40 "2 FLR" accent over
line 60 160 698 182 arrow
text 380 158 "3 重設之後：請給我資料乙" middle
line 700 196 62 218 arrow dash accent
text 380 196 "4 資料甲現在才到" middle accent
text 76 244 "5 可能被當成資料乙，寫到錯的地方" strong
caption 圖 2：晚到的回覆叫 stale completion。避免的方法是在第 2 步之前，先等舊的要求全部結束。
```

規格建議的順序是：

1. 先讓其他軟體不要再使用這個 Function。
2. 關掉它主動送出要求的能力。
3. 等 Transactions Pending 變成 0，表示沒有要求還在等回覆。
4. 發起 FLR，等 100 毫秒。
5. 重新設定，恢復使用。

第 3 步一直等不到時，規格建議等過裝置原本設定的 Completion Timeout 時間，確定舊的回覆不會再來，才重新使用。

@ B §6.6.2 724 | FLR 的用途，連線不受影響
@ P §3.8 26 | NVMe SSD 一定要支援 FLR
@ B §6.6.2 725 | 多久要做完，舊的要求還在時要等多久
@ B §6.6.2 727 | 建議的順序

=== 第 3 種：Hot Reset，埠下面的全部一起重來
Hot Reset 由上面的埠發起，用連線本身傳過去，不用另外的訊號線。它影響的是那個埠下面的每一樣東西：如果下面是一個 Switch，Switch 會再往下傳，它底下的裝置全部跟著重設。

```draw 760 270 | 在 Root Port 發起，整個 Switch 和兩顆 SSD 都重設；在 Switch 的埠發起，只有一顆
text 190 22 "在 Root Port 發起" middle strong
box r1 100 34 180 40 "Root Port" accent
box s1 100 114 180 40 "Switch" dash
box a1 20 204 150 44 "SSD A" dash
box b1 210 204 150 44 "SSD B" dash
line 190 74 190 112 arrow accent
line 150 154 95 202 arrow accent
line 230 154 285 202 arrow accent
text 570 22 "在接 SSD A 的埠發起" middle strong
box r2 480 34 180 40 "Root Port" soft
box s2 480 114 180 40 "Switch" soft
box a2 400 204 150 44 "SSD A" dash
box b2 590 204 150 44 "SSD B" soft
line 570 74 570 112
line 530 154 475 202 arrow accent
line 610 154 665 202
caption 圖 3：虛線框是被重設的裝置。同樣是 Hot Reset，發起的位置決定影響多大。
```

有好幾件事的效果和 Hot Reset 相同，軟體要用同樣的方法處理：

- 連線自己斷掉。
- 軟體用 Link Disable 關掉連線。
- DPC 切斷連線（第 12 章）。

@ B §6.6.1 723 | Switch 會往下傳
@ B §4.2.6.12 452 | 用連線本身傳過去
@ B §6.6.1 721 | 哪些事等於 Hot Reset

=== 哪些東西會留下來
設定空間大部分會回到最初的值，但是有一類特別標記的位元，FLR 和 Hot Reset 都不會動它，規格叫它們 sticky。第 11、12 章的錯誤紀錄就屬於這一類。

這是刻意的：SSD 出錯之後，常常要先重設才連得上，這時還能讀到重設之前的錯誤，才查得出原因。反過來說，**重設之後看到錯誤，不一定是重設之後才發生的。**

| | Controller Reset | FLR | Hot Reset | 重新供電 |
|---|---|---|---|---|
| 讀寫用的佇列 | 清掉 | 清掉 | 清掉 | 清掉 |
| 位址、Bus Master、中斷 | 保留 | 清掉 | 清掉 | 清掉 |
| 和連線有關的設定 | 保留 | 大多保留 | 清掉 | 清掉 |
| 錯誤紀錄（sticky） | 保留 | 保留 | 保留 | 清掉 |

所以想查原因，要先把紀錄存下來再斷電。裝置用備用電源保住這些紀錄時，是例外。

@ B §7.4 915 | 重設也不會動的位元
@ B §6.6.2 724-725 | FLR 保留哪些設定
@ B §6.6.1 721 | Conventional Reset 清掉什麼

=== 重設之後，要等多久、重做什麼
Hot、Warm、Cold Reset 之後，SSD 需要時間準備。太早去讀，可能讀不到，讓軟體誤以為 SSD 壞了。

```draw 760 250 | 重設結束、連線建立、等 100 毫秒、可以開始問，最久 1 秒要能回答
line 20 90 740 90 arrow
line 60 76 60 104
line 230 76 230 104
line 400 76 400 104
line 690 76 690 104
text 60 62 "1 重設結束" middle
text 230 62 "2 連線建立好" middle
text 400 62 "3 可以開始問" middle accent
text 680 62 "4 該有回答了" middle
line 232 124 398 124 arrow muted
text 315 146 "至少 100 毫秒" middle
line 62 176 688 176 arrow muted
text 375 198 "1 秒以內一定要能正常回答" middle
text 20 232 "3 和 4 之間，SSD 可以回答「還沒好，等一下再問」。" muted
caption 圖 4：這是上面的埠支援超過 5 GT/s 時的規則。1 秒從重設結束開始算，和連線多快建立好無關。
```

100 毫秒是「最早可以問」，1 秒是「超過還不回答，才能說它壞了」。兩個數字的意思不同，不能只記一個。上面的埠最快只到 5 GT/s 時，100 毫秒改從重設結束開始算。裝置支援提早通知「我好了」的功能，或韌體告訴作業系統這個裝置可以少等時，就不用等滿。

SSD 回答了，也只表示設定空間讀得到。要恢復讀寫，還要一層一層做回來：

1. 設定空間：重新給位址，打開 Bus Master 和中斷。FLR 和 Conventional Reset 之後都要做，Controller Reset 之後不用。
2. NVMe 控制器：設好管理用佇列，打開啟用位元，等 Ready 變成 1。
3. 讀寫用的佇列：重新建立。
4. 沒完成的命令：照第 12 章的方法，決定要不要重送。

@ B §6.6.1 722 | 什麼時候可以開始問
@ B §6.6.1 723 | 多久沒回答才算壞了
@ F §4.6.9 77 | 韌體怎麼說可以少等
@ V §3.7.2 123 | 控制器重設之後的步驟

--- confuse
FLR 會讓連線斷掉重來 | 不會。它只還原一個 Function，連線和其他 Function 都不受影響
重設之後讀到的錯誤，是重設之後發生的 | 錯誤紀錄不會被 FLR 或 Hot Reset 清掉，可能是之前留下的
等滿 100 毫秒，SSD 就可以讀寫了 | 只是可以開始問設定空間。NVMe 控制器還沒啟用，佇列也還沒建立
Hot Reset 只影響我要重設的那顆 SSD | 影響的是那個埠下面的全部裝置
Controller Reset 之後要重新設定 PCIe 的位址 | 不用。它只重設 NVMe 控制器，PCIe 的設定都還在

--- check
SSD 的驅動程式卡住，其他裝置都正常。先試哪一種重設？ | Controller Reset。它範圍最小，PCIe 的設定都保留。沒有用再試 FLR，最後才是會讓連線斷掉的 Hot Reset。
直接對還在讀主機記憶體的 SSD 做 FLR，然後馬上重新啟用，可能發生什麼事？ | 晚到的舊回覆可能被當成新要求的資料，寫到錯的地方。要先停止送出新要求，等 Transactions Pending 變成 0，再做 FLR。
Hot Reset 之後 200 毫秒，SSD 還沒有正常回答。可以判定它壞了嗎？ | 還不行。規格給它 1 秒，從重設結束開始算。這段時間它可以回答「還沒好，等一下再問」。

--- next
這一章的裝置一直插在插槽上。第 14 章看另一種情況：機器開著的時候把 SSD 拔掉、換一顆新的，軟體怎麼知道，又怎麼確定新的已經準備好。

--- zh
重設有五種，範圍由小到大。先用最小的，解決不了才用大一級的。

1. Controller Reset：NVMe 自己的重設。刪掉讀寫用的佇列，PCIe 的設定和連線都不動。
2. Function Level Reset：還原一個 Function，連線不斷，100 毫秒之內要完成。做之前先等舊的要求結束，不然晚到的回覆可能被當成新的資料。
3. Hot Reset：上面的埠發起，它下面的裝置全部重設，連線重新建立。連線斷掉、DPC 觸發，效果相同。
4. Warm Reset：平台的硬體不斷電就重設。
5. Cold Reset：重新供電。

錯誤紀錄不會被 FLR 和 Hot Reset 清掉，所以可以在重設之後查原因，也可能看到很久以前的錯誤。

Conventional Reset 之後，要等至少 100 毫秒才能開始讀設定空間。上面的埠支援超過 5 GT/s 時，從連線建立好開始算，否則從重設結束開始算；1 秒之後還不回答，才能說它壞了。接著重新設定位址和中斷、啟用控制器、建立佇列，才能讀寫。

--- en
There are five kinds of reset, from the smallest range to the largest. Start with the smallest and go up only when it does not help.

1. Controller Reset is NVMe's own. It deletes the I/O queues and leaves the PCIe settings and the link alone.
2. Function Level Reset restores one function, keeps the link up, and must finish within 100 ms. Wait for old requests to end first, or a late reply may be taken for new data.
3. Hot Reset is started by the port above and resets everything below it; the link comes up again. A link that goes down, or DPC, has the same effect.
4. Warm Reset is done by the platform's hardware without removing power.
5. Cold Reset follows new power.

FLR and Hot Reset do not clear the error records. That lets you look for the cause afterwards, but the errors you see may be old.

After a conventional reset, wait at least 100 ms before reading configuration space: from the moment the link is up when the port above supports more than 5 GT/s, otherwise from the end of the reset. Call the device broken only when it has not answered within 1 second. Then set up addresses and interrupts, enable the controller, and create the queues before any I/O.
