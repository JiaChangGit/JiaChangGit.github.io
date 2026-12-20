slug: reset-shutdown
zh: 關機、斷電與重設之後
en: Shutdown, power loss and after a reset
intro-zh: 重設和關機有什麼不同，「Controller 初始化與停用」的第 8 題已經說明。這一冊從工作上會遇到的狀況開始，說明準備斷電時要等什麼、突然斷電之後要看什麼，以及重設之後，做到一半的工作還在不在。
intro-en: Question 8 in the initialization volume explains how a reset and a shutdown differ. This volume starts from situations met at work: what to wait for before removing power, what to read after a sudden power loss, and whether half-finished work survives a reset.

=== 182 185
zh: 準備關機了，還有命令沒有完成，該怎麼辦？
en: Shutdown is coming and commands are still unfinished. What should the host do?
--- zh
先停止送新的 I/O，等送出去的做完，刪除 I/O queue，再用 CC.SHN 通知正常關機，最後等 CSTS.SHST 回報完成。

controller 收尾的時候，最好沒有新的工作一直進來。所以先清空 I/O，再通知它。

不用等所有命令都消失。等待事件的 AER 本來就不會自己結束，關機完成時還留著是正常的。
--- en
Stop sending new I/O, let the submitted commands finish, delete the I/O queues, request a normal shutdown through CC.SHN, and wait until CSTS.SHST reports completion.

One way to see it: the controller settles best when no new work keeps arriving. So I/O is drained before the notification.

Not every command has to disappear. An AER waits for an event and does not end by itself, so finding some left when the shutdown completes is normal.
--- answer
先停止送新的 I/O，等送出去的做完，刪除 I/O queue，再用 CC.SHN 通知正常關機，最後等 CSTS.SHST 回報完成。通知之前先清空工作，controller 收尾時才不會一直有新的事進來。

不用等所有命令都消失。等待事件的 AER 本來就不會自己結束，關機完成時還留著是正常的。
--- figures
B §3.6.1 114 | 正常關機的第 1 步和第 2 步 | 先停 I/O、刪 queue，再通知
B §3.1.4 F41 61 | SHN 欄位 | Host 用哪個欄位通知，正常和緊急怎麼分
B §3.1.4 F42 64-65 | SHST 欄位 | 怎麼知道還在處理，還是已經完成
B §3.6.1 115 | 倒數第二段，從 It is an implementation choice 開始 | Admin Queue 裡可以留下哪些命令
B §4.2.3.1 F103 147 | Commands Aborted due to Power Loss Notification | 關機途中，命令為什麼會被中止
--- explain
測試人員回報，關機程式卡住了，一直在等最後四筆命令。查下去，那四筆都是 AER，也就是 Host 預先送出去、等事件發生才會回覆的命令。沒有事件，它們就永遠不會完成。問題不在 controller，而在關機程式把「沒有完成的命令」全部當成同一種。

關機前要分開看：

| 命令 | 通知關機之前 |
|---|---|
| 還沒送出的 I/O | 不要再送 |
| 已經送出的 I/O | 等它完成。刪除 SQ 時還沒完成的，會被中止 |
| 一般的 Admin 命令 | 要不要先中止，由 Host 的設計決定 |
| 等待事件的 AER | 可以留著，不用等 |

分清楚之後，順序就很好記：

```draw 760 170 | 正常關機的順序：停止新的 I/O，等既有的 I/O 完成，先刪 SQ 再刪 CQ，用 CC.SHN 通知，等 CSTS.SHST 回報完成，才可以斷電。
box a 8 40 126 64 "① 停止送\n新的 I/O"
line 134 72 152 72 arrow accent
box b 156 40 126 64 "② 等送出的\nI/O 完成"
line 282 72 300 72 arrow accent
box c 304 40 126 64 "③ 刪除 SQ，\n再刪除 CQ"
line 430 72 448 72 arrow accent
box d 452 40 126 64 "④ 寫 CC.SHN\n通知關機" soft
line 578 72 596 72 arrow accent
box e 600 40 150 64 "⑤ 等 CSTS.SHST\n回報完成" accent
text 219 136 "Host 整理自己的工作" middle muted
text 600 136 "controller 收尾" middle muted
caption 依 Base 2.4 §3.6.1 的正常關機步驟整理。規格用 should 描述這些步驟，也就是建議做法。
```

①～③ 是 Host 整理自己的工作。④ 才正式通知，⑤ 交給 controller 收尾，這時不要急著清除 CC.EN，因為那是重設，可能影響關機需要的時間。

等待的這段時間，如果有命令收到 Commands Aborted due to Power Loss Notification，表示 controller 正在關機，所以不做那筆命令了。這不是故障。
--- confuse
寫了 CC.SHN，關機就完成了 | 那只是提出要求，要等 CSTS.SHST 回報完成
清除 CC.EN 就等於關機 | 那是重設，沒有表示要準備斷電
關機前，所有命令都要先結束 | AER 可以留著
收到 Commands Aborted due to Power Loss Notification，表示裝置壞了 | 關機處理期間，controller 可以用這個 Status 中止命令

=== 183
zh: 通知關機之後，什麼時候才可以真的斷電？
en: After a shutdown is requested, when may power really be removed?
--- zh
等 CSTS.SHST 顯示完成。如果 CAP.CPS 說電源範圍包含好幾個 controller，就要等全部都準備好。

RTD3E 只是一般需要的時間，不是保證。時間到了，工作不一定做完，所以要看狀態，不能只算時間。

準備好了，也可能再變回沒準備好。關機完成後又重新啟用，就一定要再關機一次；只是重設的話，規格允許兩種結果，所以也要重新關機才有把握。
--- en
When CSTS.SHST reports completion. If CAP.CPS says that the power scope covers several controllers, all of them must be ready.

RTD3E is only a typical time, not a promise. The work may not be done when the time is up, so watch the status rather than the clock.

Being ready can also end. Enabling the controller again ends it. After a reset alone the specification allows either outcome, so shut down again to be sure.
--- answer
等 CSTS.SHST 顯示完成。如果 CAP.CPS 說電源範圍包含好幾個 controller，就要等全部都準備好。RTD3E 只是一般需要的時間，不是保證，所以要看狀態，不能只算時間。

準備好了，也可能再變回沒準備好。關機完成後又重新啟用，就一定要再關機一次；只是重設的話，規格允許兩種結果，所以也要重新關機才有把握。
--- figures
B §3.1.4 F42 64 | SHST 和 ST 欄位 | 完成了沒有；完成的是哪一種關機
B §3.6 F85 113 | Controller ready to be powered off 那一欄 | 哪些狀態可以斷電
B §3.1.4 F36 56 | CPS 欄位 | 電源範圍是一個 controller、一個 domain，還是整個 subsystem
B §3.6.1 115 | A、B、C 三項 | 什麼會讓「可以斷電」失效
B §5.2.14.2.1 F338 342 | RTD3E 欄位 | 進入斷電狀態一般要多久
--- explain
一台自動測試機每天關機、斷電、重開。某天發現 SMART 的非預期斷電次數一直增加。程式確實通知了關機，也等了一秒才斷電。錯在它只看時鐘，沒有看 controller 的狀態。

規格確實提到時間，建議至少等 RTD3E 那麼久，沒有回報這個值時，至少等一秒。但這只是說「太早去看可能還沒好」，不是說「時間到就可以拔」。真正的答案在 CSTS.SHST：

```draw 760 152 | 關機的三個狀態：一般運作時不能斷電；處理中也不能斷電；完成後可以斷電。完成後若重新啟用或重設，就回到不能斷電。
box a 20 50 180 64 "① 一般運作" 
box b 290 50 180 64 "② 關機處理中"
box c 560 50 180 64 "③ 關機完成" accent
line 200 82 286 82 arrow accent
text 243 72 "CC.SHN" middle
line 470 82 556 82 arrow accent
text 513 72 "做完" middle
text 110 138 "不能斷電" middle muted
text 380 138 "不能斷電" middle muted
text 650 138 "可以斷電" middle accent
line 650 50 650 20
line 650 20 110 20
line 110 20 110 46 arrow
text 380 14 "重新啟用或重設" middle
caption 依 Base 2.4 Figure 42、Figure 85 和 §3.6.1 整理。
```

① 和 ② 都不能斷電。② 看起來什麼事都沒發生，其實 controller 正在把資料整理到媒體上。只有 ③ 可以斷電，而且它不是永久的，重新啟用或重設就會回到 ①。

接著要問，這條電源線上還有誰？CAP.CPS 回答的就是這件事。範圍如果是整個 subsystem，裡面每一個 controller 都要完成，才可以斷電。只看自己那一個是不夠的。

最後是容易漏掉的一點。關機完成之後，如果有人又做了事，前面的等待就不算數了。重新啟用、重設都會這樣。另外，管理軟體也可能透過主機以外的管道（out-of-band）送命令，並且指定忽略關機狀態，這時媒體會被叫醒。
--- confuse
等了一秒就可以斷電 | 一秒是建議至少等多久，還是要看 CSTS.SHST
自己的 controller 完成就夠了 | 先看 CAP.CPS，同一個電源範圍內的都要完成
關機完成後再重設一次比較保險 | 重設之後，就不能再假設它適合斷電
ST 是 1 表示關機失敗 | ST 說明這是整個 subsystem 的關機，不是單一 controller 的關機

=== 184
zh: 正常關機、緊急關機和直接斷電，差在哪裡？
en: How do a normal shutdown, an abrupt shutdown and a sudden power loss differ?
--- zh
正常關機先把 I/O 做完再通知；緊急關機只停止送新的 I/O，就馬上通知；直接斷電沒有通知。

差別在 controller 有多少準備時間。正常關機時，Host 會等它處理完；緊急關機時，Host 可能等，也可能不等。

緊急關機不等於失敗。只要等到 CSTS.SHST 顯示完成才斷電，controller 一樣是準備好的。
--- en
A normal shutdown finishes the I/O first and then notifies. An abrupt one only stops new I/O and notifies at once. A sudden power loss gives no notice.

What differs is the time the controller gets to prepare. In a normal shutdown the host waits for it; in an abrupt one the host may or may not wait.

An abrupt shutdown is not a failed one. If power is removed only after CSTS.SHST reports completion, the controller is just as ready.
--- answer
正常關機先把 I/O 做完、刪除 queue 再通知；緊急關機只停止送新的 I/O，就馬上通知；直接斷電完全沒有通知。差別在 controller 有多少準備時間。

緊急關機不等於失敗。只要等到 CSTS.SHST 顯示完成才斷電，controller 一樣是準備好的。不確定的是那些還沒完成的 I/O。
--- figures
B §3.6.1 114 | 兩組步驟：normal 和 abrupt | 緊急關機少做了哪些事
B §3.1.4 F41 61 | SHN 欄位的說明 | 兩種關機對「等待」的期待不同
B §5.2.13.1.3 F213 223 | UPL 欄位的最後一段 | 還沒準備好就斷電，可能有什麼後果
--- explain
開會時有人問，電池快沒電了，只剩幾秒，還要走完整的關機流程嗎？這就是緊急關機的用途。來不及等 I/O 一筆一筆做完，但至少先告訴 controller 快要斷電了。

把三種情況放在同一條時間軸上，差別就很清楚：

```draw 760 270 | 三種情況的時間軸。正常關機：做完 I/O、刪 queue、通知、等完成、斷電。緊急關機：停止新 I/O、通知，可能等完成，斷電。直接斷電：I/O 做到一半就沒電。
text 10 54 "① 正常關機" start
box a1 110 30 130 40 "做完 I/O"
box a2 244 30 110 40 "刪 queue"
box a3 358 30 70 40 "通知" soft
box a4 432 30 190 40 "等 controller 完成" accent
text 690 54 "斷電" middle
line 626 50 660 50 arrow
text 10 134 "② 緊急關機" start
box b1 110 110 130 40 "停止新 I/O"
box b3 244 110 70 40 "通知" soft
box b4 318 110 190 40 "可能等，也可能不等" dash
text 576 134 "斷電" middle
line 512 130 546 130 arrow
text 10 214 "③ 直接斷電" start
box c1 110 190 130 40 "I/O 做到一半" dash
text 310 214 "斷電" middle
line 244 210 278 210 arrow
caption 依 Base 2.4 §3.6.1 繪製。長度只是示意，不代表實際時間。
```

① 留下的不確定最少，因為斷電時沒有任何做到一半的 I/O。② 用在時間不夠的時候，至少先告訴 controller。③ 連通知都來不及，只能靠裝置自己的保護。

還沒準備好就斷電，會怎樣？規格提到，下次啟動可能比較慢，沒有斷電保護的裝置，資料還可能損壞。

要注意的是，關機的種類不能拿來推論「某一筆寫入有沒有存好」。緊急關機時，還沒完成的 I/O 結果不明。正常關機會先等它們完成，這正是多做那幾步的價值。
--- confuse
緊急關機後，UPL 一定會增加 | 等到 CSTS.SHST 完成才斷電，通常不會增加，少見的例外見 [[Q186]]
緊急關機不會回報完成 | 兩種關機都用 CSTS.SHST 回報
正常關機只是名稱好聽，效果一樣 | 它會先等 I/O 完成、刪除 queue，留下的不確定比較少

=== 349
zh: 整個 subsystem 一起關機，和單一 controller 關機差在哪裡？
en: How does shutting down the whole subsystem differ from shutting down one controller?
--- zh
單一 controller 關機，每個 controller 要各自通知、各自等待。NVM Subsystem Shutdown 只要從一個 controller 發起，同一個範圍裡的 controller 就一起關機。

完成的時候，所有 controller 都會顯示完成，所以看任何一個都可以。

代價是恢復比較麻煩。之後要用，得先做 NVM Subsystem Reset，只重新啟用 controller 不夠。
--- en
With an ordinary shutdown, every controller is notified and waited for separately. An NVM Subsystem Shutdown is started from one controller and takes down every controller in its scope.

When it is done, all of them report complete, so reading any one is enough.

Coming back takes more. An NVM Subsystem Reset is needed first; enabling a controller again is not sufficient.
--- answer
單一 controller 關機用 CC.SHN，每個 controller 要各自通知、各自等待。NVM Subsystem Shutdown 從一個 controller 發起，就會讓整個 subsystem（或一個 domain，看 CAP.CPS）的 controller 一起關機，支不支援看 CAP.NSSS。

完成時，CSTS.ST 是 1，而且 SHST 顯示完成。之後要再使用，必須先做 NVM Subsystem Reset，只清除和設定 CC.EN 是不夠的。
--- figures
B §3.6.3 117 | 第一段和支援的位元 | 從一個 controller 讓全部關機
B §3.6.3.1 117-118 | 完成的條件和 Subsystem Reset 的說明 | 怎麼知道完成，之後怎麼恢復
B §3.1.4 F42 64-65 | ST 和 SHST 欄位 | 完成的是哪一種關機
--- explain
一台伺服器要更換背板，SSD 上有四個 controller，分給四台虛擬機使用。逐一關機要等四次，還得確定每一台都有配合。這時可以一次關掉整個 subsystem：

```draw 760 280 | 左邊逐一關機，每個 controller 都要通知和等待。右邊從一個 controller 發起，所有 controller 一起關機，看任何一個就知道完成。
text 180 26 "① 一個一個關" middle strong
box a1 20 44 150 50 "controller 1\n通知、等待" soft
box a2 190 44 150 50 "controller 2\n通知、等待" soft
box a3 20 110 150 50 "controller 3\n通知、等待" soft
box a4 190 110 150 50 "controller 4\n通知、等待" soft
text 180 196 "四個都完成才可以斷電" middle muted
text 570 26 "② 整個 subsystem 一起關" middle strong
box b1 410 44 150 50 "controller 1\n從這裡發起" accent
box b2 580 44 150 50 "controller 2"
box b3 410 110 150 50 "controller 3"
box b4 580 110 150 50 "controller 4"
text 570 196 "看任何一個完成就可以斷電" middle muted
text 570 236 "③ 之後要先做 NVM Subsystem Reset" middle accent
caption 依 Base 2.4 §3.6.1 和 §3.6.3 整理，假設電源範圍是整個 subsystem。
```

① 適合只停用其中一個 controller 的情況，其他的照常運作。② 適合真的要斷電，不管另外三台虛擬機有沒有準備好，都會一起關掉。正常模式下，還有 AER 在等的 controller 會先送出事件，讓它的 Host 知道。

等待時間也不同。規格建議至少等 Identify Controller 回報的 NVM Subsystem Shutdown Latency，沒有回報就至少等 30 秒。這段時間不要重設 subsystem 或切電，否則會中止關機。

③ 最容易忘記。② 完成之後，只做 Controller Reset 再啟用，controller 不會就緒，要先做 NVM Subsystem Reset。
--- confuse
從一個 controller 發起，只會關掉自己 | 範圍內所有的 controller 都會關機
完成之後，重新啟用 controller 就能用 | 要先做 NVM Subsystem Reset
ST 是 1 表示關機失敗 | 它表示這是整個 subsystem 的關機
每個裝置都支援 | 選配，看 CAP.NSSS

=== 186 308
zh: 明明有正常關機，非預期斷電次數為什麼還是增加？
en: The host shut down normally, so why did Unexpected Power Losses go up?
--- zh
因為它看的是斷電那一刻。當時 CSTS.SHST 如果不是「完成」，UPL 就會加 1，不管之前送過哪一種關機通知。

常見的原因是還在處理就斷電，或完成之後又重設、重新啟用，然後才斷電。

只有重設、沒有斷電，UPL 不會增加。這個欄位以前叫 Unsafe Shutdowns，舊文件可能還用舊名稱。
--- en
Because it looks at the moment power is lost. If CSTS.SHST is not "complete" at that point, UPL goes up by one, whichever shutdown was requested earlier.

Two causes are common: power went while the shutdown was still in progress, or the controller was reset or enabled again after completion and before the power went.

A reset without a power loss does not raise UPL. The field used to be called Unsafe Shutdowns, and older documents may still use that name.
--- answer
因為它看的是斷電那一刻。當時 CSTS.SHST 如果不是「完成」，UPL 就會加 1，不管之前送過哪一種關機通知。常見的原因是還在處理就斷電，或完成之後又重設、重新啟用，然後才斷電。

顯示完成也有一個例外：管理介面送來的命令指定忽略關機狀態，把媒體叫醒，這時斷電一樣加 1。只有重設、沒有斷電，UPL 不會增加。這個欄位以前叫 Unsafe Shutdowns，舊文件可能還用舊名稱。
--- figures
B §5.2.13.1.3 F213 223 | UPL 欄位的條件 a 和 b | 什麼情況會加 1
B §3.1.4 F42 65 | SHST 欄位，遇到重設時的規定 | 關機完成後再重設，狀態會變回一般運作
B §5.2.13.1.14 F244 256 | UPL 和 UPLOA | 事件裡記下的次數，以及是不是管理介面造成的
--- explain
測試報告寫著，每次都有正常關機，次數還是增加，是不是韌體算錯？先不要急著怪韌體，要找的是斷電那一刻 CSTS.SHST 是什麼：

```draw 760 230 | 三種順序。關機完成後斷電，UPL 不變；還在處理就斷電，UPL 加 1；完成之後又重設再斷電，UPL 也加 1。
text 10 44 "①" start strong
box a1 40 20 150 40 "通知關機"
line 190 40 216 40 arrow
box a2 220 20 170 40 "SHST：完成" soft
line 390 40 416 40 arrow
box a3 420 20 100 40 "斷電"
text 540 45 "UPL 不變" start
text 10 114 "②" start strong
box b1 40 90 150 40 "通知關機"
line 190 110 216 110 arrow
box b2 220 90 170 40 "SHST：處理中" dash
line 390 110 416 110 arrow
box b3 420 90 100 40 "斷電"
text 540 115 "加 1：太早斷電" start accent
text 10 184 "③" start strong
box c1 40 160 150 40 "SHST：完成" soft
line 190 180 216 180 arrow
box c2 220 160 170 40 "又重設一次" dash
line 390 180 416 180 arrow
box c3 420 160 100 40 "斷電"
text 540 185 "加 1：狀態已經變回來" start accent
caption 依 Base 2.4 Figure 213 的 UPL 說明整理。
```

① 才是乾淨的關機。② 是等得不夠久，③ 最容易被忽略：有些腳本在關機之後，習慣再重設一次「確保乾淨」，反而讓 CSTS.SHST 變回一般運作。

規格說得很嚴格，條件成立才加，而且成立就一定要加。把常見的情況列出來，就知道該不該增加：

| 斷電之前發生的事 | 斷電時的狀態 | UPL |
|---|---|---|
| 正常關機，等到完成 | 完成 | 不變 |
| 緊急關機，等到完成 | 完成 | 不變 |
| 通知之後，沒等完成 | 處理中 | 加 1 |
| 完成之後，又做了一次重設 | 一般運作 | 加 1 |
| 完成之後，管理介面的命令叫醒了媒體 | 顯示完成，但媒體已經不在關機狀態 | 加 1 |
| 只有重設，沒有斷電 | 沒有斷電 | 不變 |

第五列比較少見，是管理軟體透過主機以外的管道送命令，並且指定忽略關機狀態。如果裝置會記錄 Unexpected Power Loss 事件，可以看裡面的 UPLOA，它說明是不是這個原因。

判斷時，比較斷電前後兩次讀到的差值就好，不要用總數。還要確認中間沒有其他人切過電源。
--- confuse
UPL 增加，表示 Host 沒有送關機通知 | 也可能送了，但沒等到完成，或完成後又重設
緊急關機一定會讓 UPL 增加 | 看的是斷電時的狀態，不看種類
每重設一次，UPL 就加 1 | 沒有失去主要電源，就不會增加
Unsafe Shutdowns 和 UPL 是兩個不同的計數 | 是同一個欄位，Base 2.4 改了名稱

=== 187
zh: 突然斷電之後，先看哪幾份紀錄？
en: After a sudden power loss, which records come first?
--- zh
先讀 SMART 和 Persistent Event，再做其他測試。UPL 說明這次算不算非預期斷電，Persistent Event 說明斷電前後發生過什麼。

斷電時，沒有完成的命令不會有 CQE，所以要從留下來的紀錄去推。新的測試會產生新的紀錄，因此要先存下來。

Error Information 是空的，不代表沒有出錯。規格建議斷電後清空它。
--- en
Read SMART and Persistent Event before running anything else. UPL tells whether this counted as an unexpected loss, and Persistent Event tells what happened around it.

Unfinished commands get no CQE when power is lost, so the story has to come from records that survive. New tests add new records, so save these first.

An empty Error Information log does not mean that nothing went wrong. The specification recommends clearing it at a power cycle.
--- answer
先讀 SMART 和 Persistent Event，再做其他測試，因為新的測試會產生新的紀錄。UPL 說明這次算不算非預期斷電，Persistent Event 說明斷電前後發生過什麼。

斷電時沒有完成的命令不會有 CQE，只能從留下來的紀錄去推。Error Information 是空的，不代表沒有出錯，規格建議斷電後清空它。
--- figures
B §5.2.13.1.3 F213 223 | PWRC、UPL、MDIE | 電源循環幾次、幾次非預期、有沒有救不回來的資料錯誤
B §5.2.13.1.14 F241 253-254 | FA、RDNF、CPWRC、CTSTP | 重新上電時有沒有換韌體，當時是不是正在 Format
B §5.2.13.1.14 F243 255 | Unexpected Power Loss 事件 | 有沒有把這次斷電另外記下來
B §5.2.13.1.2 218 | 表格前的最後一句 | 為什麼 Error Information 可能是空的
--- explain
機房停電，恢復之後有人問，剛才那批寫入到底有沒有成功？最直接的證據是 CQE，可是斷電的時候來不及回報。接下來能做的，是把留下來的線索排在一起。

哪些線索會留下來，可以先看這張圖：

```draw 760 230 | 斷電前後的三份紀錄。SMART 的累計值跨過斷電繼續；Persistent Event 也保留，並多一筆上電事件；Error Information 的內容建議清空。
line 400 20 400 196 dash accent
text 400 214 "斷電" middle accent
text 10 54 "① SMART" start
box a1 170 30 218 40 "累計值"
box a2 412 30 330 40 "繼續累計，UPL 可能加 1" soft
text 10 114 "② Persistent Event" start
box b1 170 90 218 40 "之前的事件"
box b2 412 90 330 40 "事件都在，多一筆上電紀錄" soft
text 10 174 "③ Error Information" start
box c1 170 150 218 40 "錯誤的內容"
box c2 412 150 330 40 "建議清空，可能是空的" dash
caption 依 Base 2.4 §5.2.13.1.2、§5.2.13.1.3 和 §5.2.13.1.14 整理。Persistent Event 要裝置有支援。
```

① 和 ② 跨過斷電都還在，最可靠。③ 可能已經清空，空的不能當成「沒有出錯」的證據。

接著按照問題去找：

| 想知道的事 | 看哪裡 |
|---|---|
| 這次算不算非預期斷電 | SMART 的 UPL 有沒有增加 |
| 斷電時是不是正在 Format | 上電事件裡的 RDNF |
| 上電時有沒有換成新韌體 | 上電事件裡的 FA |
| 有沒有救不回來的資料錯誤 | SMART 的 MDIE 有沒有增加 |
| 正在 Sanitize 嗎 | Sanitize Status log，見 [[Q130]] |

這些紀錄都說不出「某一個 LBA 有沒有寫好」。要確認資料，還是得把它讀出來比對，或靠上層自己的紀錄。
--- confuse
沒有錯誤紀錄，所以寫入都成功 | 斷電時可能來不及記錄，內容也可能已經清空
先跑一次測試，再看 log | 測試會增加新的紀錄，要先保存原來的
UPL 加 1，就是資料壞了 | 它只說明斷電時 controller 還沒準備好
每次斷電都一定有 Unexpected Power Loss 事件 | 支援哪些硬體事件由廠商決定

=== 350
zh: 平台發出即將斷電的訊號，controller 會做什麼？
en: What does a controller do when the platform signals that power is about to fail?
--- zh
要先設定過才有用。啟用 Power Loss Signaling 之後，controller 收到訊號就停止取新的命令，開始準備斷電。

有兩種模式。Forced Quiescence 會盡量做完已經取走的命令，電源沒有真的中斷時，可以接著工作。Emergency Power Fail 直接丟掉它們，爭取最短的時間。

它和關機流程不同，不需要 Host 一步一步通知。
--- en
Only if it has been set up. With Power Loss Signaling enabled, the controller stops fetching commands on the signal and prepares for the loss.

There are two modes. Forced Quiescence tries to finish the commands already fetched and can carry on if the power stays. Emergency Power Fail discards them to save time.

It differs from a shutdown in that the host does not have to go through the steps.
--- answer
啟用 Power Loss Signaling 之後，controller 收到訊號就停止從所有 SQ 取命令，並準備斷電。沒有啟用，訊號就沒有作用。這是選配的功能，支援哪些模式看 PLSI。

Forced Quiescence 模式應該把已經取走的命令做完或中止並回報；電源後來沒有中斷，就接著處理命令。Emergency Power Fail 模式會丟掉已經取走的命令，不會有 CQE，下次啟動可能需要額外的恢復時間。
--- figures
B §8.2.6 747-748 | 第一段和兩種模式的說明 | 訊號的用途，同一時間只能用一種
B §8.2.6.2 752-753 | Forced Quiescence 的步驟 | 已經取走的命令怎麼處理，電源恢復後怎麼辦
B §8.2.6.3 753-754 | Emergency Power Fail 的步驟 | 哪些命令會被丟掉，恢復需要的時間
B §5.2.30.1.20 F498 480 | PLSM 欄位 | 選擇模式，或關閉這個功能
--- explain
伺服器的電源供應器偵測到市電中斷，主機板上的電容還能撐一小段時間。這點時間來不及走完整的關機流程，但可以用一條訊號通知 SSD。SSD 收到之後怎麼做，看事先選的模式：

```draw 760 270 | 兩種模式。Forced Quiescence：停止取命令，做完已取走的，準備斷電；訊號解除就接著工作。Emergency Power Fail：停止取命令，丟掉已取走的，準備斷電；下次啟動要恢復時間。
text 10 30 "① Forced Quiescence" start strong
box a1 10 46 170 60 "停止取新的命令"
line 180 76 206 76 arrow accent
box a2 210 46 200 60 "已經取走的\n做完或中止，並回報" soft
line 410 76 436 76 arrow accent
box a3 440 46 120 60 "準備斷電"
text 576 72 "電沒有斷：\n接著處理命令" start accent
text 10 156 "② Emergency Power Fail" start strong
box b1 10 172 170 60 "停止取新的命令"
line 180 202 206 202 arrow accent
box b2 210 172 200 60 "已經取走的\n直接丟掉" dash
line 410 202 436 202 arrow accent
box b3 440 172 120 60 "準備斷電"
text 576 198 "下次啟動\n可能要恢復時間" start muted
caption 依 Base 2.4 §8.2.6 整理。
```

① 適合電源可能只是閃一下的環境。訊號解除之後，controller 直接接著工作，Host 幾乎不會察覺。② 適合剩下的電力非常少的環境，換來的代價是命令沒有任何回覆，Host 要把它們當成不知道有沒有做。

兩種模式都只是「準備」，不是保證。電力撐得不夠久，準備沒做完，之後的恢復時間會更長。

有時間的話，還是走正常關機最好（[[Q184]]）。這個訊號是來不及時的備案。
--- confuse
裝置支援就會自動生效 | 要先用 Power Loss Signaling Config 選擇模式
收到訊號之後，命令都會有 CQE | Emergency Power Fail 會丟掉已經取走的命令，沒有回覆
收到訊號就一定要重新初始化 | Forced Quiescence 在電源沒有中斷時，可以直接接著處理命令
有這個功能就不用正常關機 | 它是緊急時的備案，正常關機留下的不確定最少

=== 351
zh: 閒置時直接斷電（Runtime D3）划算嗎？怎麼判斷？
en: Is it worth cutting power while idle (Runtime D3), and how can one tell?
--- zh
比較兩個數字。進入要花的時間（RTD3E）加上回來要花的時間（RTD3R），如果比預期的閒置時間短很多，才划算。

Runtime D3 會關掉 controller 的主電源，閒置很久時可以再多省一些電，但回來時要重新初始化。

閒置時間短的時候，用不處理 I/O 的 power state 比較合適，醒來快得多。
--- en
Compare two numbers with the idle time. Entry latency (RTD3E) plus resume latency (RTD3R) should be much shorter than the expected idle period.

Runtime D3 removes main power from the controller. That saves additional power over a long idle period, but coming back means initializing again.

For short idle periods a non-operational power state is the better choice, because it wakes much faster.
--- answer
把進入的時間（RTD3E）和回來的時間（RTD3R）加起來，和預期的閒置時間比較。閒置時間比較長才划算；時間短的話，用不處理 I/O 的 power state 比較合適。

Runtime D3 會關掉主電源，可以再多省一些電，但回來時 Host 要重新啟用和初始化 controller。進入之前也要先走正常關機，等 CSTS.SHST 顯示完成才能切電。
--- figures
B §8.1.19.4 669-670 | 整節 | 兩個時間各包含什麼，怎麼判斷划不划算
B §5.2.14.2.1 F338 342 | RTD3R 和 RTD3E 欄位 | 這顆裝置大約需要多久
--- explain
筆電闔上蓋子，SSD 要不要整個斷電？使用者去開會兩小時，和去倒杯水三分鐘，答案可能不同：

```draw 760 260 | 兩條時間軸。閒置時間長：進入和回來只占一小部分，大部分時間完全沒有耗電。閒置時間短：還沒省到電就要回來。
text 10 52 "① 閒置很久" start strong
box a1 130 30 90 40 "進入" soft
box a2 220 30 410 40 "主電源關閉，省電" accent
box a3 630 30 120 40 "回來" soft
text 10 142 "② 閒置很短" start strong
box b1 130 120 90 40 "進入" soft
box b2 220 120 30 40 "" accent
box b3 250 120 120 40 "回來" soft
text 390 146 "還沒省到多少，就要回來了" start muted
text 175 196 "RTD3E" middle muted
text 310 196 "RTD3R" middle muted
text 380 236 "兩個時間加起來，要比閒置時間短很多才划算" middle accent
caption 依 Base 2.4 §8.1.19.4 繪製，長度只是示意。
```

① 的進入和回來只占一小部分，其他時間完全不用主電源。② 幾乎都花在進出上，使用者還會覺得「按一下要等好久」。

兩個時間的內容不一樣。RTD3E 從 Host 通知正常關機算起，到 CSTS.SHST 顯示完成。RTD3R 從恢復供電算起，包含 Host 重新啟用、初始化，到完成一筆小的讀取，而且前提是上次有正常關機。所以斷電前偷懶，回來就會更慢。

都是預期的時間，不是保證。實際規劃時，最好在自己的平台上量一次。

閒置時間短，改用不處理 I/O 的 power state，醒來只要 EXLAT 加 ENLAT（[[Q190]]），見 [[Q188]]。
--- confuse
Runtime D3 是 NVMe 的一種 power state | 它是 PCIe 的 D3cold，主電源已經關掉
斷電省電，所以越常用越好 | 每次進出都要時間和電力，閒置太短反而不划算
RTD3R 只是醒來的時間 | 還包含重新初始化和完成第一筆讀取
D3hot 也算 Runtime D3 | D3hot 沒有關掉主電源，不算

=== 175
zh: 更新韌體後重設了，版本卻沒變。重設的種類有關係嗎？
en: The firmware version stayed the same after a reset. Does the kind of reset matter?
--- zh
有關係。有些韌體要等 Conventional Reset 才會啟用，這時做 Controller Reset 或 FLR 都不會換版本。

這三種都會停止命令、刪除 I/O queue，差別在影響多深。Controller Reset 只由 CC.EN 觸發，PCI 暫存器不會重設；另外兩種由 PCIe 定義，連 PCI 暫存器也會重設。

重設後 queue 都不見了，不代表做的是最徹底的那一種。
--- en
Yes. Some firmware is activated only by a Conventional Reset. A Controller Reset or an FLR then leaves the version as it was.

All three stop commands and delete the I/O queues. They differ in depth. A Controller Reset comes from CC.EN alone and leaves the PCI registers; the other two are defined by PCIe and reset those registers as well.

Missing queues after a reset do not prove that the deepest kind was used.
--- answer
有關係。有些韌體要等 Conventional Reset 才會啟用，這時做 Controller Reset 或 FLR 都不會換版本，要看 Firmware Commit 的 Status 要求哪一種。

這幾種都會停止命令、刪除 I/O queue，差別在影響多深。Controller Reset 只由 CC.EN 觸發，PCI 暫存器不會重設；FLR 和 Conventional Reset 由 PCIe 定義，連 PCI 暫存器也會重設。
--- figures
B §3.11 136 | 錯誤情況的 b、c、d 三項 | 啟用韌體需要哪一種重設
B §3.7.2 122-123 | 觸發方式和例外清單 | 各種重設保留哪些暫存器
B §3.7.2 123 | Note that all CLRs 開頭的那段 | 哪些重設會讓 Host 馬上失去聯繫
P §3.3 11 | 整節 | PCIe 的哪些重設也會重設 controller，PCI 暫存器怎麼辦
--- explain
更新韌體的人說，Firmware Commit 做了，也重設了，版本還是舊的。先回去看那筆 Firmware Commit 的 Status。controller 可能在等更徹底的重設，而你做的是比較輕的那一種：

```draw 760 220 | 重設由輕到重：Controller Reset、Function Level Reset、Conventional Reset、NVM Subsystem Reset。Status 要求 Conventional Reset 時，左邊兩種都不夠。
box a 10 40 170 60 "① Controller Reset\n清除 CC.EN"
box b 200 40 170 60 "② FLR\n一個 function"
box c 390 40 170 60 "③ Conventional\nReset" accent
box d 580 40 170 60 "④ NVM Subsystem\nReset"
line 10 130 750 130 arrow
text 380 154 "影響越來越大" middle muted
text 190 190 "Status 要求 ③ 時，這兩種都不會換版本" middle
text 475 190 "做到這裡才啟用" middle accent
caption 依 Base 2.4 §3.7、§3.11 和 PCIe Transport 1.4 §3.3 整理。
```

從 ① 到 ④，影響一個比一個大。Status 是 Firmware Activation Requires Conventional Reset，就要做 ③；寫的是 NVM Subsystem Reset，就要做 ④。

從 NVMe 的角度看，幾種重設的共同點是：命令停止、I/O queue 全部刪除、要重新初始化。不同點是還會清掉什麼：

| | Controller Reset | FLR | Conventional Reset |
|---|---|---|---|
| 誰定義、怎麼觸發 | NVMe，清除 CC.EN | PCIe，重設一個 function | PCIe，例如重新上電或 Hot Reset |
| I/O queue | 刪除 | 刪除 | 刪除 |
| AQA、ASQ、ACQ | 保留 | 重設 | 重設 |
| PCI 暫存器 | 保留 | 照 PCIe 的規則重設 | 照 PCIe 的規則重設 |
| CMBMSC | 保留 | 保留 | 重設 |
| 重設當下還能回報 CQE 嗎 | 沒有排除 | 不能 | 不能 |

最後一列說明了一個常見的現象，FLR 之後，舊命令不會收到「已中止」的回覆。controller 在重設的瞬間就失去和 Host 的聯繫，沒有機會回報。Host 要自己把那些命令當成已經結束（[[Q115]]）。

NVM Subsystem Reset 的影響又更大，它會讓這個 subsystem 的 PCIe link 全部重新建立。有些韌體要等它才會啟用，Status 也會分開寫明。
--- confuse
只要重設過，新韌體就會啟用 | 要看 Firmware Commit 的 Status 要求哪一種重設
FLR 和 Controller Reset 一樣，會保留 Admin Queue 的位置 | FLR 會重設 AQA、ASQ、ACQ，只保留 CMBMSC
FLR 之後，舊命令會收到中止的 CQE | 它讓 controller 馬上失去聯繫，沒有辦法回報

=== 176 180
zh: 工作做到一半被重設，回來之後怎麼知道還在不在？
en: A reset came halfway through some work. How do you tell what is still there?
--- zh
看是哪一種工作。一般命令和 queue 都結束了；Sanitize 和完整的自我測試會繼續；短的自我測試會中止；下載到一半的韌體會丟掉。

命令只屬於重設前的那一次使用，所以跟著消失。Sanitize 這類背景工作，規格要求跨過重設繼續做。

CSTS.RDY 變成 1 只代表可以處理命令，不代表背景工作做完了。
--- en
It depends on the kind of work. Ordinary commands and queues are gone. A sanitize and an extended self-test continue, a short self-test is aborted, and a half-downloaded firmware image is discarded.

Commands belong to the session before the reset and vanish with it. For background work such as a sanitize, the specification requires it to carry on.

CSTS.RDY of 1 says only that commands can be processed, not that background work is done.
--- answer
看是哪一種工作。一般命令和 queue 都結束了；短的自我測試會中止；下載到一半的韌體會丟掉。Sanitize 和完整的自我測試則會在重設後繼續。

CSTS.RDY 變成 1 只代表可以處理命令，不代表背景工作做完了，要各自去看對應的 log。Format 沒有保證會繼續，要另外判斷。
--- figures
B §3.7.2 122 | 列出的動作 | 命令和 queue 怎麼結束
B §8.1.27 712 | 表格後第三段的後半 | Sanitize 跨過重設繼續
B §8.1.8 615 | Short Device Self-Test 的 a 項 | 短測試會中止
B §8.1.8 616 | Extended Device Self-Test 的第二段 | 完整測試會繼續，從哪裡接著做
B §5.2.10 205 | 第二段 | 沒有 Commit 的下載會丟棄
--- explain
夜間測試跑到一半，有人重設了 controller。早上要回答的是，哪些工作要重跑，哪些等著就好？

關鍵不在做到多少，而在這件工作是誰的。跟著 queue 走的會消失；規格指定要做完的會接著做：

```draw 760 290 | 重設前後比較。一般命令在重設時結束；短的自我測試中止；完整的自我測試繼續；Sanitize 繼續；還沒 Commit 的韌體下載丟棄。
line 430 14 430 254 dash accent
text 430 276 "重設" middle accent
text 10 44 "① 一般命令" start
box a 170 22 260 34 "處理中" 
text 446 44 "結束，可能沒有 CQE" start muted
text 10 94 "② 短的自我測試" start
box b 170 72 260 34 "測試中"
text 446 94 "中止" start muted
text 10 144 "③ 下載中的韌體" start
box c 170 122 260 34 "還沒 Commit"
text 446 144 "丟棄，要重新下載" start muted
text 10 194 "④ 完整的自我測試" start
box d 170 172 570 34 "重設後接著做" soft
text 10 244 "⑤ Sanitize" start
box e 170 222 570 34 "重設後接著做" soft
caption 依 Base 2.4 §3.7.2、§5.2.10、§8.1.8 和 §8.1.27 整理。
```

①～③ 停在重設那一刻，需要的話要重新送。④、⑤ 會自己接著做，再送一次反而會被拒絕，等著看進度就好。

確認時，每件事都有自己該看的地方。不要用一個「RDY 變成 1 了」回答全部的問題：

| 想確認 | 去哪裡看 |
|---|---|
| 自我測試中止了還是繼續 | Device Self-test log |
| Sanitize 做到哪裡 | Sanitize Status log，見 [[Q130]] |
| Format 有沒有做完 | [[Q123]] |
| Feature 現在是什麼值 | [[Q55]] |
| namespace 有沒有變動 | [[Q51]] |
| 現在跑哪一版韌體 | Identify 和 Firmware Slot log，見 [[Q52]] |

Format 沒有畫在圖上，因為規格沒有保證它會在重設後繼續。要從現在的狀態和紀錄去判斷。
--- confuse
重設可以讓所有背景工作停下來 | Sanitize 和完整的自我測試會繼續
RDY 是 1，就跟重設前一樣了 | 它只說明可以處理命令。queue、Feature、背景工作要分開確認
韌體下載了一半，重設後可以接著下載 | 還沒 Commit 的部分會全部丟棄
完整的自我測試會從頭開始 | 會接著做。規格只說從哪一段開始由廠商決定，建議最多重做最後一段
