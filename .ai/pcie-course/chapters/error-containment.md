slug: error-containment
number: 12
old: 12
title: 出錯時誰來回報，怎麼隔開
title-en: Who reports an error, and how it is contained

--- before
第 11 章的錯誤，硬體自己都處理好了。這一章看硬體處理不了的錯誤：誰來通知軟體、軟體怎麼找到原因、怎麼不讓一個裝置拖垮整台電腦。

先記得兩件事：讀取的要求一定要等到回覆，寫入記憶體的要求送出去就不等（第 4 章）；SSD 會自己讀寫主機的記憶體（第 5 章）。

--- story
一台伺服器有兩顆 SSD，接在同一個 Switch 下面。某天下午，SSD A 的讀寫突然全部停住。系統的紀錄寫著：Switch 上接 SSD A 的埠切斷了連線，原因是收到 SSD A 回報的致命錯誤。SSD B 完全沒受影響，幾秒之後 SSD A 也恢復了。

這中間發生了三件事：有人發現錯誤並且回報、Switch 把 SSD A 那一段切斷、軟體整理好之後再把它接回來。

```draw 760 330 | SSD A 回報錯誤，Switch 可以往上轉送訊息，或直接切斷那一段連線
box r 290 14 180 58 "Root Port\n記下是誰回報的" soft
box o 560 14 190 58 "作業系統\n收到中斷，開始處理"
line 470 43 558 43 arrow
text 514 34 "3" middle strong
box w 150 130 460 66 ""
text 598 150 "Switch" end muted
box wa 170 158 180 30 "接 SSD A 的埠" accent over
box wb 410 158 180 30 "接 SSD B 的埠" soft over
line 380 130 380 74 arrow
text 392 108 "2a 往上轉送" muted
box a 170 256 180 60 "SSD A\n發現錯誤，先記下來" accent
box b 410 256 180 60 "SSD B\n照常工作" soft
line 260 256 260 190 arrow accent
text 250 228 "1 錯誤訊息" end
line 500 256 500 190 arrow muted
text 10 176 "2b 或者在這裡\n   切斷連線" strong
caption 圖 1：1 SSD A 送出錯誤訊息。2a 沒有開啟隔離時，訊息一路送到 Root Port，3 由它通知作業系統。2b 開啟隔離時，接 SSD A 的埠直接切斷這一段，訊息不再往上送，改由這個埠通知軟體。
```

=== 先分清楚：壞的是一次傳輸，還是整段連線
PCIe 把錯誤分成三種。差別不在聽起來多嚴重，而在於**還有多少東西可以信任**。

| 種類 | 什麼不能信任 | 例子 | 通常怎麼處理 |
|---|---|---|---|
| 可修正（Correctable） | 沒有。硬體已經處理好 | Bad TLP，重送之後就好了 | 留紀錄，太多才查（第 11 章） |
| 不可修正、不致命（Non-Fatal） | 那一次傳輸 | 讀取一直等不到回覆 | 只處理那一次，連線還能用 |
| 不可修正、致命（Fatal） | 這段連線和相關的硬體 | 資料連結層收到不合規則的確認 | 可能要重設這一段 |

上面是預設的分法。支援 Advanced Error Reporting（以下稱 AER）的裝置，可以由軟體改變不可修正錯誤的等級，例如把某個不致命的錯誤改成致命。改的只是等級；收到致命錯誤之後怎麼處理，由平台決定。

@ B §6.2.2.2 671 | 致命和不致命差在哪裡
@ B §6.2.3.2.1 673 | 軟體可以改變等級
@ B §6.2.7 T6-4 686-687 | 每一種錯誤預設的等級

=== 三種說「出錯了」的方法
發現錯誤的一方，依情況用不同的方法告訴別人：

```draw 760 286 | 回覆裡說失敗、另外送錯誤訊息、把資料標記成壞的，三種方法通知的對象不同
box a 10 10 230 60 "1 回覆裡說失敗\n這個要求沒辦法完成" soft
box b 10 112 230 60 "2 錯誤訊息\n我這裡發生了某一級的錯誤" soft
box c 10 214 230 60 "3 標記壞掉的資料\n這份資料不要相信" soft
box x 520 10 230 60 "發出要求的那一方\n知道是哪一個要求"
box y 520 112 230 60 "Root Port 和作業系統\n知道是誰、哪一級"
box z 520 214 230 60 "每一個收到資料的人\n知道是哪一份資料"
line 240 40 518 40 arrow
line 240 142 518 142 arrow
line 240 244 518 244 arrow
text 380 32 "跟著回覆回去" middle muted
text 380 134 "往上送" middle muted
text 380 236 "跟著資料往前走" middle muted
caption 圖 2：三種方法互相補充。同一個錯誤可能同時用到兩種。
```

第一種只能用在需要回覆的要求。主機讀到失敗的回覆時，有的平台會讓軟體讀到每個位元都是 1 的值，所以驅動程式常把它當成「裝置可能不在了」的線索。它只是線索，因為真正的資料也可能剛好是這個值。

第三種的正式名稱是 Data Poisoning。資料照樣送到，但是附上「已經壞了」的記號，免得收到的人把它當成好的。

SSD 還有自己的一層。快閃記憶體讀不出來，不是 PCIe 的錯誤，NVMe 要 SSD 在命令的完成狀態裡說明，不要用 Data Poisoning。控制器自己當掉時，會在自己的狀態裡設一個位元（Controller Fatal Status），但不會送出中斷。所以 **PCIe 沒有報錯，不代表 SSD 還在正常工作**；驅動程式等命令等到逾時，就要主動去看這個位元。

@ B §6.2.3 671 | 三種方法
@ B §6.2.11 695 | 讀到全部是 1
@ B §6.2.3.3 677 | 標記壞掉的資料
@ P §3.8 26 | 讀取失敗要寫在命令狀態裡
@ V §9.5 825-826 | 控制器當掉不會送中斷

=== 有些不可修正的錯誤，會用「可修正」的訊息回報
開機掃描時，軟體會去讀不存在的裝置。這個讀取當然失敗，可是發出要求的軟體已經從回覆知道了。如果旁邊的硬體又大聲報一次錯，有的平台會當成系統錯誤，整台停下來。

所以規格看的是「誰最適合判斷」。發現錯誤的一方如果不是最適合的，就只送一個 ERR_COR 當作提醒，讓真正該負責的一方決定。這種情況叫 Advisory Non-Fatal Error，常見的有：

- 收到要求的一方已經回覆「失敗」，由發出要求的一方判斷要不要緊。
- Switch 轉送途中發現資料已經被標記成壞的，由最後收到的一方判斷。
- 等不到回覆，但是發出要求的一方打算再試一次。

沒有 AER 的裝置，在這些情況什麼都不送。

因此看到 ERR_COR，不能直接當成連線品質不好。要看裝置的 Correctable Error Status：如果是 Advisory Non-Fatal Error 那個位元，真正的原因要到不可修正的那一組紀錄裡找。

@ B §6.2.3.2.4 674 | 為什麼要改用提醒
@ B §6.2.3.2.4.2 675 | 轉送途中發現的情況
@ B §6.2.3.2.4.4 676 | 打算再試一次的情況

=== 收到訊息之後，怎麼找到原因
錯誤訊息本身只說「誰」和「哪一級」。細節留在回報的裝置裡，要有 AER 才看得到。

```draw 760 190 | 從 Root Port 查到裝置，再查到第一個錯誤和那個封包，最後才清掉
box a 10 20 164 84 "1 Root Port\n第一個回報的\n是誰" soft
box b 206 20 164 84 "2 那個裝置\n哪些錯誤發生過\n哪一個最早"
box c 402 20 164 84 "3 Header Log\n出錯的是\n哪一個封包"
box d 598 20 152 84 "4 都存好了\n才清掉紀錄" accent
line 174 62 204 62 arrow
line 370 62 400 62 arrow
line 566 62 596 62 arrow
text 10 146 "Root Port 只記得第一個來源。後面的錯誤可能只留下「還有其他錯誤」。" muted
caption 圖 3：先存再清。清掉第 2 步的紀錄，第 3 步的內容也可能跟著換成下一筆。
```

讀這些紀錄時，有三件事要小心：

- 回報的不一定是有問題的。SSD 說「等不到回覆」，問題可能在 SSD，也可能在路上，或在應該回覆的那一方。
- 狀態裡可能同時有好幾個位元。First Error Pointer 指出最早的那一個，後面的可能只是它帶出來的。
- 被遮住（Mask）的錯誤，狀態位元還是會設起來，但是不送訊息，也不留封包的內容。所以有狀態、沒有訊息，不一定是訊息弄丟了。

沒有 AER 的裝置，只留下發生過哪一級的錯誤，查不到是哪一種。

@ B §6.2.4.1.1 678 | Root Port 記下第一個來源
@ B §6.2.4.2 679 | 哪一個最早，什麼時候可以清
@ B §6.2.3.2.2 673 | 遮住的錯誤還是會設狀態
@ B §6.2.4 677 | 沒有 AER 只留下哪些紀錄

=== 先切斷，再處理：DPC
不可修正的錯誤發生之後，SSD A 可能還在往主機的記憶體寫資料，而這些資料不一定可靠。等軟體收到中斷再來阻止，已經晚了。

Downstream Port Containment（DPC）讓 SSD 上面的那個埠自己動手。條件一成立，它立刻切斷下面的連線：

- 從下面上來的封包，不再接受。
- 要送到下面的讀取，由這個埠直接回覆「失敗」，發出要求的一方不用一直等。
- 要送到下面的寫入，直接丟掉，不會有人通知。

```draw 760 250 | 接 SSD A 的埠切斷連線並代替它回覆失敗，SSD B 照常
box h 290 10 180 48 "主機" soft
box pa 110 110 220 58 "接 SSD A 的埠\n代替它回覆「失敗」" accent
box pb 430 110 220 58 "接 SSD B 的埠\n照常轉送" soft
line 340 58 240 108 arrow
line 200 108 316 60 arrow dash
line 420 58 540 108 arrow
box a 110 206 220 36 "SSD A" dash
box b 430 206 220 36 "SSD B" soft
line 540 168 540 204 arrow
text 220 192 "✕ 連線切斷" middle strong
caption 圖 4：切斷的只有出事的那一段。DPC 可以做在 Root Port，也可以做在 Switch 的下行埠；離出事的裝置越近，受影響的範圍越小。
```

DPC 不是每個埠都有，而且預設是關的。軟體開啟時還要選條件：只在致命的錯誤切斷，或連不致命的也切斷。埠自己發現、沒有被遮住的不可修正錯誤，兩種設定都會切斷。

有一點會讓查問題的人困惑：觸發 DPC 的那個錯誤訊息，會停在這個埠，不再往上送。Root Port 上看不到原本的訊息，要到切斷連線的那個埠，看 DPC Status 和它記下的來源。

@ B §6.2.11 694 | 什麼時候切斷，訊息去了哪裡
@ B §2.9.3 262 | 切斷期間的封包怎麼處理
@ B §7.9.14.3 1250 | 預設是關的，條件可以選

=== 接回來：順序不能亂
切斷之後，硬體不會自己把 SSD A 接回來，要由軟體照順序做：

1. 把埠和裝置的紀錄存下來。連線斷的時候讀不到 SSD A，它自己的紀錄要等接回來再讀，Hot Reset 不會把這些紀錄清掉。
2. 確認連線真的斷了，也就是 Data Link Layer Link Active 變成 0。如果是 Root Port，還要等它自己清理完。
3. 清掉 DPC Trigger Status。埠會離開切斷的狀態，連線從頭建立（第 8 章）。
4. 照重設之後的規則等待（第 13 章），再重新設定 SSD A。連線斷掉對它來說等於一次 Hot Reset，位址、中斷和 NVMe 的佇列都要重來。
5. 決定斷線時還沒完成的命令要不要重送。讀取通常可以直接重送。寫入要先確定原本的那一次不會再執行，否則舊的寫入可能蓋掉新的資料。

第 2 步沒等夠就做第 3 步，規格不保證結果。PCIe 只負責把連線接回來，前面切斷的那些要求不會自動補送。

@ B §6.2.11 694 | 要等什麼才能解除
@ B §7.9.14.4 T7-264 1252 | 清掉之後要遵守重設的等待時間
@ B §6.6.1 721 | 切斷連線等於 Hot Reset
@ V §9.6.3 829 | 命令重送之前要確認什麼

--- confuse
Non-Fatal 表示不嚴重 | 那一次傳輸的結果不能信任。不致命說的是連線還能用
Root Port 記下的來源就是壞掉的裝置 | 它是回報的裝置。原因可能在路上，也可能在它等待的對象
看到 ERR_COR 就是連線品質不好 | 也可能是 Advisory Non-Fatal Error，或 DPC 用它來通知軟體
DPC 可以讓資料不會壞 | 它擋的是後面的封包，切斷之前已經寫進記憶體的，它收不回來
清掉 DPC 狀態，SSD 就恢復了 | 只有連線恢復。SSD 要重新設定，沒完成的命令要由軟體處理

--- check
兩顆 SSD 接在同一個 Switch。只有 Root Port 支援 DPC，SSD A 送出致命錯誤，SSD B 會怎樣？ | 也會斷線。切斷的是 Root Port 下面的連線，整個 Switch 都在下面。要只影響 SSD A，Switch 接 SSD A 的那個埠要有 DPC，而且要開啟。
DPC 觸發了，但是 Root Port 沒有收到任何不可修正的錯誤訊息。是不是紀錄壞了？ | 不是。觸發 DPC 的訊息停在切斷連線的那個埠。去看那個埠的 DPC Status 和它記下的來源。
SSD 的命令一直等不到完成，PCIe 的紀錄卻是乾淨的。下一步看什麼？ | 看 NVMe 控制器的 Controller Fatal Status。控制器自己當掉不一定是 PCIe 的錯誤，也不會送中斷。

--- next
第 5 步說的「重新設定」，要做多少，看用的是哪一種重設。第 13 章從最小的重設排到最大的，說明各自清掉什麼、保留什麼。

--- zh
硬體修不了的錯誤，要有人回報、找出原因，必要時先隔開。

1. 分級看的是還能信任什麼：不致命的錯誤只影響一次傳輸，致命的錯誤連那段連線都不可靠。
2. 回報有三種方法：回覆裡說失敗、送錯誤訊息給 Root Port、把資料標記成壞的。快閃記憶體讀不出來，要寫在 NVMe 命令的完成狀態裡。
3. 發現錯誤的一方不是最適合判斷的人時，只送 ERR_COR 提醒。所以 ERR_COR 不一定是連線品質不好。
4. 查原因的順序：Root Port 說是誰，裝置說哪一個錯誤最早，Header Log 說是哪一個封包。存好才清掉。
5. DPC 讓埠自己切斷下面的連線，擋住後面的封包。它預設是關的，觸發它的訊息不會送到 Root Port。

接回來時，先確認連線真的斷了，再解除 DPC，照重設的規則等待，然後重新設定 SSD。沒完成的寫入，要先確定原本的那次不會再執行，才能重送。

--- en
Errors that the hardware cannot correct must be reported, traced, and, when needed, contained.

1. The class says what can still be trusted: after a non-fatal error one transfer cannot be trusted; a fatal error makes the link itself unreliable.
2. There are three ways to report: a failed completion, an error message to the Root Port, and data marked as bad. A failed read from flash memory belongs in the status of the NVMe command.
3. When the one that detects an error is not the best one to judge it, it only sends ERR_COR as advice. So ERR_COR does not always mean a poor link.
4. Trace it in this order: the Root Port says who reported, the device says which error came first, the Header Log shows the packet. Save everything before clearing.
5. DPC lets a port cut the link below it at once and stop later packets. It is off by default, and the message that triggers it does not reach the Root Port.

To bring the device back, make sure the link is really down, release DPC, wait as after a reset, and set up the SSD again. Before sending an unfinished write again, make sure that the first one can no longer run.
