slug: asynchronous-events
zh: 非同步事件：controller 怎麼主動通知 Host
en: Asynchronous events: how the controller notifies the host
intro-zh: controller 平常只能回答 Host 送來的命令，不能自己開口。非同步事件的做法是：Host 先送一筆命令放在那裡等，有事情發生時，controller 再用它回答。這一冊從這個方法講起，接著看怎麼讀懂事件、收到後要做什麼，最後談收不到事件或對不上資料的情況。
intro-en: A controller normally only answers the host's commands and cannot speak first. Asynchronous events work around this. The host leaves a command waiting, and the controller answers it when something happens. This volume starts with that method, then covers reading an event, what to do after receiving one, and what it means when an event does not arrive or does not match the data.

=== 82 85
zh: 為什麼要先送一筆命令，等事件發生？可以送幾筆？
en: Why send a command in advance to wait for events, and how many are allowed?
--- zh
因為 controller 只能用 CQE 回答命令，不能主動傳訊息。Host 先送 Asynchronous Event Request（AER）放著，有事件時，controller 才能用它的 CQE 通知。

沒有事件時，AER 會一直不完成，這是正常的，所以 Host 不應該替它設逾時。

同時等待的數量有上限，寫在 Identify 的 AERL 欄位。送太多，多出來的會得到 Asynchronous Event Request Limit Exceeded。
--- en
A controller can only answer commands with a CQE and cannot send a message by itself. The host leaves an Asynchronous Event Request (AER) waiting, and the controller uses its CQE to report an event.

With no event, the AER simply stays unfinished. That is normal, so the host should not put a timeout on it.

The number waiting at once is limited by the AERL field in Identify. An extra request gets Asynchronous Event Request Limit Exceeded.
--- figures
B §5.2.2 183 | 前四段 | AER 的用途，為什麼不設逾時
B §5.2.14.2.1 F338 353 | AERL 欄位 | 最多可以同時等幾筆
B §5.2.2 F150 184 | 唯一的代碼 | 送太多時的 Status
B §3.5.1 106 | 第 12 步 | 什麼時候開始送
--- explain
一般的命令是 Host 有事要做，送出去就希望趕快完成。AER 剛好相反，它是預先寄放的回郵信封：controller 有事要說的時候，才拿出來用。

```draw 760 250 | 時間由左到右。Host 先送出 AER，一段時間沒有事件，AER 保持等待；事件發生後 controller 用 CQE 回答；Host 處理完再送一筆新的 AER。
text 10 52 "Host" start strong
text 10 192 "controller" start strong
line 110 46 750 46 muted
line 110 186 750 186 muted
line 150 46 150 182 arrow accent
text 160 80 "送出 AER" start
box w 154 150 296 30 "沒有事件，一直等待" dash
box e 454 170 110 34 "事件發生" accent
line 510 168 510 50 arrow accent
text 522 110 "用 CQE 通知" start
line 690 46 690 182 arrow accent
text 682 80 "再送一筆 AER" end
caption 依 Base 2.4 §5.2.2 整理。
```

**為什麼可以送好幾筆？** 一筆 AER 只能回報一個事件。用掉之後，要等 Host 補上新的，controller 才有辦法再通知。同時多放幾筆，連續發生事件時就不用等。規格建議 controller 至少支援 4 筆。

上限算的是「同時在等的」，不是累計送過幾筆。有一筆完成了，就空出一個位置。

AER 只是通知的管道，不負責選擇要通知什麼。要收哪些事件，另外用 Asynchronous Event Configuration 設定（[[Q88]]）。controller 準備好之後，隨時都可以開始送 AER。
--- confuse
AER 很久沒完成，就是 controller 當掉了 | 沒有事件時本來就不會完成
送了 AER，就會收到所有的事件 | 選配的事件要另外啟用
AER 是去查詢現在有沒有事件 | 它會一直等，不會因為現在沒有事件就回覆
一筆 AER 可以一直用 | 用一次就完成了，要再補送

=== 83
zh: 收到事件之後，怎麼知道發生了什麼？
en: How does the host tell what happened from an event?
--- zh
看 CQE 的 Dword 0，裡面有三個欄位：AET 是哪一類，AEI 是那一類裡的哪一種，LID 是接著要讀哪一份 Log。

事件本身很短，只說「發生了什麼事」，詳細內容放在 Log 裡。

AEI 要和 AET 一起看，同樣的數字在不同類別裡意思不同。還有，Status 成功只表示 AER 正常完成，不表示發生的是好事。
--- en
Dword 0 of the CQE has three fields. AET gives the category, AEI the specific event within it, and LID the log to read next.

The event itself is short and only says that something happened. The details are in the log.

AEI must be read together with AET, since the same number means different things in different categories. Also, a successful status means only that the AER completed normally, not that the news is good.
--- figures
B §5.2.2 F151 184-185 | LID、AEI、AET | 類別、種類和要讀的 Log
B §5.2.2 F152 185 | EVNTSP 欄位 | 有些事件附帶的補充資料
B §5.2.2 F153-158 185-190 | 每一類各一張表 | AEI 的意思
B §5.2.2 183-184 | a 到 g 的清單 | 各類事件怎麼清除
--- explain
讀法和查字典一樣，先翻到正確的部首，再找那個字：

```draw 760 200 | 先用 AET 選擇是哪一張表，再用 AEI 在表裡找到事件，最後依 LID 去讀對應的 Log。
box a 10 40 200 76 "AET\n是哪一類事件？"
line 210 78 270 78 arrow accent
box b 274 40 210 76 "AEI\n是那一類的哪一種？"
line 484 78 544 78 arrow accent
box c 548 40 202 76 "LID\n細節在哪一份 Log？" soft
text 110 150 "例如 Notice" middle muted
text 379 150 "例如 namespace 有變動" middle muted
text 649 150 "例如 Changed Attached\nNamespace List" middle muted
caption 依 Base 2.4 Figure 151 整理，例子來自 Figure 155。
```

規格定義了七種類別：

| 類別 | 說明什麼 | 例子 |
|---|---|---|
| Error | 和特定命令無關的錯誤 | 寫了不合法的 Doorbell、韌體載入失敗 |
| SMART / Health | 健康狀況 | 溫度超過門檻、備用空間太少 |
| Notice | 一般的變動 | namespace 有變動、開始啟用韌體 |
| I/O Command Specific | 和命令集或清除有關 | 清除完成、Reservation 有通知 |
| Immediate | 只在當下有人等時才通知 | subsystem 開始正常關機 |
| One-Shot | 通知一次就算處理完 | 功率超過設定的門檻 |
| Vendor Specific | 廠商自己定義的事件 | 看廠商的文件 |

有些事件只看 Dword 0 還不夠。例如 Sanitize 完成，要再看 Dword 1，才知道清除的是整個 subsystem 還是某個 namespace。也有些事件沒有對應的 Log，這時不用理會 LID。

讀事件的名字也要小心。Firmware Activation **Starting** 是「開始啟用」，這時還不知道有沒有成功。
--- confuse
AER 的 Status 是成功，表示裝置沒問題 | 它只表示通知送到了，內容可能是壞消息
只看 AEI 就知道是什麼事件 | 要先看 AET，再到那一類的表裡找
LID 是出錯的 Log | 是記載詳細內容的 Log，要去讀它
每個事件都有 Log 可以讀 | Immediate 和 One-Shot 的事件多半沒有

=== 84 90
zh: 收到事件之後，Host 要做哪兩件事？
en: What two things must the host do after receiving an event?
--- zh
讀對應的 Log，再補送一筆 AER。讀 Log 是為了了解並清除這個事件，補送 AER 是為了能收到下一個。

回報之後，controller 會先擋住同一類的事件，直到 Host 清除為止，所以少做任何一件，之後都可能收不到通知。

讀 Log 時，RAE 設為 0 才會清除，設為 1 則先保留。讀取失敗的話，事件一律保留。
--- en
Read the log and submit another AER. Reading explains the event and clears it, and the new AER makes the next notice possible.

After reporting, the controller holds back further events of that type until the host clears this one. If either step is missed, later notices may not arrive.

When reading, RAE of 0 clears the event and RAE of 1 keeps it for now. If the read fails, the event is always kept.
--- figures
B §5.2.2 183 | 從 When the controller posts 開始的那一段 | 回報之後會擋住同一類事件，怎麼清除
B §5.2.13 F204 213 | RAE 欄位 | 什麼時候清除，什麼時候保留
B §B.4 837 | 整節 | 規格建議的處理順序
B §5.2.2 184 | 講 status change 的那一段 | 狀況還沒解決時，怎麼避免一直收到通知
--- explain
兩件事解決兩個不同的問題：

| 少做了 | 結果 |
|---|---|
| 沒有清除事件 | 有 AER 在等，但同一類的事件被擋住 |
| 沒有補送 AER | 事件可以回報，但沒有 AER 可以用 |

兩種情況在 Host 看來都一樣，就是「之後再也沒有通知」。

**為什麼要擋住同一類的事件？** 如果溫度一直在門檻附近，每次變動都通知，AER 很快就用完了。先擋住，等 Host 看過再說。

規格建議的完整順序是：

```draw 760 250 | 建議的處理順序：收到事件，先暫停這類通知，讀取 Log 並清除事件，判斷狀況是否還在，最後補送 AER。狀況已經解除就重新開啟通知，還在的話先不開啟。
box a 10 30 140 70 "收到事件"
line 150 65 176 65 arrow accent
box b 180 30 160 70 "暫停這類通知"
line 340 65 366 65 arrow accent
box c 370 30 170 70 "讀 Log\n清除事件" accent
line 540 65 566 65 arrow accent
box d 570 30 180 70 "狀況還在嗎？" soft
line 620 100 520 156 arrow accent
text 540 124 "解除了" end
line 700 100 700 156 arrow accent
text 710 132 "還在" start
box e 330 160 250 60 "重新開啟通知"
box f 600 160 150 60 "先不開啟\n自己定期查看"
text 10 180 "不論哪一種，\n都要補送 AER" start accent
caption 依 Base 2.4 附錄 B.4 整理。
```

為什麼要看狀況還在不在？清除事件不等於解決問題。溫度還是很高的話，清除之後會馬上再收到一次，一直重複。

**RAE 什麼時候設 1？** 需要分很多次讀的時候，例如遙測。中間先保留，最後確認資料完整，再用 0 讀一次，告訴 controller 已經讀完（[[Q77]]）。

Immediate 和 One-Shot 不適用這套流程。Immediate 不會擋住後面的事件；One-Shot 在回報的同時就已經清除。
--- confuse
補送 AER 就等於清除事件 | 補送只是多一個通知的機會，清除要靠讀 Log
清除事件，問題就解決了 | 只是讓通知可以再來，溫度還是一樣高
讀任何一份 Log 都可以清除 | 要讀事件指定的那一份
RAE 設為 1，Log 的內容就會固定不變 | 它只是讓這個事件先不算處理完，Log 的內容還是可能更新

=== 88 61 309
zh: 狀況改變了，卻沒有收到事件，先看什麼？
en: Something changed but no event arrived. What should be checked first?
--- zh
先看這種事件有沒有開啟。Asynchronous Event Configuration 用一個位元控制一種通知，SMART 的每一種警告也各有一個位元。

再看有沒有 AER 在等，以及前一個同類的事件清除了沒有。三個都沒問題，才懷疑 controller。

關掉通知不會改變裝置的狀況。警告仍然在 SMART 裡，只是 Host 要自己去看。
--- en
First, whether this kind of event is enabled. Asynchronous Event Configuration has a bit for each notice, including one for each SMART warning.

Next, whether an AER is waiting, and whether the previous event of the same type was cleared. Suspect the controller only when all three are in order.

Turning a notice off does not change the condition. The warning is still in SMART, but the host has to look for itself.
--- figures
B §5.2.30.1.6 F474 466-468 | 各個通知的位元，和最後的 SHCW | 哪些事件可以開關
B §5.2.30.1.6 466 | Figure 474 前面的說明文字 | 開啟時狀況已經存在，也會通知
B §5.2.14.2.1 F338 342-344 | OAES 的各個位元 | controller 支援哪些選配的事件
B §5.2.2 183 | 講 masked 的那一段 | 前一個事件沒清除，會擋住後面的
--- explain
事件要經過好幾關，才會送到 Host。任何一關沒過，結果都是「沒收到」：

```draw 760 240 | 事件送到 Host 之前的四關：controller 支援這種事件、通知已經開啟、前一個同類的事件已經清除、有 AER 在等。四關都通過才會送出 CQE。
box a 10 40 130 80 "狀況發生" soft
line 140 80 158 80 arrow accent
box b 162 40 130 80 "支援這種\n事件？"
line 292 80 310 80 arrow accent
box c 314 40 130 80 "通知\n開啟了？" accent
line 444 80 462 80 arrow accent
box d 466 40 130 80 "前一個\n清除了？"
line 596 80 614 80 arrow accent
box e 618 40 132 80 "有 AER\n在等？"
text 227 150 "看 OAES" middle muted
text 379 150 "看 Configuration" middle muted
text 531 150 "讀對應的 Log" middle muted
text 684 150 "Host 自己記錄" middle muted
text 380 206 "四個都是「是」，才會收到通知" middle accent
caption 依 Base 2.4 §5.2.2 和 Figure 474 整理。
```

前兩關要分清楚。**OAES** 是 controller 說「我有能力通知這種事」，**Asynchronous Event Configuration** 是 Host 說「我要收這種通知」。想開啟不支援的事件，Set Features 會失敗，Status 是 Invalid Field in Command。

開啟通知的時候，如果狀況早就存在，controller 也會通知。例如先過熱，後來才開啟溫度警告，仍然收得到。

這個設定管不到所有的事件。Error 類就沒有開關，例如寫了不合法的 Doorbell。

最後還有一種可能，規格本來就規定不通知。例如刪除 namespace 的命令是從這個 controller 送的，它就不會再通知同一個 controller 的 Host（[[Q51]]）。
--- confuse
開啟通知，就不用送 AER | 兩個都要。一個選擇種類，一個提供管道
通知關掉，警告也會消失 | 警告還在 SMART 裡
只有開啟之後才發生的事，才會通知 | 開啟時已經存在的狀況也會通知
OAES 列出的事件，會自動開始通知 | 選配的事件要等 Host 開啟之後才能送

=== 89 154 211
zh: 每一種操作完成時，都會有事件通知嗎？
en: Does every operation send an event when it finishes?
--- zh
不會。只有規格定義的情況才有事件。Sanitize 完成有；自我測試完成、Persistent Event 多了一筆記錄，都沒有專用的事件。

事件主要用來通知 Host 不知道、或要等很久的事。沒有事件的，Host 要自己查 Log。

名稱也要看清楚。韌體的事件說的是「開始啟用」，不是「啟用成功」。
--- en
No. Events exist only where the specification defines them. A completed sanitize has one. A completed self-test and a new Persistent Event record have none of their own.

Events mainly tell the host things it does not know about or would wait long for. For everything else, the host reads the log itself.

The names deserve care too. The firmware event says that activation is starting, not that it succeeded.
--- figures
B §5.2.2 F153 185 | Diagnostic Failure 和 Firmware Image Load Error | 自我測試發現故障、韌體載入失敗
B §5.2.2 F155 186 | 前三種 | namespace 變動、韌體開始啟用、遙測有新資料
B §5.2.2 F156 189-190 | 三種 Sanitize 的事件 | 清除完成、完成但有意外、進入檢查階段
B §5.2.13.1.7 F218 230 | DSTOS 和 DSTCS | 自我測試要自己查進度
--- explain
常見的操作整理如下：

| 操作 | 有沒有事件 | 怎麼知道結果 |
|---|---|---|
| Sanitize | 有，完成時通知 | 再讀 Sanitize Status，看成功還是失敗 |
| 自我測試 | 完成時沒有。發現故障時，可能有 Diagnostic Failure | 查 Device Self-test 的進度和結果 |
| Format | 沒有專用的「完成」事件 | 看命令的 CQE。namespace 的屬性改變時，可能另外收到 namespace 變動的事件 |
| 啟用韌體 | 有「開始啟用」和「載入失敗」 | 讀 Firmware Slot Information 和 FR |
| controller 收集了遙測資料 | 有 | 讀 Telemetry Controller-Initiated |
| Persistent Event 多了一筆 | 沒有 | Host 定期讀取 |
| 把 namespace 接上、移除，或改變它的屬性 | 有，但有例外（[[Q51]]） | 讀 Changed Attached Namespace List |

可以看出一個規律：**Host 自己發起、又有別的方法查進度的**，多半沒有完成事件；**Host 可能不知道的變動**，才需要 controller 通知。

Sanitize 有三種事件，容易看錯：

- **Operation Completed**：做完了。有沒有成功，要看 Log。
- **Completed With Unexpected Deallocation**：做完了，但 Host 要求保留配置，實際上沒有保留。
- **Entered Media Verification State**：清除的處理成功了，停在可以檢查媒體的階段，整個操作還沒有結束。

所以「應該要有事件卻沒收到」要先確認規格真的有這種事件，再去檢查設定（[[Q88]]）。
--- confuse
自我測試完成，會用事件通知 | 沒有這種事件，要自己查 Log
有對應的 Log，就一定有對應的事件 | Persistent Event 有 Log，但新增記錄時沒有通知
收到 Sanitize 完成的事件，就是清除成功 | 還要看 Sanitize Status
收到 Firmware Activation Starting，FR 就是新版本了 | 那時才剛開始，要等完成再確認

=== 86 87
zh: 沒有 AER 在等時發生事件，會不會漏掉？
en: Is an event lost if no AER is waiting when it happens?
--- zh
多半不會。有啟用的一般事件，controller 應該先記下來，等下一筆 AER 再回報。但 Immediate 類的事件只在當下通知，沒有人等就不會補報。

記下來的事件也可能在送出之前失效：Host 先讀了 Log，或 controller 重設。

很多件事同時發生時，內容完全相同的可以合併成一次，所以收到一次通知，不代表只發生一次。
--- en
Usually not. For ordinary events that are enabled, the controller should remember the event and report it with the next AER. Immediate events are reported only at that moment and are never sent later.

A remembered event can also lapse before it is sent, if the host reads the log first or the controller is reset.

When many things happen together, identical events may be combined into one notice. Receiving one notice does not mean that it happened once.
--- figures
B §5.2.2 184 | 講 no Asynchronous Event Request commands outstanding 的那一段 | 記下來、取消和合併的規則
B §5.2.2 183 | e 項，Immediate event | 沒有人等時，不得回報
B §5.2.2 F157 190 | 整張表 | 哪些事件屬於 Immediate
--- explain
依事件的種類，有三種不同的結果：

```draw 760 280 | 事件發生時沒有 AER 在等。Immediate 類不會回報。一般事件先記下來，之後若 Host 先讀了 Log 或 controller 重設就取消，否則在下一筆 AER 到達時回報。
box a 10 100 190 70 "事件發生\n沒有 AER 在等"
line 200 120 266 60 arrow accent
text 226 76 "Immediate" end
line 200 150 266 196 arrow accent
text 226 194 "一般事件" end
box b 270 20 210 64 "不會回報"
box c 270 166 210 64 "先記下來" soft
line 480 186 546 130 arrow accent
line 480 210 546 232 arrow accent
box d 550 90 200 64 "先讀了 Log 或重設：\n不再通知"
box e 550 200 200 64 "下一筆 AER 到達：\n立刻回報" accent
caption 依 Base 2.4 §5.2.2 整理。
```

「先讀了 Log 就不再通知」很合理：通知的目的是請 Host 去看，既然已經看過，就不用再說一次。

**同時發生好幾件事**時，規格依內容分成兩種：

| 情況 | controller 怎麼做 |
|---|---|
| 同一類，而且回報的內容完全相同 | 可以合併成一次 |
| 類別不同，或內容不同 | 應該排隊，一筆一筆用後面的 AER 回報 |

所以不能用收到幾次事件來計算發生幾次。例如三個 namespace 都變了，可能只收到一次通知，要讀 Changed Attached Namespace List 才知道是哪三個。

「記下來」和「排隊」在規格裡用的都是「應該」，不是強制。重要的狀態，Host 還是應該在啟動和重設之後自己查一次，不要只靠事件。
--- confuse
沒有 AER 在等，事件就永遠不見了 | 一般事件應該會留到下一筆 AER
收到一次事件，就是發生了一次 | 相同的事件可以合併
事件到達的順序，就是發生的順序 | 規格沒有保證這件事
重設之後，會補送之前的事件 | 重設會取消，所以重設後要自己查狀態

=== 91
zh: 不想再等事件時，AER 怎麼收回？
en: How are waiting AERs withdrawn?
--- zh
用 Abort 命令，或重設 controller。

兩種方法的結果不同。用 Abort 成功中止的，會有一筆 CQE，Status 是 Command Abort Requested。重設時，等待中的 AER 會被取消，而且不會有 CQE。

所以重設之後，Host 不能再等舊的 AER，要把它們當成已經結束，重新送新的。
--- en
With the Abort command, or by resetting the controller.

The two differ in what follows. An AER stopped by Abort gets a CQE with the status Command Abort Requested. A reset cancels every waiting AER without any CQE.

After a reset, therefore, the host must not wait for the old AERs. It treats them as finished and submits new ones.
--- figures
B §5.2.2 183 | 第二段最後一句 | 重設時，等待中的 AER 沒有 CQE
B §5.2.1 181-182 | 立即中止和延後中止的說明 | 被中止的命令怎麼回報
B §5.2.1 F148 182 | IANP 位元 | Abort 命令當下有沒有中止成功
--- explain
先比較兩種方法：

| | Abort | 重設 controller |
|---|---|---|
| 影響的範圍 | 指定的那一筆 | 所有的 AER，還有其他命令和 queue |
| AER 有沒有 CQE | 有 | 沒有 |
| 之後要做什麼 | 沒有，其他照常使用 | 重新初始化，再送新的 AER |

所以只是想停止接收事件時，用 Abort；本來就要重設時，不需要先一筆一筆中止。

**Abort 有可能來不及。** 送出 Abort 的同時，事件可能剛好發生，controller 就用那筆 AER 回報了。這時收到的是一般的事件通知，不是 Command Abort Requested。所以 Host 還是要看 AER 自己的 CQE，不能因為送了 Abort，就把它丟掉，否則會漏掉一個事件。

Abort 自己也會有一筆 CQE。IANP 為 1，表示回覆 Abort 的時候還沒有中止目標，可能找不到，也可能稍後才中止。這不算錯誤，最後的結果仍然要看 AER 那一筆。Abort 的其他規則在 [[Q107]] 之後說明。

如果只是不想收到某一種通知，不用收回 AER，關掉那種通知就好（[[Q88]]）。
--- confuse
重設後，舊的 AER 會回報失敗 | 不會有任何 CQE
送出 Abort 之後，就可以不理那筆 AER | 它可能剛好回報了事件，要看它的 CQE
Abort 成功完成，就是目標已經中止 | 要看 IANP，再看目標自己的 CQE
AER 沒有逾時，所以不能中止 | 不設逾時是因為它本來就要等，仍然可以中止

=== 92 300
zh: 收到事件，但 Log 裡看不到對應的內容，是怎麼回事？
en: An event arrived but the log shows nothing to match. Why?
--- zh
最常見的原因是狀況已經過去了。事件說的是當時發生的事，SMART 的警告則是讀取那一刻的狀態，溫度降下來就看不到了。

也可能是別人先讀過，或中間發生重設，把內容清掉了。

先確認讀的是事件指定的那一份 Log、同一個對象，再考慮是不是 controller 的問題。
--- en
Most often the condition has already passed. An event tells what happened at that time, while a SMART warning shows the state at the moment of reading. Once the temperature drops, it is gone.

Someone else may also have read the log first, or a reset in between may have emptied it.

Check that the log is the one named by the event and concerns the same target before suspecting the controller.
--- figures
B §5.2.13.1.3 F213 221 | CW 欄位開頭的說明 | 警告是讀取時的狀態，可能和事件發生時不同
B §5.2.2 184 | 講 permanent 和 transient 的那一段 | 狀況可能是暫時的
B §5.2.13.1.5 226 | 整節 | 清單只記錄上次讀取之後的變動
B §5.2.13.1.2 218 | 表格前的最後一句 | 重設後建議清空錯誤記錄
--- explain
事件和 Log 是在不同時間產生的，中間隔著一段 Host 控制不了的時間：

```draw 760 210 | 時間由左到右：溫度超過門檻，controller 送出事件；溫度降回正常；Host 才讀 SMART，這時警告已經消失。
line 20 90 740 90 muted arrow
box a 40 30 160 48 "溫度超過門檻" accent
box b 290 30 160 48 "溫度降回正常" soft
box c 540 30 180 48 "Host 讀 SMART"
line 120 78 120 88 accent
line 370 78 370 88 accent
line 630 78 630 88 accent
text 120 124 "送出事件" middle
text 370 124 "警告位元清除" middle
text 630 124 "看不到警告" middle
text 380 176 "事件和 Log 都是對的，只是時間不同" middle accent
caption 示意圖，依 Base 2.4 Figure 213 對 Critical Warning 的說明舉例。
```

依照 Log 的種類，看不到內容的原因也不同：

| Log 的種類 | 可能的原因 |
|---|---|
| 目前的狀態，例如 SMART | 狀況是暫時的，已經恢復 |
| 變動的清單，例如 Changed Attached Namespace List | 別的程式先讀過，清單重新開始累積 |
| 過去的記錄，例如 Error Information | 中間重設過，內容被清空，或被新的記錄擠掉 |

檢查的順序可以是：

1. LID 指的是哪一份？讀錯 Log，當然對不上。
2. 對象相同嗎？例如 Sanitize 的事件要看 Dword 1，確認是哪一個 namespace。
3. 收到事件到讀 Log 之間，有沒有重設，或其他程式讀過同一份？
4. 都不是的話，再看這種 Log 有沒有規定必須留下記錄。

如果只看得到結果、看不到過程，Persistent Event 是另一個可以查的地方，它保存的時間比較長（[[Q71]]）。
--- confuse
Log 看不到，就是事件誤報 | 暫時的狀況恢復之後，本來就看不到
事件會附上當時的 Log 內容 | 事件只說是哪一種，內容要另外讀，而且是讀取時的內容
只有自己會讀 Log | 其他程式或管理工具也可能先讀過
Log 讀取失敗，事件也就處理完了 | 讀取失敗時事件會保留，要再讀一次
