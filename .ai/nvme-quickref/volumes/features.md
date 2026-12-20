slug: features
zh: Features、電源、效能與資源
en: Features, Power, Performance and Resources
intro-zh: 同一個 Feature 可以讀出四種東西，設定值、拿到的值和真正發生的事也不一定相同。這一冊練習看清楚：這個數字是能力、要求、目前的設定，還是實際的結果。
intro-en: One feature can be read in four ways, and what was requested, what was granted and what really happened may differ. This volume practises telling a capability, a request, a present setting and an actual result apart.

=== features-01
zh: Get Features 成功了，讀到的數字為什麼不是目前的設定？
en: Get Features succeeded. Why is the number not the present setting?
--- zh
因為問的不是目前的設定。SEL 決定要讀目前、預設、保存的值，還是「這個 Feature 能怎麼改」。

先看 Figure 198 的 SEL。選了「能力」的那一種，回傳的內容要用 Figure 201 解讀，不能用 Feature 自己的欄位表。

紀錄只留回傳的數字，沒有留 SEL，之後就不知道它是什麼意思。
--- en
Because the present setting was not what was asked for. SEL chooses the present, default or saved value, or how the feature may be changed.

Look at SEL in Figure 198. When it asks for the capabilities, the result is read with Figure 201 and not with the field table of the feature.

A record that keeps the number but not SEL cannot be interpreted later.
--- figures
B198 210 | SEL | 問的是哪一種內容
B198 210 | FID | 問的是哪一個 Feature
B201 | CHANG、NSSPEC、SVBL | 能不能改、是不是每個 namespace 各自一份、能不能保存
B466 | FID 對照表 | 這個 Feature 自己的說明在哪一節
--- explain
工具把回傳的 Dword 0 直接顯示成「目前設定」。有一個 Feature 永遠顯示同一個數字，怎麼改都不變：

```draw 760 270 | SEL 有四種選擇。目前、預設、保存三種，回傳的內容用 Feature 自己的欄位表解讀。第四種是能力，回傳的內容要用 Figure 201 解讀。
box a 10 90 150 80 "① SEL\n問哪一種？" accent
line 160 110 226 44 arrow
line 160 122 226 104 arrow
line 160 138 226 164 arrow
line 160 152 226 226 arrow
box b 230 18 160 48 "目前" soft
box c 230 80 160 48 "預設" soft
box d 230 142 160 48 "保存" soft
box e 230 204 160 48 "能力" accent
line 390 42 466 88 arrow
line 390 104 466 104 arrow
line 390 166 466 120 arrow
line 390 228 466 228 arrow
box f 470 74 280 60 "② 用 Feature 自己的\n欄位表解讀"
box g 470 200 280 56 "③ 用 Figure 201 解讀：\n能不能改、能不能保存" accent
caption 依 Base 2.4 Figure 198 和 Figure 201 整理。
```

這個工具其實問了「能力」，走的是 ③ 這條路，卻用 ② 的方法解讀。能力本來就不會因為設定而改變，所以數字永遠一樣。

②的三種也可能互相不同：改了目前的值，沒有保存，重設之後就會回到另一個值。

Figure 466 像一張目錄，找到 Feature 的編號，就知道該翻到哪一節看欄位。有些 Feature 的內容不在 Dword 0，而是放在資料 buffer，只存 Dword 0 會漏掉。四種內容的觀念見 [[Q54]]。
--- confuse
命令成功，讀到的就是目前的值 | 要看 SEL
NSSPEC 是 0，只影響這個 controller | 影響的範圍要看那個 Feature 的說明
結果都在 Dword 0 | 有些 Feature 的內容在資料 buffer

=== features-02
zh: 要求的 queue 數量，為什麼和拿到的不一樣？
en: Why does the number of queues granted differ from the number requested?
--- zh
設定的時候填的是要求，完成的時候回傳的才是分配到的數量。controller 可以少給，也可以多給。

要求寫在 Figure 472 的 Dword 11，結果在 Figure 473 的 CQE Dword 0。SQ 和 CQ 分開算，兩個都從 0 開始算。

分配到數量，還不等於 queue 已經建立好。
--- en
The command carries a request, and the completion carries what was allocated. The controller may grant fewer or more.

The request is Dword 11 in Figure 472, the result Dword 0 of the CQE in Figure 473. SQs and CQs are counted separately, and both count from 0.

An allocation does not mean that the queues already exist.
--- figures
B472 | NSQR、NCQR | Host 要求幾個 SQ 和 CQ
B473 | NSQA、NCQA | controller 實際分配幾個
B36 55-58 | MQES | 每個 queue 最長可以多長，和數量是兩回事
--- explain
驅動要求十六組 queue，命令成功，接著建立到第五組就失敗。它沒有看錯 Status，而是沒有看回傳的內容：

```draw 760 240 | 三個階段。先用 Set Features 提出要求，再從 CQE 讀出分配到的數量，最後才依分配到的數量建立 CQ 和 SQ。
box a 10 50 200 90 "① 要求\nNSQR、NCQR" soft
line 210 95 266 95 arrow
box b 270 50 220 90 "② 分配到的\nNSQA、NCQA" accent
line 490 95 546 95 arrow
box c 550 50 200 90 "③ 建立\n先 CQ，再 SQ"
text 110 168 "寫在命令的 Dword 11" middle muted
text 380 168 "寫在 CQE 的 Dword 0" middle muted
text 650 168 "數量不能超過 ②" middle muted
text 380 212 "每個 queue 的長度另外看 CAP.MQES" middle muted
caption 依 Base 2.4 Figure 472 和 Figure 473 整理。
```

① 和 ② 的圖長得很像，欄位名稱只差一個字母，卻是兩個方向：R 是要求，A 是分配。命令成功只表示要求有被處理，數量要看 ②。

②的 SQ 和 CQ 可能不一樣多。好幾個 SQ 可以共用一個 CQ，所以 CQ 比較少也能用，見 [[Q13]]。

到了 ③，才真的建立 queue。長度的上限在 CAP 的 MQES，不要和數量混在一起。**數量、長度和中斷 vector 是三個各自獨立的限制。** 觀念見 [[Q16]]。
--- confuse
命令成功，就拿到要求的數量 | 要看 CQE 的 Dword 0
SQ 和 CQ 的數量一定相同 | 分開分配
MQES 是 queue 的數量 | 是每個 queue 的最大長度
設定完，queue 就可以用了 | 還要一個一個建立

=== features-03
zh: 自動省電的表格裡有好幾列，省電的順序要怎麼讀？
en: The autonomous power table has several rows. How is the order read?
--- zh
每一列的位置代表「現在在哪個 state」，內容說明「閒置多久、要換到哪個 state」。從現在的 state 那一列開始，一列一列接下去。

表格的格式看 Figure 477 的 ITPT 和 ITPS，整個功能有沒有打開看 Figure 475 的 APSTE。

每換一次 state，閒置的時間重新算，不是從一開始就全部一起倒數。
--- en
The position of a row is the present state, and its content says how long to idle and which state comes next. Start at the row of the present state and follow the chain.

The row format is ITPT and ITPS in Figure 477. Whether the function is on is APSTE in Figure 475.

The idle time starts again after each change of state. The rows do not all count down together.
--- figures
B475 | APSTE | 自動省電有沒有打開
B477 | ITPT | 在這個 state 閒置多久才換
B477 | ITPS | 換到哪個 state
B340 386 | EXLAT、NOPS | 目的地醒來要多久；是不是不能處理 I/O 的 state
B468 | PS | Host 手動選的 state，和自動轉換分開
--- explain
想知道這顆碟閒置之後會停在哪個 state。表格有兩列有內容，有人把兩個時間相加，有人只看比較長的那個：

```draw 760 240 | 一條轉換路線。在 PS0 閒置超過第一列的時間，換到 PS2。在 PS2 再閒置超過第三列的時間，換到 PS3。每次換 state 之後，時間重新開始算。
box a 10 60 160 80 "① PS0\n現在的 state" soft
line 170 100 296 100 arrow accent
text 233 88 "PS0 那一列" middle accent
text 233 124 "ITPT、ITPS" middle muted
box b 300 60 160 80 "② PS2\n重新計時" soft
line 460 100 586 100 arrow accent
text 523 88 "PS2 那一列" middle accent
text 523 124 "ITPT、ITPS" middle muted
box c 590 60 160 80 "③ PS3" accent
text 90 170 "有讀寫就回到這裡" middle muted
text 670 170 "醒來要多久看 EXLAT" middle muted
caption 依 Base 2.4 Figure 477 舉例，state 的編號只是示意。
```

讀法像跟著路標走：在 ①，看 PS0 那一列；到了 ②，換成看 PS2 那一列。中間的列如果從來不會走到，內容是什麼都沒有影響。

一列的 ITPT 是 0，表示在那個 state 不會自動轉換，路線就停在那裡。

表格是設定，不是紀錄。**它說明應該怎麼走，不能證明現在真的在 ③。** 想知道轉換的代價，到 Identify 的 power state 描述看 EXLAT。一直沒有進入省電狀態時，見 [[Q191]]；第一筆讀取很慢，見 [[Q190]]。
--- confuse
第一列寫的是第一個要去的 state | 列的位置是現在的 state，內容才是目的地
幾個時間會一起倒數 | 每換一次 state 重新算
表格寫到 PS3，現在就在 PS3 | 它是設定，不是目前的狀態
EXLAT 沒有填，就是不用等 | 是沒有回報

=== features-04
zh: 溫度變高又變慢，就能說是熱管理造成的嗎？
en: It is hotter and slower. Is thermal management the cause?
--- zh
還不能。要看熱管理有沒有真的啟動過，證據在 SMART 的轉換次數和時間，不在溫度。

門檻設定看 Figure 482 的 TMT1 和 TMT2，目前溫度和啟動的次數看 Figure 213，支不支援看 Identify 的 HCTMA。

次數增加，只證明這段期間啟動過，不能證明整段變慢都是它造成的。
--- en
Not yet. The question is whether thermal management really took effect, and the evidence is the transition counts and times in SMART, not the temperature.

The thresholds are TMT1 and TMT2 in Figure 482, the present temperature and the counts are in Figure 213, and support is HCTMA in Identify.

A higher count proves that it acted in that period, not that it caused the whole slowdown.
--- figures
B338 359-360 | HCTMA、MNTMT、MXTMT | 有沒有支援，門檻可以設在哪個範圍
B482 | TMT1、TMT2 | Host 設定的兩個門檻
B213 221 | Composite Temperature | 現在的溫度
B213 | Thermal Management 的轉換次數和時間 | 有沒有真的啟動過、總共多久
--- explain
效能測試跑到一半變慢，同時溫度超過第一個門檻。要在報告寫「因為過熱降速」，證據夠嗎？

```draw 760 250 | 三種證據的強弱。門檻是設定，溫度是當下的快照，轉換次數的差值才是啟動過的證據。要把變慢歸因於它，還要對齊時間並排除其他原因。
box a 10 50 170 90 "① 門檻\nTMT1、TMT2" dash
box b 200 50 170 90 "② 溫度\n那一刻的快照" soft
box c 390 50 170 90 "③ 次數和時間\n測試前後的差" accent
box d 580 50 170 90 "④ 排除其他原因\nlink、工作量" soft
text 95 168 "只是設定" middle muted
text 285 168 "只說有可能" middle muted
text 475 168 "證明啟動過" middle accent
text 665 168 "才能說是它造成的" middle muted
line 20 206 740 206 arrow
text 380 232 "能下的結論越來越強" middle muted
caption 依 Base 2.4 Figure 482 和 Figure 213 整理。
```

① 和 ② 合起來，只能說「有可能啟動」。③ 要在測試前後各讀一次，看差值，因為它是從出廠累計到現在的數字。

兩個門檻對應輕度和重度兩種降速，所以次數和時間也分成兩組，要看是哪一組增加。

即使 ③ 增加了，還有 ④。同一段時間 link 變窄、工作量改變，或進入省電狀態，也會變慢。怎麼分辨見 [[Q193]]，link 的寬度見 [[init-04]]。
--- confuse
溫度超過 TMT1，就一定在降速 | 看次數和時間有沒有增加
次數不是 0，就是剛剛發生的 | 它是累計的，要看差值
沒有啟動 HCTM，就不會因為過熱變慢 | 裝置可能有自己的保護

=== features-05
zh: HMB 的位址沒有變，就能說是還回同一塊記憶體嗎？
en: The HMB address is unchanged. Is it the same memory being returned?
--- zh
不能。MR 的意思是「和之前同一塊，而且內容沒有動過」。只要內容被清掉或改過，就不能這樣宣稱。

看 Figure 545 的 EHM 和 MR：一個是要不要啟用，一個是這塊記憶體是不是原來那一塊。

內容動過了，就當成新的 HMB，不要設 MR。
--- en
No. MR says that it is the same memory as before and that its content has not been touched. Once the content has been cleared or changed, the claim is false.

In Figure 545, EHM says whether to enable the buffer, and MR whether this is the memory used before.

If the content has changed, treat it as a new buffer and leave MR clear.
--- figures
B545 517 | EHM | 要不要讓 controller 使用
B545 517 | MR | 是不是原來那一塊，內容有沒有保留
B338 357 | HMPRE、HMMIN | controller 想要多少、最少要多少
--- explain
驅動在省電前收回 HMB，醒來後再還回去。位址、大小都相同，為了保險，它先把內容清成 0，然後設定 MR：

```draw 760 240 | 判斷能不能設 MR。要同時符合三個條件：位址和大小相同、描述子相同、內容沒有動過。任何一個不符合，就當成新的 HMB。
box a 10 40 170 80 "① 位址和\n大小相同？" soft
line 180 80 206 80 arrow
box b 210 40 170 80 "② 描述的清單\n也相同？" soft
line 380 80 406 80 arrow
box c 410 40 170 80 "③ 內容\n沒有動過？" accent
line 580 80 606 80 arrow
box d 610 40 140 80 "可以設 MR" accent
line 95 120 95 170 arrow
line 295 120 295 170 arrow
line 495 120 495 170 arrow
box e 10 174 570 44 "有一個不是：當成新的 HMB，不要設 MR" dash
caption 依 Base 2.4 Figure 545 整理。
```

前兩個條件都符合，卻在 ③ 出錯。清成 0 的好意，反而讓 controller 用到被改過的內容，結果無法預期。

Figure 545 只看得到這次的要求，看不到 Host 有沒有守規矩。所以只讀 Feature 的值，不能證明 MR 設得對，要有 Host 自己的紀錄。

什麼時候可以收回、重設之後要怎麼做，見 [[Q226]]。
--- confuse
位址一樣，就可以設 MR | 內容也要保留
把內容清成 0 比較安全 | 清掉就不是原來的內容了
EHM 啟用成功，就表示 MR 沒有設錯 | controller 不一定檢查得出來

=== features-06
zh: 權重設定好了，IOPS 為什麼沒有照比例？
en: The weights are set. Why does IOPS not follow the ratio?
--- zh
權重分配的是「拿命令的機會」，不是完成的速度。命令大小和讀寫比例不同，同樣的機會做出來的 IOPS 就不同。

先看 Figure 41 的 AMS，有沒有選用權重的方式；再看 Figure 467 的 HPW、MPW、LPW 和 AB；最後看各個 SQ 的優先權。

SQ 裡沒有命令在等時，輪到它也沒有作用。
--- en
A weight shares out the chances to fetch commands, not the speed of finishing them. With different sizes and mixes, equal chances give different IOPS.

See whether AMS in Figure 41 selects weighted arbitration, then HPW, MPW, LPW and AB in Figure 467, and finally the priority of each SQ.

A turn is wasted when the SQ has no command waiting.
--- figures
B36 58 | AMS | controller 支援哪些仲裁方式
B41 61 | AMS | Host 現在選的是哪一種
B467 | HPW、MPW、LPW | 三個優先權，一輪各可以拿幾筆
B467 | AB | 一次最多連續拿幾筆，算法和權重不同
--- explain
高優先權的權重是低優先權的兩倍，實測的 IOPS 卻幾乎一樣。先別說是 controller 排錯了：

```draw 760 250 | 三個階段。仲裁依權重決定從哪個 SQ 拿命令；拿到之後，執行時間依命令大小和種類不同；最後才是完成的 IOPS。權重只影響第一階段。
box a 10 50 220 90 "① 拿命令的機會\nAMS、權重、AB" accent
line 230 95 266 95 arrow
box b 270 50 220 90 "② 執行的時間\n大小、讀或寫" soft
line 490 95 526 95 arrow
box c 530 50 220 90 "③ 完成的 IOPS" soft
text 120 168 "權重只管這裡" middle accent
text 380 168 "大的命令花比較久" middle muted
text 640 168 "量到的是這裡" middle muted
caption 依 Base 2.4 Figure 467 和 §3.4.4 整理。
```

設定寫在 ①，量到的是 ③，中間隔著 ②。兩邊的命令大小不同，③ 就不會照 ① 的比例。

讀 ① 也要小心。權重的欄位從 0 開始算，AB 則是用指數表示，**同一張圖裡，兩種欄位的算法不同**。

要驗證仲裁，就讓兩邊的命令完全相同，而且一直有命令在等，再比較 ③。仲裁的觀念見 [[Q41]]；想直接限制速度，見 [[Q362]]。
--- confuse
權重的比例就是 IOPS 的比例 | 只是拿命令的機會
設定了權重就會生效 | 還要在 CC 選用這種仲裁方式
AB 和權重的算法一樣 | AB 用指數，權重從 0 開始算

=== figures
B464 | Set Features 的共同部分。看 FID 是哪一個 Feature，SV 是要不要保存。 | The common part of Set Features: FID names the feature, and SV asks for the value to be saved.
B294 | 一種 FDP 設定的內容：分成幾組、有幾個 handle、一個 Reclaim Unit 多大。 | One FDP configuration: how many groups and handles it has and how large a Reclaim Unit is.
N21 | 一個 Reclaim Unit Handle 現在還能寫多少、大概還能用多久。 | How much can still be written through one Reclaim Unit Handle, and roughly for how long.
B471 | 揮發寫入快取現在有沒有開啟。怎麼配合 FUA 和 Flush 一起判斷，見 [[io-04]]。 | Whether the volatile write cache is enabled now. [[io-04]] reads it together with FUA and Flush.
B543 | 中斷合併的兩個條件：累積幾筆、最多等多久。沒有收到中斷時也要看，見 [[init-05]]。 | The two conditions for coalescing interrupts: how many entries and how long to wait. See [[init-05]] for a missing interrupt.
