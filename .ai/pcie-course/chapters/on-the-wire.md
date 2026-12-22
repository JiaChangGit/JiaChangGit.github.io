slug: on-the-wire
number: 10
old: 14 18
title: 線上的樣子：編碼、Flit、CRC 與 FEC
title-en: What it looks like on the wire: encoding, Flits, CRC and FEC

--- before
第 9 章說壞掉的封包會重送。這一章往下看一層：封包怎麼變成線上的電壓，新的連線又為什麼要多一道修正。

不用記住每一種編碼。讀完之後，看到紀錄上寫著 Flit、FEC 或 CRC，能說出它在哪一步，就夠了。

--- story
你有兩台機器，SSD 都正常。一台的連線跑 16 GT/s，另一台跑 64 GT/s。

用分析儀錄下同一個讀取，兩邊看起來完全不同。慢的那一台，封包一個接一個。快的那一台，看到的是一箱一箱，每箱一樣大，封包有時還被切成兩半，放在前後兩箱裡。

再往下看，快的那一台一直有小錯誤，卻很少重送。錯誤到哪裡去了？

```draw 760 250 | 封包先裝箱並加上檢查碼和修正碼，再分到各條 Lane，打散、編碼，最後變成電壓；接收時反過來做
box a 10 50 130 84 "1 封包\n標頭加資料" soft
box b 165 50 130 84 "2 裝箱\n加編號、檢查碼\n再加修正碼" accent
box c 320 50 130 84 "3 分到各條\nLane"
box d 475 50 130 84 "4 打散和編碼"
box e 630 50 120 84 "5 電壓"
line 141 92 163 92 arrow
line 296 92 318 92 arrow
line 451 92 473 92 arrow
line 606 92 628 92 arrow
text 10 28 "送的時候" strong
line 750 176 12 176 arrow accent
text 380 200 "收的時候反過來：電壓、還原、合起來、先修再檢查、拿出封包" middle accent
caption 圖 1：這是用 Flit 傳輸時的順序。不用 Flit 時沒有裝箱和修正碼，檢查碼加在每個封包上。
```

答案在第 2 步。錯誤在收的那一端被修好了，不必麻煩對方重送。

=== 為什麼不能把 0 和 1 直接送出去
PCIe 沒有另外一條線告訴對方「現在該看下一格了」。收的人要從信號的變化，自己算出每一格在哪裡。如果連續送很多個 0，信號一直不變，收的人就會數錯。

所以送之前要做兩件事：

- 打散（scrambling）：把資料和一串固定的亂數混在一起，讓 0 和 1 不會排得太整齊。收的人用同一串亂數還原。這不是加密，規格公開了算法。
- 編碼：多送幾個位元，幫收的人對齊，也幫它分清楚「這是資料」還是「這是控制連線用的」。

多送的位元是代價。速度越快，越捨不得多送：

| 速度 | 編碼 | 代價 |
|---|---|---|
| 2.5、5 GT/s | 每 8 個位元變成 10 個 | 每 10 個位元有 2 個不是資料 |
| 8、16、32 GT/s | 每 128 個位元加 2 個 | 很少 |
| 64 GT/s | 不加位元 | 編碼本身沒有。改由 Flit 帶著檢查碼和修正碼 |

這就是為什麼從 5 GT/s 換到 8 GT/s，能用的速度幾乎是兩倍，不是 1.6 倍。

@ B §1.2 101 | 時脈藏在編碼裡
@ B §4.2.1.3 316 | 為什麼要打散
@ B §1.2 T1-1 101 | 每種速度用哪一種編碼

=== 64 GT/s：一格放兩個位元
從 32 GT/s 再加倍，信號會變得太快，線路傳不好。所以 64 GT/s 換了做法：每秒的格數不變，每一格從兩種電壓變成四種，一格可以放兩個位元。這種做法叫 PAM4。

```draw 760 260 | 兩種電壓時間隔很大，四種電壓時間隔只剩三分之一，同樣的雜訊比較容易看錯
text 180 24 "32 GT/s 以下：兩種電壓" middle strong
line 60 60 300 60
line 60 210 300 210
text 320 65 "1"
text 320 215 "0"
line 180 66 180 204 both muted
text 192 140 "間隔大" muted
text 560 24 "64 GT/s：四種電壓" middle strong
line 440 60 680 60 accent
line 440 110 680 110 accent
line 440 160 680 160 accent
line 440 210 680 210 accent
text 700 65 "10" accent
text 700 115 "11" accent
text 700 165 "01" accent
text 700 215 "00" accent
line 560 114 560 156 both muted
text 572 140 "間隔小" muted
caption 圖 2：相鄰的兩種電壓只差一個位元。看錯一格，通常只壞一個位元。
```

代價是間隔變小。同樣的雜訊，以前不會看錯，現在會。規格直接說，這時的錯誤率預期會比以前差很多，而且錯誤常常連著來。

以前「錯了就重送」夠用，因為錯誤很少。現在如果每次都重送，時間都花在重送上。所以要先試著修。

@ B §4.2.3.1.1 342 | 格數不變，一格兩個位元
@ B §4.2.3.1.1 343 | 錯誤率變差
@ B §4.2.3.1.3 344 | 相鄰電壓只差一個位元

=== Flit：固定大小的箱子
要修正錯誤，得先知道「這一段從哪裡到哪裡」。封包有長有短，不方便。所以把資料裝進固定大小的箱子，叫 Flit。

```draw 760 170 | 一個 Flit 有 256 bytes：236 bytes 給封包，6 bytes 給連線自己的訊息，8 bytes 是檢查碼，6 bytes 是修正碼
box a 10 50 440 70 "放封包的地方\n236 bytes" soft
box b 450 50 100 70 "連線的訊息\n6"
box c 550 50 100 70 "CRC 檢查碼\n8" accent
box d 650 50 100 70 "FEC 修正碼\n6" accent
text 10 32 "一個 Flit，一共 256 bytes" strong
text 10 146 "裝得下好幾個短封包。長的封包會跨到下一個 Flit。沒有封包可送時，放空的進去。" muted
caption 圖 3：寬度不照比例。數字是規格給的。
```

「連線的訊息」就是第 9 章的那些通知：收到幾號、空出幾個位置。它們有固定的位置，不用另外送。

箱子裝好之後，每個 byte 輪流分給各條 Lane。所以一個封包會散在所有 Lane 上。這也解釋了一個常見的現象：只有一條 Lane 接觸不良，每個封包卻都可能出錯。

64 GT/s 一定用 Flit。比較慢的速度，只要兩端都支援，也可以用。

@ B §4.2.3.1.1 343 | 為什麼要固定大小
@ B §4.2.3.3 351 | 一個 Flit 裡有什麼
@ B §4.2.3.4.1 357 | 封包可以跨過好幾個 Flit
@ B §4.2.3.1 340 | 64 GT/s 一定用 Flit

=== 先修，再檢查，最後才重送
收到一個 Flit 之後，有三道關卡：

1. FEC（修正碼）試著修。它只能修很小的錯誤，好處是很快。
2. CRC（檢查碼）檢查修完的結果。修得不對，或是根本修不好，都在這裡被抓到。
3. 還是不對，才請對方重送（第 9 章）。

為什麼修完還要檢查？因為錯誤太多時，FEC 可能「修」成另一個錯的樣子，自己卻不知道。CRC 不會修，但是很會抓錯。**一個負責修，一個負責抓，缺一個都不行。**

連著來的錯誤，FEC 一次修不了那麼多。所以規格把 Flit 裡的 bytes 輪流分成三組，每組各修各的。一條 Lane 上短短一串錯誤，會分散到不同組，每組只壞一個 byte，就都修得好。

所以情境裡的錯誤都在第 1 關被修好了。連線看起來正常，其實一直在修。想知道修了多少，要看第 11 章的 Flit Logging。

@ B §4.2.3.3 352 | 三組，每組修一個 byte
@ B §4.2.3.4.3 384 | 修完再檢查
@ B §4.2.3.4.2 359 | 什麼才算好的 Flit

=== 看紀錄之前，先問是不是 Flit
同一個名字，在兩種連線上代表的東西不同：

| | 不用 Flit | 用 Flit |
|---|---|---|
| 檢查碼保護 | 一個封包 | 一個 Flit |
| 會先修正嗎 | 不會 | 會 |
| 小錯誤的結果 | 重送 | 通常就地修好 |
| 沒有封包時 | 線上送閒置的符號 | 送空的 Flit |
| 看錯誤 | 可修正錯誤的紀錄 | 還要加上 Flit Logging |

要不要用 Flit，在連線剛開始訓練、還沒有接通的時候決定。所以把 64 GT/s 的連線降到 16 GT/s，它還是用 Flit。

軟體可以看 Link Status 2 裡的 Flit Mode Status。也有一個開關可以不准用 Flit，但是關掉之後，64 GT/s 也不能用了。

@ B §4.2.7.3.2.1 468 | 連線接通之前就決定
@ B §7.5.3.7 974 | 關掉 Flit，也就沒有 64 GT/s
@ B §4.2.3.3 352 | 比較慢的速度也帶著修正碼

--- confuse
打散就是加密 | 不是。算法是公開的，只是為了讓信號好傳
64 GT/s 是把信號變快一倍 | 每秒的格數和 32 GT/s 一樣，一格多放一個位元
有 FEC 就不需要 CRC | FEC 可能修錯，要靠 CRC 抓出來
一個 Flit 裝一個封包 | 可以裝好幾個，長的封包也可以跨到下一個
降到比較慢的速度，就不是 Flit 了 | 要重新接通連線才會改變

--- check
64 GT/s 的連線一直有錯誤被修正，但是沒有重送。資料有沒有壞？ | 沒有。FEC 修好之後，CRC 也檢查過了。但是錯誤一直增加時，要去查線路。
FEC 說修好了，CRC 說不對。要相信誰？ | CRC。這個 Flit 不能用，要請對方重送。
SSD 接在 x4 的插槽上，只有一條 Lane 不好。為什麼不是四分之一的封包出錯？ | 每個 byte 輪流分到各條 Lane，所以幾乎每個封包都有一部分走過那條 Lane。

--- next
現在知道錯誤在哪一步被修好、在哪一步要重送。第 11 章從另一頭開始：連線出了問題，怎麼用這些紀錄一步一步找。

--- zh
封包送上線之前，要先打散和編碼，讓收的人算得出每一格在哪裡。速度越快，編碼多送的位元越少。

- 64 GT/s 每秒的格數和 32 GT/s 一樣，但是用四種電壓，一格放兩個位元。間隔變小，錯誤變多。
- 所以要用固定大小的 Flit，裡面放封包、連線的訊息、CRC 和 FEC。
- 收到之後先用 FEC 修，再用 CRC 檢查，還是不對才重送。FEC 只能修小錯誤，也可能修錯，所以兩個都需要。
- 每個 byte 輪流分到各條 Lane。一條 Lane 不好，每個封包都可能受影響。
- 要不要用 Flit，在連線接通之前決定。降低速度不會改變它。

看錯誤紀錄之前，先查 Link Status 2 的 Flit Mode Status。用 Flit 時，修好的小錯誤不會變成重送。

--- en
Before a packet goes on the wire it is scrambled and encoded, so that the receiver can tell where each unit begins. The faster the link, the fewer extra bits the encoding may cost.

- 64 GT/s sends as many units per second as 32 GT/s, but with four voltage levels, two bits in each unit. The levels are closer together, so errors are more frequent.
- That is why it uses Flits, boxes of a fixed size that hold packets, link messages, a CRC and an FEC.
- The receiver first repairs with the FEC, then checks with the CRC, and asks for a replay only when the result is still wrong. The FEC repairs small errors only and may repair them wrongly, so both are needed.
- Bytes are dealt out to the lanes in turn. One bad lane can affect every packet.
- Whether a link uses Flits is decided before it comes up. A lower speed does not change it.

Before you read error records, look at Flit Mode Status in Link Status 2. With Flits, a small error that was repaired never becomes a replay.
