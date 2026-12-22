slug: flow-control-and-replay
number: 9
old: 8 17
title: 資料怎麼不掉：流量控制與重送
title-en: How nothing gets lost: flow control and replay

--- before
第 4 章和第 5 章都假設封包一定會到。這一章看是誰在保證，以及這個保證有多遠。

第 8 章的連線已經訓練好，兩端可以互相送東西。

--- story
SSD 正在全速把資料寫進主機。連線的另一端是一個 Switch，它要把封包收下來，再往上送。

有兩種情況會讓封包不見。第一種是 Switch 來不及往上送，沒有空位可以放新的封包。第二種是線上有雜訊，封包到的時候已經壞了。

PCIe 用兩個辦法分別對付。沒有空位的，一開始就不讓它送出來。半路壞掉的，由送的人再送一次。

```draw 760 330 | 送的人要有空位才送封包，並且留著副本；收的人檢查之後回報收到，等位置空出來再回報空位
box s 10 40 250 250 ""
text 135 28 "SSD（送的人）" middle strong
box s1 30 66 210 60 "還能送幾個\n（credit）" over accent
box s2 30 196 210 60 "副本\n還沒確認的都留著" over soft
box r 500 40 250 250 ""
text 625 28 "Switch（收的人）" middle strong
box r1 520 66 210 60 "檢查\n有沒有壞、有沒有漏" over soft
box r2 520 196 210 60 "接收的空位" over accent
line 262 84 518 84 arrow accent
text 390 74 "1 封包，帶著編號" middle accent
line 518 116 242 214 arrow
text 446 184 "2 收到幾號了" middle
line 625 128 625 194 arrow
line 518 240 288 240 288 108 242 108 arrow muted
text 404 260 "3 又空出幾個位置" middle
caption 圖 1：兩件事分開回報。2 讓送的人丟掉副本，3 讓送的人可以再送。先收到，不等於已經空出位置。
```

這兩個辦法都只管一段連線。封包經過 Switch 之後，下一段連線從頭再做一次。

=== 流量控制：沒有空位，就不送
連線一通，收的人先告訴對方：我有多少空位。這個數字叫 credit。送的人每送一個封包就用掉一些，用完就停下來等。收的人把封包處理掉，空出位置，再通知對方。

空位不是只有一種。封包先分成三類：

- 不等回覆的：寫入記憶體、訊息。
- 等回覆的：讀取、寫設定空間。
- 回覆本身。

每一類的標頭和資料再分開算，所以一共有六種空位。送一筆寫入，要「不等回覆的標頭」和「不等回覆的資料」兩種都夠。

分開算是為了不要全部卡死。假設只有一種空位，而且被讀取的要求佔滿了，回覆就進不來。沒有回覆，讀取就做不完，空位永遠不會空出來。

一般的裝置還有一條特別的規則：對於回覆，要宣告「空位無限」。空位當然不是真的無限，意思是「你不用等我」。所以裝置送出讀取之前，就要自己先留好放答案的地方。

**收到新的 credit，只表示對方空出位置，不表示那筆寫入已經完成。** 想確認寫入到了，還是要用第 5 章的方法。

@ B §2.6 235 | 只管一段連線
@ B §2.6.1 237 | 六種空位
@ B §2.6.1 T2-46 238-239 | 對回覆要宣告無限
@ B §2.6.1.1 244 | 不夠就不能送
@ B §2.6.1.1 246 | 有空位不等於做完了

=== 重送：壞了或不見了，再送一次
送的人給每個封包一個編號，再加上一段檢查碼，並且留一份副本。收的人算一次檢查碼，再看編號有沒有接上。

```draw 760 330 | 送的人送出 5、6、7 號，6 號在路上壞掉，收的人只收下 5 號，於是送的人從 6 號開始重送
text 200 22 "送的人" middle strong
text 560 22 "收的人" middle strong
line 200 34 200 316 muted
line 560 34 560 316 muted
line 200 48 560 72 arrow
text 250 44 "5" strong
text 576 78 "收下 5"
line 200 82 560 106 arrow dash
text 250 78 "6" strong
text 576 112 "檢查碼不對，丟掉"
line 200 116 560 140 arrow
text 250 112 "7" strong
text 576 146 "少了 6，也丟掉"
line 560 168 200 192 arrow accent
text 380 170 "5 以前都收到了，後面請重送" middle accent
text 184 198 "丟掉 5 的副本" end
line 200 224 560 248 arrow
text 250 220 "6" strong
text 576 254 "收下 6"
line 200 258 560 282 arrow
text 250 254 "7" strong
text 576 288 "收下 7"
caption 圖 2：不用 Flit 時的重送。7 號沒有壞，但是順序不能亂，所以跟著重送。
```

圖裡往回的那一句叫 Nak。沒有問題的時候，收的人回的是 Ack，意思是「這個編號以前的都收到了」。一個 Ack 可以確認很多封包，不必一個一個回。

往回的通知也可能壞掉。這種通知沒有副本，也不會重送，因為下一個通知會帶著更新的內容。萬一一直等不到，送的人就照自己的計時器重送：

| 哪裡出了問題 | 誰發現 | 怎麼救 |
|---|---|---|
| 封包壞了 | 收的人，檢查碼不對 | 丟掉，回 Nak |
| 封包整個不見 | 收的人，編號跳過去了 | 丟掉後面的，回 Nak |
| Ack 或 Nak 不見 | 送的人，等太久 | 把還沒確認的重送一次 |
| 重送來的，其實早就收過 | 收的人，編號是舊的 | 丟掉，再回一次 Ack |
| 重送好幾次都不成功 | 送的人 | 重新訓練連線（第 8 章） |

第四種情況很重要。收的人靠編號認出重複的封包，所以同一筆寫入不會往上交兩次。

重送也不會再用掉 credit，因為第一次送的時候，位置就已經留好了。

@ B §3.6.1 287 | 加上編號和檢查碼
@ B §3.6.3.1 301 | 編號是舊的，就是重複的
@ B §3.1 264 | 留著副本，直到對方確認
@ B §3.1 264 | 通知不見了，下一個會補上
@ B §3.6.2.1 294 | 重送不用再要空位
@ B §3.6.2 288 | 一直不成功，就重新訓練

=== 用 Flit 傳輸時，換了單位
比較新的連線把封包裝進固定大小的箱子，叫 Flit（第 10 章）。目的一樣，做法有三點不同：

| | 不用 Flit | 用 Flit |
|---|---|---|
| 編號和檢查碼加在 | 每一個封包 | 每一個 Flit。裡面可能有好幾個封包 |
| 發現壞了 | 重送所有還沒確認的 | 先試著修。修不好，可以只要求重送那一個 |
| 空位 | 每一類有自己的 | 可以拿一部分出來共用 |

所以看紀錄時，要先知道連線用的是哪一種。同樣是「重送一次」，代表的資料量不一樣。

@ B §3.6.2.1 293 | 以 Flit 為單位重送
@ B §4.2.3.4.2.1 363 | 只重送一個
@ B §2.6 235 | 空位可以共用

=== 慢，但是沒有資料不見
這兩個辦法保證資料不掉，代價是時間。使用者看到的都是「慢」，原因卻不一樣：

| 看到什麼 | 可能是哪一個 | 接著看 |
|---|---|---|
| 可修正的錯誤一直增加 | 重送 | 哪一段連線、哪個方向（第 11 章） |
| 沒有錯誤紀錄，就是比預期慢 | 等空位，或是號碼用完了（第 4 章） | 收的那一端是不是處理不過來 |
| 某個裝置很忙時，別的裝置也變慢 | 它們共用的那段連線在等空位 | 換一個插槽，不共用那段連線再比 |

第二列特別容易漏掉。等空位是正常狀況，不是錯誤，所以錯誤紀錄裡什麼都沒有。

收的人空位太少、通知得太慢，或是路太長，都會讓送的人停下來等。所以規格建議接收的空位要比最低要求大，通知也要早一點送。這些由硬體決定，軟體通常改不了。

@ B §2.6.1.2 251 | 空位要夠大，通知要夠早

=== 保證到哪裡為止
重送保證的是「一段連線的兩端之間沒有壞」。封包在 Switch 裡面時，已經離開前一段連線，還沒進入下一段。如果它在這時候壞掉，兩邊的檢查碼都不會發現。

要從頭保護到尾，有一個選用的檢查碼叫 ECRC。最早的送出者加上去，最後的接收者檢查，中間的 Switch 照樣傳下去。它只負責發現，不會重送。發現之後怎麼處理，第 12 章再談。

@ B §2.7 252 | 中間壞掉，連線的檢查看不到
@ B §2.7 252 | 從頭到尾的檢查

--- confuse
收到 Ack，表示寫入已經完成 | 只表示這段連線的另一端收到了
收到新的 credit，表示資料已經處理完 | 只表示空出了位置
Ack 和 credit 是同一個通知 | 分開的。先確認收到，之後才空出位置
重送會讓同一筆寫入做兩次 | 不會。編號重複的會丟掉
沒有錯誤紀錄，連線就沒有拖慢速度 | 等空位不算錯誤，不會留下紀錄

--- check
送的人收到 Ack，但是一直沒有新的 credit。它可以丟掉副本嗎？可以送新的封包嗎？ | 副本可以丟，對方已經收到了。新的封包要看剩下的 credit 夠不夠，不夠就要等。
Ack 在路上壞掉了，會發生什麼事？ | 通常下一個 Ack 就補上了。如果一直沒有，送的人會重送，收的人看到舊的編號，丟掉再回一次 Ack。
兩顆 SSD 接在同一個 Switch 上。一顆很忙時，另一顆也變慢，而且沒有任何錯誤紀錄。先懷疑什麼？ | 它們共用的那段連線。可能是頻寬用滿了，也可能是上面的空位來不及空出來。

--- next
這一章把線上的樣子跳過去了：封包怎麼變成電壓，新的連線為什麼要裝箱。第 10 章接著看。

--- zh
每一段連線自己保證封包不掉，靠兩個分開的辦法。

- 流量控制：收的人先說有多少空位，送的人用完就停。空位分成六種：三類封包，標頭和資料分開算。這樣回覆才不會被別的封包卡住。
- 重送：封包帶著編號和檢查碼，送的人留著副本。壞了或漏了，收的人回 Nak；等太久沒有消息，送的人自己重送。重複的封包靠編號認出來，不會往上交兩次。
- Ack 表示這段連線的另一端收到了，credit 表示空出了位置。兩個都不表示寫入已經完成。
- 用 Flit 傳輸時，編號、檢查和重送都以 Flit 為單位，小錯誤先修，修不好才重送。

重送會留下可修正的錯誤；等空位不算錯誤，不會留下紀錄。Switch 裡面壞掉的資料，連線的檢查看不到，要靠選用的 ECRC。

--- en
Every link makes sure on its own that no packet is lost. It uses two separate methods.

- Flow control: the receiver says how much room it has, and the sender stops when that room is used up. Room is counted in six kinds: three classes of packets, with headers and data apart. That way other packets cannot block the completions.
- Replay: every packet carries a number and a check code, and the sender keeps a copy. When a packet is damaged or missing, the receiver answers with a Nak. When no answer comes for too long, the sender sends again on its own. The number shows which packets are duplicates, so none is handed up twice.
- An Ack means that the other end of this link has the packet. A credit means that room is free again. Neither means that the write is complete.
- With Flits, the number, the check and the replay belong to a whole Flit. Small errors are repaired first; only what cannot be repaired is sent again.

Replays leave correctable errors behind. Waiting for room is not an error and leaves no record. Data damaged inside a switch is not seen by the checks of the link; the optional ECRC is there for that.
