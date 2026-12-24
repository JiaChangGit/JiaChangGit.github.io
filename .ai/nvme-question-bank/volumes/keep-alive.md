slug: keep-alive
zh: Keep Alive：確認對方還在
en: Keep Alive: checking that the other side is still there
intro-zh: Keep Alive 是一個倒數的計時器。只要 Host 還有消息，時間就重新開始算；太久沒有消息，controller 就認定失去聯繫並停下來。這一冊從設定它、以及莫名其妙逾時的狀況開始。
intro-en: Keep Alive is a countdown. As long as the host is heard from, it starts over; after too long a silence, the controller concludes that contact is lost and stops. This volume starts from setting it up and from timeouts that seem to make no sense.

=== 217
zh: 用 PCIe 接的裝置，也需要 Keep Alive 嗎？
en: Does a device attached through PCIe need Keep Alive?
--- zh
可以不用。PCIe 的規格沒有要求一定要開，預設也是關閉的。要不要用，先看 Identify 的 KAS，0 表示這個 controller 不支援。

Keep Alive 用來發現對方不見了。有些傳輸方式自己不容易及早發現斷線，規格才要求一定要開啟。

KAS 不只是支援與否。不是 0 的時候，它也說明時間可以設定得多細。
--- en
It can do without. The PCIe specification does not require it, and it is off by default. To see whether it is available, read KAS in Identify, where 0 means that the controller does not support it.

Keep Alive finds out that the other side is gone. Some transports do not notice a lost connection in time by themselves, and only for those is it mandatory.

KAS says more than yes or no. When it is not 0, it also tells how finely the time can be set.
--- answer
可以不用。PCIe 的規格沒有要求一定要開，預設也是關閉的。要不要用，先看 Identify 的 KAS，0 表示這個 controller 不支援；不是 0 的時候，它也說明時間可以設定得多細。

Keep Alive 用來發現對方不見了。有些傳輸方式自己不容易及早發現斷線，規格才要求一定要開啟。
--- figures
B §3.9 129 | 第一段和最後一段 | 它偵測哪些狀況，哪些傳輸方式一定要開
B §5.2.14.2.1 F338 359 | KAS 欄位 | 0 表示不支援，其他值是設定時間的刻度
B §5.2.30.1.9 F481 471 | KATO 欄位的預設值 | PCIe 預設是關閉，需要它的傳輸方式預設是開啟
--- explain
有人把網路儲存的 Host 程式改來用在 PCIe 裝置上，第一步就卡在設定 Keep Alive。命令失敗，是裝置有缺陷嗎？

先想它為什麼存在。Host 和 controller 隔著網路時，另一端當機了，這一端可能只看到一片安靜。分不出是沒事做，還是已經不在了。Keep Alive 的辦法是約好時間，到了還沒消息，就當作失去聯繫。

```draw 760 190 | 兩種情況。上面是透過網路連接，斷線時可能只看到沒有消息，所以需要計時器。下面是 PCIe，Host 可以直接讀 Register，Keep Alive 是選配。
box a 20 24 150 54 "Host"
box b 590 24 150 54 "controller"
line 170 51 586 51 dash
text 380 40 "網路，斷線時可能只是沒有消息" middle
text 380 74 "① 要求用 Keep Alive" middle accent
box c 20 114 150 54 "Host"
box d 590 114 150 54 "controller"
line 170 141 586 141
text 380 130 "PCIe，Host 可以直接讀 Register" middle
text 380 164 "② 選配，預設關閉" middle muted
caption 示意圖。需要開啟的條件依 Base 2.4 §3.9，PCIe 的預設值依 Figure 481。
```

① 隔著網路，安靜可能有很多原因，所以需要約定一個時間。② 在 PCIe 上，Host 懷疑 controller 出問題時，可以直接讀 CSTS（[[Q6]]），不用等計時器。

這不表示 ② 沒有用處。controller 支援的話，Keep Alive 仍然能讓它發現 Host 已經當掉，不再繼續處理命令。

回到那個失敗的命令。先讀 KAS，如果是 0，controller 沒有這個功能，拒絕是對的，該改的是 Host 程式。
--- confuse
Keep Alive 只有網路儲存能用 | PCIe 也可以用，只是選配，預設關閉
PCIe 裝置不支援 Keep Alive，就是不符合規格 | PCIe 沒有要求支援
KAS 是逾時的時間 | 它是刻度，時間要用 KATO 設定

=== 218 221
zh: 設定的 Keep Alive 時間，讀回來為什麼不一樣？重設後還在嗎？
en: Why does the Keep Alive time read back differently, and does it survive a reset?
--- zh
controller 會把 KATO 往上調整到它的刻度，太短的也會改成它能支援的最小值。所以設定之後，要用 Get Features 讀回真正使用的時間。

它的用意是容忍比較久，不會比 Host 要求的更早逾時。

重設之後要重新設定。PCIe 上的預設值是 0，也就是關閉，所以忘了設定時不會逾時，只是少了這層保護。
--- en
The controller rounds KATO up to its granularity and raises a value that is too short to the minimum it supports. After setting it, read the time really in use with Get Features.

The effect is to wait longer, never to time out earlier than the host asked.

Set it again after a reset. On PCIe the default is 0, which means off, so forgetting it causes no timeout but removes the protection.
--- answer
controller 會把 KATO 往上調整到它的刻度，太短的也會改成它能支援的最小值，所以設定之後要用 Get Features 讀回真正使用的時間。調整只會變長，不會比 Host 要求的更早逾時。

重設之後要重新設定。PCIe 上的預設值是 0，也就是關閉，忘了設定時不會逾時，只是少了這層保護。
--- figures
B §3.9.1 130 | 第二段和第三段 | 太短會怎麼調，往上對齊刻度，怎麼讀回來
B §5.2.30.1.9 F481 471 | KATO 欄位 | 單位、0 的意思、預設值
B §3.9.2 130 | 列出的五個條件 | 什麼時候計時器才會真的動
B §5.2.30 F466 458 | Keep Alive Timer 那一列 | 沒有保存時，重設後不會保留
--- explain
驗證報告寫著「設定 2 秒多一點，讀回 3 秒，資料不一致」。這個不一致是規格允許的，而且方向固定，只會變長：

```draw 760 170 | KATO 往上對齊刻度。刻度是每秒一格，設定落在 2 和 3 秒之間，controller 改用 3 秒。
line 60 80 720 80 arrow
line 100 70 100 90
line 280 70 280 90
line 460 70 460 90
line 640 70 640 90
text 100 114 "1 秒" middle
text 280 114 "2 秒" middle
text 460 114 "3 秒" middle accent
text 640 114 "4 秒" middle
text 330 34 "① Host 要求的" middle
line 330 42 330 76 arrow
line 340 66 450 66 arrow accent
text 520 60 "② 往上靠到刻度" start accent
text 380 154 "刻度由 KAS 決定，這裡假設一格是一秒" middle muted
caption 依 Base 2.4 §3.9.1 舉例。
```

① 不在刻度上，② 就往上靠。往下調的話，Host 以為還有時間，controller 卻已經宣告逾時，所以規格只允許往上。

要調整的原因有兩個。每個 controller 的計時器有自己的刻度，KAS 說明一格是多少，設定值不在刻度上，就往上靠到下一格。另外，傳輸方式或 controller 可能有最短的限制，低於它就改用那個最小值。

設定成功，也不等於計時器馬上開始走。五個條件都成立，它才是啟用的：

| 條件 | 白話的意思 |
|---|---|
| CC.EN 是 1 | controller 已經啟用 |
| CSTS.RDY 是 1 | 已經就緒 |
| CC.SHN 沒有要求關機 | Host 沒有要它關機 |
| CSTS.SHST 是一般運作 | 沒有在關機 |
| KATO 不是 0 | 有設定時間 |

少了任何一個，規格就要求 controller 不可以宣告逾時。所以關機或重設的過程中，不用擔心 Keep Alive 突然插進來。

重設之後，重新初始化會讓前四個條件成立，剩下的是 KATO。這個 Feature 在 Figure 466 標示為不會保留，沒有保存過就回到預設值。PCIe 上就是關閉，Host 要自己再設定一次。
--- confuse
讀回的時間比較長，是韌體的錯 | 規格要求往上調整，短的也會改成最小值
關機等太久，會發生 Keep Alive 逾時 | 關機期間計時器不啟用
KATO 設成 0，表示馬上逾時 | 0 表示關閉
重設後計時器會接著用原來的時間 | 沒有保存就回到預設值，PCIe 上是關閉

=== 219 222
zh: 一直都有讀寫，為什麼還是 Keep Alive 逾時？
en: I/O never stopped, so why did Keep Alive time out?
--- zh
因為這個 controller 只認 Keep Alive 命令。看 Identify 的 TBKAS，0 表示一般讀寫不算數，Host 仍然要定期送 Keep Alive。

TBKAS 是 1 時，controller 會看這段時間有沒有取得任何命令。有，就不算逾時，所以忙的時候可以少送。

不要等到快逾時才送。規格建議 Host 以逾時時間的一半為間隔來送，用一般流量時則每四分之一檢查一次。
--- en
Because this controller accepts only the Keep Alive command. Look at TBKAS in Identify. At 0, ordinary I/O does not count, and the host still has to send Keep Alive regularly.

At 1, the controller checks whether it fetched any command in the interval. If so, there is no timeout, and a busy host can send fewer.

Do not wait until the last moment. The host should send at half the timeout, or, when relying on traffic, check at every quarter of it.
--- answer
因為這個 controller 只認 Keep Alive 命令。看 Identify 的 TBKAS，0 表示一般讀寫不算數，Host 仍然要定期送 Keep Alive。1 表示這段時間只要取得過任何命令，就不算逾時。

不要等到快逾時才送。規格建議 Host 以逾時時間的一半為間隔來送，用一般流量時則每四分之一檢查一次。
--- figures
B §5.2.14.2.1 F338 346 | TBKAS 位元 | controller 用哪一種方式判斷
B §3.9.3.1 131 | 重新計時的兩個條件 | 只有 Keep Alive 命令和重新設定才算數
B §3.9.4.1 132 | 宣告逾時的三個條件 | 有流量時，怎麼判斷沒有逾時
B §3.9.4.1 F90 133 | 整張圖 | 用流量判斷時，最久要兩倍時間才會發現
B §3.9.3.2 131 | 第二段 | Host 應該多久送一次
--- explain
壓力測試跑得正順，I/O 從來沒有停過，controller 卻忽然停止工作，Error Information 裡出現 Keep Alive Timeout Expired。直覺會說「明明一直有消息」，可是 controller 可能根本沒有把讀寫當成消息。

規格有兩種判斷方式，差別就在什麼算數：

```draw 760 270 | 同樣的流量，兩種判斷方式。只認命令時，讀寫不算，要收到 Keep Alive 命令才重新計時，所以逾時。看流量時，期間取得過任何命令就不算逾時。
text 10 40 "送來的命令" start
box r1 170 20 70 32 "讀"
box r2 260 20 70 32 "寫"
box r3 350 20 70 32 "讀"
box r4 440 20 70 32 "寫"
box r5 530 20 70 32 "讀"
text 10 124 "① 只認命令" start
text 10 144 "TBKAS=0" start muted
line 170 120 600 120 arrow
text 385 108 "倒數沒有重新開始" middle
text 612 124 "逾時" start accent
text 10 214 "② 看流量" start
text 10 234 "TBKAS=1" start muted
line 170 210 380 210 arrow
line 384 210 594 210 arrow
text 277 198 "有命令，重新開始" middle
text 490 198 "有命令，重新開始" middle
text 612 214 "沒有逾時" start
caption 示意圖，依 Base 2.4 §3.9.3.1 和 §3.9.4.1 繪製。
```

① 是開頭那種情況，讀寫再多也沒有用，倒數一直在走。② 的 controller 每隔一段時間檢查一次，這段時間取得過命令就重新開始。

最保險的做法，是不管哪一種 controller，Host 都定期送 Keep Alive 命令。反過來就不行：controller 只認命令時，Host 不應該靠一般流量。

送的時機要留餘地。controller 開始倒數和 Host 開始計時不是同一刻，命令在路上也要時間。只用命令時，規格建議每隔逾時時間的一半就送。Keep Alive 走 Admin Queue，所以也要記得留位置給它，Admin Queue 塞滿時會送不出去。

看流量的方式還有一個特點，就是發現得比較慢。controller 每隔一段逾時時間才檢查一次，Host 剛好在檢查後不久消失，就要等到再下一次才會發現，最久接近兩倍的時間。
--- confuse
有 I/O 就不會逾時 | 要看 TBKAS，0 的時候只有 Keep Alive 命令算數
設成 10 秒，失聯 10 秒就一定會發現 | 看流量時，最久可能接近 20 秒
快要逾時才送 Keep Alive 就好 | 規格建議用一半的時間當間隔，替延遲留餘地
支援 TBKAS 就不能再送 Keep Alive 命令 | 可以送，兩種都算數

=== 220
zh: Keep Alive 逾時之後，Host 會看到什麼？
en: What does the host see after a Keep Alive timeout?
--- zh
controller 會停止處理命令、設定 CSTS.CFS，並在 Error Information 記下 Keep Alive Timeout Expired。Host 看到的是命令都沒有回應。

它認為 Host 已經不在了，繼續處理舊命令可能有危險，所以選擇停下來。

這不一定是 controller 壞了。恢復的方法和其他 CFS 一樣，先重設，再重新初始化。
--- en
The controller stops processing commands, sets CSTS.CFS and records Keep Alive Timeout Expired in Error Information. To the host, commands simply stop answering.

It believes that the host is gone. Going on with old commands could be dangerous, so it stops.

This does not prove that the controller is broken. Recovery is the same as for any other CFS: reset it, then initialize it again.
--- answer
controller 會停止處理命令、設定 CSTS.CFS，並在 Error Information 記下 Keep Alive Timeout Expired。Host 看到的是命令都沒有回應。它認為 Host 已經不在了，繼續處理舊命令可能有危險，所以選擇停下來。

這不一定是 controller 壞了。恢復的方法和其他 CFS 一樣，先重設，再重新初始化。
--- figures
B §3.9.5 134-135 | 列出的動作 | controller 逾時後一定要做哪幾件事
B §5.2.14.2.1 F338 366 | CQT 欄位 | 停下所有命令預期最久要多久
B §9.5 825-826 | 整節 | CFS 為 1 時怎麼恢復
B §9.6.1 826-827 | 第一段的清單 | Host 自己怎麼判斷失去聯繫
--- explain
除錯會議上，韌體的人說「是 Host 沒送 Keep Alive」，驅動程式的人說「是 controller 先不回應」。要分出先後，就看 controller 留下的痕跡。

逾時之後，controller 必須做的事有固定的內容：

```draw 760 150 | 逾時後的動作：記一筆 Error Information，停止處理命令，設定 CSTS.CFS。三件事要在 CQT 的時間內完成。之後由 Host 重設並重新初始化。
box a 10 40 110 60 "① 逾時"
line 120 70 146 70 arrow accent
box b 150 24 330 92 "② 記下 Keep Alive Timeout Expired\n停止處理命令\nCSTS.CFS 設為 1" soft
line 480 70 506 70 arrow accent
box c 510 40 240 60 "③ Host 重設，重新初始化"
text 315 138 "要在 CQT 的時間內做完" middle muted
caption 依 Base 2.4 §3.9.5 和 §9.5 整理。方框內三件事沒有表示先後。
```

① 的原因在 Host 沒有送消息。② 的三件事都做完，controller 就停在那裡，不會自己恢復。③ 要由 Host 動手。

所以線索很清楚。Error Information 裡有 Keep Alive Timeout Expired，表示 controller 是因為太久沒收到消息才停下來，接著要查 Host 為什麼沒送，例如程式卡住，或者誤以為一般讀寫就夠了（[[Q219]]）。沒讀到這一筆，還不能說是 controller 內部的錯誤，因為紀錄可能已經清掉了。

麻煩的是，這份紀錄常常讀不到。controller 已經停止處理命令，重設之前去讀，多半沒有回應；重設之後，它的內容又建議清空。所以 Host 自己要記下最後一次送 Keep Alive 的時間，再看重設後還在的 Persistent Event Log，那時有沒有 Controller Fatal Status 的事件。

還沒完成的命令也要小心。controller 說它停止了，不代表那些命令都沒做。Host 想改由另一個 controller 重送寫入時，要先確定舊的不會再生效，理由和例子在 [[Q115]]。
--- confuse
逾時後 controller 會自己恢復 | 它會停下來，等 Host 重設
CFS 是 1，就是 controller 故障 | Keep Alive 逾時也必須設定 CFS
逾時之後，舊命令都會收到失敗的 CQE | controller 停止處理命令，不保證會回覆
逾時的那一刻，所有命令就立刻停止 | 規格給 CQT 這段時間讓它停下來
