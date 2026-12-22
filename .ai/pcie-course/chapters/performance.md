slug: performance
number: 17
old: 16 25 37
title: 效能、優先順序與時間同步
title-en: Performance, priorities and a common time

--- before
前面的章節都在問「對不對」：資料有沒有到、裝置有沒有壞。這一章問「夠不夠快」，還有兩個相關的問題：誰先走，以及兩個裝置怎麼對時間。

先記得三件事：號碼決定同時能問幾個問題（第 4 章）；沒有空位就不能送（第 9 章）；編碼會佔掉一部分速度（第 10 章）。

--- story
你買了一顆很快的 SSD，自己測卻只有標示的一半。連線的速度和寬度都對，也沒有任何錯誤紀錄。

SSD 沒有騙你，連線也沒有壞。是你一次只問一個問題，問完等答案，再問下一個。大部分的時間，線上是空的。

```draw 760 260 | 一次只問一個問題時線上大多是空的，同時問很多個時線上才會滿
text 10 28 "一次問一個" strong
box a1 10 44 70 40 "問" accent
box a2 230 44 90 40 "答案" soft
box a3 340 44 70 40 "問" accent
box a4 560 44 90 40 "答案" soft
line 84 64 226 64 both muted
text 155 56 "線上是空的" middle muted
line 414 64 556 64 both muted
text 485 56 "線上是空的" middle muted
text 10 140 "同時問很多個" strong
box b1 10 156 70 40 "問 1" accent
box b2 90 156 70 40 "問 2" accent
box b3 170 156 70 40 "問 3" accent
box c1 230 206 90 40 "答案 1" soft
box c2 326 206 90 40 "答案 2" soft
box c3 422 206 90 40 "答案 3" soft
text 530 232 "一個接一個，沒有空檔" muted
caption 圖 1：每一次來回的時間沒有變短，但是同樣的時間裡拿到更多答案。
```

=== 三件事決定能跑多快
讀取的速度，由三個數字決定：

- 每次要多少資料。
- 同時有幾個問題在路上。
- 一次來回要多久。

前兩個越大越快，第三個越大越慢。規格就是這樣寫的：速度等於前兩個相乘，再除以來回的時間。當然，最多只能到連線的上限。

所以「慢」可以從三個方向改。來回的時間最難改，因為 SSD 本身和路上的 Switch 已經決定了。每次要多少、同時問幾個，通常由軟體決定。這就是測試工具都有「區塊大小」和「佇列深度」兩個設定的原因。

這也解釋了一個常見的疑問：為什麼換到更快的連線，單一個小讀取幾乎沒有變快？因為時間大多花在 SSD 裡面，不在線上。

@ B §2.2.6.2 158 | 三個數字的關係
@ B §2.2.6.2 158 | 號碼不夠會變成瓶頸

=== 線上的速度，不是你拿到的速度
就算線上全滿，也不是全部都是你的資料：

| 被誰用掉 | 可以改嗎 |
|---|---|
| 編碼（第 10 章） | 不行，由速度決定 |
| 每個封包的標頭和檢查碼 | 封包大一點，比例就小一點。上限是 Max_Payload_Size（第 4 章） |
| 確認和空位的通知（第 9 章） | 不行，但是很少 |
| 重送 | 連線品質好，就幾乎沒有（第 11 章） |

另外，連線的兩個方向是分開的。只讀的時候，只用到一個方向的大部分。廠商有時把兩個方向加起來寫，比較之前要先看清楚。

共用也要算進去。兩顆 SSD 接在同一個 Switch 上，上面那段連線的速度是大家分的。單獨測都很快，一起測就慢，通常不是壞掉。

@ B §1.2 101 | 兩個方向各自分開
@ B §1.2 T1-1 101 | 扣掉編碼之後的速度

=== 一步一步找出在等誰
不要一次改很多設定。每次只改一個，看數字怎麼變：

| 改什麼 | 變快了，表示 | 沒有變，表示 |
|---|---|---|
| 同時問的數量加倍 | 原本線上是空的 | 已經有別的地方滿了 |
| 每次讀大一點 | 標頭佔太多，或問的次數太多 | 不是封包的問題 |
| 換到不共用的插槽 | 原本和別人搶 | 不是共用的問題 |
| 只讀，再只寫，分開測 | 兩個方向的瓶頸不同 | 可能是 SSD 自己的上限 |

如果到了連線的上限就停住，那是正常的。如果遠低於上限，而且怎麼改都不動，再去看省電（第 16 章）、錯誤紀錄（第 11 章）和 SSD 的溫度。

用 Flit 的連線還有一個選用的功能，叫 Flit Performance Measurement，可以量連線花了多少時間在某些狀態。不是每個裝置都有。

@ B §7.8.12 1166 | 選用，而且只有 Flit 能用

=== 誰先走：TC 和 VC
有些資料不能等。例如聲音晚到就會斷斷續續，檔案晚一點沒有人發現。它們走在同一段連線上時，怎麼讓急的先走？

PCIe 的做法分成兩層。封包上貼一個標籤，說明屬於哪一類，叫 Traffic Class（TC）。路上準備幾條分開的隊伍，每條隊伍有自己的空位，叫 Virtual Channel（VC）。軟體決定哪一類排哪一條隊伍。

```draw 760 230 | 封包先貼標籤，依標籤排進不同的隊伍，兩條隊伍再共用同一段連線
box a 10 40 150 56 "一般的封包\n標籤 TC0" soft
box b 10 140 150 56 "急的封包\n標籤 TC7" accent
box c 230 40 190 56 "隊伍 VC0\n自己的空位" soft
box d 230 140 190 56 "隊伍 VC1\n自己的空位" accent
box e 490 90 110 56 "輪到誰"
box f 660 90 90 56 "同一段\n連線"
line 162 68 228 68 arrow
line 162 168 228 168 arrow
line 422 68 488 104 arrow
line 422 168 488 132 arrow
line 602 118 658 118 arrow
caption 圖 2：一條隊伍塞住，不會擋到另一條。這是分開空位的好處。
```

用的時候有三個陷阱：

- 連線兩端的分法要一樣。封包的標籤沒有對應的隊伍時，會被當成格式錯誤丟掉，而且佔掉的空位拿不回來。
- 如果設成「急的永遠先走」，急的又一直來，一般的就走不了，最後等太久變成逾時。所以急的那一類要限制用量。
- 不同標籤的封包之間沒有順序保證（第 5 章）。資料和完成記號要用同一個標籤。

**規格只要求 TC0 和 VC0，其他都是選用的。** 沒有特別設定時，大家排同一條隊。所以平常查 SSD 太慢，不必先懷疑這裡。

@ B §2.5 229 | 為什麼要分開
@ B §2.5 230 | 只有第一條是一定要有的
@ B §6.3.2 703 | 沒有對應的隊伍
@ B §6.3.3.2.1 710 | 一般的可能走不了

=== 兩個裝置怎麼對時間：PTM
網路卡記下封包到達的時間，SSD 記下寫入的時間。想知道哪一個先發生，兩邊的時鐘卻各走各的。

直接問「現在幾點」不夠準，因為回答走到這裡時，已經過了一小段時間。PTM（Precision Time Measurement）的做法是量出路上花了多久，再扣掉。

```draw 760 250 | 裝置記下送出和收到的時間，上面的埠也記下收到和回答的時間，用這四個時間算出路上花多久
text 180 22 "裝置" middle strong
text 580 22 "上面的埠（有標準時間）" middle strong
line 180 34 180 196 muted
line 580 34 580 196 muted
line 180 60 580 92 arrow
text 380 62 "問" middle
line 580 140 180 172 arrow accent
text 380 146 "答，帶著上一次的時間" middle accent
text 168 64 "t1 送出" end
text 592 96 "t2 收到"
text 592 144 "t3 回答"
text 168 176 "t4 收到" end
text 380 226 "全部花的時間，扣掉埠想答案的時間，再除以二，就是路上的時間" middle muted
caption 圖 3：這個算法假設去和回一樣久。兩個方向差很多時，就會不準。
```

第一次問的時候，埠還沒有完整的時間可以給。它把時間記下來，下一次回答時才帶過去。所以至少要問兩次，才算得出來。

PTM 做完之後，裝置的時鐘不會被調整。它得到的是「我的時間和標準時間差多少」。怎麼用這個差，由裝置和軟體決定。

@ B §6.21.1 795 | 算出彼此的關係
@ B §6.21.2 797 | 用上一次記下的時間
@ B §6.21.2 799 | 假設兩個方向一樣久

=== 只是建議：TPH
裝置寫資料到記憶體時，最清楚接下來誰會用。例如完成記號馬上就會有一個處理器核心來讀。TPH（TLP Processing Hints）讓裝置在封包上留一句建議，主機可以把資料放到離那個核心近一點的快取。

它只是建議，選用，主機可以不理。不影響資料對不對，只影響快慢。

@ B §6.17 778 | 選用的建議

--- confuse
測出來比標示慢，就是連線有問題 | 先看是不是同時問得太少
連線換快一倍，每個小讀取也快一倍 | 小讀取的時間大多花在 SSD 裡面
標示的速度就是一個方向的速度 | 有時是兩個方向加起來
急的封包永遠先走最好 | 其他的可能一直走不了，要限制用量
PTM 會把裝置的時鐘調準 | 它只算出差多少

--- check
同時問的數量從 1 改成 32，速度快了很多；再改成 64，沒有變。表示什麼？ | 原本線上是空的，現在別的地方滿了。接著看是不是到了連線的上限，或是 SSD 自己的上限。
兩顆 SSD 單獨測都正常，一起測各剩一半。先看哪裡？ | 它們共用的那段連線。加起來如果接近那段的上限，就是正常的。
PTM 為什麼不能只問一次？ | 埠要把這一次收到和回答的時間記下來，下一次才帶給裝置。

--- next
一顆 SSD 夠快之後，常常會想分給好幾台虛擬機用。第 18 章看一個裝置怎麼變成好幾個。

--- zh
讀取有多快，看三件事：每次要多少、同時問幾個、一次來回多久。速度是前兩個相乘再除以第三個，最多到連線的上限。

- 測出來太慢，先增加同時問的數量。每次只改一個設定，看數字怎麼變。
- 線上的速度要扣掉編碼、標頭、通知和重送。兩個方向分開算，共用的那段連線大家分。
- TC 是封包的標籤，VC 是分開的隊伍。兩端的分法要一樣；急的要限制用量，不然一般的走不了。沒有特別設定時，只有一條隊伍。
- PTM 量出路上花多久，算出兩個時鐘差多少。它假設去和回一樣久，而且至少要問兩次。
- TPH 是裝置給主機的建議，只影響快慢。

遠低於上限，而且怎麼改都不動，再去看省電、錯誤紀錄和溫度。

--- en
How fast reads can be depends on three things: how much each one asks for, how many are under way at once, and how long a round trip takes. Speed is the first two multiplied, divided by the third, up to the limit of the link.

- If a test is slow, first raise the number of requests under way. Change one setting at a time and watch the numbers.
- From the speed of the wire, take away encoding, headers, link messages and replays. The two directions are separate, and devices share the link they have in common.
- A TC is a label on a packet; a VC is a separate queue. Both ends must map them alike. Limit urgent traffic, or the rest may never get through. Unless software sets up more, there is a single queue.
- PTM measures the time on the way and works out how far two clocks are apart. It assumes that both directions take equally long, and it needs at least two exchanges.
- TPH is a hint from the device to the host. It affects speed only.

If the result stays far below the limit whatever you change, look at power saving, error records and temperature.
