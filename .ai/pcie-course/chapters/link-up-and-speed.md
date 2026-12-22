slug: link-up-and-speed
number: 8
old: 8 19
title: 連線怎麼建立，為什麼會降速
title-en: How a link comes up, and why it runs slower than expected

--- before
第 3 章從「裝置已經可以讀設定空間」開始。這一章往前一步：裝置剛接上電，兩端還沒有任何默契，怎麼變成一條能傳資料的連線。

讀完之後，你可以說出連線建立的順序，也能在速度或寬度不如預期時，判斷是哪一邊的限制，還是訊號有問題。

--- story
你買了一顆支援 16 GT/s、四條 Lane 的 NVMe SSD，插上主機板，作業系統也認得它。可是量出來的讀取速度只有預期的一半。查了一下，連線現在是 8 GT/s，寬度沒有少。

GT/s 是傳輸速率的單位，表示每條 Lane 每秒傳幾十億次；Lane 是一組送、一組收的線路。每條 Lane 的速度少一半，四條加起來能搬的資料也少一半。

SSD 沒有壞，主機也沒有報錯。這是因為 PCIe 的連線不是一插上就用最快的速度。它先用最慢的速度建立起來，再試著往上換；換不上去，就留在比較慢的速度繼續工作。

```draw 760 310 | 連線先用 2.5 GT/s 走過四個狀態，再經過 Recovery 換到更快的速度
text 10 22 "先用 2.5 GT/s 建立連線" muted
box d 10 36 160 64 "1 Detect\n對面有沒有東西" soft
box p 200 36 160 64 "2 Polling\n先聽懂對方的訊號" soft
box c 390 36 160 64 "3 Configuration\n決定寬度和編號" soft
box l 580 36 170 64 "4 L0\n可以傳資料了" accent
line 170 68 198 68 arrow
line 360 68 388 68 arrow
line 550 68 578 68 arrow
box r 380 150 370 134 "" soft
line 665 100 665 206 arrow
text 394 174 "Recovery：暫停傳資料，換速度" strong
box s 580 208 158 60 "5 講好新的速度\n兩端一起換過去"
box e 392 208 158 60 "6 Equalization\n調整送出的訊號"
line 580 238 552 238 arrow
box n 200 208 150 60 "7 回到 L0\n用新的速度傳" accent
line 392 238 352 238 arrow
text 10 234 "兩端都支援更快\n的速度，才會往下換" muted
caption 圖 1：連線建立的順序。前四步都用 2.5 GT/s；第 5、6 步都在 Recovery 裡面。要換到好幾級以上的速度時，第 5、6 步會重複幾次。
```

=== 前四步：從有沒有東西，到可以傳資料
兩端的硬體各自照著同一套狀態走，這套狀態叫 LTSSM。整個過程不需要軟體參與，軟體這時也還看不到裝置。

- Detect：送出端看線路的另一頭有沒有接著東西。沒有就一直停在這裡，插槽空著就是這個樣子。
- Polling：兩端開始互送固定格式的訊號，叫做 Training Sequence。先靠它對準每個位元的位置，再對準每個符號的位置。
- Configuration：把各條 Lane 編號，決定哪幾條組成這條連線。
- L0：正常工作的狀態，封包從這裡開始才送得出去。

Training Sequence 不只用來對準。兩端會在裡面寫上自己支援哪些速度，所以走到 L0 的時候，雙方已經知道能不能更快。

到了 L0，資料連結層還要再做一次自己的準備，包括交換接收空間的大小（第 9 章）。兩件事都完成，上層的要求才能通過。**實體層連上了，不等於裝置已經可以讀寫。**

@ B §4.2.6 444-445 | 每個狀態的目的
@ B §4.2.5.10 441 | 為什麼都從 2.5 GT/s 開始
@ B §3.2.1 265-268 | 資料連結層還要做什麼準備

=== 寬度：能用幾條 Lane
寬度在 Configuration 決定。插槽和 SSD 都是四條 Lane，也不保證最後是四條：例如有一條一直收不到對方的訊號，就不會算進這條連線。

規格只要求一個 ×4 的埠做得到 ×4 和 ×1，中間的 ×2 可以做也可以不做。所以壞掉一條 Lane 之後，有的產品變成 ×2，有的直接變成 ×1。

連線建立之後，寬度也可能再變：

- 某條 Lane 一直出錯，硬體可以退出 L0，重新設定成比較窄的連線。
- 為了省電而變窄。使用 Flit 傳輸、而且兩端都支援的連線，有一種叫 L0p 的做法，資料少的時候只留幾條 Lane 工作，需要時再打開。這時看到的寬度變小不是故障。

@ B §4.2.5.11.1 442 | 哪些寬度一定要支援
@ B §4.2.7.4.4 509 | 因為出錯而變窄
@ B §4.2.6.7 445-446 | L0p 怎麼減少工作的 Lane
@ B §7.5.3.8 T7-26 978 | 寬度欄位包含連線建立之後的變化

=== 速度：由最小的那個上限決定
走到 L0 之後，兩端如果都支援更快的速度，就進入 Recovery 換過去。能換到多快，看三個上限裡最小的那一個。

```draw 760 226 | SSD 支援的速度、上面的埠支援的速度、軟體設的上限，取最小的
box a 10 14 220 64 "SSD 宣告的速度\n最高 16 GT/s"
box b 270 14 220 64 "上面的埠宣告的速度\n最高 16 GT/s"
box c 530 14 220 64 "軟體設的上限\n最高 8 GT/s" accent
line 120 78 120 112 380 112
line 640 78 640 112 380 112
line 380 78 380 146 arrow
box r 270 148 220 64 "連線的目標\n8 GT/s" soft
text 506 184 "取最小的那一個" muted
caption 圖 2：速度的三個上限。數字是例子：兩端都支援 16 GT/s，軟體的上限卻留在 8 GT/s，連線就只會到 8 GT/s。
```

軟體的上限寫在上面那個埠的 Target Link Speed 欄位。改了它不會馬上生效，還要在同一個埠寫入 Retrain Link，讓連線重新進入 Recovery。

兩端宣告的速度也可能比產品規格上寫的低。連線如果不可靠，任一端都可以把那個速度從自己的清單拿掉，對方看到的就是一個比較慢的裝置。怎樣算不可靠，由產品自己決定。

@ B §6.11 750-751 | 軟體的上限和兩端的能力怎麼一起決定速度
@ B §7.5.3.19 T7-36 1001 | Target Link Speed 欄位
@ B §7.5.3.7 T7-24 971-972 | Retrain Link 欄位

=== Equalization：速度越快，訊號越需要調整
訊號經過主機板上的線路和接頭會變形，速度越快越嚴重。從 8 GT/s 開始，第一次換到某個速度時，兩端要先做 Equalization：接收的一方告訴送出的一方怎麼調整波形，直到自己收得清楚。

```draw 760 250 | 兩個方向輪流調整：先由 SSD 要求上面的埠調整，再由埠要求 SSD 調整
text 10 24 "先調往下的方向" strong
box a 10 38 200 56 "上面的埠\n送出訊號" soft
box b 550 38 200 56 "SSD\n檢查收得清不清楚"
line 210 54 548 54 accent arrow
line 550 80 212 80 dash muted arrow
text 380 46 "測試用的訊號" middle accent
text 380 100 "要求換一種波形" middle muted
text 10 144 "再調往上的方向" strong
box c 10 158 200 56 "上面的埠\n檢查收得清不清楚"
box d 550 158 200 56 "SSD\n送出訊號" soft
line 550 174 212 174 accent arrow
line 210 200 548 200 dash muted arrow
text 380 166 "測試用的訊號" middle accent
text 380 220 "要求換一種波形" middle muted
caption 圖 3：Equalization 的核心是「收的人說了算」。兩個方向分開調整，結果可以不同。
```

調好的設定會存起來，之後回到同一個速度就不用重做。

通常要一級一級來：8 GT/s 做完，才做 16 GT/s，再往上也一樣。兩個例外都要兩端都支援 32 GT/s 以上，而且雙方都同意：一個是跳過 8 和 16，直接從 32 GT/s 做起；另一個是雙方都說不需要，整個省略。

這一步沒做好，通常就用不了那個速度。照這樣推論，線路太長或接頭接觸不良時，連線可能還是建立得起來，只是停在比較慢的速度。這是從前面的規則推出來的，規格沒有直接這樣寫。

@ B §4.2.4 392 | 什麼時候一定要做
@ B §4.2.4 393 | 一級一級做，以及跳過的條件
@ B §4.2.4 F4-41 403 | 兩個方向各在哪個階段調整

=== 換不上去，或用到一半不穩，會退到哪裡
連線不會因為一次換速度失敗就斷掉。退到哪裡，看它是在換速度的時候失敗，還是本來好好的速度變得不能用。

```draw 760 266 | 換速度失敗會回到換之前的速度；原本的速度變得不能用會退到 2.5 GT/s
text 10 22 "情況一：想換到更快，沒有成功" strong
box a 10 36 190 60 "8 GT/s\n正常工作" soft
box b 285 36 190 60 "16 GT/s\n兩端對不準"
box c 560 36 190 60 "8 GT/s\n回到換之前的速度" soft
line 200 66 283 66 arrow
line 475 66 558 66 arrow dash
text 10 156 "情況二：原本的速度變得不能用" strong
box d 10 170 190 60 "16 GT/s\n訊號變差" soft
box e 285 170 190 60 "16 GT/s\n重新對準也失敗"
box f 560 170 190 60 "2.5 GT/s\n從最慢的重新開始" accent
line 200 200 283 200 arrow
line 475 200 558 200 arrow dash
text 10 254 "原本是 64 GT/s 時，情況二先退到 32 GT/s。" muted
caption 圖 4：兩種失敗，退到的地方不同。速度是例子。
```

情況一之後，提出要求的一端不能馬上再試同一個或更快的速度。它要等回到 L0 滿 200 毫秒，或是看到對方重新宣告支援更快的速度，看哪個先發生。情況二退下來之後，也還是可以再試著往上換。

連最慢的速度也對不準時，連線才會真的斷掉，回到 Detect 從頭來過。對軟體來說，這就像裝置被拔掉。

@ B §4.2.7.4.1 487 | 對不準時退到哪個速度
@ B §6.11 751 | 失敗之後多久可以再試
@ B §3.2.1 265-266 | 連線斷掉對上層的影響

=== 怎麼看出是哪一種降速
回到開頭那顆 SSD。先比較三個地方，再看狀態位元：

| 看哪裡 | 問什麼 |
|---|---|
| 兩端的 Link Capabilities | 兩邊最高各支援多快、多寬。有一邊只到 8 GT/s，那就是正常結果。寬度要小心：這裡寫的 Lane 數，可以比插槽實際接的線還多 |
| 上面那個埠的 Target Link Speed | 軟體的上限是不是設得太低 |
| Link Status | 現在實際的速度和寬度 |

三個上限都有 16 GT/s，實際卻是 8 GT/s，才往訊號的方向查。這時看上面那個埠的 Link Status 裡的兩個位元，它們說明速度或寬度為什麼變過：

| 位元 | 被設起來的意思 |
|---|---|
| Link Bandwidth Management Status | 軟體要求的重新訓練做完了，或硬體因為連線不可靠而換了速度或寬度 |
| Link Autonomous Bandwidth Status | 硬體為了別的原因換的，例如省電 |

這兩個位元只有 Root Port 和 Switch 的下行埠才有，而且埠要支援對應的通知功能。它們沒有被設起來，只能說沒有這項紀錄。

還有一個位元容易誤會。Link Training 只有在 Configuration、Recovery，或剛要求重新訓練時是 1，在 Detect 和 Polling 時是 0。**讀到 0 不代表連線已經建立好了。**要確認連線可用，看 Data Link Layer Link Active；埠要支援這項回報，這個位元才有意義。

@ B §7.5.3.6 T7-23 967 | 最高速度和寬度
@ B §7.5.3.8 T7-26 978-979 | 實際的速度、寬度和兩個狀態位元
@ B §7.5.3.8 T7-26 978-979 | Link Training 什麼時候是 1

--- confuse
插上去就用最快的速度連線 | 每次都先用 2.5 GT/s 建立，再經過 Recovery 往上換
速度變慢就是裝置壞了 | 可能是一邊只支援到那裡、軟體設了上限、為了省電，或訊號不夠好
×4 的連線少一條 Lane 就變成 ×3 | 沒有 ×3。會變成 ×2 或 ×1，而 ×2 不是每個產品都支援
改了 Target Link Speed，速度就會變 | 還要寫入 Retrain Link，連線才會重新協商
Link Training 是 0，表示連線建立好了 | 停在 Detect 或 Polling 時也是 0

--- check
SSD 和主機板都支援 16 GT/s，連線卻停在 8 GT/s。第一件要查的是什麼？ | 上面那個埠的 Target Link Speed。它是三個上限裡唯一由軟體設定的，查起來最快。上限沒問題，再查 16 GT/s 的 Equalization 有沒有成功，還有線路和接頭。
連線本來是 16 GT/s，跑了幾天變成 2.5 GT/s。這和「換不上 16 GT/s」有什麼不同？ | 換不上去時，會回到換之前的速度。退到 2.5 GT/s，表示原本能用的 16 GT/s 變得不能用，重新對準也失敗，要查訊號為什麼變差。
為什麼規格要大家都從 2.5 GT/s 開始？ | 兩端一開始不知道對方支援什麼。2.5 GT/s 是每個裝置都會的速度，先用它交換清單，才知道能不能更快。

--- next
連線建好了，封包可以開始送。第 9 章看兩件事：接收的一方空間不夠時怎麼辦，以及封包在路上壞掉時，怎麼補送一份。

--- zh
PCIe 的連線不是一插上就用最快的速度。它先用 2.5 GT/s 建立起來，再試著往上換。換不上去，就留在比較慢的速度繼續工作。

1. Detect 看對面有沒有東西，Polling 對準訊號，Configuration 決定用幾條 Lane，到了 L0 才能傳資料。
2. 兩端在建立連線時交換各自支援的速度。都支援更快，就進入 Recovery 換過去。
3. 能換到多快，看三個上限裡最小的：裝置宣告的、上面的埠宣告的、軟體設在 Target Link Speed 的。
4. 從 8 GT/s 開始，第一次換到某個速度要先做 Equalization，由接收的一方要求對方調整訊號。兩端都同意時可以省略。
5. 換速度失敗，回到換之前的速度。原本能用的速度變得不能用，就退到 2.5 GT/s；原本是 64 GT/s 時，先退到 32 GT/s。

降速時先比較兩端的 Link Capabilities 和軟體的上限，都沒有問題，再往訊號的方向查。Link Training 讀到 0 不代表連線建立好了，停在 Detect 或 Polling 時也是 0。

--- en
A PCIe link does not start at its highest speed. It comes up at 2.5 GT/s and then tries to move up. When a higher speed does not work, the link stays at a lower one and keeps working.

1. Detect looks for something at the other end, Polling aligns the signals, Configuration decides which lanes form the link, and only in L0 can data move.
2. While the link comes up, both ends exchange the speeds they support. If both support more, they enter Recovery and change.
3. The smallest of three limits decides the speed: what the device advertises, what the port above it advertises, and what software sets in Target Link Speed.
4. From 8 GT/s on, the first change to a speed includes equalization, in which the receiving end asks the other end to adjust its signal. It can be left out when both ends agree.
5. If a change fails, the link goes back to the speed it had before. If a speed that worked stops working, the link falls back to 2.5 GT/s, or first to 32 GT/s when it was running at 64 GT/s.

When a link is slow, compare the Link Capabilities of both ends and the software limit first, and look at the signal only when these are fine. Link Training reading 0 does not mean that the link is up; it is also 0 in Detect and Polling.
