slug: firmware-boot
zh: 韌體更新與 Boot Partition
en: Firmware update and Boot Partitions
intro-zh: 更新韌體的流程是：下載、Commit、啟用，三步都可能在現場出狀況。這一冊從回報的現象開始，說明要看 slot 的哪些資訊、下載的片段有哪些規則、Commit 的動作怎麼選，以及斷電或載入失敗之後裝置會怎樣。最後兩題談 Boot Partition，它和 controller 的韌體用同一組命令更新，但用途不同。
intro-en: A firmware update has three steps, download, commit and activation, and each can go wrong in the field. This volume starts from what gets reported: which slot information to read, the rules for downloaded pieces, how to choose a Commit Action, and what the device does after a power loss or a failed load. The last two questions cover Boot Partitions, which are updated with the same commands as controller firmware but serve another purpose.

=== 136
zh: 更新之前，怎麼知道有幾個 slot、哪個可以寫、現在用哪一個？
en: Before updating, how do you learn the slot count, which slot is writable and which is running?
--- zh
slot 的數量和 slot 1 能不能寫，看 Identify Controller 的 FRMW。現在用哪個 slot、下次重設要用哪個，看 Firmware Slot Information log 的 CAFS 和 NAFS。

能力是 controller 的固定資訊，所以放在 Identify；用到哪裡是會變的狀態，所以放在 log。

FR 只說正在執行的版本，不說每個 slot 放了什麼。
--- en
The slot count and whether slot 1 is writable come from FRMW in Identify Controller. Which slot is running and which one the next reset will use come from CAFS and NAFS in the Firmware Slot Information log.

One way to see it: capabilities are fixed facts about the controller, so they sit in Identify, while the position of an update changes and sits in a log.

FR names only the running version, not what each slot holds.
--- answer
slot 的數量和 slot 1 能不能寫，看 Identify Controller 的 FRMW。現在用哪個 slot、下次重設要用哪個、每個 slot 放什麼版本，看 Firmware Slot Information log。

FR 只說正在執行的版本，不說每個 slot 放了什麼。下 Firmware Commit 時，FS 填 0 就讓 controller 自己選 slot；指定的 slot 不存在或是唯讀，會得到 Invalid Firmware Slot。
--- figures
B §5.2.14.2.1 F338 354 | FRMW 欄位 | slot 有幾個（NOFS），slot 1 是不是唯讀（FFSRO）
B §5.2.13.1.4 F215 226 | AFI 的 CAFS 和 NAFS | 現在用的 slot，和下次重設要啟用的 slot
B §5.2.13.1.4 F215 226 | FRS1 到 FRS7 | 每個 slot 放的版本，沒有有效版本或不支援時是 0
B §5.2.9 F187 203 | FS 欄位 | 填 0 的時候，由 controller 自己選 slot
B §5.2.9 F189 204 | Invalid Firmware Slot | 指定的 slot 不能用時，Commit 會得到什麼
--- explain
要升級一批機器，動手前得先知道這台有幾個 slot、新版放哪一個、現在跑的是哪一個。答案分在兩個地方：

```draw 760 260 | 左邊 Identify 的 FRMW 說明有幾個 slot、slot 1 是否唯讀。右邊 slot log 說明每個 slot 的版本，CAFS 指到目前執行的 slot 1，NAFS 指到下次重設要用的 slot 2。
box f 10 80 200 90 "① FRMW\n有幾個 slot？\nslot 1 能寫嗎？" soft
line 210 125 276 125 arrow muted
text 500 30 "② Firmware Slot Information log" middle strong
box s1 280 50 270 44 "slot 1：1.0 版"
box s2 280 104 270 44 "slot 2：2.0 版"
box s3 280 158 270 44 "slot 3：沒有有效版本" dash
line 610 72 554 72 arrow accent
text 618 77 "CAFS：現在用的" start accent
line 610 126 554 126 arrow
text 618 131 "NAFS：下次要用的" start
caption 依 Base 2.4 Figure 215 和 Figure 338 舉例，版本是假設的。
```

① 是固定的能力。NOFS 說這個 domain 有幾個 slot，範圍是 1 到 7；FFSRO 說 slot 1 是唯讀還是可寫，唯讀的 slot 1 可能放著一份基準韌體。同一個 domain 裡的 controller 共用 slot，換一個 controller 來問，答案一樣。

② 是目前的狀況。圖裡的新版已經放進 slot 2，正在等下一次重設。要寫入時，避開 CAFS 指的那一個，寫錯了還有原來的版本可以用。

NAFS 是 0，只表示 controller 沒有指出下次要用哪個 slot，不代表沒有新版在等，這時要回頭看當初 Commit 用的動作（[[Q144]]）。
--- confuse
Identify 的 FR 就是 slot 裡最新的版本 | FR 是現在執行的版本，每個 slot 放什麼要讀 Firmware Slot Information log
slot 1 一定是唯讀 | 只有 FFSRO 是 1 才唯讀，是 0 就可以寫
NAFS 是 0，代表沒有新版在等 | 0 只表示 controller 沒有指出下次要啟用哪個 slot
某個 slot 的版本是 0，代表那個 slot 壞了 | 沒有有效版本，或這個 slot 不支援，都是 0

=== 137 138
zh: 下載分成好幾段，漏了一段或重疊會怎樣？
en: If a download comes in several pieces, what happens when one is missing or two overlap?
--- zh
每一段用 OFST 和 NUMD 說明自己在 image 的哪個範圍。各段可以不照順序送，但從頭開始的那一段，offset 必須是 0。Host 應該避免範圍重疊，也應該符合 FWUG。

Download 只負責把片段放進去，整份完不完整，要到 Commit 才驗證。缺口、重疊、不從 0 開始，都會讓 image 被視為無效。

下載被中止是「可以」，不是一定：重疊時可以回 Overlapping Range，不符合 FWUG 時可以回 Invalid Field in Command。
--- en
Each piece states its range of the image with OFST and NUMD. Pieces may arrive out of order, but the piece at the start must have offset 0. The host should keep ranges from overlapping and should follow FWUG.

One way to see it: Download only places the pieces, and whether the whole image is sound is judged at Commit. A gap, an overlap, or a start other than 0 makes the image invalid.

Aborting a download is something the controller may do, not always: it may return Overlapping Range for an overlap, and Invalid Field in Command when FWUG is not followed.
--- answer
各段可以不照順序送，但從頭開始的那一段 offset 必須是 0，而且整份不能有缺口或重疊。每一段的起點和長度，也應該符合 FWUG。

Download 只負責把片段放進去，整份完不完整，要到 Commit 才驗證。缺口、重疊、不從 0 開始，都會讓 image 被視為無效。下載時的退回是「可以」，不是一定，所以每一段都成功，不代表整份沒有問題。
--- figures
B §5.2.10 F191 205-206 | NUMD 和 OFST 的說明 | 每段的範圍怎麼表示，從頭的那一段 offset 是多少
B §5.2.10 F193 205-206 | 第二段，和 Overlapping Range 那一列 | 重疊時 controller 可以怎麼回
B §3.11 135 | 步驟 2 | 缺口、重疊、不從 0 開始，都視為無效 image
B §5.2.14.2.1 F338 359 | FWUG 欄位 | 這台要求的粒度和對齊，0 和 FFh 各代表什麼
B §5.2.9 F189 204 | Invalid Firmware Image | Commit 認為 image 無效時的 Status
--- explain
廠商工具把一份 image 切成很多段，在一台裝置上順利完成，換到另一台卻下載到一半被退回。每一段的範圍由 OFST 和 NUMD 組成，三種排法的結局不同：

```draw 760 230 | 三種下載排法。完整排法：三段首尾相接，從 offset 0 開始。缺一段：第二段沒有送，留下缺口。重疊：第二段的開頭蓋到第一段的結尾。
text 10 40 "① 完整" start
box a 130 20 200 40 "第 1 段，從 0 開始"
box b 330 20 200 40 "第 2 段"
box c 530 20 200 40 "第 3 段"
text 10 114 "② 缺一段" start
box d 130 94 200 40 "第 1 段，從 0 開始"
box e 330 94 200 40 "沒人送這一段" dash
box f 530 94 200 40 "第 3 段"
text 10 188 "③ 重疊" start
box g 130 168 240 40 "第 1 段，從 0 開始"
box h 320 178 240 40 "第 2 段" soft
text 640 206 "兩段範圍有交集" middle muted
caption 依 Base 2.4 §3.11 和 §5.2.10 繪製。長度只是示意。
```

① 首尾相接，從 0 開始，順序亂了也沒關係。② 少送一段，每筆 Download 都可能成功，到 Commit 才會發現。③ 範圍有交集，controller 在下載時就可以回 Overlapping Range。

開頭的例子，要看被退回的那一筆是什麼 Status。是 Overlapping Range，多半是 ③，但也可能是 offset 或長度不符合那台自己的 FWUG；是 Invalid Field in Command，多半是 FWUG 的問題，因為每台要求的粒度可能不同。

Commit 時，controller 會驗證最後下載的 image，②、③ 和不從 0 開始的都視為無效，也可以再用廠商自己的檢查，例如 checksum 或簽章。

還有一條順序：下載完一個 image 就要先 Commit，才能下載下一個。Commit 完成後的第一個 Download 會把殘留的片段丟掉。
--- confuse
各段一定要按順序送 | Firmware 的片段可以亂序送。Boot Partition 才必須依序，見 [[Q147]]
缺一段時，Download 命令就會失敗 | 規格把缺口列在 Commit 驗證時的無效條件，Download 不一定看得出來
FWUG 是 0 表示不能分段 | 0 表示沒有提供粒度的資訊，FFh 才是沒有限制
重疊一定會被中止 | 規格寫的是 controller 可以中止

=== 139 140
zh: Firmware Commit 的動作怎麼選？馬上啟用和等重設差在哪？
en: How is the Firmware Commit action chosen, and how does immediate activation differ from waiting for a reset?
--- zh
Firmware 有四種動作：只存進 slot；存好，下次重設啟用；啟用 slot 裡原有的 image，也是下次重設；存好並馬上啟用。

馬上啟用時，Commit 要等啟用結束才完成。等重設的做法，Commit 成功之後，任何一種 Controller Level Reset 都會啟用，除非 Status 另有要求。

馬上啟用不一定成功。FAWR 是 0 的 controller 要重設才能換韌體，成功時 image 也可能只是存好了。
--- en
Four actions apply to firmware: store in a slot only; store and activate at the next reset; activate the image already in a slot, again at the next reset; store and activate at once.

With immediate activation the Commit completes only after activation ends. With the reset route, after a successful Commit any Controller Level Reset activates the image, unless the Status asks for another kind.

Immediate activation may not succeed. A controller with FAWR cleared needs a reset to change firmware, so a successful Commit may mean only that the image is stored.
--- answer
韌體有四種動作：只存進 slot；存好，下次重設啟用；啟用 slot 裡原有的 image，也是下次重設；存好並馬上啟用。

馬上啟用時，Commit 要等啟用結束才完成，而且不一定成功：FAWR 是 0 的 controller 要重設才能換韌體。等重設的做法，Commit 成功之後，任何一種 Controller Level Reset 都會啟用，除非 Status 另有要求。
--- figures
B §5.2.9 F187 203 | CA 欄位的值表 | 四種韌體動作各做什麼，哪一個要等啟用結束
B §5.2.9 F189 204-205 | 0Bh、10h、11h、12h 那幾列 | 馬上啟用做不到時，要求什麼重設
B §3.11 136-137 | 不重設就啟用的步驟 3 | 各種錯誤之後 image 在哪裡、要怎麼接著做
B §5.2.14.2.1 F338 354 | FRMW 的 FAWR | controller 支不支援不重設就啟用
B §5.2.9 204 | Command Completion 的第一段 | 成功之後，哪些重設會啟用新 image
--- explain
產線想先把新版韌體存起來，等下班再換；測試人員卻想現在就換。兩種需求用的都是 Firmware Commit，差在動作怎麼選：

```draw 760 270 | 兩種啟用方式。等重設：Commit 成功後，下一次 Controller Level Reset 啟用。馬上啟用：Commit 一直進行到啟用結束，結果有三種：成功、回 Requires 開頭的 Status、回 Maximum Time Violation。
box a1 10 14 200 56 "① Commit：存好，\n下次重設啟用"
line 210 42 240 42 arrow accent
box a2 244 14 130 56 "Status\n回報成功"
line 374 42 404 42 arrow accent
box a3 408 14 342 56 "下一次 Controller Level Reset\n就會啟用" accent
box b1 10 145 200 56 "② Commit：存好，\n馬上啟用"
line 210 173 240 173 arrow accent
box b2 244 145 130 56 "命令一直進行\n到啟用結束"
line 374 173 404 119 arrow accent
line 374 173 404 173 arrow accent
line 374 173 404 227 arrow accent
box c1 408 96 342 46 "③ 成功，新版已經在跑" accent
box c2 408 150 342 46 "④ Requires 開頭的 Status\nimage 已存好，等指定的重設" soft
box c3 408 204 342 46 "⑤ Maximum Time Violation\nimage 已存好，之後再用 Commit 啟用" soft
caption 依 Base 2.4 §3.11 和 §5.2.9 整理。馬上啟用的結果由 controller 決定。
```

① 最單純。Commit 成功，image 就在 slot 裡，下一次 Controller Level Reset 時啟用，適合產線。② 適合不能重開機的環境，但結果有三種。

③ 是最理想的情況。④ 的意思是 image 已經存好，只是需要名稱後半寫的那種重設才能啟用。⑤ 表示啟用需要的時間超過 controller 宣告的上限（MTFA），所以沒有做；image 還在 slot 裡，可以再送一次 Commit，動作選「啟用 slot 裡原有的 image」。

④ 和 ⑤ 都不是失敗，不用重新下載。

另外，如果新版會讓 controller 的行為出現 Host 沒有預期的變化，例如 UUID 清單不相容，馬上啟用會得到 Firmware Activation Requires Conventional Reset。Boot Partition 的另外兩個動作見 [[Q147]]，重設種類的差別見 [[Q175]]。
--- confuse
Commit 選了馬上啟用，就一定不用重設 | controller 可以回 Requires 開頭的 Status，要求某一種重設才啟用
Requires 開頭的 Status 表示 image 沒存進去 | Status 說明 Commit 成功了，只是啟用要等指定的重設
只存不啟用的動作可以隨便用在目前的 slot | 有多個 slot 時，對正在執行的 slot 這樣做，controller 可以回 Command Sequence Error，換一個 slot 就能避免
等重設的 Commit 成功後，要用特定的重設 | 任何一種 Controller Level Reset 都會啟用，除非 Status 要求更徹底的那種

=== 144 305
zh: Firmware Commit 已經回報成功，版本為什麼還是舊的？
en: Firmware Commit reported success, so why is the version still the old one?
--- zh
先查 Commit 用的動作，只存不啟用的，版本一定不會變。再讀 Firmware Slot Information log 的 NAFS，非 0 表示有 slot 在等下一次重設。

接著看那筆 Commit 的 Status。要求 Conventional Reset 或 NVM Subsystem Reset 的，做比較輕的重設不會啟用；要求 Controller Level Reset 的，下一次 Controller Level Reset 就會啟用。

最後才考慮載入失敗。新 image 載入失敗，controller 會退回舊的，並用 Firmware Image Load Error 回報。
--- en
First check the action the Commit used: an action that only stores never changes the version. Then read NAFS in the Firmware Slot Information log. A non-zero value means a slot is waiting for the next reset.

Next read the Status of that Commit. When it asks for a Conventional Reset or an NVM Subsystem Reset, a lighter reset does not activate the image; when it asks for a Controller Level Reset, the next Controller Level Reset does.

Only then consider a failed load. If the new image cannot be loaded, the controller falls back to the old one and reports a Firmware Image Load Error.
--- answer
照順序排除三件事。第一，Commit 用的是不是「只存不啟用」的動作，是的話版本本來就不會變。第二，是不是還在等重設，或做的重設比 Status 要求的輕。第三，才是新 image 載入失敗，controller 退回了舊版。

Firmware Commit 的 Success 只表示 Commit 完成，不表示新版已經在跑。
--- figures
B §5.2.9 F187 203 | CA 欄位的值表 | 哪一種動作不會啟用
B §5.2.13.1.4 F215 226 | NAFS 欄位 | 下一次重設要啟用哪個 slot
B §5.2.9 F189 204 | Requires 開頭的三列 | Commit 成功，但啟用要求哪一種重設
B §3.11 137 | 載入失敗那一段 | 退回哪個 image，用什麼事件回報
B §5.2.2 F153 185 | Firmware Image Load Error | 事件的意思
B §3.11 137 | 覆寫 active slot 那一段 | 蓋掉執行中的 slot，可能出現什麼狀況
--- explain
Firmware Commit 回 Success，重開機之後 FR 還是舊的。是韌體沒有更新進去嗎？不要先下結論，照順序排除：

```draw 760 240 | 排除順序。先看 Commit 的動作是否只存不啟用；再看是否還在等重設或重設太輕；最後看有沒有 Firmware Image Load Error。
box a 10 30 220 70 "① Commit 的動作\n有要求啟用嗎？" soft
line 230 65 266 65 arrow accent
box b 270 30 220 70 "② 做過 Status\n要求的重設嗎？" soft
line 490 65 526 65 arrow accent
box c 530 30 220 70 "③ 有沒有\n載入失敗的事件？" accent
line 120 100 120 136 arrow
line 380 100 380 136 arrow
line 640 100 640 136 arrow
text 120 158 "沒有：再送一次\nCommit 去啟用" middle
text 380 158 "沒有：做指定的重設，\nNAFS 會指向新的 slot" middle
text 640 158 "有：已經退回舊版，\n查 image 為什麼不能用" middle
caption 依 Base 2.4 §3.11、§5.2.9 和 Figure 215 整理。
```

① 最常見，也最容易排除。② 要注意重設的種類：Status 要求 Conventional Reset，只做 Controller Reset 不會啟用。③ 的原因是規格要求載入失敗時退回最近啟用的 slot，或唯讀的基準韌體（如果有），所以看起來就像沒有更新。

對照看到的現象：

| 看到 | 可以這樣判斷 |
|---|---|
| Commit 用「只存不啟用」的動作 | 版本不會變，要再送一次 Commit 去啟用 |
| NAFS 指向新的 slot，CAFS 還是舊的 | image 已存好，在等下一次能啟用它的重設 |
| Status 是 Requires 開頭 | 做的重設太輕，要換成 Status 指定的那一種 |
| Status 是 Maximum Time Violation | image 已存好，但沒有啟用 |
| Status 是 Firmware Activation Prohibited | controller 因為廠商自己的理由拒絕啟用，例如不接受舊版 |
| 做過正確的重設，仍然是舊版 | 查有沒有 Firmware Image Load Error |

還有一種情況容易被忽略。Host 把新 image 直接寫進正在使用的 slot，原本的版本就不見了。之後任何需要用到那個 slot 的動作，例如重新上電，都可能用裡面的新 image。
--- confuse
Commit 的 Status 是 Success，就代表新版已經在跑 | Success 只說 Commit 完成，要不要等重設，由動作和 slot log 決定
NAFS 是 0，就沒有韌體在等 | 0 只表示 controller 沒有指出，要回頭看 Commit 的動作和 Status
Firmware Activation Requires 開頭的 Status 是失敗 | 開頭就寫 commit 成功了。寫著某種 Reset 的，等那種重設就好；寫 Maximum Time Violation 的，要再送一次 Commit 去啟用。細節見 [[Q94]]
重設之後版本沒變，一定是沒有做 Commit | 也可能是新 image 載入失敗，controller 退回了舊的

=== 142 143
zh: 更新到一半斷電，或新韌體載入失敗，裝置會怎樣？
en: What does the device do if power fails mid-update, or the new firmware fails to load?
--- zh
下載到一半、Commit 還沒完成就發生重設，下載的片段會全部丟棄，要重新下載。載入失敗時，controller 必須退回最近啟用的 slot，或唯讀的基準韌體（如果有），並用 Firmware Image Load Error 回報。

Commit 送出之後、完成之前進入 D3cold，controller 可以用原本的版本，也可以用新啟用的版本。

規格寫的是重設，沒有寫斷電會不會留下片段。
--- en
If a reset comes after a download and before the Commit completes, all downloaded pieces are discarded and the download starts over. When a load fails, the controller shall revert to the most recently activated slot, or to the read-only baseline image if there is one, and report a Firmware Image Load Error.

If the controller enters D3cold after a Commit is submitted and before it completes, it may resume with either the old image or the newly activated one.

The text speaks of a reset. It does not say whether a power loss leaves pieces behind.
--- answer
要看斷在哪一步。下載到一半、Commit 還沒完成就發生重設，片段會全部丟棄，要重新下載。Commit 送出之後、完成之前進入 D3cold，可能是原本的版本，也可能是新啟用的版本，只能事後讀 FR 確認。

新韌體載入失敗時，controller 必須退回最近啟用的 slot，或唯讀的基準韌體（如果有），並用 Firmware Image Load Error 回報。
--- figures
B §3.11 137 | 最後一段 | 下載和 Commit 之間發生重設，片段怎麼處理
B §3.11 137 | D3cold 那一段 | Commit 送出後進入 D3cold，用哪一版
B §3.11 137 | 載入失敗那一段 | 退回哪個 image，Sanitize 會怎樣
B §5.2.2 F153 185 | Firmware Image Load Error | 事件怎麼說明退回
B §5.2.10 205-206 | 倒數第二段 | 下載命令對殘留片段的處理
--- explain
壓力測試在更新途中隨機切斷電源，重新開機後要判斷裝置現在的狀態對不對。先弄清楚電是在哪一步斷的：

```draw 760 220 | 更新的三個階段和中斷的結果。下載途中重設，片段全部丟棄；Commit 途中進入 D3cold，可能是舊版也可能是新版；啟用時載入失敗，退回舊版並回報事件。
box a 10 30 200 60 "① 下載片段"
line 210 60 276 60 arrow accent
box b 280 30 200 60 "② Commit" soft
line 480 60 546 60 arrow accent
box c 550 30 200 60 "③ 載入新韌體" accent
line 110 90 110 126 arrow
line 380 90 380 126 arrow
line 650 90 650 126 arrow
text 110 148 "重設：片段全部丟棄，\n從頭下載" middle
text 380 148 "進入 D3cold：\n舊版或新版都有可能" middle
text 650 148 "失敗：退回舊版，\n並用事件回報" middle
caption 依 Base 2.4 §3.11 整理。
```

① 最單純，重新下載就好。② 沒有固定的答案，測試程式不能預設一定是舊版或新版，要先讀 FR，再看 slot log 的 CAFS 和 NAFS。③ 裝置不會因此不能用，只是版本沒有變。

要留意用詞。規格對 ① 寫的是「重設」會丟棄片段，沒有寫斷電會不會留下，所以上電之後不要假設片段還在，直接重新下載最安全。

③ 還有一個影響。controller 在 Sanitize 進行中換了韌體，包括退回舊版，Sanitize 就會失敗，要重新處理，狀態怎麼看見 [[Q128]]。
--- confuse
斷電之後，已經下載的片段一定還在 | 規格寫的是重設會丟棄，斷電沒有寫，不要假設
載入失敗會讓裝置無法使用 | controller 必須退回舊 image 或唯讀基準韌體（如果有），失敗用事件說明
Commit 被打斷，就一定還是舊版 | D3cold 那一段寫的是兩者皆可
退回舊版對其他工作沒有影響 | 進行中的 Sanitize 會因此失敗

=== 141 145
zh: 不重設就啟用時，Host 會看到什麼？之後要重新查什麼？
en: When firmware activates without a reset, what does the host see and what must it check afterwards?
--- zh
Commit 會一直進行到啟用結束。controller 開始啟用時，如果有開啟 Firmware Activation Notices，受影響的 controller 會送 Firmware Activation Starting。這段時間 controller 暫停處理命令，CSTS.PP 是 1。

暫停的時間有上限，MTFA 就是這個上限，超過的啟用不會做。

事件說的是「開始」，不是成功。
--- en
The Commit stays in progress until activation ends. When the controller starts to activate, and if Firmware Activation Notices is enabled, each affected controller sends Firmware Activation Starting. During this time the controller pauses commands and CSTS.PP is 1.

One way to see it: the pause has a limit, and MTFA states it. An activation that would take longer is not carried out.

The event says that activation is starting, not that it succeeded.
--- answer
Commit 會一直進行到啟用結束，這段時間 controller 暫停處理命令，CSTS.PP 是 1，最長不超過 MTFA。有開啟 Firmware Activation Notices 的話，受影響的 controller 會先送 Firmware Activation Starting，它說的是「開始」，不是成功。

啟用結束之後，能力和上限都可能改變，要重新讀 FR、Identify、CAP 和各種支援清單。
--- figures
B §3.11 136 | 不重設就啟用的步驟 2 | 什麼時候送 Firmware Activation Starting
B §5.2.2 F155 186 | Firmware Activation Starting | 事件的意思，CSTS.PP 怎麼用，怎麼清除事件
B §3.1.4 F42 64 | PP 欄位 | 暫停處理命令時，CSTS.PP 是多少
B §5.2.14.2.1 F338 357 | MTFA 欄位 | 暫停處理命令的最長時間，0 代表什麼
B §5.2.14.2.1 F338 364 | MPTFAWR 欄位 | Commit 整個做完要多久
B §5.2.30.1.6 F474 468 | FAN 位元 | Host 有沒有要求送這個事件
--- explain
客戶在升級的時候看到 I/O 突然停了一小段，問是不是當機。先看 CSTS.PP，它是 1，就表示 controller 只是暫時停止處理命令。整個過程是這樣：

```draw 760 170 | 不重設就啟用的時間順序：送出 Commit，controller 送出 Firmware Activation Starting，暫停處理命令，CSTS.PP 為 1，最多 MTFA 這麼久，啟用結束之後 Commit 完成，Host 再重新讀取資料。
box a 8 30 140 56 "① Host 送出\nCommit"
line 148 58 164 58 arrow accent
box b 168 30 150 56 "② 送出 Firmware\nActivation Starting" soft
line 318 58 334 58 arrow accent
box c 338 30 150 56 "③ 暫停處理命令\nCSTS.PP 是 1" accent
line 488 58 504 58 arrow accent
box d 508 30 110 56 "④ Commit\n完成" 
line 618 58 634 58 arrow accent
box e 638 30 112 56 "⑤ Host 重新\n讀取資料" soft
line 338 112 488 112 arrow muted
text 413 140 "最多 MTFA 這麼久" middle muted
caption 依 Base 2.4 §3.11、§5.2.2 和 CSTS 的說明整理。事件只在 Host 開啟 Firmware Activation Notices 時才送。
```

① 的 Commit 不是背景工作，會一直進行到啟用結束，所以一直沒有 CQE 是正常的。② 是提醒，要 Host 事先開啟才會送。③ 的期間不處理命令，I/O 就會停住，上限是 MTFA；MTFA 是 0，表示最長時間沒有定義，不是零秒。④ 完成才知道結果。

⑤ 最容易忘記。韌體換了，就像換了一個 controller，支援的功能和上限都可能不同：

| 想確認 | 去哪裡看 |
|---|---|
| 現在跑哪一版 | FR，slot 的狀況見 Firmware Slot Information log |
| 能力和上限有沒有改變 | Identify 和 CAP，見 [[Q52]] |
| 事件有沒有清除 | 讀過 Firmware Slot Information log 之後，才能收到下一個 |

事件清除的方式，是讀 Firmware Slot Information log，並把 Retain Asynchronous Event 清成 0。
--- confuse
收到 Firmware Activation Starting，就表示新版已經啟用成功 | 只表示開始。要等 Commit 完成，再讀 FR 和 slot log
CSTS.PP 是 1 表示 controller 當機 | 規格把它列為暫時停止處理命令，韌體啟用就是例子
MTFA 是 0，表示不會暫停 | 0 表示最長時間沒有定義，並不是零秒
不重設就啟用，不需要 Host 重新探索 | 能力可能改變，Identify 和 CAP 還是要重讀

=== 146 148
zh: Boot Partition 是什麼？和韌體更新有什麼不同？
en: What is a Boot Partition, and how does it differ from a firmware update?
--- zh
Boot Partition 是一塊選配的儲存區，Host 不用建立 queue、也不用啟用 controller，就能讀出來，用來放開機最早期要載入的程式。有支援的 controller 有兩個大小相同的 Boot Partition。

它和韌體更新用同一組命令，但放的東西不同：韌體由 controller 自己執行，Boot Partition 的內容是給 Host 讀的。

韌體更新不會改動 Boot Partition。
--- en
A Boot Partition is an optional storage area that the host can read without creating queues or enabling the controller. It holds the earliest code needed to boot. A controller that supports it has two Boot Partitions of equal size.

They share the same commands as a firmware update, but the contents differ: the controller runs its own firmware, while a Boot Partition holds data for the host to read.

A firmware update does not modify a Boot Partition.
--- answer
Boot Partition 是一塊選配的儲存區，Host 不用建立 queue、也不用啟用 controller 就能讀出來，用來放開機最早期要載入的程式。有支援的 controller 有兩個大小相同的 Boot Partition。

它和韌體更新用同一組命令，但放的東西不同：韌體由 controller 自己執行，Boot Partition 的內容是給 Host 讀的。更新韌體不會改動 Boot Partition。
--- figures
B §8.1.3 586 | 第一段和第二段 | Boot Partition 是什麼，為什麼有兩個
B §8.1.3 587 | 讀取的步驟 1 到 3 | 怎麼知道支援，哪一個是 active
B §3.1.4 F36 56 | BPS 欄位 | controller 支不支援 Boot Partition
B §3.1.4 F49 69 | ABPID、BRS、BPSZ | 哪個是 active、讀取的狀態、大小
B §5.2.10 205 | 第三段的最後一句 | 韌體更新不會改動 Boot Partition
B §5.2.9 F187 203 | CA 的最後兩列 | Boot Partition 專用的兩個動作
--- explain
更新了 SSD 的韌體之後，平台還是載入舊的 bootloader，有人以為更新失敗。其實兩份東西放在不同的地方，給不同的人用：

```draw 760 250 | SSD 裡有兩種區域。韌體 slot 由 controller 自己執行；Boot Partition 0 和 1 由 Host 讀取。Host 在建立 queue 之前就能讀 Boot Partition。
box s 250 14 500 210 ""
text 268 38 "SSD" start strong
box f 280 56 440 60 "① 韌體 slot：controller 自己執行" soft
box b0 280 142 210 60 "② Boot Partition 0\n（active）" accent
box b1 510 142 210 60 "② Boot Partition 1"
box h 10 142 150 60 "Host\n剛開機"
line 276 172 164 172 arrow accent
text 80 130 "③ 還沒有 queue 也能讀" middle accent
caption 依 Base 2.4 §8.1.3 整理。
```

① 是 controller 的韌體。② 是給 Host 的內容，有兩份，其中一份標記為 active。③ 說明它存在的理由：平台最早期的程式可以從這裡讀，不必另外放在 SPI flash。這時 queue 還沒建立，controller 也還沒啟用，只要整個 NVM subsystem 有電就可以讀。

| | controller 韌體 | Boot Partition |
|---|---|---|
| 誰使用內容 | controller 自己執行 | Host 讀出來使用 |
| 放在哪裡 | slot 1 到 7 | 編號 0 和 1，大小相同 |
| 寫入用的命令 | Firmware Image Download 和 Firmware Commit | 同左 |
| 下載片段 | 可以亂序 | 必須從頭開始依序 |
| 生效的方式 | 重設，或馬上啟用 | 取代內容，再標記哪一個 active |

怎麼確認有沒有支援？先看 CAP.BPS，再讀 BPINFO 的 ABPID 和 BPSZ，就知道哪一個是 active、有多大。所以開頭那個例子，要另外更新 Boot Partition，做法見 [[Q147]]。
--- confuse
Boot Partition 就是放 controller 韌體的 slot | 兩者分開。slot 放 controller 的韌體，Boot Partition 放給 Host 讀的內容
要讀 Boot Partition，要先啟用 controller | 不用，只要 NVM subsystem 有電，CC.EN 是不是 1 都可以讀
更新韌體，會順便更新 Boot Partition | 韌體更新流程不會修改 Boot Partition，要另外下載、Commit
Boot Partition 的片段也可以亂序下載 | Host 必須依序，從頭開始

=== 147
zh: 更新 Boot Partition 時，怎麼避免開不了機？
en: How do you avoid ending up unable to boot when updating a Boot Partition?
--- zh
用兩個 Boot Partition 輪流：寫其中一個，讀回驗證，確認沒問題，再用 Commit 標記成 active。建議驗證之後才標記。

原因在於中途出錯，內容可能是舊的、新的，或兩者混合。active 那一個不動，開機就還有一份可用。

寫入有保護：要先解鎖才能寫，寫完要再鎖回去。
--- en
Use the two Boot Partitions in turn: write one, read it back to verify, and only then mark it active with a Commit. Verifying before marking is a recommendation.

The reason is that an error in the middle can leave the old contents, the new contents, or a mixture. One way to see it: while the active one stays untouched, boot still has a usable copy.

Writes are protected: unlock before writing and lock again afterwards.
--- answer
用兩個 Boot Partition 輪流：寫沒有在用的那一個，讀回驗證，確認沒問題，再用 Commit 標記成 active。這樣就算中途斷電，還有原來的一份可以開機。

寫入有保護，要先解鎖才能寫，寫完再鎖回去。沒有解鎖就寫，會得到 Boot Partition Write Prohibited。片段必須從頭依序下載，和韌體不同。
--- figures
B §8.1.3 587-588 | Writing to a Boot Partition 的六個步驟 | 下載、解鎖、Commit、驗證、標記、重新鎖定
B §8.1.3 588 | 步驟後面的第一段和第二段 | 出錯時內容可能是什麼，寫的時候能不能讀
B §5.2.9 F187 203 | CA 的最後兩列 | 取代 Boot Partition 的動作，標記 active 的動作
B §8.1.3.3.1 F681 590 | 狀態定義表 | 解鎖之後，重設和斷電會不會維持
B §5.2.9 F189 205 | Boot Partition Write Prohibited | 沒解鎖就寫，Commit 會得到什麼
B §5.2.14.2.1 F338 348 | BPCAP 欄位 | 這台用哪種方式保護 Boot Partition
--- explain
一台機器在更新 Boot Partition 的時候停電，重新開機之後找不到 bootloader。因為寫的時候發生內部錯誤、重設或斷電，那個 Boot Partition 的內容可能是舊的、新的，或兩者混合。對策是只寫其中一個，驗證之後才切過去：

```draw 760 190 | 更新 Boot Partition 的六個步驟：依序下載、解鎖、Commit 取代內容、讀回驗證、Commit 標記 active、重新鎖定。
box a 8 30 112 64 "① 依序下載\n整個 image"
line 120 62 134 62 arrow accent
box b 138 30 112 64 "② 解鎖要寫的\nBoot Partition"
line 250 62 264 62 arrow accent
box c 268 30 112 64 "③ Commit 取代\nBoot Partition" soft
line 380 62 394 62 arrow accent
box d 398 30 112 64 "④ 讀回來\n驗證" accent
line 510 62 524 62 arrow accent
box e 528 30 112 64 "⑤ Commit 標記\nactive" soft
line 640 62 654 62 arrow accent
box f 658 30 92 64 "⑥ 重新鎖定"
text 380 136 "驗證通過之前，不標記 active" middle muted
text 380 160 "寫的時候不要同時讀它" middle muted
caption 依 Base 2.4 §8.1.3.2 整理。驗證是選擇性的步驟，規格建議標記 active 之前要驗證。
```

① 必須從頭依序送，不能像韌體那樣亂序。② 解鎖的方式要看 BPCAP。③ 只是取代內容，這時 active 還是原來那一個，所以到 ④ 為止，任何一步出錯都不影響開機。④ 是選擇性的步驟，但規格建議標記之前一定要驗證。⑤ 才真正切換。⑥ 重新鎖定，避免之後被誤寫。

用 Set Features 保護的裝置，預設是鎖住的。解鎖之後，power cycle 會讓它回到鎖住，Controller Level Reset 則不會。

更新期間有兩件事要避免：不要同時讀正在寫的那一個，可能讀到新舊混合；也不要讓另一個更新的命令穿插進來，規格說結果沒有定義。
--- confuse
更新中途停電，Boot Partition 一定還是舊的 | 可能是舊的、新的，或兩者混合，所以要驗證
寫的時候順便讀回來驗證 | 規格建議不要在寫入期間讀，可能讀到新舊混合
下載完 Commit 取代內容，新的就已經是 active | 取代和標記 active 是兩個不同的動作
解鎖之後會一直維持 | 用 Set Features 保護的時候，power cycle 會讓它回到鎖住，Controller Level Reset 則不會
