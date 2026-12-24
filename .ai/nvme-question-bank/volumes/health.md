slug: health
zh: 省電、溫度與 SMART 健康狀態
en: Power states, temperature and SMART health
intro-zh: 裝置變慢、變熱、快要用完壽命時，controller 都會留下線索。這一冊從這些狀況開始，說明線索在哪裡，以及哪些數字容易看錯。
intro-en: A device that slows down, heats up or nears the end of its life leaves clues in the controller. This volume starts from those situations, shows where the clues are, and points out the numbers that are easily misread.

=== 188 189
zh: 想讓裝置省電，怎麼知道有哪些 power state 可以選？
en: How do you find out which power states a device offers?
--- zh
看 Identify Controller。NPSS 說明有幾個 power state，每個狀態各有一份說明，寫著最大耗電、切換時間和相對快慢。

NOPS 把狀態分成兩類。0 表示還能處理 I/O，1 表示不處理 I/O，也就是真正的閒置狀態。

編號越大，最大耗電只會更低或一樣，速度卻沒有保證越慢。快慢要看另外四個相對值。
--- en
Look at Identify Controller. NPSS gives the number of power states, and each state has a descriptor with its maximum power, transition times and relative performance.

NOPS splits the states into two kinds. At 0 the controller still processes I/O; at 1 it does not, which makes it a true idle state.

A higher number never has a higher maximum power, but nothing says that it is always slower. Four separate relative values describe speed.
--- answer
看 Identify Controller。NPSS 說明有幾個 power state，每個狀態各有一份說明，寫著最大耗電、切換時間和相對快慢。NOPS 把狀態分成兩類：0 還能處理 I/O，1 不處理 I/O，也就是真正的閒置狀態。

編號越大，最大耗電只會更低或一樣，速度卻沒有保證越慢，快慢要看另外四個相對值。
--- figures
B §5.2.14.2.1 F338 356 | NPSS 欄位 | 支援幾個 power state
B §5.2.14.2.1 F340 384-386 | NOPS、MP、IDLP、ENLAT、EXLAT、RRT、RRL、RWT、RWL | 每個狀態的耗電、切換時間和相對快慢
B §8.1.19 666 | Figure 738 後的第一段 | 編號和最大耗電的關係
B §8.1.19 F739 667 | 整張範例表 | 把所有狀態排在一起怎麼比較
B §8.1.19.1 668 | 第一段和下面的清單 | 不處理 I/O 的狀態還能做什麼
--- explain
產品規劃時常有人問，這顆碟放進筆電，閒置時能降到多少瓦？答案不用猜，controller 會自己列出一張清單。每一列是一個 power state，從最耗電的 0 開始往下排。

可以把這張清單想成下樓梯。越往下最大耗電越低，走到某一階之後，就不再處理 I/O：

```draw 760 250 | 示意圖。power state 0 最耗電，往右最大耗電逐步下降。左邊三個狀態 NOPS 為 0，可以處理 I/O；右邊兩個狀態 NOPS 為 1，不處理 I/O。
box a 20 30 130 170 "state 0" soft
box b 164 66 130 134 "state 1" soft
box c 308 106 130 94 "state 2" soft
box d 470 160 130 40 "state 3" dash
box e 614 180 130 20 "" dash
text 679 172 "state 4" middle
line 454 20 454 226 muted dash
text 229 226 "① NOPS=0，可以處理 I/O" middle
text 607 226 "② NOPS=1，不處理 I/O" middle
caption 示意圖，高度代表最大耗電。實際有幾個狀態、各是多少，由 controller 回報。
```

① 這一邊還能處理 I/O，適合工作時限制耗電。② 這一邊不處理 I/O，適合閒置時省電，收到 I/O 就要先醒來。

選狀態時，通常要同時看三件事：

| 想知道 | 看哪些欄位 | 怎麼解讀 |
|---|---|---|
| 最多會用多少電 | MP | 持續的最大值。閒置時的一般耗電另外看 IDLP |
| 換進去、換出來要多久 | ENLAT、EXLAT | 都是最大值，0 表示沒有回報 |
| 會變慢多少 | RRT、RRL、RWT、RWL | 只能比較名次，數字小比較好 |

最後一列要小心。這四個值只說明「同一項能力裡誰比較好」，不是速度本身，也不能拿讀取的名次去和寫入比。

不處理 I/O 的狀態並沒有完全停工。Admin 命令、讀寫暫存器和已經開始的自我測試都可以繼續，這時的耗電允許超過該狀態標示的數字，但不會超過最近一個工作狀態的最大值。
--- confuse
編號越大的狀態一定越慢 | 編號只保證最大耗電不會更高，快慢要看相對值
RRT 是 2，表示速度剩一半 | 它只是名次，不能換算成速度
NOPS 是 1 時，controller 什麼都不做 | Admin 命令和暫存器存取仍然可以
MP 就是平常的耗電 | 它是持續的最大值，閒置看 IDLP，有負載看 ACTP

=== 190 192 317
zh: 閒置一陣子之後，第一筆讀取特別慢，正常嗎？
en: The first read after an idle period is slow. Is that normal?
--- zh
很可能正常。controller 如果在不處理 I/O 的狀態，收到 I/O 會先回到工作狀態，再處理命令，所以第一筆會多等一段時間。

離開舊狀態最多要 EXLAT，進入新狀態最多要 ENLAT，兩段要加起來看。

Host 量到的時間比 EXLAT 長，還不能說違反規格，因為裡面也包含進入新狀態和處理命令本身的時間。
--- en
Most likely. A controller in a state that processes no I/O first returns to a working state and only then handles the command, so the first one waits longer.

Leaving the old state takes up to EXLAT and entering the new one up to ENLAT. The two are added together.

A measured time longer than EXLAT does not prove a violation, because it also contains entering the new state and processing the command.
--- answer
很可能正常。controller 如果在不處理 I/O 的狀態，收到 I/O 會先回到工作狀態，再處理命令，所以第一筆會多等一段時間。

離開舊狀態最多要 EXLAT，進入新狀態最多要 ENLAT，兩段要加起來看，再加上處理命令本身的時間。Host 量到的時間比 EXLAT 長，還不能說違反規格。
--- figures
B §5.2.14.2.1 F340 386 | ENLAT 和 EXLAT 欄位 | 進入和離開各要多久，0 代表沒有回報
B §8.1.19 667 | The maximum amount of time to transition 開頭的那段 | 換狀態的時間怎麼相加
B §8.1.19.1 668 | 最後一段 | 收到 I/O 時，會自己回到哪個狀態
B §5.2.30.1.2 461-462 | Idle I/O Exit Latency Limit Attribute | 工作狀態下，閒置後的第一筆也可能變慢
--- explain
使用者抱怨「放著不動，再點開檔案會頓一下」。測試人員量到第一筆讀取比規格表上的 EXLAT 還久，想回報韌體違規。先把這段時間拆開來看：

```draw 760 180 | 時間軸。Host 送出讀取後，controller 依序離開省電狀態，最多 EXLAT；進入工作狀態，最多 ENLAT；處理讀取；寫回 CQE。Host 量到的是全部加起來的時間。
text 10 64 "Host 送出讀取" start
line 118 30 118 130 dash
box a 122 40 180 44 "① 離開省電狀態"
box b 306 40 160 44 "② 進入工作狀態"
box c 470 40 190 44 "③ 處理這筆讀取" soft
line 664 30 664 130 dash
text 676 64 "CQE" start
text 212 108 "最多 EXLAT" middle muted
text 386 108 "最多 ENLAT" middle muted
line 124 146 660 146 arrow accent
text 392 168 "Host 量到的時間" middle accent
caption 依 Base 2.4 §8.1.19 繪製。EXLAT 屬於舊的狀態，ENLAT 屬於新的狀態。
```

① 和 ② 是多出來的時間，③ 是平常就要花的。合理的比較方式，是拿「閒置後的第一筆」減去「平常同樣的一筆」，得到的就是 ① 加 ②。

算出來之後，再和 EXLAT 加 ENLAT 的總和比。如果中途還換過別的狀態，每一次的時間都要算進去。

要回報問題之前，還有兩件事先確認。EXLAT 或 ENLAT 是 0 時，意思是沒有回報，不是零延遲。另外，Host 量到的時間也包含自己排程和中斷處理，這些都不屬於 controller。

有時候 power state 根本沒有換，第一筆還是比較慢。controller 可以在工作狀態裡做一些內部的省電措施，規格另外提供 Idle I/O Exit Latency Limit 讓 Host 限制這種延遲，不過它是選配的功能。
--- confuse
第一筆超過 EXLAT 就是違規 | 還要加上新狀態的 ENLAT，以及處理命令的時間
EXLAT 是 0，表示馬上就醒 | 0 表示沒有回報
Host 要先下命令叫醒它，才能送 I/O | 收到 I/O 時，controller 必須自己回到最近一個工作狀態
power state 沒變，就不會有額外延遲 | 工作狀態裡也可能有內部省電的延遲

=== 191 195
zh: 開了自動省電，裝置為什麼一直沒有進入省電狀態？
en: Autonomous transitions are on, so why does the device never enter a low-power state?
--- zh
先看三件事。APSTE 有沒有開；目前這個狀態的 ITPT 是不是 0，0 等於沒設定；I/O 是不是真的全部停了，而且停得夠久。

APST 只在閒置超過 ITPT 時才動作，閒置的意思是所有 I/O SQ 都沒有未完成的命令。

重設之後也要再看一次。這個 Feature 的設定如果沒有保存，重設後會回到預設的關閉。
--- en
Check three things: whether APSTE is on, whether ITPT is 0 for the present state, since 0 means not configured, and whether I/O has really stopped for long enough.

APST acts only after an idle time longer than ITPT. Idle means that no I/O SQ has an unfinished command.

Look again after a reset. If the setting was not saved, this Feature returns to its default, which is off.
--- answer
先看三件事。APSTE 有沒有開；目前這個狀態的 ITPT 是不是 0，0 等於沒設定；I/O 是不是真的全部停了，而且停得夠久。閒置的意思是所有 I/O SQ 都沒有未完成的命令，等待中的 AER 不算。

重設之後也要再看一次。這個 Feature 的設定如果沒有保存，重設後會回到預設的關閉。
--- figures
B §5.2.30.1.7 F475 468 | APSTE 欄位 | 有沒有開啟，預設是關閉
B §5.2.30.1.7 F477 468-469 | ITPT 和 ITPS 欄位 | 閒置多久、換到哪個狀態，0 代表什麼
B §8.1.19.2 668-669 | 第二段和第三段 | 什麼才算閒置，哪些工作會讓它不要換
B §5.2.30 F466 457-459 | Autonomous Power State Transition 那一列 | 沒有保存時，重設後會不會保留
--- explain
筆電待機測試的耗電一直偏高，記錄顯示裝置從頭到尾都停在 state 0。設定看起來有送，問題出在哪裡？

每個 power state 各有一組設定，寫著閒置多久、要換去哪裡。controller 只看「目前所在狀態」的那一組，所以可以一階一階往下走，也可能卡在沒有設定的那一階：

```draw 760 190 | 例子：state 0 設定閒置一段時間後換到 state 3，state 3 再設定閒置更久後換到 state 4。state 1 的 ITPT 是 0，所以停在 state 1 時不會自動換。有 I/O 進來就回到最近的工作狀態。
box a 20 30 150 54 "state 0"
box b 300 30 150 54 "state 3" soft
box c 590 30 150 54 "state 4" soft
line 170 57 296 57 arrow accent
text 233 44 "① 閒置 ITPT" middle
line 450 57 586 57 arrow accent
text 518 44 "② 再閒置 ITPT" middle
line 375 84 375 118
line 375 118 95 118
line 95 118 95 88 arrow
text 235 138 "④ 有 I/O 命令進來，回到最近的工作狀態" middle
box d 590 116 150 54 "③ state 1\nITPT=0" dash
text 576 148 "停在這裡不會自動換" end muted
caption 示意圖，依 Base 2.4 §5.2.30.1.7 和 §8.1.19.2 繪製。
```

①、② 依照各自的設定一階一階往下走。③ 這一階的 ITPT 是 0，停在這裡就不會再往下。④ 只要有 I/O 進來，計時就會重來。

「閒置」的定義也容易看錯。它只看 I/O SQ，等待事件的 AER 屬於 Admin Queue，留在那裡不會妨礙省電。反過來，只要有一筆背景掃描之類的 I/O 定期出現，計時就會一再重來。

正在做自我測試這類工作時，controller 也不應該自己換到省電狀態，因為耗電會超過那個狀態標示的值。等工作做完再觀察。

設定本身也可能根本沒有成功。目的地必須是 NOPS 為 1 的狀態，填了工作狀態時，規格建議 controller 用 Invalid Field in Command 拒絕。

HCTM 剛好相反，Figure 466 標示它的設定會保留。各種 Feature 重設後會變成什麼，[[Q55]] 有完整的說明。
--- confuse
送過 Set Features，重開機後就一直有效 | 沒有保存的話，APST 會回到預設的關閉
有 AER 在等，就不算閒置 | 閒置只看 I/O SQ
ITPT 填 0 表示立刻換 | 0 表示這個狀態不使用自動轉換
只要設定一組，所有狀態都適用 | 每個狀態有自己的一組，要分開設定

=== 352
zh: 想限制裝置最多用多少電，怎麼設定？
en: How can a host limit the power a device may use?
--- zh
用 Power Limit 設定一個上限。最大耗電超過上限的 power state 會被禁用，controller 只能使用剩下的。

直接指定 power state 也能省電，但 controller 或別的設定之後可能換到更耗電的狀態。設了上限，就換不過去。

禁用之後，清單會重新編號。以前記下的編號不能再用，要重新讀 Identify Controller。
--- en
Set a ceiling with Power Limit. Power states whose maximum power is above it are prohibited, and the controller uses only the rest.

Choosing a power state also saves power, but something may later move the controller to a hungrier one. With a ceiling it cannot.

The remaining states are renumbered. Numbers noted earlier no longer apply, so read Identify Controller again.
--- answer
用 Power Limit 這個 Feature 設定上限。最大耗電（MP）超過上限的 power state 會被禁用，controller 只能使用剩下的。這是選配的功能，支不支援看 CTRATT 的 PLS。

被禁用的狀態會從 Identify Controller 消失，剩下的從 0 重新編號，APST 的設定也會跟著調整。所以設定之後，NPSS 和每個狀態的說明都要重新讀。
--- figures
B §8.1.19.6 671-672 | 前幾段 | 上限怎麼影響可以用的 power state
B §5.2.30.1.26 495-496 | Power Limit 的說明和 PLV | 上限怎麼填，怎麼取消
B §5.2.14.2.1 F338 344 | CTRATT 的 PLS 位元 | 支不支援
B §5.2.14.2.1 F340 384 | MP 欄位 | 拿來和上限比較的數字
--- explain
一個機箱要塞滿 24 顆 SSD，供電只夠每顆 12 瓦，可是每顆的 power state 0 都會用到 25 瓦。開機時把每顆都設成比較省電的狀態，過一陣子還是有幾顆跑回 state 0。要從根本限制：

```draw 760 250 | 設定前後的 power state 清單。設定前有四個狀態，25 瓦、15 瓦、12 瓦、5 瓦。上限 12 瓦之後，前兩個被禁用，剩下的重新編號為 state 0 和 state 1。
text 170 26 "① 設定之前" middle strong
box a0 40 44 260 36 "state 0：25 W" dash
box a1 40 84 260 36 "state 1：15 W" dash
box a2 40 124 260 36 "state 2：12 W" soft
box a3 40 164 260 36 "state 3：5 W" soft
line 310 122 446 122 arrow accent
text 378 108 "② 上限 12 W" middle accent
text 580 26 "③ 設定之後" middle strong
box b0 450 84 260 36 "state 0：12 W" soft
box b1 450 124 260 36 "state 1：5 W" soft
text 580 196 "重新從 0 編號" middle muted
caption 依 Base 2.4 §8.1.19.6 舉例，瓦數是假設的。
```

① 的 state 0 和 1 超過上限。② 設定之後，這兩個狀態就不存在了，誰都換不過去。③ 剩下的重新編號，現在的 state 0 其實是原來的 state 2。

編號改變是最容易出錯的地方。程式如果還記得「state 2 是 12 瓦」，這時會指到錯誤的狀態，甚至不存在。所以設定之後，要重新讀 NPSS 和每個狀態的說明。取消或調高上限，原來的狀態會回來，編號也會再變一次。

上限比的是 MP，也就是每個狀態宣告的最大值，不是實際量到的耗電。想知道實際用了多少，見 [[Q353]]。
--- confuse
Power Limit 會讓 controller 在每個狀態都少用一點電 | 它只是禁用超過上限的狀態
設定之後，power state 的編號不變 | 會重新從 0 編號，要重新讀 Identify Controller
用 Power Management 指定狀態，效果一樣 | 那只是目前的選擇，之後還可能換到別的狀態
上限是依實際耗電來判斷 | 比的是每個狀態宣告的最大值

=== 353
zh: 怎麼知道裝置實際用了多少電？
en: How can one see how much power the device really uses?
--- zh
支援的裝置可以自己量。SMART 的 IPM 是最近一秒的平均功率，OLEC 是出廠以來用掉的總能量。

想看一段時間的變化，用 Power Measurement 開始記錄，再從 log 讀平均值和最大值。

Power state 的說明只寫最多會用多少，不是實際用量，兩者不要混在一起。
--- en
A device that supports it measures by itself. IPM in SMART is the average power over a recent second, and OLEC is the energy used since the device was new.

For a longer period, start Power Measurement and read the average and the maximum from its log.

A power state's description only says how much it may use at most. That is not the actual consumption.
--- answer
支援的裝置可以自己量。SMART 的 IPM 是最近一次的測量值，也就是一秒內的平均功率；OLEC 是累計用掉的能量。想觀察一段時間，用 Power Measurement 開始記錄，再從 Power Measurement log 讀平均值、最大值和分布。

想在超過某個功率時收到通知，用 Power Threshold。這些都是各自獨立的選配功能，沒有支援時讀到的是 0。
--- figures
B §8.1.20 677-679 | 前三段和 Figure 746 | 測量的單位是一秒，有哪些地方可以讀
B §8.1.20.1 679-680 | Power Measurement 的開始和停止 | 怎麼記錄一段時間
B §5.2.13.1.3 F213 224-225 | OLEC 和 IPM 欄位 | 累計能量和目前功率
B §5.2.30.1.27 496-497 | Power Threshold | 超過多少時通知
--- explain
機房要估算電費，規格表上寫著每顆 SSD 最大 25 瓦，24 顆就是 600 瓦。實際量整台機器，卻遠低於這個數字。最大值不是平常的用量，想知道實際情況，可以直接問裝置：

```draw 760 230 | 三種看法。IPM 看現在，最近一秒的平均；Power Measurement 看一段時間，平均、最大和分布；OLEC 看一輩子，累計能量。
box a 10 40 236 90 "① 現在\nSMART 的 IPM\n最近一秒的平均" soft
box b 262 40 236 90 "② 一段時間\nPower Measurement log\n平均、最大、分布" accent
box c 514 40 236 90 "③ 從出廠到現在\nSMART 的 OLEC\n累計的能量" soft
text 128 160 "馬上就能讀" middle muted
text 380 160 "要先開始記錄" middle muted
text 632 160 "相減可以算平均" middle muted
text 380 206 "規格表的 MP 是上限，不是實際用量" middle accent
caption 依 Base 2.4 §8.1.20 整理。三種都是選配。
```

① 只代表那一秒，忙碌時讀和閒置時讀差很多，不適合拿來估算電費。② 適合做測試：開始記錄，跑一段工作，停止，再讀結果。③ 適合長期統計，每個月讀一次，兩次相減除以時間，就是這個月的平均功率。

不是每一秒都會量。所有 controller 都在不處理 I/O 的狀態、正在重設或已經關機時，可以不測量，所以 ② 的資料中間可能有空檔。

想主動收到通知，用 Power Threshold 設定門檻，超過時會有非同步事件。想直接禁止裝置用太多電，見 [[Q352]]。
--- confuse
Power state 的 MP 就是目前的耗電 | 它是那個狀態允許的最大值
IPM 可以代表平常的耗電 | 它只是一秒的平均，要看一段時間才準
讀到 0 表示完全沒有耗電 | 0 可能表示沒有支援或沒有測量
Power Threshold 會限制耗電 | 它只通知。要限制用 Power Limit

=== 193 194
zh: 效能忽然掉下來，怎麼看是不是在降溫？
en: Performance suddenly dropped. How do you tell whether it is cooling itself?
--- zh
看 SMART 的 TMT1TC 和 TMT2TC 有沒有增加。它們記錄 HCTM 讓 controller 開始降溫的次數，另外兩個欄位記錄持續了幾秒。

Host 可以設兩個溫度門檻。在 TMT1 和 TMT2 之間，盡量不影響效能地降溫；到了 TMT2，不管效能，先降溫。

次數沒有增加，不代表沒有降溫。controller 也可能使用自己的溫度保護，不經過 HCTM。
--- en
See whether TMT1TC and TMT2TC in SMART went up. They count how often HCTM made the controller start cooling, and two other fields tell for how many seconds.

The host can set two temperature thresholds. Between TMT1 and TMT2 the controller cools while limiting the effect on performance. From TMT2 on it cools whatever the cost.

A count that stays the same does not rule out cooling. The controller may also protect itself outside HCTM.
--- answer
看 SMART 的 TMT1TC 和 TMT2TC 有沒有增加。它們記錄 HCTM 讓 controller 開始降溫的次數，另外兩個欄位記錄持續了幾秒。在 TMT1 和 TMT2 之間，盡量不影響效能地降溫；到了 TMT2，不管效能，先降溫。

次數沒有增加，不代表沒有降溫。controller 也可能使用自己的溫度保護，不經過 HCTM。
--- figures
B §5.2.13.1.3 F213 224 | TMT1TC、TMT2TC、TTTMT1、TTTMT2 | 因為 HCTM 降溫幾次、共多久
B §8.1.19.5 F741 671 | 溫度曲線和兩個門檻 | 兩段降溫的差別，停止的溫度由廠商決定
B §8.1.19.5 670 | a、b 兩項和後面一段 | TMT1 用 should，TMT2 用 shall
B §5.2.30.1.10 F482 472 | TMT1 和 TMT2 的限制 | 可以設的範圍，以及兩者的大小關係
B §8.1.19 666 | 第一段最後一句 | controller 自己的溫度管理仍然存在
--- explain
長時間寫入測試跑到第十分鐘，速度突然少了一半，過幾分鐘又回來。這種「掉下去又自己恢復」的曲線，很像溫度控制。要證實，先在測試前後各讀一次 SMART，比較次數。

溫度和降溫動作的關係，可以看這條曲線：

```draw 760 280 | 溫度隨時間變化。超過 TMT1 後開始輕度降溫；超過 TMT2 後強力降溫；溫度降到某個由廠商決定的點之後，恢復正常。
line 60 230 60 20 arrow
line 60 230 740 230 arrow
text 400 256 "時間" middle muted
line 60 90 740 90 dash accent
text 70 82 "TMT2" start accent
line 60 150 740 150 dash muted
text 70 142 "TMT1" start
line 80 216 240 150
line 240 150 370 90
line 370 90 420 66
line 420 66 500 120
line 500 120 600 190
line 600 190 730 200
text 300 182 "① 盡量不影響效能" middle
text 424 46 "② 不管效能，先降溫" middle
text 640 176 "③ 恢復正常" middle
caption 依 Base 2.4 Figure 741 改畫。從哪個溫度開始恢復，由廠商決定。
```

① 通常感覺不到。② 就是速度突然掉一半的那一段。③ 溫度降下來之後自己恢復，從哪裡開始恢復由廠商決定。

看懂曲線，就能解讀數字。TMT1TC 增加，代表曾經輕度降溫。TMT2TC 增加，速度大幅下降就不奇怪。再看總秒數，可以知道降溫佔了測試多少時間。

如果兩個次數都是 0，有三種可能：從來沒有超過門檻、HCTM 沒有開啟，或 controller 沒有實作這些欄位。這時改看 WCTT、CCTT 和目前的溫度，判斷裝置是不是真的過熱（[[Q200]]）。

門檻是 Host 設定的，不是裝置的極限。設得太低，會讓裝置太早開始降速。同一組門檻放在不同機器上，效果也可能不同，所以規格提醒要在實際平台上驗證。
--- confuse
TMT1TC 沒增加，就不是溫度造成的 | controller 也可能用自己的溫度保護
TMT1 和 TMT2 是廠商訂的上限 | 它們由 Host 設定，範圍要落在 MNTMT 和 MXTMT 之間
溫度一降到 TMT1 以下就馬上恢復 | 什麼時候停止降溫由廠商決定
門檻填 0，代表溫度一高就降速 | 0 表示不使用那一個門檻

=== 200 201
zh: 感測器的溫度和 SMART 的溫度不一樣，該看哪一個？
en: The sensors and the SMART temperature disagree. Which one counts?
--- zh
判斷過熱看 CTEMP，也就是 Composite Temperature。警告和嚴重兩個溫度門檻 WCTEMP、CCTEMP 都是用它來比。

它是 controller 算出來的代表值，計算方法由廠商決定，可能不等於任何一個實際位置的溫度。

各個感測器的值用來找哪裡比較熱。感測器在什麼位置、準不準，規格沒有規定，所以不同產品不能直接互比。
--- en
Judge overheating by CTEMP, the Composite Temperature. The warning and critical thresholds, WCTEMP and CCTEMP, are compared with it.

The controller computes it as a representative value. The vendor chooses the method, and it may match no physical point.

The separate sensors help to find the hot spot. Where they sit and how accurate they are is not specified, so different products cannot be compared directly.
--- answer
判斷過熱看 CTEMP，也就是 Composite Temperature，兩個溫度門檻 WCTEMP、CCTEMP 都是用它來比。它是 controller 算出來的代表值，計算方法由廠商決定，可能不等於任何一個實際位置的溫度。

各個感測器的值用來找哪裡比較熱。感測器在什麼位置、準不準，規格沒有規定，所以不同產品不能直接互比。
--- figures
B §5.2.13.1.3 F213 221 | CTEMP 欄位 | 代表值怎麼來，為什麼不是某一點的溫度
B §5.2.13.1.3 F213 223 | WCTT 和 CCTT 欄位 | 過熱的累計時間怎麼算
B §5.2.13.1.3 F214 225 | TST 欄位 | 感測器的位置由廠商決定，0 代表沒有實作
B §5.2.14.2.1 F338 357 | WCTEMP 和 CCTEMP 欄位 | 兩個門檻各代表多嚴重
--- explain
散熱測試的報告上有兩個數字，SMART 的溫度比其中一個感測器低了不少。於是有人問，是不是 SMART 報錯了？

兩個數字回答的是不同問題。感測器說的是「這一點現在幾度」。CTEMP 說的是「整體來看，該不該擔心」。controller 可以把不同位置的溫度加上自己的判斷，換成一個代表值，所以兩邊不相等很正常。

要不要擔心，就拿 CTEMP 去對照兩條線：

```draw 760 210 | 溫度由左到右升高。低於 WCTEMP 是正常；WCTEMP 到 CCTEMP 之間是過熱，時間計入 WCTT；CCTEMP 以上是嚴重過熱，時間計入 CCTT。
box a 20 50 300 60 "① 正常"
box b 320 50 220 60 "② 過熱，仍可工作" soft
box c 540 50 200 60 "③ 嚴重過熱" accent
line 320 30 320 130
line 540 30 540 130
text 320 22 "WCTEMP" middle
text 540 22 "CCTEMP" middle
text 430 150 "時間計入 WCTT" middle
text 640 150 "時間計入 CCTT" middle
line 20 184 740 184 arrow muted
text 380 204 "Composite Temperature 升高" middle muted
caption 依 Base 2.4 Figure 213 和 Figure 338 整理。
```

① 不用處理。② 已經過熱，但還能工作，該檢查散熱。③ 是嚴重過熱，要立刻處理。拿去比的一律是 CTEMP，不是單一感測器。

兩段時間是分開算的。溫度衝過 CCTEMP 之後，累計的是 CCTT，不算進 WCTT。有設定溫度的 hysteresis，也就是要多降幾度才算恢復時，WCTT 還會把那段等待算進去。所以看到 WCTT 沒有增加，還要看 CCTT，才能說沒有過熱。

溫度的單位是 Kelvin，時間的單位是分鐘，短暫的尖峰可能看不出來。門檻是 0 時，表示 controller 沒有回報這個門檻，累計時間也就一直是 0。

這裡的門檻是裝置出廠時決定的。Host 想在別的溫度收到通知，用的是 Temperature Threshold，見 [[Q342]]。
--- confuse
CTEMP 是所有感測器的平均 | 怎麼算由廠商決定
最熱的感測器超過 WCTEMP，就算過熱 | WCTEMP 比的是 CTEMP
WCTT 包含嚴重過熱的時間 | 嚴重過熱只計入 CCTT
感測器讀到 0，表示溫度很低 | 0 表示沒有實作這個感測器

=== 196 202
zh: SMART 出現 Critical Warning，代表發生了什麼事？
en: SMART shows a Critical Warning. What has happened?
--- zh
看 CW 裡是哪一個位元。備用空間不足、溫度超過門檻、可靠度下降、媒體變成唯讀，是四種不同的問題，可以同時出現。

每個位元表示讀取當時的狀態，不是歷史。溫度降下來，溫度那個位元就會消失。

全部媒體唯讀的位元，不包括 Host 自己設定的 namespace 寫入保護。
--- en
See which bit of CW is set. Low spare space, a temperature beyond its threshold, degraded reliability and read-only media are four different problems, and they can appear together.

Each bit shows the state at the moment of reading, not history. When the temperature returns to normal, that bit disappears.

The bit for read-only media does not cover namespace write protection set by the host.
--- answer
看 CW 裡是哪一個位元。備用空間不足、溫度超過門檻、可靠度下降、媒體變成唯讀、備援電源失效，是不同的問題，可以同時出現。

每個位元表示讀取當時的狀態，不是歷史，溫度降下來，溫度那個位元就會消失。全部媒體唯讀的位元，不包括 Host 自己設定的 namespace 寫入保護。
--- figures
B §5.2.13.1.3 F213 221 | CW 的每一個位元 | 各是哪一種問題，為什麼只代表現在
B §5.2.2 F154 185 | 三種事件 | 哪些警告會歸到哪一種通知
B §5.2.13.1.14 F243 255 | Critical Warning Condition | 事後從哪裡查曾經出現過的警告
B §5.2.13.1.3 F213 222 | EGCWS 欄位 | 警告來自哪一類 Endurance Group 問題
--- explain
監控系統半夜發出警報，寫著「Critical Warning 不是 0」。早上登入去看，已經變回 0 了。是誤報嗎？CW 像儀表板上的燈，問題解除，燈就熄滅，所以要看是哪一盞：

```draw 760 190 | Critical Warning 常見的五盞燈：溫度、備用空間、可靠度下降、媒體唯讀、備援電源失效。溫度會自己恢復，其他的多半要處理。
box a 10 40 140 60 "① 溫度" soft
box b 160 40 140 60 "② 備用空間" accent
box c 310 40 140 60 "③ 可靠度下降" accent
box d 460 40 140 60 "④ 媒體唯讀" accent
box e 610 40 140 60 "⑤ 備援電源" accent
text 80 130 "溫度恢復，\n燈就熄滅" middle muted
text 455 130 "當成持續的問題，先備份再查" middle
caption 依 Base 2.4 Figure 213 整理。
```

會自己恢復的，多半是 ①。②～⑤ 出現過又消失並不尋常，要從 Persistent Event Log 查當時的紀錄。

各個警告的意思：

| 警告 | 代表什麼 | 會自己消失嗎 |
|---|---|---|
| 溫度 | 有溫度高於上限或低於下限 | 溫度恢復就會 |
| 備用空間 | 可以替換壞區塊的空間低於門檻 | 通常不會，它只會越用越少 |
| 可靠度下降 | 媒體錯誤太多，或有內部錯誤 | 規格沒有說明，要當成持續的問題處理 |
| 媒體唯讀 | 全部媒體都不能再寫入 | 同上 |
| 備援電源失效 | 保護揮發性記憶體的裝置壞了 | 同上 |
| PMR 唯讀（圖上沒畫） | Persistent Memory Region 變成唯讀，或不可靠 | 同上 |
| personality 狀態不明（圖上沒畫） | 改 personality 的設定沒有成功，也退不回原來的 | 同上 |

「會不會自己消失」這一欄，除了溫度以外是從定義推論的，不是規格的條文。

想在第一時間知道，就要開啟通知。controller 會用非同步事件告訴 Host，內容分成三種：可靠度受影響、溫度、備用空間。可靠度這一種涵蓋了唯讀和備援電源失效，所以收到之後還是要讀 SMART，才知道是哪一個位元。通知沒有出現的原因，[[Q88]] 有整理。

錯過了也有辦法補查。支援 Persistent Event Log 的裝置，可能把「某個警告出現」記成一筆事件，並且附上當時的內容。
--- confuse
CW 現在是 0，表示沒發生過問題 | 它只說明現在，過去的要查 Persistent Event Log 或監控紀錄
namespace 被設成寫入保護，會出現唯讀警告 | 這種情況不可以設定這個位元
出現警告就一定會收到事件 | 要先開啟對應的通知，而且有 AER 在等
Critical Warning 表示資料已經遺失 | 它說明裝置的狀態，資料有沒有問題要另外確認

=== 197
zh: 這顆碟還能用多久？要看哪個數字？
en: How long will this drive last, and which number tells?
--- zh
看兩個數字。PUSED 估計壽命用了百分之幾，AVSP 說明備用空間還剩百分之幾，低於 AVSPT 就會警告。

它們看的是不同的事。一個估計正常磨損，一個反映有多少壞掉的地方已經被替換，所以不會剛好加起來等於 100。

PUSED 到 100 不表示故障，只表示用到了廠商估計的耐用程度，之後還會繼續往上加。
--- en
Two numbers. PUSED estimates how many percent of the life is used, and AVSP tells how much spare space is left, with a warning once it falls below AVSPT.

They describe different things. One estimates normal wear, and the other reflects how many bad areas have been replaced, so they do not add up to 100.

PUSED at 100 is not a failure. It means that the endurance estimated by the vendor has been reached, and the value goes on rising.
--- answer
看兩個數字。PUSED 估計壽命用了百分之幾，AVSP 說明備用空間還剩百分之幾，低於 AVSPT 就會警告。一個估計正常磨損，一個反映有多少壞掉的地方已經被替換，所以不會剛好加起來等於 100。

PUSED 到 100 不表示故障，只表示用到了廠商估計的耐用程度，之後還會繼續往上加。
--- figures
B §5.2.13.1.3 F213 221 | AVSP、AVSPT、PUSED 欄位 | 剩多少備用、什麼時候警告、壽命用了多少
B §5.2.13.1.3 F213 221 | CW 的 ASCBT 位元 | 備用空間低於門檻時的警告
B §8.1.8 F700 615 | 第 8 項 Drive Life | 自我測試怎麼用這個數字判斷
--- explain
採購問：「這批碟用了兩年，要不要換？」只看使用時間沒有答案，因為寫得多和寫得少差很多。controller 提供的兩個數字，剛好從兩個方向回答：

```draw 760 220 | 兩個數字的方向相反。PUSED 從 0 往上加，到 100 還會繼續。AVSP 從 100 往下減，低於 AVSPT 時出現警告。
text 10 62 "① PUSED" start
box a 110 40 470 34 "用掉的壽命，越來越大" soft
line 580 57 740 57 arrow accent
line 500 28 500 86 dash
text 500 22 "100" middle
text 660 42 "可以超過 100" middle
text 10 162 "② AVSP" start
box b 110 140 630 34 "剩下的備用空間，越來越少" soft
line 250 128 250 186 dash accent
text 250 206 "AVSPT，低於這裡就警告" middle accent
caption 示意圖，依 Base 2.4 Figure 213 整理。兩條線各自獨立。
```

① 從左往右加，適合拿來安排更換時間。② 從右往左減，碰到門檻就要盡快處理。兩條線各自獨立，不要放在一起算。

PUSED 是估計值，由廠商根據實際用量和預測的壽命算出來。它適合拿來安排更換時間，例如看過去半年增加多少，推測還剩多久。它每個通電小時更新一次，controller 在睡眠狀態時除外，所以短時間看不出變化很正常。

AVSP 更像是安全存量。媒體出現壞的地方，就拿備用的來補。平常變化很小，如果短時間內快速下降，比 PUSED 高更值得注意。

所以更換的判斷可以這樣看：PUSED 高而 AVSP 正常，是照計畫變舊，可以排時間換；AVSP 接近門檻或已經警告，就要先備份、盡快處理。這是把欄位的意思用在實務上，規格沒有規定什麼時候必須更換。
--- confuse
PUSED 到 100，裝置會停止工作 | 它是估計值，可以超過 100，不一定表示故障
AVSP 加 PUSED 等於 100 | 兩者計算的東西不同
AVSP 是剩下的可用容量 | 它是用來替換的備用空間，不是使用者的剩餘空間
PUSED 一直沒有變，表示這個欄位壞了 | 每個通電小時更新一次，而且只顯示整數的百分比

=== 198 199
zh: 想用 SMART 看裝置有多忙，哪些數字可以用？
en: Which SMART numbers show how busy a device is?
--- zh
看 DUR、DUW 的資料量，HRC、HWC 的命令數，以及 CBT 的忙碌時間。取兩次讀數的差，就能算出這段時間的平均效能。

它們都是從出廠開始累計的，所以單看一次的數字，只知道總量，不知道最近發生什麼。

DUW 是 Host 寫進來的量，不包含 controller 為了整理資料而多寫的部分。
--- en
DUR and DUW for the amount of data, HRC and HWC for the number of commands, and CBT for the busy time. The difference between two readings gives the average performance in between.

They add up over the life of the controller, so a single reading shows only a total, not what happened lately.

DUW is what the host wrote. It leaves out the extra writes the controller makes to organise data.
--- answer
看 DUR、DUW 的資料量，HRC、HWC 的命令數，以及 CBT 的忙碌時間。它們都是從出廠開始累計的，取兩次讀數的差，才能算出這段時間的平均效能。

DUW 是 Host 寫進來的量，不包含 controller 為了整理資料而多寫的部分。讀到 0 也可能表示裝置沒有提供這個數字。
--- figures
B §5.2.13.1.3 220 | 倒數第二段，從 Performance may be calculated 開始 | 規格建議用哪些數字算效能
B §5.2.13.1.3 F213 222-223 | DUR、DUW、HRC、HWC、CBT、PWRC、POH | 每個數字的單位和不包含的東西
B §5.2.13.1.3 F213 223 | MDIE 和 NEILE 欄位 | 錯誤類的累計各算什麼
N §1.4.2.7 11 | 1.4.2.7、1.4.2.8 和 1.4.2.10 | 哪些命令會算進讀取量、讀取次數和寫入量
--- explain
監控系統每小時抓一次 SMART，想畫出負載曲線。做法很簡單，用這一次減去上一次就好：

```draw 760 150 | 兩次讀取 SMART，相減得到這一小時的資料量、命令數和忙碌時間，再算出平均頻寬、每秒命令數和忙碌比例。
box a 20 40 170 60 "① 上一次的讀數"
box b 230 40 170 60 "② 這一次的讀數"
line 400 70 446 70 arrow accent
text 423 60 "相減" middle
box c 450 40 290 60 "③ 這段時間的資料量、\n命令數、忙碌時間" accent
text 210 76 "→" middle muted
caption 依 Base 2.4 §5.2.13.1.3 的說明舉例。
```

① 和 ② 單獨看都只是總量。③ 相減之後，資料量除以時間就是平均頻寬，命令數除以時間就是每秒幾筆，忙碌時間除以時間就是忙碌的比例。

難的是知道每個數字包含什麼：

| 想知道 | 欄位 | 容易誤會的地方 |
|---|---|---|
| 讀寫多少資料 | DUR、DUW | 以一千個單位為一格，並且無條件進位，小量資料看不準。不包含 metadata |
| 做了幾筆命令 | HRC、HWC | Compare 和 Copy 也會算進去。寫入和讀取各算哪些命令，NVM 規格有清單 |
| 有多忙 | CBT | 只要有一筆 I/O 還沒完成就算忙，所以一筆和一百筆同樣算忙 |
| 用了多久 | POH | 停在不處理 I/O 的省電狀態時，可能沒有算進去 |
| 開過幾次機 | PWRC | 電源循環的次數。是不是非預期斷電，看 [[Q186]] |

錯誤也有兩個累計值，不要混在一起。MDIE 算的是救不回來的資料錯誤，這個數字增加要認真看待。NEILE 算的是 Error Information 記過幾筆。命令填錯如果留下紀錄，它也會增加，所以變大不一定表示裝置不健康。

資料量是 0 時，要先懷疑是不是沒有回報。規格讓 controller 用 0 表示 DUR 或 DUW 不提供。
--- confuse
DUW 除以容量，就是媒體被寫過幾次 | 它只算 Host 寫入的量，controller 內部搬移的不在裡面
CBT 高，表示效能已經到頂 | 只表示一直有 I/O 沒完成，不說明同時有幾筆
NEILE 增加，表示裝置快壞了 | 命令填錯也可能留下紀錄。要看 MDIE 有沒有增加
DUW 是 0，表示沒有寫過資料 | 0 也可能表示沒有提供這個數字
