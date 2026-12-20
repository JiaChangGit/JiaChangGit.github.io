slug: security
zh: 安全：上鎖、解鎖與禁止命令
en: Security: locking, unlocking and prohibiting commands
intro-zh: NVMe 有兩套不同的限制。一套保護資料，由 TCG 這類安全協定負責，NVMe 只幫忙傳遞；另一套禁止某些命令，叫做 Lockdown，由 NVMe 自己定義。先分清楚是哪一套，才知道要去哪裡解除。
intro-en: NVMe has two separate kinds of restriction. One protects data and belongs to a security protocol such as TCG, which NVMe only carries. The other prohibits certain commands, is called Lockdown, and is defined by NVMe itself. Knowing which one applies tells you where to lift it.

=== 237
zh: 想用 TCG 上鎖，NVMe 的命令負責哪一部分？
en: To lock a drive with TCG, which part do NVMe commands play?
--- zh
只負責傳送。Security Send 把安全協定的內容送給 controller，Security Receive 把結果拿回來。內容是什麼意思，由那個協定自己規定。

NVMe 不需要懂密碼或鎖定範圍，換一種協定，命令還是同樣這兩個。

支援哪些協定也要用 Security Receive 去問，不能只看命令有沒有支援。
--- en
Only delivery. Security Send carries the content of a security protocol to the controller, and Security Receive brings the result back. What the content means is set by that protocol.

NVMe does not need to understand passwords or locking ranges. With another protocol the commands stay the same.

Which protocols are supported is also asked through Security Receive. Support for the commands alone does not tell.
--- figures
B §5.2.29 455 | 第一段 | Security Send 傳送什麼
B §5.2.28 454 | 第一段到第三段 | Security Receive 拿回什麼，怎麼和前一筆對應
B §5.2.28.2 455 | 整節 | 怎麼查支援哪些協定
B §5.2.28.3 F459 455 | 整張表 | NVMe 自己使用的協定有哪些用途
--- explain
把這兩個命令想成郵差。信封上寫著要給哪個協定，郵差只看信封，不拆信：

```draw 760 220 | Host 把協定內容放進 Security Send，controller 交給對應的安全協定處理；結果由 Security Receive 取回。NVMe 只看信封上的協定編號。
box h 10 50 130 110 "Host\n安全軟體" soft
box n 300 50 160 110 "NVMe\n只看信封\n（SECP）"
box p 590 50 150 110 "安全協定\n例如 TCG" accent
line 140 80 296 80 arrow accent
text 218 70 "① Security Send" middle
line 460 80 586 80 arrow accent
text 523 70 "交給協定" middle
line 586 130 464 130 arrow
line 296 130 144 130 arrow
text 218 152 "② Security Receive" middle
text 380 196 "信的內容由協定規定，NVMe 規格不說明" middle muted
caption 依 Base 2.4 §5.2.28 和 §5.2.29 繪製。
```

① 和 ② 通常成對出現。送出之後要自己去拿結果，controller 不會主動通知。

中間如果發生重設，還沒拿走的結果可能不會保留，所以要從頭再來一次。
--- confuse
支援 Security Send，就支援 TCG | 還要查支援哪些協定
NVMe 規格有說明怎麼設定密碼 | 那在安全協定自己的規格裡

=== 238 239
zh: 命令顯示成功，為什麼還是沒有解鎖？
en: The command succeeded, so why is the drive still locked?
--- zh
因為有兩層結果。CQE 的 Status 只說明信有沒有送到，解鎖成不成功寫在 Security Receive 拿回來的內容裡。

密碼錯誤是協定裡的失敗，命令本身照樣可以成功完成。

反過來，Status 是 Invalid Field in Command 時，問題在命令的欄位，例如協定編號不支援，協定根本還沒開始處理。
--- en
Because there are two layers of result. The status in the CQE says only that the letter was delivered. Whether the unlock worked is in the content returned by Security Receive.

A wrong password is a failure inside the protocol, and the command itself may still complete successfully.

On the other hand, Invalid Field in Command points to a field of the command, such as an unsupported protocol number, and the protocol never started.
--- figures
B §5.2.28 F457 454 | SECP 欄位 | 協定不支援時的 Status
B §5.2.29 F461 456 | SECP 欄位 | 保留的協定編號會怎樣
B §5.2.29 455 | 第一段 | 協定的狀態要用 Security Receive 取得
--- explain
看到「成功」卻沒有效果，先問這個成功是哪一層說的：

```draw 760 210 | 兩層結果。第一層是命令的 Status：欄位錯誤、傳輸錯誤會在這裡出現。第二層是協定的結果：密碼錯誤、權限不足在這裡，要用 Security Receive 讀。
box a 20 30 330 70 "第一層：命令送到了嗎？\n看 CQE 的 Status" soft
box b 20 120 330 70 "第二層：協定答應了嗎？\n看 Security Receive 的內容" accent
line 354 65 406 65 arrow
line 354 155 406 155 arrow
text 416 60 "協定編號不支援\n資料傳輸出錯" start
text 416 150 "密碼錯誤、順序不對、\n權限不足" start
caption 依 Base 2.4 §5.2.28 和 §5.2.29 整理，第二層的例子由安全協定定義。
```

除錯時照這個順序走。第一層失敗，修改命令；第一層成功，就讀第二層，再去查那個協定的規格。把第二層的錯誤當成 NVMe 的問題回報，通常會找錯人。
--- confuse
Status 成功就是解鎖成功 | 要看協定回覆的內容
密碼錯誤會得到 Access Denied | 那是存取被鎖住的資料時的 Status，和送出密碼是兩回事

=== 240 241
zh: 裝置被鎖住時，會看到什麼錯誤？重新開機會解開嗎？
en: What errors appear on a locked device, and does a restart unlock it?
--- zh
讀寫資料會得到 Access Denied。其他命令因為權限不足被拒絕，會得到 Operation Denied。看到這兩種，就往安全設定去查。

哪些範圍被鎖、哪些命令受影響，由安全協定決定，NVMe 只規定用哪個 Status 回報。

重設或斷電後會不會重新上鎖，也是協定的規則。以 TCG 來說，常見的設定是斷電就上鎖，所以重開機反而可能多出鎖定。
--- en
Reading or writing data gives Access Denied. Other commands refused for lack of rights give Operation Denied. Either one points to the security settings.

Which ranges are locked and which commands are affected is decided by the security protocol. NVMe only says which status to report.

Whether a reset or power loss locks the device again is also a rule of the protocol. With TCG a common setting is to lock on power loss, so a restart may add a lock.
--- figures
B §4.2.3.3 F107 154 | Access Denied | 存取被保護的資料時
B §4.2.3.1 F103 148 | Operation Denied | 其他命令權限不足時
B §5.2.28 454 | 第三段 | 重設後，還沒取回的結果可能不見
--- explain
換到新機器上的碟，Identify 正常、容量正常，一讀資料就失敗。這正是上鎖的典型樣子：

```draw 760 190 | 上鎖的裝置。Identify、Get Log Page 這類命令通常照常；讀寫受保護的範圍得到 Access Denied；需要權限的管理命令得到 Operation Denied。
box a 20 40 220 90 "查詢類命令\n通常照常回答" soft
box b 270 40 220 90 "讀寫被鎖住的資料\nAccess Denied" accent
box c 520 40 220 90 "需要權限的其他命令\nOperation Denied" accent
text 380 166 "實際影響哪些命令，由安全協定定義" middle muted
caption 依 Base 2.4 Figure 103 和 Figure 107 整理。
```

不要把它當成媒體故障。媒體有問題時，Status 會是 Unrecovered Read Error 這一類，而且通常只有部分位置失敗；上鎖則是整個範圍都失敗，而且每次都一樣。

要解開，得用安全協定的方法。NVMe 的重設沒有這個能力。
--- confuse
Format 可以清掉上鎖的資料重新使用 | 受保護時 Format 也可能被拒絕
Controller Reset 可以解除鎖定 | 鎖定由安全協定管理，重設不會解開

=== 242
zh: Lockdown 可以禁止哪些事？不能禁止哪些？
en: What can Lockdown prohibit, and what can it not?
--- zh
它禁止的是管理動作，包括某個 Admin 命令，或修改某一個 Feature。讀取和寫入這類 I/O 命令不在範圍內。

能禁止哪些由廠商決定，要先讀 Lockdown 的 log 才知道。

它不是保護資料的鎖。想避免資料被讀走，要用安全協定；想避免資料被改，用 namespace 的寫入保護。
--- en
It prohibits management actions, that is, a given Admin command or a change to a given Feature. I/O commands such as reads and writes are outside its range.

The vendor decides which ones can be prohibited, and the Lockdown log tells.

It is not a lock for data. To keep data from being read use a security protocol, and to keep it from being changed use namespace write protection.
--- figures
B §8.1.5 597 | 第一段到第三段 | 可以禁止的四種對象，哪些由廠商決定
B §5.2.16 F365 406 | SCP、IFC、CSEL 欄位 | 禁止什麼、在哪個入口、影響誰
B §5.2.13.1.20 279 | 第一段 | 怎麼查可以禁止哪些
--- explain
出貨前想確保沒有人能更新韌體或執行 Format，這就是 Lockdown 的用途。一條禁令要說清楚三件事：

```draw 760 190 | 一條禁令的三個部分。禁止什麼：某個命令或某個 Feature。從哪裡來的：Admin Queue、管理介面，或兩者。對誰：整個 subsystem、一個 controller，或某個 primary 底下的 secondary。
box a 20 40 220 100 "① 禁止什麼\n一個命令，或\n修改一個 Feature" soft
box b 270 40 220 100 "② 從哪個入口\nAdmin Queue、\n管理介面，或兩者" accent
box c 520 40 220 100 "③ 對誰有效\n整個 subsystem、\n指定的 controller" soft
caption 依 Base 2.4 Figure 365 整理。
```

② 最容易漏掉。只擋了 Admin Queue，從管理介面（out-of-band）送來的同一個命令照樣可以執行。想完全禁止，兩個入口都要擋。

③ 支援指定 controller 是另一項能力，不是每個裝置都有。
--- confuse
Lockdown 之後，資料就不能讀寫 | 它管的是 Admin 命令和 Feature，不管讀寫
禁止一個命令，所有入口都會擋 | 要看 IFC 選了哪個入口

=== 243 316
zh: 已經 Lockdown 了，為什麼命令還能執行？
en: It was locked down, so why does the command still run?
--- zh
先看禁止的是哪個入口、哪個 controller。只禁止 Admin Queue 時，管理介面仍然可以用；只禁止一個 controller 時，其他的不受影響。

真的被禁止的命令，會得到 Command Prohibited by Command and Feature Lockdown。看不到這個 Status，通常表示禁令沒有涵蓋到它。

也可能根本沒有設定成功。有些命令不允許被禁止，Lockdown 命令當時就會失敗。
--- en
See first which entry and which controller the prohibition covers. If only the Admin Queue was chosen, the management interface still works. If only one controller was chosen, the others are unaffected.

A command that is really prohibited gets Command Prohibited by Command and Feature Lockdown. Without that status, the prohibition most likely does not cover it.

It may also never have been set. Some commands cannot be prohibited, and the Lockdown command itself would have failed.
--- figures
B §8.1.5 598 | If a controller in the NVM subsystem processes 開頭的那段 | 被禁止時的 Status
B §8.1.5 598 | The prohibition or allowance 開頭的那段 | 依命令從哪個入口進來判斷
B §5.2.16 F367 408 | Prohibition of Command Execution Not Supported | 這個命令不能被禁止
--- explain
驗證人員回報「漏鎖」，說 Firmware Commit 還是成功了。照著入口和對象查一遍，多半就有答案：

```draw 760 250 | 依序檢查三件事。Lockdown 命令當時有沒有成功；命令從哪個入口進來；送到哪個 controller。三項都符合，命令仍然執行，才是漏鎖。
box a 20 30 300 50 "① Lockdown 當時有成功嗎？"
line 320 55 376 55 arrow
text 384 60 "沒有，這個命令可能不能被禁止" start muted
line 170 80 170 96 arrow
box b 20 100 300 50 "② 命令從被禁止的入口進來？"
line 320 125 376 125 arrow
text 384 130 "不是，例如走管理介面" start muted
line 170 150 170 166 arrow
box c 20 170 300 50 "③ 送到被禁止的 controller？"
line 320 195 376 195 arrow
text 384 200 "不是，例如另一個 controller" start muted
line 170 220 170 236 accent
text 184 242 "三項都符合卻仍然執行，才是漏鎖" start accent
caption 依 Base 2.4 §5.2.16 和 §8.1.5 整理。
```

重複禁止同一個命令不算錯誤，所以不確定時可以再設定一次，看 Lockdown 命令回什麼。

最後也要排除時間因素。禁令可能已經因為斷電而消失（[[Q245]]）。
--- confuse
命令被禁止時會得到 Access Denied | 從 Admin Queue 送來的，是 Command Prohibited by Command and Feature Lockdown
其他 controller 也會一起被禁止 | 看 CSEL 選的是整個 subsystem，還是特定的 controller

=== 244
zh: 怎麼查現在禁止了哪些命令？
en: How do you see which commands are prohibited now?
--- zh
讀 Command and Feature Lockdown log，並且在命令裡說清楚要問什麼。同一份 log 可以回答三種問題：可以禁止哪些、Admin Queue 現在禁止哪些、管理介面現在禁止哪些。

拿到的是一串編號，是命令還是 Feature，要看 SS 說明的種類。

一般格式只回答「所有 controller 共同」的部分。只禁止某一個 controller 的，要用增強格式才看得到。
--- en
Read the Command and Feature Lockdown log and say in the command what you are asking. The same log answers three questions: what can be prohibited, what is prohibited now on the Admin Queue, and what is prohibited now on the management interface.

The answer is a list of numbers, and SS tells whether they are commands or Features.

The ordinary format covers only what applies to all controllers. A prohibition on a single one shows only in the enhanced format.
--- figures
B §5.2.13.1.20 F274 280 | CNTTS、SCP、ELPF 欄位 | 要問哪一種問題、哪一種對象、哪一種格式
B §5.2.13.1.20 F276 281 | CS 和 SS 欄位，以及 on all controllers 的說明 | 一般格式的清單代表什麼
B §5.2.13.1.20 F278 283 | ACNTL 位元 | 是全部 controller，還是只有一部分
--- explain
只讀了一次，看到空的清單就說「沒有任何禁令」，是最常見的誤判。清單的意思取決於你問了什麼：

| 想知道 | 要問的內容 |
|---|---|
| 這個裝置可以禁止哪些 | 可以禁止的清單 |
| 從 Admin Queue 送的，現在禁止哪些 | Admin Queue 的目前清單 |
| 從管理介面送的，現在禁止哪些 | 管理介面的目前清單 |

而且命令和 Feature 要分開問，所以完整檢查一次，要讀好幾次。

在增強格式裡，可以指定一個 controller，也可以一次問全部。問全部時，每一項會用 ACNTL 說明是不是每個 controller 都有。0 的意思是「有的有、有的沒有」，不是沒有禁止。
--- confuse
清單是空的，就是沒有禁令 | 可能問的是另一個入口、另一種對象，或只限某個 controller
ACNTL 是 0，表示沒有禁止 | 表示至少一個有、但不是全部

=== 245
zh: 斷電之後，Lockdown 還有效嗎？
en: Does Lockdown survive a power cycle?
--- zh
預設不會。禁令持續到 subsystem 斷電，或有另一個 Lockdown 命令解除它。單純的 Controller Reset 不在解除的條件裡。

想跨過斷電保留，要裝置支援 Lockdown Persistence 並且開啟，而且只有對整個 subsystem 的禁令才適用。

所以產線上設定一次就出貨，到客戶手上可能已經失效。
--- en
By default it does not. A prohibition lasts until the subsystem is power cycled or another Lockdown command lifts it. A mere Controller Reset is not among the conditions that lift it.

To keep it across a power cycle, the device must support Lockdown Persistence and have it enabled, and this applies only to prohibitions on the whole subsystem.

Setting it once on the production line may therefore leave nothing by the time the drive reaches the customer.
--- figures
B §8.1.5 597-598 | 兩種 CSEL 的持續條件 | 什麼時候解除，哪一種可以跨過斷電
B §5.2.30.1.25.4 F518 493 | LDPE 位元 | 有沒有開啟跨斷電保留
--- explain
```draw 760 230 | 三種情況在重設和斷電後的結果。整個 subsystem 的禁令且開啟持續：兩者都保留。整個 subsystem 的禁令但沒開啟：斷電後解除。指定 controller 的禁令：斷電後解除。
text 440 34 "Controller Reset" middle
text 650 34 "斷電" middle
box r1 10 50 320 46 "整個 subsystem，有開啟持續" soft
box a1 350 50 180 46 "還在" soft
box b1 550 50 200 46 "還在" accent
box r2 10 106 320 46 "整個 subsystem，沒有開啟持續"
box a2 350 106 180 46 "還在" soft
box b2 550 106 200 46 "解除" dash
box r3 10 162 320 46 "指定 controller"
box a3 350 162 180 46 "還在" soft
box b3 550 162 200 46 "解除" dash
caption 依 Base 2.4 §8.1.5 整理。
```

沒有持續功能的裝置，常見的做法是每次開機時，由最早執行的系統韌體重新設定一次，在作業系統啟動之前就把禁令補回來。

要驗證有沒有保留，斷電再開機之後讀一次 log，不要只看 Lockdown 命令當時成功。
--- confuse
Controller Reset 可以解除 Lockdown | 規格列出的解除條件是斷電，或另一個 Lockdown 命令
開啟持續之後，所有禁令都會保留 | 只有對整個 subsystem 的才會
