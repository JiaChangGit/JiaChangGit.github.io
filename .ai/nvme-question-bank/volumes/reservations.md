slug: reservations
zh: Reservation：多台 Host 共用一個 namespace
en: Reservations: several hosts sharing one namespace
intro-zh: 叢集裡的好幾台 Host 可以連到同一個 namespace，但 SSD 不會自動讓它們輪流。Reservation 提供一套登記和占用的方法，由 controller 負責擋下沒有權限的命令。這一冊先講它怎麼運作，再比較六種占用方式，接著處理被擋下來、持有者當機和斷電之後的情況。
intro-en: Several hosts in a cluster may reach the same namespace, but the SSD does not make them take turns by itself. Reservations offer a way to register and to hold a namespace, and the controller turns away commands without the right. This volume covers how that works, compares the six kinds of holding, and then deals with a refused command, a holder that has failed, and what remains after a power loss.

=== 329
zh: 兩台 Host 共用一個 namespace，怎麼避免互相蓋掉資料？
en: Two hosts share a namespace. How do they avoid overwriting each other?
--- zh
用 Reservation。每台 Host 先登記一把自己的 key，再由其中一台占用 namespace。之後沒有權限的 Host 來寫，controller 會直接擋下。

只靠 Host 之間說好誰能寫並不夠。其中一台出了問題，不照約定做，就可能把資料寫壞。改由 controller 檢查每一筆命令，就不必靠每台 Host 都守規矩。

Reservation 只負責擋，誰該占用、什麼時候交接，還是要由 Host 的軟體決定。
--- en
With reservations. Each host first registers a key of its own, and one of them then holds the namespace. When a host without the right tries to write, the controller refuses the command.

An agreement between hosts is not enough. A host that has gone wrong and no longer follows it can still damage the data. With a reservation the controller checks each command, whether or not the host behaves.

A reservation only refuses commands. Who should hold it and when it changes hands is still decided by the hosts' software.
--- answer
用 Reservation。每台 Host 先登記一把自己的 key，成為 registrant，再由其中一台占用（acquire）namespace。之後沒有權限的 Host 送來的命令，controller 會用 Reservation Conflict 中止。

這是選配的功能，要先看 controller 的 ONCS 和 namespace 的 RESCAP。規格只提供工具，誰該占用、怎麼交接，由 Host 的軟體決定；用錯了仍然可能弄壞資料。
--- figures
B §8.1.25 701 | 前兩段 | 用途，以及沒有權限時的 Status
B §8.1.25 F767 702 | 整張圖 | Host、controller 和 namespace 的關係
B §8.1.25.3 706 | Registering | 為什麼要先登記
B §8.1.25.5 707 | Acquiring a Reservation | 怎麼占用，同時只能有一個
B §5.2.14.2.8 F346 392 | RESCAP 欄位 | namespace 支援哪幾種
--- explain
兩台伺服器組成叢集，共用一個 namespace，平常由 A 寫入，B 待命。某天網路斷了，B 以為 A 已經當機，開始接手寫入，A 其實還活著，也繼續寫。兩邊各寫各的，檔案系統就壞了。要避免這種情況，得由 SSD 來把關：

```draw 760 270 | Host A 和 Host B 各自登記 key，A 占用 namespace。之後 A 的寫入可以通過，B 的寫入被 controller 用 Reservation Conflict 擋下。
box a 10 20 170 70 "Host A"
box b 10 170 170 70 "Host B"
box n 560 70 190 120 "" soft
text 655 96 "namespace" middle strong
text 655 124 "① 登記：A、B" middle
text 655 150 "② 占用者：A" middle accent
line 180 55 556 106 arrow accent
text 340 60 "A 寫入，通過" middle
line 180 205 420 166 dash
line 420 166 420 146
line 420 166 420 186
text 300 160 "B 寫入" middle
text 432 214 "③ 擋下：Reservation Conflict" start accent
caption 依 Base 2.4 §8.1.25 舉例，占用方式是只允許占用者寫入的那一種。
```

① 登記讓 SSD 認得每一台 Host。同一台 Host 可能從好幾個 controller 連進來，靠 Host Identifier 認出是同一台，所以登記一次就好。

② 占用才會真正產生限制，同一時間只能有一個占用。③ 之後由 controller 檢查每一筆命令，不靠 B 自己守規矩。不過 Reservation 是用來協調的，不是身分驗證，誰能登記、key 怎麼選，都由叢集軟體管理。

占用的方式有六種，有的連讀取也擋，有的讓登記過的 Host 都能寫，見 [[Q330]]。A 真的當機時，B 要怎麼接手，見 [[Q332]]。
--- confuse
登記之後，別人就不能寫了 | 登記只是讓 SSD 認得你。占用之後才有限制
有了 Reservation，Host 就不用互相協調 | 誰該占用、什麼時候交接，規格沒有規定，要由軟體決定
每個 controller 都要登記一次 | 同一台 Host 用相同的 Host Identifier，登記一次就好
支援共用 namespace 的 SSD，一定支援 Reservation | 它是選配的，controller 和 namespace 都要支援

=== 330
zh: 六種 Reservation 差在哪裡？各擋得住誰？
en: How do the six reservation types differ, and whom does each keep out?
--- zh
看兩件事：擋寫入，還是讀寫都擋；以及誰可以不受限制。

Write Exclusive 只擋寫入，Exclusive Access 連讀取也擋。名稱沒有後綴的，只有占用者不受限制；Registrants Only 讓登記過的 Host 都不受限制。

All Registrants 的權限和 Registrants Only 相同，差別在每個登記過的 Host 都算占用者，其中一台離開，占用也不會消失。
--- en
Two things differ: whether only writes are refused or reads as well, and who is exempt.

Write Exclusive refuses writes only, while Exclusive Access refuses reads too. Without a suffix, only the holder is exempt. With Registrants Only, every registered host is.

All Registrants gives the same access as Registrants Only, but every registered host counts as a holder, so the reservation stays when one of them leaves.
--- answer
看兩件事。第一，擋什麼：Write Exclusive 只擋寫入，Exclusive Access 連讀取也擋。第二，誰例外：沒有後綴的只有占用者，Registrants Only 和 All Registrants 讓所有登記過的 Host 都可以讀寫。

後兩種的差別在占用者有幾個。Registrants Only 只有一個，他取消登記，占用就解除；All Registrants 的每個登記者都是占用者，要最後一個離開才會解除。
--- figures
B §8.1.25.1 F768 703-704 | 整張表 | 六種方式下，誰可以讀、誰可以寫
B §8.1.25.1 F769 704-705 | Write Command Group | 除了寫入，還有哪些命令會被擋
B §8.1.25.4 707 | 後兩段 | 占用者取消登記時，占用會不會解除
--- explain
三種叢集有三種需求：主機加備援，只有一台能寫；好幾台一起寫；還有一種是資料機密，沒登記的連看都不能看。六種方式其實是兩個問題的組合：

```draw 760 260 | 兩列三欄。上列只擋寫入，下列讀寫都擋。三欄依例外的對象：只有占用者、所有登記者而占用者一個、所有登記者都是占用者。
text 60 94 "① 只擋寫入" middle strong
text 60 184 "② 讀寫都擋" middle strong
text 220 26 "③ 只有占用者例外" middle muted
text 430 26 "④ 登記過的都例外" middle muted
text 640 26 "⑤ 同 ④，都算占用者" middle muted
box a 130 52 190 70 "Write Exclusive" soft
box b 336 52 190 70 "Write Exclusive -\nRegistrants Only" soft
box c 542 52 200 70 "Write Exclusive -\nAll Registrants" soft
box d 130 142 190 70 "Exclusive Access"
box e 336 142 190 70 "Exclusive Access -\nRegistrants Only"
box f 542 142 200 70 "Exclusive Access -\nAll Registrants"
caption 依 Base 2.4 Figure 768 整理。沒有登記的 Host，在 ① 還能讀，在 ② 不能讀寫。
```

先決定要不要讓外人讀，選 ① 或 ②。再決定誰可以寫：主機加備援適合 ③；好幾台一起寫適合 ④ 或 ⑤。

④ 和 ⑤ 的讀寫權限完全相同，差別在占用者離開的時候。④ 只有一個占用者，他取消登記，占用就解除，其他人要重新占用。⑤ 的每個登記者都是占用者，走了一個，限制還在，直到最後一個離開為止。

「寫入」的範圍比想像中大。除了 Write，Format、Sanitize、附加或移除 namespace、Flush 也都算在寫入那一類，會一起被擋。
--- confuse
Write Exclusive 表示別人完全不能碰 | 別人還是可以讀。讀寫都擋的是 Exclusive Access
Registrants Only 和 All Registrants 的權限不同 | 讀寫權限相同，差在誰算占用者
占用 namespace 之後，管理命令不受影響 | Format、Sanitize 這些也會被擋
每個 namespace 都支援六種 | 要看 RESCAP，不同 namespace 支援的可能不同

=== 331
zh: 收到 Reservation Conflict，是誰擋住的？
en: A command gets Reservation Conflict. Who refused it?
--- zh
是 controller 照著目前的占用狀態擋下的。占用者是別的 Host，不是裝置故障。

用 Reservation Report 可以看到現在是哪一種占用、誰登記過、誰是占用者，對照六種方式的權限就知道原因。

Reservation 自己的命令也可能得到這個 Status，這時多半是 key 填錯，或這台 Host 還沒有登記。
--- en
The controller did, according to the current reservation. Another host holds the namespace; the device is not faulty.

Reservation Report shows the kind of reservation, who has registered and who holds it. Compared with the rights of the six types, that gives the reason.

The reservation commands can get this status too. Then the key is usually wrong, or this host has not registered yet.
--- answer
是 controller 照著目前的占用狀態擋下的，原因是占用者是別的 Host，不是裝置故障。用 Reservation Report 可以看到現在是哪一種占用、誰登記過、誰是占用者。

要先看是哪一種命令被擋。讀寫或管理命令被擋，是這台 Host 沒有權限；Reservation 自己的命令被擋，多半是 key 填錯、還沒有登記，或 namespace 已經有人占用。
--- figures
B §8.1.25 701 | 第三、四段 | 什麼時候檢查，用廣播值時怎麼算
B §8.1.25.1 F769 704-705 | A 和 C 的標示 | 哪一類命令在哪種占用下會被擋
B §8.1.25.5 707 | 各種 Reservation Conflict | 占用的命令為什麼也會被拒絕
B §7.8 F673 577 | 登記者和占用者的資料 | 現在是誰占用
--- explain
備份伺服器昨天還能讀，今天讀取全部失敗，Status 是 Reservation Conflict。SSD 沒有壞，是有人換了占用方式。先分清楚是哪一種命令被擋：

```draw 760 260 | 判斷流程。被擋的是讀寫或管理命令，表示這台 Host 沒有權限，用 Reservation Report 查占用者。被擋的是 Reservation 命令，檢查有沒有登記、key 是否正確、是否已經有人占用。
box a 10 90 190 70 "Reservation\nConflict" accent
line 200 110 266 62 arrow accent
line 200 140 266 192 arrow accent
box b 270 24 220 70 "① 讀寫或管理命令"
box c 270 160 220 70 "② Reservation 的命令"
line 490 59 526 59 arrow
line 490 195 526 195 arrow
text 536 42 "這台 Host 沒有權限" start strong
text 536 64 "用 Reservation Report" start muted
text 536 84 "看是誰占用、哪一種" start muted
text 536 176 "還沒登記、key 不對，" start strong
text 536 198 "或已經有別人占用" start strong
caption 依 Base 2.4 §8.1.25 整理。
```

① 最常見。查到占用方式之後，對照 [[Q330]] 就知道原因。例如從 Write Exclusive 換成 Exclusive Access，沒登記的 Host 就從「能讀」變成「不能讀」，開頭的例子就是這樣。

② 是占用或搶占時的錯誤。要先登記才能占用，key 要和登記時相同，而且同一時間只能有一個占用。

占用狀態沒有改變的話，重送多少次結果都一樣。該做的是登記、等占用者釋放，或在確定對方已經失效時搶占（[[Q332]]）。

檢查只在 controller 開始處理命令的時候做一次。通過檢查的命令，不會因為後來有人占用而被 Reservation Conflict 中止。
--- confuse
Reservation Conflict 表示 namespace 壞了 | 只是沒有權限，資料和裝置都正常
重試幾次就會成功 | 占用狀態不變，結果就一樣
只有寫入才會被擋 | Exclusive Access 連讀取也擋，管理命令也可能被擋
別人一占用，我執行到一半的命令就會失敗 | 已經通過檢查的不會。只有對方用 Preempt and Abort 時，才可能被中止

=== 332
zh: 原本的 Host 當掉了，怎麼把占用權搶過來？
en: The holder has crashed. How can another host take over?
--- zh
用 Reservation Acquire 的 Preempt。先確定自己登記過，再指出目前占用者的 key，controller 會把對方除名、解除原來的占用，並換成新的占用者。

這些動作一次完成，中間不會有空檔讓第三者插進來。

原來那台 Host 的命令可能還在執行。選 Preempt and Abort，會一併要求中止它們，並等它們都結束才回報完成。
--- en
With the Preempt action of Reservation Acquire. After making sure it has registered itself, the new host names the key of the current holder. The controller removes that registration, ends the old reservation and installs the new holder.

All of this happens as one step, leaving no gap for a third host.

Commands from the old host may still be running. Preempt and Abort also asks for them to be aborted, and completes only when they have all ended.
--- answer
用 Reservation Acquire 的 Preempt。搶的人要先登記過，再用 PRKEY 指出目前占用者的 key。controller 會把對方除名、解除原來的占用，並建立新的占用，這三件事是一個不可分割的動作。如果指到的是其他登記者，就只會把它除名，占用不變。

對方的命令可能還在執行，所以接手之前，用 Preempt and Abort 比較安全。它會要求中止那些命令，並等它們都結束才完成；能不能真的中止，仍然是盡力而為。
--- figures
B §8.1.25.7 708-709 | a 項的三個動作，和 Preempt and Abort 的兩個差別 | 搶占時一次做了哪些事
B §8.1.25.8 709 | Clearing a Reservation | 全部清掉重來的方法
B §7.5 F659 571-572 | RACQA 的三個值 | 占用、搶占和搶占加中止
--- explain
Host A 占用著 namespace，卻突然沒有回應，B 要接手服務。B 直接寫入會得到 Reservation Conflict，因為占用還在，A 又沒辦法自己釋放。這時要由 B 主動搶占：

```draw 760 230 | 搶占的過程。B 先確定自己登記過，再用 Preempt and Abort 指出 A 的 key。controller 一次完成除名、解除、建立新占用，接著中止 A 還在執行的命令，全部結束後才回報完成。
box a 10 40 150 76 "① B 已經\n登記過"
line 160 78 186 78 arrow accent
box b 190 40 190 76 "② Preempt and Abort\n指出 A 的 key"
line 380 78 406 78 arrow accent
box c 410 40 160 76 "③ A 除名，\nB 成為占用者" accent
line 570 78 596 78 arrow accent
box d 600 40 150 76 "④ 等 A 的命令\n都結束" soft
text 490 146 "一次完成，中間沒有空檔" middle accent
text 675 146 "之後才回報完成" middle muted
caption 依 Base 2.4 §8.1.25.7 整理。
```

① 沒有登記就不能搶占。② 要指出對方的 key，所以叢集軟體通常會事先記錄每台 Host 用哪一把。占用方式是 All Registrants 時，每個登記者都算占用者，要把 PRKEY 填 0，才會一次換掉全部的人。③ 是一個整體，不會出現「A 已經除名，B 還沒占用」的空檔。

④ 是 Preempt 和 Preempt and Abort 的差別。A 看起來當掉了，它先前送出的寫入卻可能還在 controller 裡。只用 Preempt 就接手，B 剛寫好的資料有可能被 A 的舊命令蓋掉。等 ④ 完成，A 的舊命令都有了結果，B 才可以放心寫。

A 恢復之後，它的寫入會得到 Reservation Conflict，因為已經被除名。這正是想要的效果：A 還不知道自己被取代，也寫不進去。

想全部重來，可以用 Reservation Release 的 Clear，它會解除占用，並把所有 Host 除名。
--- confuse
占用者當機，占用就會自動解除 | 不會。重設也不會解除，要有人搶占或清除
任何 Host 都可以搶占 | 要先登記過
搶占之後馬上就可以寫 | 用 Preempt 時，對方的舊命令可能還在執行，用 Preempt and Abort 比較安全
Preempt and Abort 保證舊命令都沒有生效 | 中止是盡力而為，有些可能已經做完。它保證的是完成時都已經結束

=== 333
zh: 斷電之後占用還在嗎？怎麼知道被別人改過？
en: Does a reservation survive a power loss, and how does a host learn of changes?
--- zh
重設不會影響占用和登記，斷電則看 PTPL：設為 1 會保留，設為 0 就全部消失。

每個 namespace 各有自己的 PTPL，所以不能假設上電之後還在，要用 Reservation Report 確認。

占用被搶走、被釋放或登記被取消時，controller 會留下通知，並可以用非同步事件提醒受影響的 Host。
--- en
Resets leave reservations and registrations alone. A power loss depends on PTPL: with 1 they are kept, with 0 they are all gone.

Each namespace has its own PTPL, so nothing can be assumed after power returns. Reservation Report shows the actual state.

When a reservation is taken or released, or a registration is removed, the controller leaves a notification and can alert the affected hosts with an asynchronous event.
--- answer
Controller Level Reset 和 NVM Subsystem Reset 都不會影響占用和登記。斷電則看每個 namespace 自己的 PTPL：1 會保留，0 就全部消失。重新上電之後，要用 Reservation Report 確認。

被別人改變時，controller 會留下通知，分成登記被搶占、占用被釋放、占用被清除三種，Host 可以關掉不想收的。受影響的 Host 可以用非同步事件得知，再讀 Reservation Notification log，一次讀一筆。
--- figures
B §8.1.25.1 704 | Figure 768 後面那一段 | 重設和斷電的差別
B §5.2.30.1.37 F540 512 | PTPL 位元 | 每個 namespace 怎麼設定
B §8.1.25.2 705-706 | 三種通知 | 什麼情況會通知，怎麼關掉
B §5.2.13.1.37 F311 312-313 | LPC、RNLPT、NALP | 通知一筆一筆排隊，怎麼知道有沒有漏掉
--- explain
機房停電，叢集重新上電。A 記得自己停電前占用了 namespace，就直接開始寫。可是占用可能已經不在了，別的 Host 也能寫，兩邊又會撞在一起：

```draw 760 250 | 占用在各種情況之後是否還在。重設之後仍在；斷電時看 PTPL，1 保留，0 消失；被別人搶占則換人，並留下通知。
box a 10 90 160 66 "A 占用中" soft
line 170 105 286 45 arrow accent
text 216 60 "重設" end
line 170 123 286 123 arrow accent
text 228 113 "斷電" middle
line 170 141 286 203 arrow accent
text 216 200 "被搶占" end
box b 290 20 200 50 "① 占用和登記都還在"
box c 290 98 200 50 "② 看 PTPL" accent
box d 290 178 200 50 "③ 換人占用，留下通知"
line 490 112 546 96 arrow
line 490 134 546 152 arrow
text 556 98 "1：都還在" start
text 556 158 "0：全部消失" start
line 490 203 546 203 arrow
text 556 208 "A 收到非同步事件" start muted
caption 依 Base 2.4 §8.1.25.1 和 §8.1.25.2 整理。
```

① 不分 Controller Level Reset 或 NVM Subsystem Reset，只要沒有斷電都一樣。② 的設定屬於 namespace，一顆 SSD 裡可能有的保留、有的不保留。所以上電後第一件事是查 Reservation Report，不要靠記憶。

③ 的通知有三種：Registration Preempted 是你被除名了，Reservation Released 是占用解除了，Reservation Preempted 是有人用 Clear 全部清掉了。收到非同步事件之後去讀 Reservation Notification log，每讀一次拿到最舊的一筆，並從佇列移除，NALP 說明後面還有幾筆。

佇列滿了會漏掉通知，但編號（LPC）仍然會增加。看到編號跳號，就要重新查一次目前的狀態。Controller Level Reset 之後，編號會從頭開始算。
--- confuse
重設 controller 可以解除占用 | 重設不影響占用和登記
斷電後占用一定會消失 | 看 PTPL。設為 1 就會保留
通知會列出現在是誰占用 | 它只說發生了哪一種改變，目前的狀態要用 Reservation Report 查
自己釋放占用，也會收到通知 | 通知送給其他受影響的 Host，不包括下命令的那一台
