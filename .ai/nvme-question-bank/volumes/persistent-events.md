slug: persistent-events
zh: Persistent Event Log：事後還原發生過什麼
en: Persistent Event Log: reconstructing what happened
intro-zh: 裝置送回來分析時，最想知道的是它經歷過什麼。Persistent Event Log 把重大事件留在裝置裡，斷電和重設都不會消失。這一冊說明它記了哪些事、怎麼完整讀出來，以及時間看起來不對時該怎麼想。
intro-en: When a device comes back for analysis, the first question is what it went through. The Persistent Event Log keeps major events inside the device, and neither power loss nor reset removes them. This volume covers what it records, how to read it completely, and what to think when the times look wrong.

=== 205
zh: 這顆碟有記錄溫度過高，那顆沒有，是壞了嗎？
en: One drive recorded overheating and another did not. Is something broken?
--- zh
不一定，先看它支援記哪些事。Identify 的 PES 說明有沒有這份 log，log 開頭的 SEB 再逐項說明支援哪些事件。

有些事件是必須記的，例如更新韌體、上電和重設。溫度過高和設定變更則是選配。

有支援、也真的發生了，仍可能沒有紀錄，因為太頻繁的事件可以不再記。
--- en
Not necessarily. See first what it is able to record. PES in Identify tells whether the log exists, and SEB in the log header lists the supported events one by one.

Some events must be recorded, such as firmware commits, power-on and resets. Overheating and changes of settings are optional.

Even a supported event that really happened may be missing, because events that come too often may be left out.
--- answer
不一定，先看它支援記哪些事。Identify 的 PES 說明有沒有這份 log，log 開頭的 SEB 再逐項說明支援哪些事件。有些事件是必須記的，例如更新韌體、上電和重設；溫度過高和設定變更則是選配。

有支援、也真的發生了，仍可能沒有紀錄，因為太頻繁的事件可以不再記。
--- figures
B §5.2.14.2.1 F338 355-356 | PES 位元 | 有沒有這份 log
B §5.2.13.1.14 F233 249 | SEB 欄位 | 這個裝置會記哪些事件
B §5.2.13.1.14.1 F236 251 | O/M 欄和附註 | 哪些一定要支援，哪些是選配
B §5.2.13.1.14 244 | The controller shall log all supported events 開頭的那段 | 什麼情況可以不記
--- explain
兩顆同型號的碟放在同一個機箱，只有一顆留下 Thermal Excursion。要判斷是不是漏記，從外往內問三個問題：

```draw 760 210 | 三層判斷。第一層 PES，有沒有這份 log。第二層 SEB，支不支援這種事件。第三層，發生時有沒有被記下，太頻繁時可以省略。
box a 20 40 210 90 "① 有這份 log 嗎？\nIdentify 的 PES" soft
line 230 85 266 85 arrow accent
box b 270 40 210 90 "② 支援這種事件嗎？\nlog 開頭的 SEB" soft
line 480 85 516 85 arrow accent
box c 520 40 220 90 "③ 發生時有記下嗎？\n太頻繁可以不記" accent
text 125 156 "不支援就不會有" middle muted
text 375 156 "選配，沒有很正常" middle muted
text 630 156 "到這裡才談得上漏記" middle muted
caption 依 Base 2.4 §5.2.13.1.14 整理。
```

② 最常是答案。規格把事件分成三類，有支援這份 log 就一定要有的、支援那個命令才要有的，以及完全選配的。Format 和 Sanitize 屬於第二類，溫度屬於第三類。

③ 同一種事件短時間內一直發生時，controller 可以停止記錄重複的，門檻由廠商決定。所以「只有一筆」不代表只發生一次。

所以比較兩顆碟之前，先把兩邊的 SEB 放在一起看。同型號但韌體版本不同，支援的事件也可能不一樣。
--- confuse
支援 Persistent Event Log，就會記下所有事件 | 支援哪些，要看 SEB
沒有紀錄，就是沒有發生 | 可能不支援，也可能因為太頻繁而省略
兩顆同型號的碟，支援的事件一定相同 | 韌體版本不同就可能不同，要各自看 SEB

=== 206 207 212
zh: 讀到一半出現 Command Sequence Error，做錯了什麼？
en: Command Sequence Error halfway through reading. What went wrong?
--- zh
順序不對。要先請 controller 建立一份讀取用的內容，也就是 reporting context，才能分段讀。沒有建立就讀，或已經有了又建立，都會得到這個錯誤。

分段讀的時候，新的事件可能還在發生。先固定一份，前後才對得起來。

重設會讓這份內容消失，事件本身還在。重設之後要重新建立，從頭再讀。
--- en
The order is wrong. The controller has to create a fixed copy for reading, the reporting context, before the log can be read in parts. Reading without one, or creating one when it already exists, gives this error.

New events may occur while the parts are read. Fixing a copy first keeps them consistent.

A reset removes this copy but not the events. Create it again and read from the start.
--- answer
順序不對。要先請 controller 建立一份讀取用的內容，也就是 reporting context，才能分段讀，讀完要釋放。沒有建立就讀，或已經有了又建立，都會得到這個錯誤。

重設會讓這份內容消失，事件本身還在。重設之後要重新建立，從頭再讀。
--- figures
B §5.2.13.1.14 F232 246 | ACT 欄位的四種動作 | 建立、讀取、釋放，以及各自什麼時候會失敗
B §5.2.13.1.14 245 | 保留條件的清單 | 這份內容什麼時候會消失
B §5.2.13.1.14 245 | 中間那一段 | 建立之後發生的事件怎麼處理
--- explain
工具第一次執行很正常，中途按了取消，再執行就一直失敗。原因是上一次建立的內容沒有釋放，還留在 controller 裡。正確的流程有頭有尾：

```draw 760 220 | 三個動作依序進行。建立並讀第一段，接著讀其他段，最後釋放。中途重設會讓內容消失，要回到第一步。
box a 20 50 200 70 "① 建立\n順便讀第一段" accent
line 220 85 276 85 arrow accent
box b 280 50 200 70 "② 讀取其他段\n可以很多次"
line 480 85 536 85 arrow accent
box c 540 50 200 70 "③ 釋放\n讀完一定要做" soft
line 380 120 380 160 dash
line 380 160 120 160 dash
line 120 160 120 124 arrow dash
text 380 184 "中途重設，內容消失，要從 ① 重來" middle
caption 依 Base 2.4 Figure 232 整理。
```

① 已經有一份時再建立，會失敗。不確定有沒有，可以用另一種「建立並只讀開頭」的動作，它遇到既有的也會成功，並且用 RCE 說明原本就有。

② 建立之後新發生的事件照樣會記錄，只是不會出現在這一份裡。想看到它們，就要釋放再建立。

③ 沒有東西可以釋放時，釋放也會成功，所以工具一開始先釋放一次，就能避開上面的問題。
--- confuse
Command Sequence Error 表示 log 壞了 | 只是動作的順序不對
建立之後發生的事件會遺失 | 有記下來，下次建立時就看得到
讀完就會自動釋放 | 要自己送出釋放的動作，否則下次建立會失敗

=== 208 209
zh: 想查一件過去的事，該找哪一種事件？
en: Which event should you look for when tracing something in the past?
--- zh
先想那件事是誰引起的。Host 下過的命令，找 Firmware Commit、Change Namespace、Format 和 Sanitize 這幾種。裝置自己遇到的狀況，找上電、硬體錯誤和溫度。

Format 和 Sanitize 各有開始和完成兩種事件，只有開始沒有完成，可能還在進行，也可能中途出了事。

更新韌體的事件連失敗的也會記，而且附上當時的 Status。
--- en
Ask first who caused it. For commands the host sent, look at Firmware Commit, Change Namespace, Format and Sanitize. For what befell the device itself, look at power-on, hardware errors and temperature.

Format and Sanitize each have a start and a completion event. A start without a completion means that it is still running, or that something cut it short.

The firmware event is recorded for failures too, along with the status at the time.
--- answer
先想那件事是誰引起的。Host 下過的命令，找 Firmware Commit、Change Namespace、Format 和 Sanitize 這幾種。裝置自己遇到的狀況，找上電、硬體錯誤和溫度。

Format 和 Sanitize 各有開始和完成兩種事件，只有開始沒有完成，可能還在進行，也可能中途出了事。更新韌體的事件連失敗的也會記，而且附上當時的 Status。
--- figures
B §5.2.13.1.14.1 F236 251 | 整張表 | 一共有哪些事件
B §5.2.13.1.14.2.2 F238 252 | OFR、NFR、SRFCC | 更新前後的版本，以及那筆命令的結果
B §5.2.13.1.14.2.6 258 | 第一段 | Change Namespace 只記成功的命令
B §5.2.13.1.14.2.1 251-252 | 第一段 | SMART 快照多久留一次
--- explain
客戶說「這顆碟某天開始變慢，我們什麼都沒做」。把事件依來源分成兩排，就知道要驗證的是哪一句：

```draw 760 250 | 兩排事件放在同一條時間軸上。上排是 Host 的命令：韌體更新、namespace 變更、Format、Sanitize。下排是裝置自己的狀況：上電和重設、硬體錯誤、溫度過高、SMART 快照。
text 10 44 "Host 做過什麼" start
box a 150 20 140 46 "① Firmware\nCommit" soft
box b 300 20 150 46 "② Change\nNamespace" soft
box c 460 20 130 46 "③ Format" soft
box d 600 20 140 46 "④ Sanitize" soft
line 20 120 740 120 arrow muted
text 380 110 "依時間排在一起看" middle muted
text 10 184 "裝置遇到什麼" start
box e 150 160 140 46 "⑤ 上電、重設"
box f 300 160 150 46 "⑥ 硬體錯誤"
box g 460 160 130 46 "⑦ 溫度過高"
box h 600 160 140 46 "⑧ SMART 快照"
caption 依 Base 2.4 Figure 236 分類，只列出常用的幾種。
```

①～④ 是 Host 這一邊的動作，⑤～⑧ 是裝置自己的經歷。先在上排找那一天附近有沒有命令，再看下排有沒有溫度或硬體的問題，「什麼都沒做」是真是假就很清楚。

SMART 快照特別好用。支援這份 log 的裝置，通電時至少每 24 小時會留一份完整的 SMART。把前後兩份相減，就知道那段時間寫了多少、溫度多高，不必靠外部的監控。

也要知道每種事件的限制。Change Namespace 只記成功的管理命令，所以失敗的嘗試不會出現。Set Feature 是選配，而且設定沒有真的改變時可以不記。
--- confuse
更新韌體失敗就不會有紀錄 | 會有，而且記下失敗的 Status
只有 Format 的開始事件，表示還在進行 | 也可能中途斷電，要看現在的狀態，見 [[Q123]]
每一筆失敗的讀寫都會記在這裡 | 它記重大事件，單筆命令的錯誤在 Error Information（[[Q106]]）

=== 213
zh: 怎麼確定這份 log 有完整讀完？
en: How can you be sure the log was read completely?
--- zh
比對兩件事。讀到的總長度要等於 TLL，事件的筆數要等於 TNEV。

每一筆事件長度不同，只能靠它自己開頭的 EHL 和 EL 算出下一筆在哪裡。任何一筆算錯，後面就全部錯位。

分段讀的時候還要看 GNUM。讀之前和讀之後不一樣，表示中間換了一份，這次讀到的不能用。
--- en
Compare two things. The total length read must equal TLL, and the number of events must equal TNEV.

Events differ in length, so the next one is found only from EHL and EL at the start of each. One mistake shifts everything after it.

When reading in parts, watch GNUM as well. If it differs before and after, the copy changed in between and what was read cannot be used.
--- answer
比對兩件事。讀到的總長度要等於 TLL，事件的筆數要等於 TNEV。每一筆事件長度不同，只能靠它自己開頭的 EHL 和 EL 算出下一筆在哪裡，任何一筆算錯，後面就全部錯位。

分段讀的時候還要看 GNUM。讀之前和讀之後不一樣，表示中間換了一份，這次讀到的不能用。
--- figures
B §5.2.13.1.14 F233 247 | TNEV、TLL、GNUM 欄位 | 應該有幾筆、總共多長、是不是同一份
B §5.2.13.1.14 F234 249-250 | EHL、EL、VSIL 欄位 | 每一筆事件有多長
B §5.2.13.1.14 245 | 最後一段和下面的清單 | GNUM 不同時要怎麼做
--- explain
解析工具跑出一筆「類型不存在的事件」，通常不是裝置寫錯，是工具走錯了位置。每一筆都像一個大小不一的包裹，標籤上寫著自己多長：

```draw 760 200 | log 由開頭和一筆一筆事件組成。每筆事件有事件開頭、廠商資料和事件內容。下一筆的位置由這一筆的長度算出。
box h 10 40 150 60 "① log 開頭\nTLL、TNEV、GNUM" soft
box e1 164 40 110 60 "② 事件開頭\nEHL、EL" accent
box v1 278 40 100 60 "③ 廠商資料\n可能沒有" dash
box d1 382 40 110 60 "④ 事件內容"
box e2 496 40 110 60 "事件開頭\nEHL、EL" accent
box r 610 40 140 60 "……"
line 168 124 490 124 accent
line 490 124 490 104 arrow accent
text 328 146 "用這一筆的長度，找到下一筆" middle accent
text 85 124 "先讀這裡" middle muted
caption 依 Base 2.4 Figure 233 和 Figure 234 繪製，方塊大小不代表實際長度。
```

① 先知道應該有幾筆、總共多長。② 說明這一筆從哪裡到哪裡。③ 夾在中間，常常被忘記。④ 才是要解讀的內容。照著長度一筆一筆走，走完剛好等於 TLL，才算完整。

最常見的錯誤是忘了廠商資料。它夾在開頭和內容中間，長度寫在 VSIL，而且已經算在 EL 裡。工具如果以為內容緊接在開頭後面，遇到有廠商資料的裝置就會解錯。
--- confuse
每一筆事件的大小固定 | 要照每一筆自己的長度走
TNEV 是總共發生過幾次 | 它是這一份裡有幾筆，舊的可能已經移除
讀取命令都成功，就表示讀完整了 | 還要比對 TLL、TNEV，以及前後的 GNUM

=== 214 215
zh: 設定了時間，過一陣子讀回來卻慢了，為什麼？
en: The time was set, so why does it read behind a while later?
--- zh
controller 可能在省電時停止計時。SYNC 說明有沒有這種可能，0 表示一直連續在算，1 表示可能停過。

Timestamp 是 Host 給的起點，加上 controller 自己數的時間。它不會自己對時，所以數得不準或停過，就會落後。

TSTMPO 說明起點從哪裡來。如果不是 Host 設定的，讀到的就只是重設之後過了多久，不是日期。
--- en
The controller may stop counting while saving power. SYNC tells whether that is possible: 0 means it counted without a break, 1 that it may have stopped.

Timestamp is a starting point given by the host plus the time the controller counted. It never corrects itself, so a pause or an inaccurate count leaves it behind.

TSTMPO tells where the start came from. If the host did not set it, the value is only the time since the reset, not a date.
--- answer
controller 可能在省電時停止計時。SYNC 說明有沒有這種可能：0 表示一直連續在算，1 表示可能停過。Timestamp 是 Host 給的起點加上 controller 自己數的時間，不會自己對時，數得不準或停過，就會落後。

TSTMPO 說明起點從哪裡來。如果不是 Host 設定的，讀到的就只是重設之後過了多久，不是日期。
--- figures
B §5.2.30.1.8 469-470 | 第一段，和 The accuracy of a Timestamp value 開頭的那段 | 時間怎麼往前走，為什麼會不準
B §5.2.30.1.8 F480 470-471 | TSTMP、TSTMPO、SYNC | 現在幾點、起點從哪裡來、有沒有停過
--- explain
兩台機器的記錄要對齊，一台裝置的時間卻慢了十幾分鐘。把 Timestamp 想成一支要人撥時間的手錶，就容易理解：

```draw 760 210 | 時間由左到右。重設後從 0 開始計，這時只是經過的時間。Host 設定後變成真正的日期時間，繼續往前。省電時可能停住，之後就落後。
line 20 110 740 110 arrow muted
line 40 90 40 130
text 40 76 "① 重設" middle
box a 50 92 180 36 "從 0 開始數" dash
line 240 80 240 140 accent
text 240 66 "② Host 設定" middle accent
box b 250 92 200 36 "變成日期時間" soft
box c 454 92 110 36 "③ 省電，停住" dash
box d 568 92 160 36 "繼續，但已經落後"
text 140 168 "TSTMPO 說明是這一種" middle muted
text 490 168 "SYNC=1 表示可能發生過" middle muted
caption 示意圖，依 Base 2.4 §5.2.30.1.8 繪製。
```

③ 是開頭那個問題的答案：省電時停住的時間沒有算進去，醒來之後就一直落後。

① 重設之後有兩種可能。controller 如果能跨過這種重設繼續計時，起點的資訊也會保留；不能的話，就從 0 開始。

② 想要準確的時間，Host 應該在每次初始化之後重新設定，並且定期再對一次。

規格另外提醒，這個時間不適合用在安全用途，因為任何能設定它的人都可以改變它。後半句是常見的理解，規格沒有寫出原因。
--- confuse
設定一次之後，時間就一直準確 | 沒有自動對時，SYNC 是 1 時還可能停過
讀到的值很小，表示壞了 | 可能是重設後還沒設定，只代表經過的時間
SYNC 是 0，時間就完全準確 | 只表示沒有停過，計數本身仍然可能有誤差

=== 216 310
zh: 兩筆事件的時間前後顛倒，是紀錄錯了嗎？
en: Two events show their times in the wrong order. Is the record wrong?
--- zh
不一定。事件上的時間來自當時的 Timestamp，中間只要有人改過時間，或重設後回到舊的值，後發生的事件就可能寫著較早的時間。

要找出轉折點。時間被改掉會留下 Timestamp Change 事件，裡面有舊的時間；上電和重設也各有事件。

事件的排列也只能參考。規格建議新的排前面，先後怎麼判斷由廠商決定。
--- en
Not necessarily. The time on an event comes from Timestamp at that moment. If someone changed it, or a reset brought back an old value, a later event may carry an earlier time.

Look for the turning point. A changed time leaves a Timestamp Change event holding the old value, and power-on and resets leave events too.

The listing order is only a hint. The specification recommends newer events first, and the vendor decides how order is determined.
--- answer
不一定。事件上的時間來自當時的 Timestamp，中間只要有人改過時間，或重設後回到舊的值，後發生的事件就可能寫著較早的時間。要先找出轉折點，也就是 Timestamp Change、上電和重設的事件。

事件的排列也只能參考。規格建議新的排前面，先後怎麼判斷由廠商決定。
--- figures
B §5.2.13.1.14.2.3 F239 253 | PTSTP 和 MSR 欄位 | 改之前是幾點，距離上次重設多久
B §5.2.13.1.14 F234 250 | ETSTP 欄位 | 每一筆事件的時間從哪裡來
B §5.2.30.1.8 469 | Note 那一段 | 保存過的時間，重設後可能倒退
B §5.2.13.1.14 244 | 倒數第三段附近，more recent events are reported earlier | 排列順序只是建議
--- explain
分析報告的時間軸亂掉了，「斷電」排在「更新韌體」之前，客戶卻堅持是先更新。不要急著相信其中一邊，先把時間軸切成幾段：

```draw 760 230 | 時間軸被兩個轉折點切成三段。第一段用舊的時間；Timestamp Change 事件之後是新的時間；上電事件之後可能回到保存過的舊值。每一段裡的先後可信，跨段要換算。
box a 10 60 220 60 "第一段\n時間一致" soft
line 246 40 246 140 dash accent
text 246 30 "① Timestamp Change" middle accent
box b 262 60 220 60 "第二段\n時間一致" soft
line 498 40 498 140 dash accent
text 498 30 "② 上電或重設" middle accent
box c 514 60 230 60 "第三段\n時間一致" soft
text 246 162 "記著舊的時間" middle muted
text 498 162 "記著各 controller 的時間" middle muted
text 380 206 "同一段裡直接比，跨過虛線要先換算" middle
caption 示意圖，依 Base 2.4 §5.2.13.1.14.2.3 和 §5.2.13.1.14.2.4 繪製。
```

① 是時間被改掉的地方，② 是重新開始計時的地方。兩個轉折點把時間軸切成三段，每一段裡的先後可以相信。

同一段裡，事件的時間可以直接比較。跨過虛線時，用轉折事件換算：Timestamp Change 的開頭是新的時間，內容裡是舊的時間，兩者的差就是要補的量。

如果沒有轉折事件，順序還是對不起來，可以改用不受時間設定影響的數字，例如上電事件裡的電源循環次數。次數比較大的，一定比較晚。
--- confuse
排在前面的事件一定比較新 | 這是建議，先後由廠商的方法決定
時間倒退表示裝置故障 | 保存過的時間在重設後恢復，就會看起來倒退
電源循環次數也會跟著時間倒退 | 它只會增加，所以可以用來判斷先後
