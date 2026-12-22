slug: link-debug
number: 11
old: 20 21 22
title: 連線出問題，從哪裡查起
title-en: Finding out what is wrong with a link

--- before
第 8 章說明連線怎麼建立、為什麼會降速。這一章接著看：連線建立好了，速度和寬度也對，卻一直有錯誤，要從哪裡查起。

讀完之後，你可以從兩端的紀錄判斷是哪一段連線、哪個方向、哪一條 Lane 有問題，也知道每一種紀錄什麼時候不能相信。

--- story
第 8 章的那顆 SSD 換了插槽，現在用 16 GT/s、四條 Lane 正常連線。讀寫的資料都正確，但是偶爾有幾次讀取特別慢。系統的紀錄裡，每隔一陣子就多一筆「可修正的錯誤」。

資料沒有壞，換一顆 SSD 又要停機。先別急著換，問題可能在插槽的接點、主機板的線路，或任何一端的晶片。PCIe 的兩端各自記下自己看到的錯誤，照順序看，可以一步一步縮小範圍。

```draw 760 300 | 從哪一段連線開始，依序查到方向、Lane 和剩下的餘裕
box p 10 30 190 70 "上面的埠\n有自己的紀錄" soft
box s 560 30 190 70 "SSD\n有自己的紀錄" soft
line 200 52 558 52 arrow
line 560 80 202 80 arrow
text 380 44 "往下的四條 Lane" middle muted
text 380 100 "往上的四條 Lane" middle muted
box a 10 160 160 74 "1 哪個方向\n看是誰記到錯誤"
box b 206 160 160 74 "2 哪一種錯誤\n收錯，還是重送"
box c 402 160 160 74 "3 哪一條 Lane\n一條，還是全部"
box d 598 160 152 74 "4 剩多少餘裕\n還差多遠會出錯" accent
line 170 197 204 197 arrow
line 366 197 400 197 arrow
line 562 197 596 197 arrow
text 10 270 "四步都用連線自己的紀錄，不用拆機器。還分不出來，才做專門的測試。" muted
caption 圖 1：查的順序。每一段連線有兩端、兩個方向，方向不同，走的線路和負責接收的晶片也不同。
```

=== 資料沒壞，時間花掉了
可修正的錯誤，是硬體自己處理完、沒有遺失資料的錯誤，不需要軟體補救。最常見的是封包在路上壞了：接收的一端檢查出來，把它丟掉，請對方再送一次。上層拿到的是第二次送來的好封包。

這就是那顆 SSD 偶爾變慢的一種可能。**偶爾一次沒有關係，一直出現就表示這段連線不夠可靠。**

錯誤的狀態位元只說「發生過」，不說幾次，也不說什麼時候。熱重設（Hot Reset）也不會把它清掉，所以看到的可能是很久以前的事。做法是先清掉，讓 SSD 工作一陣子，再看它會不會又出現。

@ B §6.2.2.1 670 | 可修正的錯誤是什麼
@ B §7.8.4.5 1118 | 狀態位元怎麼清掉
@ B §7.4 915 | 重設之後還留著的位元

=== 第一、二步：誰記到的，記的是什麼
同一段連線的兩端，各記各的錯誤。先看是哪一端記到的，再看是哪一種，就知道方向。

| 紀錄 | 誰記下來 | 發生了什麼 |
|---|---|---|
| Receiver Error | 接收的一端 | 收到的訊號解不出正確的格式 |
| Bad TLP | 接收的一端 | 封包的檢查碼或序號不對，封包被丟掉 |
| Bad DLLP | 接收的一端 | 兩端用來確認和回報空間的小訊息壞了，直接丟掉 |
| Replay Timer Timeout | 送出的一端 | 等太久沒有等到對方確認，於是重送 |
| REPLAY_NUM Rollover | 送出的一端 | 同一批封包重送好幾次都沒有成功，要求重新訓練連線 |

```draw 760 250 | SSD 送出的封包在路上壞掉，由上面的埠記下 Bad TLP
box p 10 60 180 80 "上面的埠\n記下 Bad TLP" accent
box s 570 60 180 80 "SSD\n重送一次" soft
line 570 80 392 80 arrow
box x 300 58 90 44 "壞掉" dash
line 300 80 192 80 arrow dash
line 190 122 568 122 arrow muted
text 380 142 "請再送一次" middle muted
text 380 30 "1 讀取的資料，從 SSD 往上送" middle
text 10 190 "2 要查的是往上的方向：" strong
text 10 214 "SSD 的送出端、往上的線路和接點、上面的埠的接收端。"
caption 圖 2：紀錄在上面的埠，問題卻在它收到的那個方向。只看 SSD 自己的紀錄，會漏掉這一筆。
```

前三種由接收的一端記下，所以要查的是「往它送」的那個方向。後兩種由送出的一端記下，方向比較難說：可能是送出去的封包沒有到，也可能是對方的確認在回程壞了。這時要和另一端的紀錄一起看。

這些檢查在每一段連線各做一次。中間如果有 Switch，上面一段和下面一段是兩段連線，要分開看，不會混在一起。

有兩個原因會讓紀錄看起來比實際乾淨。詳細的錯誤紀錄（Advanced Error Reporting）不是每個裝置都有；就算有，Receiver Error 這個位元也可以不做。所以沒看到 Receiver Error，不能說訊號沒有問題。

@ B §3.6.3.1 301 | Bad TLP 由接收的一端判斷
@ B §3.6.2.1 293-294 | 重送的兩種紀錄
@ B §6.2.7 T6-4 686-687 | 每一種錯誤由哪一端偵測
@ B §7.8.4.5 T7-138 1119 | Receiver Error 可以不做

=== 第三步：是一條 Lane，還是全部
四條 Lane 各走各的線路和接點。如果錯誤都集中在同一條，問題多半在那一條的路上；如果每一條都有，比較像是共用的東西，例如接頭沒插好、時脈或供電。這是一般的推論，不是規格的規定。

接收的一端會幫每一條 Lane 各留一個位元。看哪一組，由速度決定：

- 8 GT/s：看 Lane Error Status。
- 16 GT/s 以上：還要看 Local Data Parity Mismatch Status。送出的一端會定期附上每條 Lane 的檢查結果，接收的一端自己算一次，不一樣就記下來。

這種比對不符不算 Receiver Error，也不會讓連線重新訓練。所以前兩步可能什麼都沒看到，這裡卻已經有紀錄。

```draw 760 256 | 出廠編號 2 的 Lane 有錯，協商之後它的編號變成 1
text 10 24 "出廠的編號，紀錄用的是這一排" strong
box a0 10 38 170 48 "Lane 0"
box a1 200 38 170 48 "Lane 1"
box a2 390 38 170 48 "Lane 2，有錯誤" accent
box a3 580 38 170 48 "Lane 3"
line 95 86 95 158 arrow
line 285 86 285 158 arrow
line 475 86 475 158 arrow accent
line 665 86 665 158 arrow
box b0 10 160 170 48 "Lane 3"
box b1 200 160 170 48 "Lane 2"
box b2 390 160 170 48 "Lane 1" accent
box b3 580 160 170 48 "Lane 0"
text 10 232 "協商後的編號" strong
caption 圖 3：有的產品支援把 Lane 的順序反過來接，主機板比較好走線。紀錄裡的編號不會跟著變，要用出廠的編號去對線路圖。
```

長距離的線路上可能有 Retimer，它把訊號重新整理後再送出去，一條連線因此分成兩段或三段。16 GT/s 以上另外有兩組位元，記下路上第一個和第二個 Retimer 有沒有發現比對不符，可以看出是哪一段先出錯。路上沒有 Retimer 時，這兩組的值沒有意義。

@ B §7.7.3.3 1030 | 紀錄用的是出廠編號
@ B §4.2.5.11.1 442 | Lane 的順序可以反過來，但是不一定支援
@ B §4.2.8.2 531-532 | 怎麼比對每條 Lane
@ B §7.7.5.5 1041 | 16 GT/s 以上看哪裡
@ B §7.7.5.6 T7-71 1042 | 沒有 Retimer 時不能看

=== 第四步：離出錯還有多遠
前三步看的是已經發生的錯誤。Lane Margining 問的是另一件事：現在收得到，但是還剩多少空間？

接收的一端在每個位元的中間取樣，因為那裡最穩。Lane Margining 讓取樣的位置故意往左或往右移一點，看移到哪裡開始出錯。能移得越遠，餘裕越大。

```draw 760 236 | 兩條 Lane 都沒有錯誤，但是 Lane 2 能移動的範圍比較小
text 10 50 "Lane 0" strong
box a 110 26 560 44 "" dash
box b 190 26 400 44 "" soft over
text 390 53 "移到這個範圍裡都收得到" middle
text 10 130 "Lane 2" strong
box c 110 106 560 44 "" dash
box d 310 106 160 44 "" accent over
text 490 133 "再過去就出錯" 
line 390 72 390 104 dash
line 390 150 390 184 dash
text 390 204 "平常取樣的位置" middle muted
caption 圖 4：兩條 Lane 現在都沒有錯誤，但是 Lane 2 只要再差一點就會開始出錯。寬度是示意，不是量到的值。
```

它用裝置本來就有的功能，連線照常工作就能量，不用外接儀器。能用的條件有幾個：

- 連線要在 16 GT/s 以上，而且停在 L0。比較慢的速度不支援。
- 量之前，軟體要先關掉連線的自動省電，也要關掉硬體自己換速度和寬度的功能，免得量到一半連線變了。
- 左右移動（時間）一定支援，但左邊和右邊不一定能分開量。上下移動（電壓）在 16 GT/s 可以不支援，32 GT/s 以上一定要支援。

量之前也要先問接收端：有的產品用另一個取樣點來量，不影響正在傳的資料；有的直接移動正在用的取樣點，量的時候可能讓資料出錯。

一次命令只量一個接收端。要看往下的方向，量 SSD 的接收端；要看往上的方向，量上面那個埠的接收端。有 Retimer 時，它的接收端也要分開量。

@ B §4.2.18 550 | 哪些速度支援，什麼時候結束
@ B §4.2.18.3 560 | 量之前軟體要準備什麼
@ B §8.4.4 1395 | 不需要外接儀器
@ B §8.4.4 T8-12 1396-1397 | 會不會影響正在傳的資料

=== 用 Flit 傳輸時，小錯誤會被悄悄修好
64 GT/s 的連線一定用 Flit 傳輸，比較慢的速度在兩端都支援時也可以用。Flit 帶著修正碼，小的錯誤在接收的一端就地修好，不必重送。好處是快，壞處是問題會藏起來。

這時要看 Flit Logging：它有逐筆的紀錄，也有一個計數器。計數器有三個地方容易看錯：

- 要先打開才會開始數。讀到 0，可能只是沒打開。
- 它數的是整條連線，不分 Lane。
- 沒有新的錯誤時，它會隨時間慢慢減少。所以它表示最近有多密集，不是總共幾次。

@ B §4.2.3.1 340 | 64 GT/s 一定用 Flit
@ B §7.7.8 1060 | 只在 Flit 模式有用
@ B §7.7.8.4 T7-94 1065 | 打開計數，選擇要數什麼
@ B §7.7.8.5 T7-95 1066 | 計數會自己減少

=== 還分不出來，才做專門的測試
前四步都在正常工作的連線上做。如果還分不出是哪一端的晶片，或要證明晶片合不合規格，就要停下正常工作，改做測試：

- Loopback：一端把收到的訊號原樣送回去，送出的一端自己比對。它可以把範圍縮小到一段來回的路。規格只規定怎麼進入和離開，怎麼啟動、送什麼、怎麼判讀由產品決定。
- Compliance：讓送出的一端一直送固定的測試訊號，給儀器量。
- 電氣測試：規格的數值以晶片的接腳為準，可是接腳通常碰不到。要用專門的測試板在外面量，再把測試板的影響算掉。在一般主機板上隨便一點量到的電壓，不能直接和規格的數字比。

@ B §4.2.6.11 452 | Loopback 規定了什麼
@ B §4.2.7.2.2 458 | Compliance 送什麼
@ B §8.3.1 1318 | 為什麼不能直接量

--- confuse
SSD 沒有錯誤紀錄，連線就沒有問題 | 往上的方向壞掉時，紀錄在上面那個埠。兩端都要看
狀態位元是 1，表示現在正在出錯 | 只表示發生過，熱重設也不會清掉。先清掉，再看會不會又出現
紀錄說 Lane 2，就是協商後的 Lane 2 | 紀錄用的是出廠的編號，不會因為順序反過來或變窄而改變
Lane Margining 的餘裕小，表示現在有錯誤 | 現在可能完全沒有錯誤，只是比較容易開始出錯
Flit 的錯誤計數是 0，表示沒有錯誤 | 可能沒打開，也可能是之前的錯誤已經隨時間減掉了

--- check
SSD 的紀錄是乾淨的，上面那個埠有 Bad TLP。要先查哪個方向？ | 從 SSD 往上的方向。Bad TLP 由接收的一端記下，所以要查 SSD 的送出端、往上的線路和接點，還有上面那個埠的接收端。
四條 Lane 裡只有一條一直有比對不符，但是沒有 Receiver Error，連線也沒有重新訓練。這樣有問題嗎？ | 有。這種比對不符本來就不算 Receiver Error，也不會讓連線重新訓練。它已經指出是哪一條 Lane，接著可以用 Lane Margining 看那一條還剩多少餘裕。
連線停在 8 GT/s，可以用 Lane Margining 看剩多少餘裕嗎？ | 不行，要 16 GT/s 以上才支援。這時看 Lane Error Status，再照第 8 章查為什麼停在 8 GT/s。

--- next
這一章的錯誤，硬體自己都處理好了。第 12 章看處理不了的錯誤：誰來通知軟體，又怎麼把出錯的裝置隔開，不讓整台電腦跟著停下來。

--- zh
連線的速度和寬度都對，卻一直有可修正的錯誤，表示硬體在重送或修正。資料沒有壞，時間花掉了。照四步縮小範圍：

1. 哪個方向：Receiver Error、Bad TLP、Bad DLLP 由接收的一端記下，要查往它送的那個方向。所以兩端的紀錄都要看。
2. 哪一種錯誤：Replay Timer Timeout 和 REPLAY_NUM Rollover 由送出的一端記下，可能是封包沒到，也可能是確認在回程壞了。
3. 哪一條 Lane：8 GT/s 看 Lane Error Status，16 GT/s 以上還要看 Local Data Parity Mismatch Status。編號是出廠的編號。
4. 剩多少餘裕：Lane Margining 在 16 GT/s 以上、連線照常工作時就能量，不用外接儀器。有的產品在量的時候可能讓資料出錯。

狀態位元只表示發生過，先清掉再觀察。用 Flit 傳輸時，小錯誤會被就地修好，要看 Flit Logging；它的計數器要先打開，而且會隨時間減少。

還分不出來，才用 Loopback、Compliance 和電氣測試。

--- en
When a link has the right speed and width but keeps reporting correctable errors, the hardware is sending again or repairing. The data is right; time is lost. Narrow it down in four steps:

1. Which direction: Receiver Error, Bad TLP and Bad DLLP are recorded by the receiving end, so look at the direction towards it. Read the records at both ends.
2. Which kind of error: Replay Timer Timeout and REPLAY_NUM Rollover are recorded by the sending end. Either the packet did not arrive or its acknowledgement was lost on the way back.
3. Which lane: read Lane Error Status at 8 GT/s, and also Local Data Parity Mismatch Status from 16 GT/s on. The numbers are the default lane numbers.
4. How much margin is left: Lane Margining works from 16 GT/s on while the link is running, without external equipment. On some products it can cause errors in the data while it measures.

A status bit only says that something happened, so clear it and watch. With Flits, small errors are repaired on the spot; read Flit Logging, whose counter must be switched on and goes down over time.

Only when this is not enough, use Loopback, Compliance and electrical tests.
