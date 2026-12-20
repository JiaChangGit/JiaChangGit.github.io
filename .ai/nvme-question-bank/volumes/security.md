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
--- answer
只負責傳送。Security Send 把安全協定的內容送給 controller，Security Receive 把結果拿回來，內容是什麼意思，由那個協定自己規定。NVMe 不需要懂密碼或鎖定範圍。

支援哪些協定也要用 Security Receive 去問，不能只看命令有沒有支援。
--- figures
B §5.2.29 455 | 第一段 | Security Send 傳送什麼
B §5.2.28 454 | 第一段到第三段 | Security Receive 拿回什麼，怎麼和前一筆對應
B §5.2.28.2 455 | 整節 | 怎麼查支援哪些協定
B §5.2.28.3 F459 455 | 整張表 | NVMe 自己使用的協定有哪些用途
--- explain
寫驅動程式的人翻遍 NVMe 規格，找不到「怎麼設定密碼」。因為它根本不在這本規格裡。把 Security Send 和 Security Receive 想成郵差，信封上寫著要給哪個協定，郵差只看信封，不拆信：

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

① 和 ② 通常成對出現。送出之後，協定的結果要由 Host 用 Security Receive 去拿。

中間如果發生 Controller Level Reset 或連線中斷，還沒拿走的結果可能不會保留，所以要從頭再來一次。

所以分工很清楚。要查命令怎麼送、欄位怎麼填，看 NVMe；要查密碼怎麼設、哪一段要上鎖、失敗代表什麼，看安全協定自己的規格，例如 TCG 的文件。
--- confuse
支援 Security Send，就支援 TCG | 還要查支援哪些協定
NVMe 規格有說明怎麼設定密碼 | 那在安全協定自己的規格裡
換一種安全協定，就要換一組命令 | 用的還是同樣這兩個，只是信封上的協定編號不同

=== 238 239
zh: 命令顯示成功，為什麼還是沒有解鎖？
en: The command succeeded, so why is the drive still locked?
--- zh
因為有兩層結果。CQE 的 Status 說的是 NVMe 這個命令有沒有成功，解鎖成不成功寫在 Security Receive 拿回來的內容裡。

密碼錯誤是協定裡的失敗，命令本身照樣可以成功完成。

反過來，Status 是 Invalid Field in Command 時，問題在命令的欄位，例如協定編號不支援，協定根本還沒開始處理。
--- en
Because there are two layers of result. The status in the CQE says whether the NVMe command itself succeeded. Whether the unlock worked is in the content returned by Security Receive.

A wrong password is a failure inside the protocol, and the command itself may still complete successfully.

On the other hand, Invalid Field in Command points to a field of the command, such as an unsupported protocol number, and the protocol never started.
--- answer
因為有兩層結果。CQE 的 Status 說的是 NVMe 這個命令有沒有成功，解鎖成不成功寫在 Security Receive 拿回來的內容裡。密碼錯誤是協定裡的失敗，命令本身照樣可以成功完成。

反過來，Status 是 Invalid Field in Command 時，問題在命令的欄位，例如協定編號不支援，協定根本還沒開始處理。
--- figures
B §5.2.28 F457 454 | SECP 欄位 | 協定不支援時的 Status
B §5.2.29 F461 456 | SECP 欄位 | 保留的協定編號會怎樣
B §5.2.29 455 | 第一段 | 協定的狀態要用 Security Receive 取得
--- explain
解鎖工具回報「成功」，資料卻還是讀不出來。先問這個成功是哪一層說的：

```draw 760 210 | 兩層結果。第一層是命令的 Status：欄位錯誤、傳輸錯誤會在這裡出現。第二層是協定的結果：密碼錯誤、權限不足在這裡，要用 Security Receive 讀。
box a 20 30 330 70 "① 第一層：命令成功了嗎？\n看 CQE 的 Status" soft
box b 20 120 330 70 "② 第二層：協定答應了嗎？\n看 Security Receive 的內容" accent
line 354 65 406 65 arrow
line 354 155 406 155 arrow
text 416 60 "協定編號不支援\n資料傳輸出錯" start
text 416 150 "密碼錯誤、順序不對、\n權限不足" start
caption 依 Base 2.4 §5.2.28 和 §5.2.29 整理，第二層的例子由安全協定定義。
```

① 只說 NVMe 命令本身有沒有出錯。② 才是真正的答案，要用 Security Receive 去拿。

除錯時照這個順序走。第一層失敗，修改命令；第一層成功，就讀第二層，再去查那個協定的規格。把第二層的錯誤當成 NVMe 的問題回報，通常會找錯人。
--- confuse
Status 成功就是解鎖成功 | 要看協定回覆的內容
密碼錯誤會得到 Access Denied | 那是存取被鎖住的資料時的 Status，和送出密碼是兩回事
Security Receive 成功，就表示上一步成功 | 它只表示結果拿到了，內容可能寫著失敗

=== 240 241
zh: 裝置被鎖住時，會看到什麼錯誤？重新開機會解開嗎？
en: What errors appear on a locked device, and does a restart unlock it?
--- zh
因為權限不足被拒絕時，讀寫資料的命令通常得到 Access Denied，其他命令得到 Operation Denied。看到這兩種，就往安全設定去查。

哪些範圍被鎖、哪些命令受影響，由安全協定決定，NVMe 只規定用哪個 Status 回報。

重設或斷電後會不會重新上鎖，也是協定的規則。以 TCG 來說，常見的設定是斷電就上鎖，所以重開機反而可能多出鎖定。
--- en
When access rights are missing, reads and writes normally get Access Denied and other commands get Operation Denied. Either one points to the security settings.

Which ranges are locked and which commands are affected is decided by the security protocol. NVMe only says which status to report.

Whether a reset or power loss locks the device again is also a rule of the protocol. With TCG a common setting is to lock on power loss, so a restart may add a lock.
--- answer
因為權限不足被拒絕時，讀寫資料的命令通常得到 Access Denied，其他命令得到 Operation Denied。看到這兩種，就往安全設定去查。哪些範圍被鎖、哪些命令受影響，由安全協定決定。

重設或斷電後會不會重新上鎖，也是協定的規則。以 TCG 來說，常見的設定是斷電就上鎖，所以重開機反而可能多出鎖定。
--- figures
B §4.2.3.3 F107 154 | Access Denied | 存取被保護的資料時
B §4.2.3.1 F103 148 | Operation Denied | 其他命令權限不足時
B §5.2.28 454 | 第三段 | 重設後，還沒取回的結果可能不見
--- explain
換到新機器上的碟，Identify 正常、容量正常，一讀資料就失敗。這正是上鎖的典型樣子：

```draw 760 190 | 上鎖的裝置。Identify、Get Log Page 這類命令通常照常；讀寫受保護的範圍得到 Access Denied；需要權限的管理命令得到 Operation Denied。
box a 20 40 220 90 "① 查詢類命令\n通常照常回答" soft
box b 270 40 220 90 "② 讀寫被鎖住的資料\nAccess Denied" accent
box c 520 40 220 90 "③ 需要權限的其他命令\nOperation Denied" accent
text 380 166 "實際影響哪些命令，由安全協定定義" middle muted
caption 依 Base 2.4 Figure 103 和 Figure 107 整理。
```

① 的命令通常照常回答，所以裝置看起來很正常。② 一讀寫就失敗，這是最明顯的特徵。③ 換成管理命令被拒絕。

不要把它當成媒體故障。媒體有問題時，Status 會是 Unrecovered Read Error 這一類，而且通常只有部分位置失敗；上鎖則是整個範圍都失敗，而且每次都一樣。

要解開，得照安全協定規定的步驟做，這些步驟不在 NVMe 規格裡。
--- confuse
Format 可以清掉上鎖的資料重新使用 | 受保護時 Format 也可能被拒絕
Controller Reset 可以解除鎖定 | 鎖定由安全協定管理，重設不會解開
Access Denied 表示媒體壞了 | 媒體的問題是 Unrecovered Read Error 這一類，通常只影響部分位置

=== 357
zh: RPMB 是什麼？為什麼別人不能偷偷改它的內容？
en: What is the RPMB, and why can its contents not be changed unnoticed?
--- zh
RPMB 是一小塊特別的儲存區，寫入時要附上用 key 算出來的驗證碼。不知道 key 的人算不出來，controller 就會拒絕。

它還防止「重播」。每寫一次，計數就加一，驗證碼也包含這個計數，所以把以前錄下來的合法要求再送一次，會因為計數不對而失敗。

適合存放不能被倒回舊版的東西，例如安全設定。
--- en
The RPMB is a small special storage area. Every write carries an authentication code calculated with a key. Someone without the key cannot calculate it, and the controller refuses.

It also prevents replay. A counter goes up with every write and is part of the code, so sending a recorded valid request again fails because the counter no longer matches.

It suits things that must not be rolled back, such as security settings.
--- answer
RPMB 是一小塊獨立的儲存區，不屬於任何 namespace，要用 Security Send 和 Security Receive 存取。寫入時要附上用 key 算出來的驗證碼（MAC），不知道 key 就寫不進去。

它還會記錄寫了幾次。每次寫入都要帶著正確的計數，所以把以前錄下來的合法要求再送一次，會被拒絕。Key 要先寫進去，而且應該在安全的環境做，例如製造的時候。
--- figures
B §8.1.24 690 | 第三段 | 為什麼需要 key、計數和亂數
B §8.1.24.2.3 696-697 | 寫入時的檢查順序 | 哪一步不符合就不會寫入
B §5.2.14.2.1 F338 358 | RPMBS 欄位 | 支援幾個、多大、用哪一種驗證方法
--- explain
手機廠商把「允許解鎖的版本」存在 SSD 裡。攻擊者在更新前把通訊錄下來，更新後再重新播放一次，想把設定倒回舊版。一般的儲存區擋不住，因為那筆要求本來就是合法的。RPMB 多了一道計數：

```draw 760 260 | 寫入 RPMB 的檢查。Host 的要求包含資料、計數和驗證碼。controller 先算驗證碼，不符就拒絕；再比計數，不符也拒絕；都對才寫入，並把計數加一。
box a 10 40 180 90 "① Host 的要求\n資料、計數 7、\n用 key 算的驗證碼" soft
line 190 85 226 85 arrow accent
box b 230 40 160 90 "② 驗證碼\n對不對？" accent
line 390 85 426 85 arrow accent
box c 430 40 160 90 "③ 計數\n是不是 7？" accent
line 590 85 616 85 arrow accent
box d 620 40 130 90 "④ 寫入，\n計數變成 8" soft
line 310 130 310 166 arrow
line 510 130 510 166 arrow
text 310 188 "不對：沒有 key 的人" middle
text 510 188 "不對：重播舊的要求" middle
text 410 226 "任何一關不符，都不會寫入" middle muted
caption 依 Base 2.4 §8.1.24.2.3 簡化，計數是舉例。
```

② 擋的是不知道 key 的人。③ 擋的是重播：錄下來的要求裡計數還是 7，現在已經變成 8，所以對不上。④ 成功之後計數一定往前，不能倒退。

讀取也有保護。Host 會附上一個亂數，controller 的回覆要帶著它，Host 才知道拿到的是現在的內容，不是以前的錄音。

NVMe 自己也用 RPMB 管理兩件事：Boot Partition 的寫入保護（[[Q147]]），以及允許 namespace 進入不能解除的保護（[[Q65]]）。

規格提醒，RPMB 使用的演算法強度，不適合有 CNSA 2.0 要求的環境。
--- confuse
RPMB 會把內容加密，別人看不到 | 它防止偷改和重播，不保證內容保密
RPMB 是某一個 namespace | 它獨立於 namespace 之外，命令的 NSID 要填 0
忘記 key 可以重設 | 應該在製造時就寫好並保管，規格沒有提供清除重來的流程
結果會寫在 Security Send 的 Status | 命令可能成功，結果要用 Security Receive 讀（[[Q238]]）

=== 358
zh: 每個 I/O 用不同的金鑰加密，怎麼做到？
en: How can every I/O use a different encryption key?
--- zh
用 Key Per I/O。Host 先用安全協定把許多金鑰放進 SSD，每一把有一個編號。之後讀寫命令附上編號，controller 就用那一把加密或解密。

這樣同一個 namespace 裡，不同客戶的資料可以用不同的金鑰，刪掉一把，就等於清掉那個客戶的資料。

讀取時要用寫入時的同一個編號，否則解不開。
--- en
With Key Per I/O. The host first uses a security protocol to place many keys in the SSD, each with a number. A read or write can then carry a number, and the controller encrypts or decrypts with that key.

Data of different customers in one namespace can have different keys, and removing one key erases that customer's data.

A read has to name the same key as the write, or the data cannot be decoded.
--- answer
用 Key Per I/O。Host 先用安全協定（例如 TCG）把金鑰放進 SSD，每一把對應一個 key tag。之後讀寫命令把 CETYPE 設成 KPIOTAG，並在 CEV 填上 key tag，controller 就用那一把加密或解密。

這是選配的功能。controller 支不支援看 KPIOS，namespace 支不支援看 KPIOSNS。金鑰怎麼放進去、怎麼和編號對應，不在 NVMe 規格的範圍內。
--- figures
B §8.1.15 658 | 前兩段 | 金鑰怎麼放進去，命令怎麼指定
B §8.1.15 F734 658-659 | CETYPE 和 KEYTAG | 命令裡的哪個欄位說明用哪一把
B §5.2.14.2.1 F338 364 | KPIOS 位元 | controller 支不支援
--- explain
一個 namespace 裡放著上千個客戶的檔案。其中一個客戶解約，要求立刻銷毀所有資料，可是它們散在各處，逐一覆寫太慢，清除整個 namespace 又會波及別人。如果每個客戶用自己的金鑰，刪掉金鑰就好：

```draw 760 270 | Key Per I/O 的流程。Host 先用安全協定放入金鑰 A 和 B。寫入命令附上 key tag 1，用金鑰 A 加密；另一筆附上 key tag 2，用金鑰 B 加密。刪掉金鑰 A，客戶 A 的資料就解不開。
box h 10 60 140 150 "Host" soft
box k 330 20 190 60 "① 金鑰\nkey tag 1、key tag 2" accent
line 150 80 326 50 arrow
text 206 44 "安全協定" middle muted
box d1 560 110 190 46 "客戶 A 的資料" soft
box d2 560 170 190 46 "客戶 B 的資料"
line 150 133 556 133 arrow accent
text 350 124 "② 寫入，key tag 1" middle
line 150 193 556 193 arrow
text 350 184 "② 寫入，key tag 2" middle
text 380 250 "③ 刪掉 key tag 1 的金鑰，客戶 A 的資料就解不開了" middle accent
caption 依 Base 2.4 §8.1.15 舉例。
```

① 由安全協定處理，NVMe 只負責傳送（[[Q237]]）。② 是 NVMe 規定的部分：每一筆讀寫都帶著 key tag。讀取時也要填，而且要和當初寫入的同一把，否則讀出來的內容沒有意義。③ 是這個做法最大的好處，銷毀一個客戶的資料只要刪一把金鑰。

同一個 key tag 在不同的 namespace，可能對應到不同的金鑰，所以記錄時要連 NSID 一起記。

一般的整碟加密只有一把或少數幾把金鑰，由裝置自己管理；Key Per I/O 則把選擇的權利交給 Host，Host 也要負責保管。
--- confuse
命令裡直接帶著金鑰 | 只帶編號，金鑰要先用安全協定放進去
填錯 key tag，讀取會失敗並回報錯誤 | 可能讀出沒有意義的內容，要靠上層檢查
同一個 key tag 到哪裡都是同一把 | 不同 namespace 可能對應到不同的金鑰
金鑰忘了可以向 SSD 要回來 | Host 要自己保管

=== 242
zh: Lockdown 可以禁止哪些事？不能禁止哪些？
en: What can Lockdown prohibit, and what can it not?
--- zh
它禁止的是管理動作：某個 Admin 命令、修改某一個 Feature，或管理介面自己的命令。讀取和寫入這類 I/O 命令不在範圍內。

能禁止哪些由廠商決定，要先讀 Lockdown 的 log 才知道。

它不是保護資料的鎖。想避免資料被讀走，要用安全協定；想避免資料被改，用 namespace 的寫入保護。
--- en
It prohibits management actions: a given Admin command, a change to a given Feature, or a command of the management interface. I/O commands such as reads and writes are outside its range.

The vendor decides which ones can be prohibited, and the Lockdown log tells.

It is not a lock for data. To keep data from being read use a security protocol, and to keep it from being changed use namespace write protection.
--- answer
它禁止的是管理動作，對象有四種：Admin 命令、修改某一個 Feature，以及管理介面的兩類命令（Management Interface 和 PCIe Command Set）。讀取和寫入這類 I/O 命令不在範圍內。能禁止哪些由廠商決定，要先讀 Lockdown 的 log 才知道。

它不是保護資料的鎖。想避免資料被讀走，要用安全協定；想避免資料被改，用 namespace 的寫入保護。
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

① 先想好要擋什麼。一條禁令只管一件事，想擋韌體更新和 Format，就要分兩次設定。

② 最容易漏掉。只擋了 Admin Queue，從管理介面（out-of-band）送來的同一個命令照樣可以執行。想完全禁止，兩個入口都要擋。

③ 支援指定 controller 是另一項能力，不是每個裝置都有。
--- confuse
Lockdown 之後，資料就不能讀寫 | 它管的是 Admin 命令、Feature 和管理介面的命令，不管讀寫
禁止一個命令，所有入口都會擋 | 要看 IFC 選了哪個入口
任何命令都可以禁止 | 能禁止哪些由廠商決定，不允許的會在設定當時失敗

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
--- answer
先看禁止的是哪個入口、哪個 controller。只禁止 Admin Queue 時，管理介面仍然可以用；只禁止一個 controller 時，其他的不受影響。也可能根本沒有設定成功，因為有些命令不允許被禁止。

真的被禁止的命令，會得到 Command Prohibited by Command and Feature Lockdown。看不到這個 Status，通常表示禁令沒有涵蓋到它。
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

① 最快確認。② 是最常見的原因，命令走的是另一個入口。③ 在有好幾個 controller 的裝置上才會遇到。

重複禁止同一個命令不算錯誤，所以不確定時可以再設定一次，看 Lockdown 命令回什麼。

最後也要排除時間因素。禁令可能已經因為斷電而消失（[[Q245]]）。
--- confuse
命令被禁止時會得到 Access Denied | 從 Admin Queue 送來的，是 Command Prohibited by Command and Feature Lockdown
其他 controller 也會一起被禁止 | 看 CSEL 選的是整個 subsystem，還是特定的 controller
再設定一次同樣的禁令會出錯 | 不算錯誤，可以用來確認設定有沒有成功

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
--- answer
讀 Command and Feature Lockdown log，並且在命令裡說清楚要問什麼。同一份 log 可以回答三種問題：可以禁止哪些、Admin Queue 現在禁止哪些、管理介面現在禁止哪些。命令和 Feature 也要分開問。

一般格式只回答「所有 controller 共同」的部分。只禁止某一個 controller 的，要用增強格式才看得到。
--- figures
B §5.2.13.1.20 F274 280 | CNTTS、SCP、ELPF 欄位 | 要問哪一種問題、哪一種對象、哪一種格式
B §5.2.13.1.20 F276 281 | CS 和 SS 欄位，以及 on all controllers 的說明 | 一般格式的清單代表什麼
B §5.2.13.1.20 F278 283 | ACNTL 位元 | 是全部 controller，還是只有一部分
--- explain
稽核時讀了一次 Lockdown log，清單是空的，報告就寫「沒有任何禁令」。實際上韌體更新早就被禁止了，只是問錯了問題。讀之前要先選三件事：

```draw 760 220 | 查詢時的三個選擇：問哪一種清單，問命令還是 Feature，用一般格式還是增強格式。三個都選對，答案才有意義。
box a 10 40 236 90 "① 問哪一種清單？\n可以禁止的、\n或現在禁止的" soft
box b 262 40 236 90 "② 問哪一種對象？\n命令，或 Feature" accent
box c 514 40 236 90 "③ 用哪一種格式？\n全部共同的，\n或看個別 controller" soft
text 380 176 "清單是空的，只代表「這樣問，沒有答案」" middle accent
caption 依 Base 2.4 Figure 274 到 Figure 278 整理。
```

① 決定清單的意思：

| 想知道 | 要問的內容 |
|---|---|
| 這個裝置可以禁止哪些 | 可以禁止的清單 |
| 從 Admin Queue 送的，現在禁止哪些 | Admin Queue 的目前清單 |
| 從管理介面送的，現在禁止哪些 | 管理介面的目前清單 |

② 兩種對象的編號長得很像，拿到一串編號時，要看 SS 說明的是命令還是 Feature。

③ 一般格式只列出每個 controller 都有的禁令。增強格式可以指定一個 controller，也可以一次問全部；問全部時，每一項用 ACNTL 說明是不是每個 controller 都有，0 的意思是「有的有、有的沒有」，不是沒有禁止。

所以要證明「沒有任何禁令」，得把組合都問過一遍。
--- confuse
清單是空的，就是沒有禁令 | 可能問的是另一個入口、另一種對象，或只限某個 controller
ACNTL 是 0，表示沒有禁止 | 表示至少一個有、但不是全部
讀一次就能看到全部的禁令 | 入口、對象、格式不同，要分開讀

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
--- answer
預設不會。禁令持續到 subsystem 斷電，或有另一個 Lockdown 命令解除它，單純的 Controller Reset 不在解除的條件裡。

想跨過斷電保留，要裝置支援 Lockdown Persistence 並且開啟，而且只有對整個 subsystem 的禁令才適用。
--- figures
B §8.1.5 597-598 | 兩種 CSEL 的持續條件 | 什麼時候解除，哪一種可以跨過斷電
B §5.2.30.1.25.4 F518 493 | LDPE 位元 | 有沒有開啟跨斷電保留
--- explain
產線上把韌體更新禁止之後出貨，客戶收到後卻還是能更新。禁令沒有撐過運送途中的斷電：

```draw 760 230 | 三種情況在重設和斷電後的結果。整個 subsystem 的禁令且開啟持續：兩者都保留。整個 subsystem 的禁令但沒開啟：斷電後解除。指定 controller 的禁令：斷電後解除。
text 440 34 "Controller Reset" middle
text 650 34 "斷電" middle
box r1 10 50 320 46 "① 整個 subsystem，有開啟持續" soft
box a1 350 50 180 46 "還在" soft
box b1 550 50 200 46 "還在" accent
box r2 10 106 320 46 "② 整個 subsystem，沒有開啟持續"
box a2 350 106 180 46 "還在" soft
box b2 550 106 200 46 "解除" dash
box r3 10 162 320 46 "③ 指定 controller"
box a3 350 162 180 46 "還在" soft
box b3 550 162 200 46 "解除" dash
caption 依 Base 2.4 §8.1.5 整理。
```

① 三種條件都符合才會一直有效：對整個 subsystem、裝置支援、而且有開啟持續。② 少了開啟這一步，斷電就沒了，開頭的例子就是這樣。③ 只針對某個 controller 的禁令，不管怎麼設定，斷電後都會解除。

中間那一欄說明 Controller Reset 都不會解除禁令，所以只重設不斷電，是測不出問題的。要驗證有沒有保留，斷電再開機之後讀一次 log（[[Q244]]），不要只看 Lockdown 命令當時成功。

沒有持續功能的裝置，常見的做法是每次開機時，由最早執行的系統韌體重新設定一次，在作業系統啟動之前就把禁令補回來。
--- confuse
Controller Reset 可以解除 Lockdown | 規格列出的解除條件是斷電，或另一個 Lockdown 命令
開啟持續之後，所有禁令都會保留 | 只有對整個 subsystem 的才會
禁令設定之後就不能解除 | 沒有另外限制時，可以用另一個 Lockdown 命令解除
