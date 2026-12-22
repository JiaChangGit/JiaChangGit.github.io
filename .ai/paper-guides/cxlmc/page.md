=== 1
機器當掉，寫進 CXL 共享記憶體的資料為什麼會不見？
--- answer
因為剛寫的資料還在那台機器自己的 cache 裡，要等到寫回（write back）之後，才真的到了共享記憶體。機器在寫回之前當掉，最新的內容就跟著消失。

其他機器的 cache 不受影響，已經寫回的內容也還在。麻煩就在這裡：其他機器會繼續執行，並且可能讀到一份只更新了一半的資料。
--- figures
P 548 圖 1 | 從 Core 到 CXL Shared Memory Node 的路 | 寫入要先經過 store buffer 和 cache | Three Machines with x86-TSO
P 546 §1 | 談 compute node 當機的那一段 | 最新的內容可能只有當掉的那台有 | the only copy of those stores
P 548 §2.2 | 最後一段 | 寫回沒有固定順序，所以需要 flush | do not follow any specific order
--- explain
兩台伺服器共用一塊 CXL 記憶體。A 寫進一筆訂單，程式已經往下執行，這時 A 的主機板故障。B 去讀，訂單卻不在。A 明明寫過了，資料停在哪裡？

```draw 760 290 | 機器 A 的寫入依序經過 store buffer 和 cache，寫回之後才到 CXL 共享記憶體。A 當掉時，store buffer 和 cache 的內容都消失，只有已經寫回的還在。機器 B 讀到的是共享記憶體的內容。
box outer 10 34 450 110 ""
text 20 24 "機器 A" start strong
box core 30 64 90 54 "Core"
line 120 91 152 91 arrow
box sb 156 64 124 54 "① store buffer" soft
line 280 91 312 91 arrow
box c 316 64 124 54 "② cache" soft
line 440 91 536 91 arrow accent
text 498 80 "寫回" middle accent
box mem 540 54 210 74 "③ CXL 共享記憶體\n寫回的還在" accent
text 298 170 "A 當掉，① 和 ② 的內容都消失" middle muted
box b 316 214 144 54 "機器 B"
line 460 236 610 134 arrow
text 560 222 "A 當掉之後，\nB 只能讀到 ③ 的內容" start muted
caption 依論文圖 1 簡化重畫。圖 1 原本是三台機器、兩個記憶體裝置。
```

① 的內容只有寫入的那個 thread 看得到。② 的內容，其他機器可以透過 cache coherence 讀到，所以看起來像是已經存好了，其實還在 A 這一邊。③ 才撐得過 A 當機。

從 ② 到 ③ 的時間由硬體決定，通常是 cache 需要空間的時候。**不同的 cache line 沒有固定的寫回順序**，先寫的資料可能比較晚寫回。

想要自己決定時間，就要用 flush 指令，要求把某一條 cache line 寫回；再用 fence，規定前後的順序。x86 有三種 flush：`clflush`、`clflushopt` 和 `clwb`。後兩種比較快，但順序比較鬆，通常要搭配 fence，論文把它們當成同一種處理。
--- confuse
寫入的指令執行完，資料就安全了 | 只代表進了 store buffer 或 cache，寫回之後才安全
有 cache coherence，資料就不會不見 | 它讓大家看到一致的內容，不保證當機之後還在
先寫的資料一定先存好 | 不同 cache line 的寫回沒有固定順序
一台當掉，整塊共享記憶體都不能用 | 不見的只有它還沒寫回的內容

=== 2
不是有 GPF 會把 cache 寫回去嗎？
--- answer
GPF（Global Persistent Flush）會在斷電之前把 cache 寫回，但前提是機器的主要零件還能動，而且備用電力夠用。主機板、CPU、電源供應器或 CXL 線材故障時，它可能做不完。

所以論文假設最壞的情況：當掉的機器不會把 cache 寫回。就算 GPF 每次都成功，論文仍然找得到兩個錯，因為別台機器停在半路的工作，不是寫回 cache 就能解決的。
--- figures
P 549 §2.2 | Global Persistent Flush 那一段 | GPF 針對斷電，哪些故障它處理不了 | GPF may not successfully flush the caches
P 557 §6.2 | 整節 | 假設 GPF 一定成功，還剩哪些錯 | The two bugs from CXL-SHM were detected
C 839 §9.8 | 第一段 | 規格對 GPF 的定義 | -
C 840 §9.8.1 | 前三段 | 誰要支援；有些設定會略過寫回 cache | -
--- explain
設計會議上有人說：「平台支援 GPF，程式就不用自己 flush 了。」這句話對不對，要看機器是怎麼壞的：

```draw 760 250 | 兩種當機。斷電而備用電力足夠時，GPF 把 cache 寫回，內容保留。主機板、CPU、電源供應器或線材故障時，GPF 可能做不完，cache 的內容消失。
box a 10 30 220 76 "① 斷電\n備用電力還夠" soft
line 230 68 286 68 arrow accent
box b 290 30 200 76 "② GPF 把 cache\n寫回" accent
line 490 68 546 68 arrow accent
text 556 62 "寫過的內容還在" start strong
text 556 84 "但工作可能只做了一半" start muted
box c 10 150 220 76 "③ 主機板、CPU、\n電源或線材故障"
line 230 188 286 188 arrow
box d 290 150 200 76 "④ GPF 可能做不完" dash
line 490 188 546 188 arrow
text 556 182 "cache 的內容消失" start strong
text 556 204 "論文處理的是這一種" start muted
caption 依論文 §2.2 的 Global Persistent Flush 一段整理。
```

① 和 ② 是 GPF 設計來處理的情況。③ 和 ④ 則不能指望它，因為 GPF 本身就需要這些零件正常工作。

論文還做了一個對照：假設 GPF 一定成功，再跑一次全部的程式。RECIPE 的 22 個錯都不再出現，CXL-SHM 的 2 個錯還在。前者和 cache 內容遺失有關；後者是恢復的過程中，又有機器當掉所造成的。

規格和論文的說法有兩個地方值得對照。CXL 4.0 把 GPF 定義成搭配持久性記憶體的機制，目標是把資料送到重新啟動後還會保留的地方，論文談的則是一般的共享 DRAM。論文說不確定會不會普遍支援 GPF；規格要求 host 和 switch 都要支援（eRCH 這種舊型的除外），但也允許某些設定略過「寫回 cache」這一步，例如電力不夠的時候。所以「支援 GPF」還不夠，要問清楚平台的設定會不會寫回 cache。
--- confuse
支援 GPF，就不必自己 flush | 只有 GPF 能順利做完的當機才有用
GPF 成功，資料結構就是完整的 | 它只保住已經寫過的內容，做到一半的操作還是一半
規格要求支援 GPF，cache 就一定會寫回 | 規格允許某些設定略過寫回 cache

=== 3
這和持久性記憶體的當機問題，差在哪裡？
--- answer
兩者都會因為 cache 沒有寫回而遺失資料，差別在「誰當掉」。持久性記憶體的程式假設整個系統一起停，重新開機後先恢復，再開始工作。CXL 共享記憶體則可能只有一台當掉，其他機器還在用同一份資料。

所以恢復要和正常的工作同時進行。恢復到一半，還可能又有一台當掉。
--- figures
P 546 §1 | 最後一段的開頭 | 一台當掉和全部當掉的差別 | partial failures in which one compute node fails
P 547 §1 | 第一段 | 恢復途中又有機器當掉 | a machine may fail while another machine is running recovery code
P 548 §2.2 | 談 key ways 的那一段 | 別台讀取會造成寫回；裝置知道哪些 cache line 遺失 | returns a poison value
C 86 §2.4.4 | 第一段 | 裝置怎麼追蹤 cache line 在誰手上 | -
--- explain
你有一個在持久性記憶體上用了好幾年的索引，當機恢復都測過了。現在要搬到 CXL 共享記憶體，讓好幾台機器一起用。原本的恢復程式可以直接拿來用嗎？

```draw 760 290 | 兩條時間軸。持久性記憶體：全部執行，全部停止，恢復，再繼續。CXL 共享記憶體：機器 A 當掉，機器 B 一邊工作一邊處理 A 留下的資料，途中機器 C 又當掉。
text 10 30 "持久性記憶體" start strong
box p1 130 44 170 46 "全部執行" soft
box p2 310 44 110 46 "① 全部停止" dash
box p3 430 44 130 46 "② 先恢復" accent
box p4 570 44 180 46 "再開始工作" soft
text 10 134 "CXL 共享記憶體" start strong
text 118 175 "A" end
box a1 130 148 170 42 "執行" soft
text 310 174 "③ A 當掉" start accent
text 118 223 "B" end
box b1 130 196 620 42 "④ 一直在工作，還要處理 A 留下的資料" accent
text 118 271 "C" end
box c1 130 244 340 42 "執行" soft
text 480 270 "⑤ 恢復途中，C 也當掉" start accent
caption 依論文 §1 整理，時間只是示意。
```

持久性記憶體有 ① 這個乾淨的分界：停下來之前是舊的世界，② 之後是新的世界。恢復程式執行的時候，沒有別人在動資料。

CXL 沒有這個分界。③ 發生時，④ 可能正好走到 A 改到一半的節點。⑤ 更麻煩，連負責恢復的程式都可能遇到另一次當機。**所以只在啟動時執行一次的恢復程式，搬過來就不夠用了。**

還有幾個差別會影響後面的方法：

| 比較 | 持久性記憶體 | CXL 共享記憶體 |
|---|---|---|
| 誰當掉 | 整個系統 | 一台或幾台，其他繼續 |
| 遺失什麼 | 所有 cache 裡沒寫回的內容 | 只有當掉的那台 |
| 什麼會造成寫回 | flush，或 cache 需要空間 | 再加上別台機器讀取（[[Q6]]） |
| 知不知道哪些遺失了 | 不知道 | 裝置有機會知道，並用 poison 回報 |

最後一列要看裝置。規格說，支援硬體一致性的裝置要追蹤每條 cache line 在哪個 host 手上，但追蹤得多細由廠商決定。CXLMC 可以模擬 poison，不過論文的評估沒有打開，因為還沒有程式是針對它設計的。
--- confuse
持久性記憶體的程式可以直接搬過來 | 恢復的時機不同，要改成能和正常工作同時進行
恢復時只要處理一台當機 | 恢復途中可能又有一台當掉
CXL 裝置一定會說出哪些資料遺失了 | 要看裝置追蹤得多細，也要看有沒有使用 poison

=== 4
程式通常錯在哪裡？為什麼測試不容易發現？
--- answer
最常見的是少了一次 flush。資料還在 cache 裡，「資料準備好了」的標記卻先寫回了。這時當機，其他機器看到標記，就會去讀一份舊的資料。

測試很難碰到，因為當機要剛好落在那一小段時間，那條 cache line 也要剛好還沒寫回。平常怎麼跑都正常，不代表沒有錯。
--- figures
P 549 §3.3 | 談 commit store 的那幾句 | 先存資料、再存標記的寫法 | commit store makes a group of prior stores
P 557 表 3 | Type of Bug 欄 | 22 個錯裡，最多的是 Missing flush | Bugs found in RECIPE
P 547 §1 | 第二段 | 過去的工具在持久性記憶體程式找到 183 個錯 | 183 crash
--- explain
A 要交一筆資料給 B：先寫 `data`，再把 `ready` 設成 1。B 看到 `ready` 是 1，才去讀 `data`。論文把 `ready` 這種寫入叫做 commit store：它一出現，前面的資料就算數。`data` 和 `ready` 在不同的 cache line。

| 步驟 | 正確的寫法 | 少一步的寫法 |
|---|---|---|
| 1 | 寫 `data` | 寫 `data` |
| 2 | flush `data`，等它完成 | （忘了） |
| 3 | 寫 `ready` | 寫 `ready` |
| 4 | flush `ready`，等它完成 | flush `ready`，等它完成 |

A 在中途當掉之後，B 可能看到下面幾種組合：

```draw 760 230 | 當機之後 B 可能看到的四種組合。資料舊而標記 0、資料新而標記 0、資料新而標記 1 都沒有問題。資料舊而標記 1 是錯的，只有少了 flush 才會發生。
box a 10 40 170 80 "① data 舊\nready 0" soft
box b 200 40 170 80 "② data 新\nready 0" soft
box c 390 40 170 80 "③ data 新\nready 1" soft
box d 580 40 170 80 "④ data 舊\nready 1" accent
text 95 146 "B 不會去讀" middle muted
text 285 146 "B 不會去讀" middle muted
text 475 146 "B 讀到正確的資料" middle muted
text 665 146 "B 讀到舊資料" middle accent
line 10 172 560 172 muted
text 285 196 "兩種寫法都可能出現" middle
line 580 172 750 172 accent
text 665 196 "少了 flush 才會出現" middle accent
caption 例子是自己舉的，寫法對應論文 §3.3 說的 commit store。
```

正確的寫法只會得到 ①、② 或 ③。少了第 2 步，`data` 什麼時候寫回就沒有人管，`ready` 卻一定會寫回，於是多了 ④。

④ 難抓的原因是它不一定會出現。只要 cache 剛好把 `data` 寫回，或當機晚了一點，結果就是 ③。**程式的錯每次都在，能不能看到卻要靠運氣**，所以需要一個工具，有系統地把當機的可能性都試過。
--- confuse
程式碼先寫 data，當機後 data 一定先在 | 執行順序不等於寫回順序，要靠 flush 和 fence
壓力測試跑很久都正常，就沒有問題 | 沒有剛好在那段時間當機，就看不到
只 flush 標記就夠了，它是最後寫的 | flush 只管那一條 cache line，不會順便寫回別條

=== 5
當機後的狀態那麼多，為什麼不用全部試？
--- answer
因為很多狀態對後面的程式沒有差別。CXLMC 不列出每一種狀態，只替每條 cache line 記住「最後一次寫回可能發生在哪一段時間」。等到真的有人讀取，才決定讀到哪個值。

全部列出來的話，數量會爆炸。論文算出：每條 cache line 有 n 次不確定的寫入，共 m 條，就有 (n+1) 的 m 次方種。舉例來說，10 條、每條 3 次，就超過一百萬種。
--- figures
P 550 §3.3 | 左欄最上面 | 狀態數量怎麼算出來 | the possible number of post-crash
P 549 §3.3 | 第一段 | 當機後的內容，只由最後一次寫回決定 | all stores to the cache line ordered before the last write
P 550 圖 2 | 紅色線段 | 一次 clflush 之後，最後一次寫回可能落在哪裡 | Figure 2. Execution of a CXL
--- explain
A 依序寫了六次，中間做過一次 `clflush`，然後當機。`x` 和 `y` 在同一條 cache line。接手的 B 會讀到什麼？

```draw 760 230 | 時間軸：y=1、x=2、clflush、y=3、x=4、y=5、x=6，然後當機。clflush 之前的寫入一定留下，之後的不一定。最後一次寫回落在 clflush 到當機之間。
line 20 70 740 70 arrow
text 60 56 "y=1" middle
text 145 56 "x=2" middle
text 250 56 "② clflush" middle accent
text 355 56 "y=3" middle
text 440 56 "x=4" middle
text 525 56 "y=5" middle
text 610 56 "x=6" middle
text 695 56 "④ 當機" middle strong
line 60 64 60 76
line 145 64 145 76
line 250 60 250 80 accent
line 355 64 355 76
line 440 64 440 76
line 525 64 525 76
line 610 64 610 76
line 695 60 695 80
text 102 28 "① 一定留下" middle
text 482 28 "③ 不一定" middle
line 250 130 690 130 arrow accent
line 250 122 250 138 accent
text 470 158 "最後一次寫回，落在這段時間裡" middle accent
text 470 182 "論文把這段範圍叫做 cache line constraint" middle muted
caption 依論文圖 2 重畫。
```

② 保證 ① 已經寫回，所以最後一次寫回不會早於 ②。④ 之後不會再寫回，所以也不會晚於 ④。中間的 ③ 可能全部留下、留下一部分，或完全沒有。

一條 cache line 是整條一起寫回的，所以只要知道最後一次寫回的時間，`x` 和 `y` 的值就都確定了：

| 最後一次寫回的時間 | 讀 y | 讀 x |
|---|---|---|
| `clflush` 到 y=3 之前 | 1 | 2 |
| y=3 到 x=4 之前 | 3 | 2 |
| x=4 到 y=5 之前 | 3 | 4 |
| y=5 到 x=6 之前 | 5 | 4 |
| x=6 到當機 | 5 | 6 |

「y 是 5、x 卻是 2」不會發生，因為寫回 y=5 的那一次，會把 x=4 一起帶回去。（這張表是照論文的規則自己推出來的。）

CXLMC 不會把五列都跑一遍。它先記住 ② 到 ④ 這段範圍。如果之後的程式只讀 `y`，需要分開試的就只有 1、3、5 三種；沒有人讀的 cache line，就不用為它多試。

這個想法不是全新的。它來自先前替持久性記憶體做的工具 Jaaru（有一位作者相同），CXLMC 把它改成適用於「只有一台當掉」的情況。
--- confuse
工具會把每一種當機狀態都跑一遍 | 只跑之後讀得出差別的
讀到 y=5，x 可能還是 2 | 兩者在同一條 cache line，會一起寫回
flush 之後的寫入一定遺失 | 不一定，cache 可能自己先寫回了
clflush 之後，整個 cache 都安全了 | 只有那一條 cache line

=== 6
另一台機器讀了資料，會改變什麼？
--- answer
會讓不確定的範圍變小。A 還活著時，B 讀到 A 剛寫的值，cache coherence 會讓那條 cache line 寫回共享記憶體。從此以後，這個值不會因為 A 當機而消失。

這是 CXL 特有的規則，持久性記憶體的工具不需要考慮。後來有論文專門研究這條規則可以省掉多少 flush，見 [[Q13]]。好幾台機器都當掉時，每一台各有自己的範圍，要分開記。
--- figures
P 550 圖 3 | 虛線和實線兩段紅線 | B 讀兩次，範圍縮小兩次 | machines A and B. Assume x and y
P 550 圖 4 | A 和 B 各自的紅線 | 兩台當機，兩個範圍 | machines A, B, and C. Assume
P 553 演算法 4 | 第 7 到 12 行 | 當掉的和活著的機器，更新的方式不同 | select a store from the output of BuildMayReadFrom
P 554 §4.6 | 第 (4) 點 | 和持久性記憶體工具的差別 | effectively persists that store
--- explain
和 [[Q5]] 一樣，A 寫六次之後當機，但這次沒有 `clflush`。B 在 A 還活著的時候讀過一次 `x`，在 A 當掉之後又讀了 `y`：

```draw 760 300 | 上面是機器 A 的六次寫入和當機。下面是機器 B：第一次在 x=2 之後讀 x，得到 2，範圍變成從 x=2 到當機。第二次在當機之後讀 y，得到 3，範圍縮小成從 y=3 到 y=5。
text 10 64 "A" start strong
line 40 70 745 70 arrow
text 80 48 "y=1" middle
text 165 48 "x=2" middle
text 335 48 "y=3" middle
text 420 48 "x=4" middle
text 505 48 "y=5" middle
text 590 48 "x=6" middle
text 650 48 "當機" middle strong
line 80 64 80 76
line 165 64 165 76
line 335 64 335 76
line 420 64 420 76
line 505 64 505 76
line 590 64 590 76
line 650 60 650 80
text 10 134 "B" start strong
line 40 140 745 140 arrow
line 250 134 250 146 accent
text 250 122 "① 讀 x，得到 2" middle accent
line 700 134 700 146 accent
text 696 122 "② 讀 y，得到 3" middle accent
text 10 206 "① 之後" start muted
line 165 200 650 200 arrow muted dash
text 408 190 "最後一次寫回的範圍" middle muted
text 10 256 "② 之後" start accent
line 335 250 501 250 arrow accent
line 335 242 335 258 accent
text 418 240 "縮小了" middle accent
text 520 256 "之後再讀 y 一定是 3，讀 x 是 2 或 4" start
caption 依論文圖 3 重畫。
```

① 的時候 A 還活著。B 讀到 2，表示這條 cache line 已經寫回，而且包含 x=2。所以 A 後來當掉，最後一次寫回也不會早於 x=2。

② 的時候 A 已經當掉，沒有人能再寫回，B 的讀取等於打開盒子看結果。讀到 3，就知道最後一次寫回在 y=3 之後、y=5 之前。**之後的讀取都要符合這個結果**，不能前一次讀到 3，下一次又變成 5。

兩次讀取的作用不同：① 改變了記憶體，② 只是讓我們知道更多。

論文的圖 4 把它推廣到兩台當機。A 寫了 x=2 和 x=4 就當掉；B 寫了 y=5、做了 `clflush`，然後也當掉。C 讀 `x` 時要看 A 的範圍，可能得到 2 或 4，或更早的值；讀 `y` 時要看 B 的範圍，一定是 5。同一條 cache line，要看是誰寫的，再決定用哪一個範圍。

對照原文時要留意：內文把 ② 之後的範圍寫成 [4, 7)，但照圖 3 的事件數下來，y=5 是第 6 個，圖上的紅線也停在 y=5，看起來應該是 [4, 6)。這是對照圖和文字得到的推論，不影響方法本身。
--- confuse
讀取不會改變任何事 | 讀到別台機器剛寫的值，會讓那條 cache line 寫回
同一台機器的另一個 thread 讀取，也會造成寫回 | 不會，它直接從自己的 cache 讀
當機後每次讀取都可能得到不同的值 | 第一次讀到什麼，之後就要一致
兩台當機，可以共用一個範圍 | 通常要分開記；兩次當機之間沒有寫回過，才會相同

=== 7
工具怎麼決定要在哪裡讓機器當掉？
--- answer
只在「當不當機，之後會讀到不同結果」的地方。這種地方有兩種：一台機器的 flush 正要生效之前，以及一台機器讀到別台還沒寫回的值的時候。

每一個地方只有兩條路：當，或不當。工具先走一條，記下來，下一次再走另一條，直到全部走完。
--- figures
P 554 演算法 5 | 第 16、17 行 | 在 flush 生效之前插入當機 | is a flush that increments a cache line constraint
P 552 演算法 3 | 第 13 到 16 行 | 讀取時，假設寫入的機器先當掉，還能讀到什麼 | read-set construction algorithm
P 553 §4.2 | BuildMayReadFrom 的說明 | 為什麼讀取時也要考慮當機 | tries to inject a failure
P 549 §3.3 | 最後一段 | 先存資料再存標記的寫法，只要試兩種執行 | only two executions are explored
--- explain
一個程式有幾萬個指令，每個指令後面都可能當機。全部試太多，隨便挑又會漏。看看 A 寫入、B 讀取的這一小段：

```draw 760 300 | 決定的過程。A 寫入之後，在 flush 生效之前有一個分岔：當機，舊值可能留著；不當機，資料寫回，不會再遺失。如果還沒 flush，B 就來讀，又有一個分岔：A 已經當掉，B 讀到較早的值；A 還活著，B 讀到新值，並且造成寫回。
box a 10 110 130 70 "A 寫入\nx=1"
line 140 130 196 70 arrow
line 140 160 196 222 arrow
box b 200 34 200 70 "① A 的 flush\n正要生效" soft
box c 200 188 200 70 "② 還沒 flush，\nB 就來讀 x" soft
line 400 56 456 36 arrow
line 400 82 456 100 arrow
box b1 460 10 290 46 "當掉：x=1 可能遺失" accent
box b2 460 78 290 46 "沒當掉：寫回，不會再遺失"
line 400 210 456 190 arrow
line 400 236 456 254 arrow
box c1 460 166 290 46 "A 先當掉：B 讀到較早的值" accent
box c2 460 234 290 46 "A 還活著：B 讀到 1，順便寫回"
caption 依論文演算法 3 和演算法 5 整理，例子是自己舉的。
```

① 是資料還可能遺失的最後一刻。flush 生效之後，這個可能就沒有了，所以要在它之前試一次當機。更早當機，遺失的內容也一樣，就不用再試。

② 是 CXL 才有的情況。B 讀到新值，同時會讓它寫回，等於把「x=1 遺失」這條路關掉。所以在讀之前，要先問：如果 A 在這之前就當掉了，B 會讀到什麼？

這樣挑出來的點很少。像 [[Q4]] 那種「先存資料、再存標記」的正確寫法，論文說只要試兩種執行：標記寫回之前當掉，以及完全沒有當掉。

論文的表 5 有一欄 #FPoints，就是每個程式有多少個這樣的點。最多的 P-CLHT 也只有四千多個。
--- confuse
工具會隨機讓機器當掉 | 它只在有差別的地方當，而且每條路都會走
每個指令後面都要試一次當機 | 結果相同的當機點，試一次就夠
只有寫入的機器才需要考慮當機 | 讀取時也要考慮寫入的那台是不是已經當掉
當機點越多，程式就越有問題 | 它大致反映有多少 flush 和跨機器的讀取，和對錯無關

=== 8
真的程式要怎麼放進去跑？
--- answer
用 LLVM 編譯時，把程式裡的記憶體讀寫、fence 和 flush 都換成呼叫 CXLMC。執行時用一個 process 代表一台機器，大家共用一塊模擬的 CXL 記憶體，由 CXLMC 決定現在輪到誰執行、誰在這裡當掉。

整個過程不需要 CXL 硬體。論文發表時，支援多台共享的硬體還買不到。
--- figures
P 549 §3 | 第一段 | 整個系統的樣子 | replaces all memory accesses
P 555 §5 | 整節 | 共用記憶體、排程、lock 怎麼做 | then passed to forked processes
P 555 §5 | 談 node stack 的那一段 | 怎麼記住走過哪些路 | node stack that represents a depth-first search
P 549 §3.1 | 第一段 | 模擬的機器長什麼樣子 | multiple x86 compute nodes sharing a single memory device
--- explain
你手上有一個 C++ 寫的共享索引，想知道它撐不撐得過當機。要做的事情是把程式交給 CXLMC，讓它一遍一遍地重跑：

```draw 760 280 | 四個步驟。C 或 C++ 程式，經過 LLVM 把記憶體操作換成呼叫，再由多個 process 執行並共用模擬的記憶體，跑完記下這次的決定，換一條路從頭再跑。
box a 10 50 150 80 "① C／C++ 程式" soft
line 160 90 196 90 arrow
box b 200 50 170 80 "② LLVM 把讀寫、\nflush、fence\n換成呼叫"
line 370 90 406 90 arrow
box c 410 50 170 80 "③ 一台機器\n一個 process" accent
line 580 90 616 90 arrow
box d 620 50 130 80 "④ 記下\n這次的決定"
line 685 130 685 200 accent
line 685 200 495 200 accent
line 495 200 495 134 arrow accent
text 590 222 "換一條路，從頭再跑" middle accent
text 295 178 "模擬的 CXL 記憶體，" middle muted
text 295 200 "所有 process 共用" middle muted
line 360 160 420 134 muted
caption 依論文 §3 和 §5 整理。
```

② 讓 CXLMC 看得到每一次讀寫，這樣才能模擬 store buffer 和 cache。③ 裡面每個 process 可以有好幾個 thread，但同一時間由排程器決定誰執行。順序固定，跑第二次才會走到一樣的地方。④ 用一個堆疊記住每個分岔選了哪一邊，下一次從最後一個還沒走完的分岔換邊。

發現 crash 或 assertion 失敗時，CXLMC 會報告並停下來。開發者修好再跑，直到沒有新的錯。

lock 有特別的處理。持有 lock 的機器當掉時，lock 會自動放開，並且提供一個 API，讓下一個拿到的人知道前一個是正常放開，還是當掉了。這個設計後來真的用得上，見 [[Q9]]。

論文附了可以重現結果的套件（Docker），作者估計全部跑完約 10 分鐘，需要約 11 GB 的空間。這一頁沒有實際跑過，後面的數據都是論文裡的。
--- confuse
要有 CXL 伺服器才能用 | 它在一般的電腦上模擬
CXLMC 分析原始碼，不用執行 | 它真的執行程式，而且會執行很多次
跑完沒有錯，執行順序也都試過了 | 一次只用一種固定的順序，見 [[Q11]]

=== 9
找到了哪些錯？
--- answer
依論文的表 3 和表 4，8 個程式裡找到 24 個錯。其中 22 個在 RECIPE 的 6 個索引結構，大多是少了 flush；另外 2 個在 CXL-SHM，它是給 CXL 用的記憶體配置器。

新發現的錯，大多不是少了 flush，而是邏輯問題：兩個欄位沒有一起更新、沒有檢查範圍，或沒想到持有 lock 的機器會當掉。
--- figures
P 557 表 3 | Type of Bug 欄，和名稱後面的 * | 錯的種類，* 是新發現的 | Bugs found in RECIPE
P 557 表 4 | 整張表 | CXL-SHM 的兩個錯 | Bugs found in CXL-SHM benchmarks
P 556 §6.1 | 從 new bugs 開始的幾段 | 每個新錯誤的原因 | We next discuss the new bugs we found
P 557 §6.2 | 整節 | 假設 GPF 一定成功，哪些錯會消失 | none of the RECIPE benchmark bugs
--- explain
看表 3 的時候，不要一列一列讀。先把「Type of Bug」歸類，再看哪些有 * 號：

```draw 760 300 | 依種類統計的長條圖。少了 flush 有 16 個，其中 1 個是新的。沒有一起更新 2 個，沒有偵測到當機 2 個，欄位對齊 1 個，沒有檢查範圍 1 個，都是新的。CXL-SHM 的恢復程式 2 個，也都是新的。
text 200 43 "① 少了 flush" end
box a 212 24 20 28 "" accent
box a2 232 24 300 28 "" soft
text 544 43 "16 個，1 個是新的" start
text 200 87 "② 沒有一起更新" end
box b 212 68 40 28 "" accent
text 264 87 "2 個，都是新的" start
text 200 131 "③ 沒有偵測到當機" end
box c 212 112 40 28 "" accent
text 264 131 "2 個，都是新的" start
text 200 175 "④ 欄位沒有對齊" end
box d 212 156 20 28 "" accent
text 244 175 "1 個，是新的" start
text 200 219 "⑤ 沒有檢查範圍" end
box e 212 200 20 28 "" accent
text 244 219 "1 個，是新的" start
text 200 263 "⑥ CXL-SHM 的恢復" end
box f 212 244 40 28 "" accent
text 264 263 "2 個，都是新的" start
text 560 150 "粗框：新發現的" start accent
text 560 174 "淡色：以前就知道的" start muted
caption 依論文表 3 和表 4 統計，分類是自己歸的。
```

① 幾乎都是以前就知道的，很多是 Jaaru 在持久性記憶體版本找到的。②到⑥ 才是這篇論文的新發現。三個最值得弄懂：

- 以為兩個欄位會一起寫回（表 3 第 12 號）。P-ART 的一種節點裡，程式 flush 了計數器，以為旁邊的 key 會跟著寫回。但節點剛好跨在兩條 cache line 上時，key 就被漏掉了。
- 拿到 lock，不代表前一個人做完了（第 22 號）。P-MassTree 走訪節點時會檢查需不需要恢復，但檢查完之後，別的機器才當掉，留下改到一半的節點。解法是用 [[Q8]] 的 lock API 判斷，再補做恢復。
- 恢復程式自己也會遇到當機（CXL-SHM 第 2 號）。監控程式一輪做到一半，另一個程式當掉，某個結構被清成 0，下一輪拿它當除數，就發生除以零。

第 22 號是論文明確說「只有部分當機才會發生」的錯。P-ART 的幾個新錯誤，論文說整個系統當機時也可能發生，Jaaru 以前沒找到，可能是因為測試的 key 比較少。

對照原文時要留意：摘要說 24 個錯裡有 7 個是新的，但表 3 有 7 個 * 號，表 4 的 2 個也有 * 號，加起來是 9 個。摘要的 7 個應該只算了 RECIPE。
--- confuse
24 個錯都是 CXL 才有的 | 很多在持久性記憶體的版本就有了
找到的錯都已經由原作者確認 | CXL-SHM 的作者確認了；論文發表時，RECIPE 的作者還沒有回覆
這些程式本來就是為 CXL 寫的 | RECIPE 是持久性記憶體的程式，作者改過才能在共享記憶體上跑
有 GPF 就不會有這些錯 | RECIPE 的 22 個不會出現，CXL-SHM 的 2 個還在

=== 10
跑一次要多久？
--- answer
依論文的表 5，最慢的 P-CLHT 約 43 秒，其他五個都不到 6 秒。時間大致跟著執行次數走。

這是作者在自己的機器上量的，這裡沒有重跑。設定也很小：2 個 process、各 2 個 thread、總共 10 個 key。找 P-ART 的新錯誤時，用到 48 到 256 個 key，那時花多久，論文沒有寫。
--- figures
P 557 表 5 | 前六列（沒有 GPF 的） | 執行次數、時間、當機點 | Performance Results for CXLMC
P 557 §6.3 | 第一段和最後一段 | 測試的設定；P-BwTree 為什麼特別多 | 2 threads each and a total of 10 keys
P 556 §6.1 | 談 P-ART 的那一段 | 找到錯時用了多少 key | 48, 50, 128, and 256 keys
P 555 表 2 | CPU 那一列 | 論文寫的測試機器 | System configuration
P 562 附錄 A.3.2 | 第一句 | 附錄寫的測試機器不同 | i9-10900K
--- explain
想把它放進每天的自動測試，第一個問題就是要等多久。表 5 的時間畫出來是這樣：

```draw 760 300 | 六個程式的執行時間長條圖：P-CLHT 42.96 秒，P-BwTree 5.08 秒，CCEH 4.31 秒，P-ART 0.22 秒，FAST_FAIR 0.13 秒，P-MassTree 0.03 秒。
text 130 43 "① P-CLHT" end
box a 142 24 430 28 "" accent
text 584 43 "42.96 秒，4128 次" start
text 130 87 "② P-BwTree" end
box b 142 68 51 28 "" soft
text 205 87 "5.08 秒，1266 次" start
text 130 131 "③ CCEH" end
box c 142 112 43 28 "" soft
text 197 131 "4.31 秒，1097 次" start
text 130 175 "P-ART" end
box d 142 156 2 28 "" soft
text 156 175 "0.22 秒，104 次" start
text 130 219 "FAST_FAIR" end
box e 142 200 1 28 "" soft
text 156 219 "0.13 秒，77 次" start
text 130 263 "P-MassTree" end
box f 142 244 1 28 "" soft
text 156 263 "0.03 秒，20 次" start
caption 依論文表 5 沒有 GPF 的六列繪製，長度依時間的比例。
```

① 的當機點最多，有 4122 個，幾乎每個點只需要執行一次。③ 也是這樣。

② 很特別。它只有 62 個當機點，卻執行了 1266 次，平均每個點約 20 次。原因是 P-BwTree 有一個回收記憶體用的編號，故意不 flush，因為讀到舊的編號也沒關係。沒有 flush，當機後可能讀到的值就很多，每一種都要試。**所以拖慢它的是沒有 flush 的寫入，不是程式的大小。** 假設 GPF 一定成功時，同一個程式就只剩 59 次。

引用這些數字之前，要知道三個限制：

- 大小不同。時間是用 10 個 key 量的，P-ART 那幾個新錯誤則是用 48、50、128 和 256 個 key 找到的。
- 機器寫得不一致。表 2 寫 Xeon E3-1245 v6，附錄寫效能是在 Intel i9-10900K 上量的。
- 沒有比較對象。論文說它是目前唯一檢查 CXL 程式的工具。CXL-SHM 的錯沒有全部修好，所以也沒有量它的時間。
--- confuse
43 秒就能檢查任何程式 | 那是 10 個 key 的小設定
程式越大就越慢 | 主要看執行次數，沒有 flush 的寫入會讓次數變多
修好錯之前也量過時間 | 表 5 是全部修好之後量的，中途發現錯會先停下來

=== 11
結果可以信到什麼程度？
--- answer
它報出來的錯，在論文的模型裡都真的會發生，不是誤報。反過來，沒有報錯不等於程式沒有問題。

它只把「當機」造成的變化試完，沒有試完 thread 的各種執行順序；而且只有程式 crash 或 assertion 失敗，才算是錯。
--- figures
P 549 §3.2 | 第一段 | 報出來的錯都可行 | soundness guarantee
P 549 §3.2 | 第二段 | 保證試完的是什麼 | for a fixed schedule
P 549 §3.1 | 整節 | 假設的機器，和沒有處理的情況 | sharing a single memory device
P 547 §2.2 | 第一段 | CXL 還沒有標準的記憶體順序模型 | there is no definite standard on the CXL memory model
--- explain
跑完 CXLMC，畫面上沒有任何錯誤。可以放心上線嗎？先看它檢查了多大的範圍：

```draw 760 290 | 三層範圍。最裡面是固定順序下的所有當機情況，會試完。中間是其他執行順序，換 seed 才會碰到一部分。最外面是模型沒有包含的情況，例如記憶體裝置故障。
box o 10 20 740 250 "" dash
text 30 48 "③ 模型以外：記憶體裝置故障、不同架構的機器混用、軟體維持一致的共享" start muted
box m 40 66 660 180 ""
text 60 94 "② 其他執行順序：換 random seed 可以多試幾種，不保證試完" start
box i 70 112 560 110 "① 一種固定的順序下，當機造成的每一類結果\n會試完" accent
caption 依論文 §3.1、§3.2 和 §2.2 整理。
```

① 是論文保證的部分。報出來的錯一定能在這個模型裡發生，同一種順序下的當機結果也不會漏。②是刻意留下的取捨，因為兩種都試完，執行次數會太多。③ 要靠別的方法。

用在自己的程式之前，可以逐項問：

| 問題 | 論文能回答的 | 還不知道的 |
|---|---|---|
| 報出來的錯是真的嗎？ | 在模型裡一定可行 | 某一款處理器上可能碰不到，但作者建議還是要修 |
| 會不會漏？ | 固定順序下的當機不會漏 | 要特定 thread 順序才出現的錯 |
| 怎樣才算錯？ | crash，或 assertion 失敗 | 資料悄悄變舊，又沒有 assertion 檢查 |
| 和真的硬體一樣嗎？ | 依 x86 的順序規則，並和 Intel 工程師討論過 | 支援共享的硬體還沒上市，規則可能有出入 |

第三列最容易被忽略。**CXLMC 只能發現程式自己會抱怨的錯**，所以 assertion 寫得越完整，它越有用。
--- confuse
沒有報錯，就證明程式正確 | 只代表這個順序、這些 assertion 下，沒有因為當機而出錯
報出來的可能是誤報 | 在模型裡都可行；特定硬體碰不到是另一回事
它也會找出一般的 race condition | 那不是它的目標，只有剛好在選到的順序裡才看得到
CXL 裝置壞掉也會測到 | 論文沒有處理整塊記憶體消失的情況

=== 12
自己寫這類程式，可以帶走什麼？
--- answer
寫入時，先寫資料並等它寫回，再寫標記。只要假設「這兩個欄位會一起寫回」，就要確認它們真的在同一條 cache line。

讀取時，不要以為恢復只在啟動時做一次。拿到 lock，先問前一個持有者是正常放開，還是當掉了。
--- figures
P 549 §3.3 | 談 commit store 的那幾句 | 先存資料、再存標記 | commit store makes a group of prior stores
P 556 §6.1 | Bug 4 和 Bug 12 的說明 | 對齊錯了，flush 就會漏掉一部分 | incorrect padding
P 556 §6.1 | Bug 22 的說明 | 恢復不能只檢查一次 | our lock API can determine
P 556 §6.1 | Bug 10 的說明 | 兩個計數欄位要一起更新 | were not incremented atomically
--- explain
明天就要開始寫一個放在 CXL 共享記憶體裡的索引，也還沒有 CXLMC 可以用。先把論文裡的錯變成寫程式時的習慣：

```draw 760 270 | 寫入端四步：寫資料、flush 資料、寫標記、flush 標記。讀取端：拿到 lock，問前一個持有者是否當掉，是就先修復，不是就直接使用。
text 10 30 "寫入的機器" start strong
box a 10 44 160 54 "① 寫資料" soft
line 170 71 200 71 arrow
box b 204 44 160 54 "② flush，等完成" accent
line 364 71 394 71 arrow
box c 398 44 160 54 "③ 寫標記" soft
line 558 71 588 71 arrow
box d 592 44 158 54 "④ flush，等完成" accent
text 10 150 "接手的機器" start strong
box e 10 176 160 54 "⑤ 拿到 lock"
line 170 203 200 203 arrow
box f 204 176 200 54 "⑥ 前一個持有者\n當掉了？" accent
line 404 190 446 164 arrow
line 404 216 446 242 arrow
box g 450 138 300 46 "是：先修復，再使用"
box h 450 220 300 46 "不是：直接使用"
caption 依論文 §3.3 和 §6.1 的例子整理，不是論文列出的步驟。
```

②不能省，這是 24 個錯裡最多的一種。④ 也不能省，否則別的機器當下看得到標記，A 當掉之後標記卻可能消失。⑥ 是從單機搬到多台共享時，最容易忘記的一步。

檢查程式碼時，可以照這幾點找：

- 每個「寫了就算數」的標記前面，它保護的資料都 flush 了嗎？
- 用一次 flush 帶走好幾個欄位的地方，這些欄位一定在同一條 cache line 嗎？配置的位址有沒有對齊？
- 需要一起改變的兩個欄位，會不會只有一個寫回？能不能合成一次寫入？
- 恢復程式只在啟動時執行嗎？它執行到一半，又有一台當掉會怎樣？
- 有沒有寫 assertion，讓讀到錯誤資料的時候會停下來？

這一題是從論文的錯誤整理出來的建議，不是論文的結論。
--- confuse
每次寫入後面都加 flush 就對了 | 順序也要對，資料要在標記之前寫回
結構宣告時對齊，就不會跨 cache line | 還要看配置到的位址，以及中間的 padding
lock 會自動放開，所以當機不用處理 | 放開之後，被保護的資料可能只改了一半

=== 13
還有哪些類似的研究？各自關注什麼？
--- answer
可以分成五個方向：找錯的工具、預防錯誤的方法、當機的規則、撐得過當機的系統，以及硬體和協定本身。CXLMC 屬於第一個，方法來自持久性記憶體的工具 Jaaru。

CXLMC 的團隊近兩年往兩邊走：一邊把檢查範圍擴大到「硬體不保證一致」的記憶體；另一邊不靠找錯，改由編譯器或語言保證不會少 flush。
--- figures
P 558 §7 | 從 Most closely related 開始的一段 | 哪些工具和 CXLMC 最像 | Most closely related to CXLMC is the body of work
P 558 §7 | 談 CXL0 和 CXL.cache 的那幾句 | 研究 CXL 正確性的論文還很少 | work that focuses on correctness has been scarce
P 554 §4.6 | 整節 | CXLMC 自己說和 Jaaru 差在哪裡 | generalizes Jaaru
--- explain
讀完這篇，想再找幾篇來讀，搜尋「CXL」卻出現幾百篇，大部分在談效能。先弄清楚各個方向和 CXLMC 的關係，比較容易挑：

```draw 760 330 | CXLMC 在中間，周圍是五個研究方向。找錯的工具提供方法，當機的規則是它依據的前提，硬體和協定是它假設正確的部分，撐得過當機的系統是它檢查的對象，預防錯誤則是另一種做法。
box a 10 20 230 66 "① 找錯的工具\n方法從這裡來" soft
box b 520 20 230 66 "② 預防錯誤\n另一種做法"
box m 270 126 220 74 "CXLMC\n找出當機造成的錯" accent
box c 10 240 230 66 "③ 當機的規則\n它依據的前提" soft
box h 270 250 220 66 "⑤ 硬體和協定\n它假設這裡是對的" soft
box d 520 240 230 66 "④ 撐得過當機的系統\n它檢查的對象"
line 220 90 290 122 arrow
line 540 90 470 122 dash
line 220 236 290 204 arrow
line 380 246 380 204 arrow
line 470 204 540 236 arrow
caption 依各篇論文的摘要自己分類。
```

下面的「來源」欄，「引用」表示 CXLMC 的參考文獻裡就有，「延伸」是另外找到的。標「預印本」的還沒看到正式發表的版本。

#### ① 找錯的工具

| 論文 | 主題 | 關注的重點 | 來源 |
|---|---|---|---|
| [Yat](https://www.usenix.org/conference/atc14/technical-sessions/presentation/lantz)，2014 | 測試持久性記憶體的軟體 | 把當機後的狀態全部列出來檢查，很徹底但數量太多 | 引用 |
| [XFDetector](https://doi.org/10.1145/3373376.3378452)，2020 | 持久性記憶體程式的錯 | 同時看當機前和恢復後兩段，找出兩段配合不起來的錯 | 引用 |
| [Jaaru](https://doi.org/10.1145/3445814.3446735)，2021 | 持久性記憶體的 model checking | 等到讀取時才決定值，不用列出所有狀態；CXLMC 的前身 | 引用 |
| [Witcher](https://doi.org/10.1145/3477132.3483556)，2021 | 持久性的 key-value store | 自動推測「怎樣才算正確」，不用人寫檢查條件 | 引用 |
| [Yashme](https://doi.org/10.1145/3503222.3507766)，2022 | 只寫回一半的資料 | 編譯器最佳化讓一次寫入不再完整，當機後只留下一部分 | 引用 |
| [PSan](https://doi.org/10.1145/3519939.3523723)，2022 | 少了 flush 的錯 | 不必等程式 crash，用 robustness 這個條件直接判斷有沒有少 flush | 引用 |
| [LEGOLAS](https://www.usenix.org/conference/nsdi24/presentation/wu-haoze)，2024 | 分散式系統的部分當機 | 在訊息傳遞的系統裡注入故障，沒有共享記憶體和 cache 的問題 | 引用 |
| [HawkSet](https://doi.org/10.1145/3689031.3717477)，2025 | 多個 thread 同時寫持久性記憶體 | 要特定執行順序才出現的錯，正好是 CXLMC 不處理的部分 | 延伸 |
| [SMMOCC](https://escholarship.org/uc/item/4jm8k39r)，2026 | CXL 共享記憶體的 model checking | CXLMC 第二作者的博士論文；加入由軟體維持一致的記憶體 | 延伸 |

#### ② 預防錯誤

| 論文 | 主題 | 關注的重點 | 來源 |
|---|---|---|---|
| [PMRobust](https://arxiv.org/abs/2509.19459)，2025 | 自動加上 flush 和 fence | 由編譯器分析並補上，目標是完全沒有少 flush 的錯；和 CXLMC 同一個團隊 | 延伸 |
| [CrashLang](https://doi.org/10.1145/3763077)，2025 | 保證當機後仍然正確的語言 | 通過型別檢查的程式，就保證撐得過當機；也和 CXLMC 同一個團隊 | 延伸 |
| [PMVerify](https://doi.org/10.1145/3669940.3707269)，2025 | 自動證明 robustness | 用求解器檢查所有的執行和狀態，不靠測試案例 | 延伸 |
| [Pinvice](https://arxiv.org/abs/2612.23928)，2026，預印本 | 自動證明多 thread 的持久性程式 | 自動找出證明需要的條件，不用人寫 | 延伸 |

#### ③ 當機的規則

| 論文 | 主題 | 關注的重點 | 來源 |
|---|---|---|---|
| [x86 持久性語意](https://doi.org/10.1145/3371079)，2020 | Intel x86 的寫入和 flush 順序 | 用數學定義哪些順序會保留；CXLMC 的記憶體規則以它為基礎 | 引用 |
| [Barely Distributed and Almost Persistent](https://arxiv.org/abs/2405.19626)，2024，預印本 | CXL 共享記憶體有哪些故障 | 分成資料故障和 process 故障，並比較持久性記憶體的解法能不能用 | 引用 |
| [CXL0](https://doi.org/10.1145/3779212.3790121)，2026 | 給 CXL 用的程式模型 | 定義讀寫的意義，並提供方法，把一般的並行演算法改成撐得過部分當機 | 引用 |
| [Coherence Writes Back What Surviving Hosts See](https://arxiv.org/abs/2611.29335)，2026，預印本 | 哪些 flush 真的需要 | 活著的機器看過的資料一定已經寫回（[[Q6]] 的規則），所以只需要維持順序的 flush；前提是當掉的機器上的使用者也一起消失 | 延伸 |

#### ④ 撐得過當機的系統

| 論文 | 主題 | 關注的重點 | 來源 |
|---|---|---|---|
| [RECIPE](https://doi.org/10.1145/3341301.3359635)，2019 | 把記憶體索引改成持久性的版本 | 哪些索引只要小改就撐得過當機；CXLMC 的主要測試對象 | 引用 |
| [CXL-SHM](https://doi.org/10.1145/3600006.3613135)，2023 | 共享記憶體的配置和回收 | 有機器當掉也不會漏掉或重複釋放；CXLMC 在它裡面找到 2 個錯 | 引用 |
| [Lupin](https://doi.org/10.1145/3698783.3699377)，2024 | 容忍部分當機的系統軟體 | 修改 kernel 並提供函式庫，讓程式一邊服務一邊恢復 | 引用 |
| [Tigon](https://www.usenix.org/conference/osdi25/presentation/huang-yibo)，2025 | 用 CXL 同步的分散式資料庫 | 以效能為主：用共享記憶體的原子操作代替網路訊息 | 引用 |
| [部分一致的 CXL 索引](https://arxiv.org/abs/2511.06460)，2025，預印本 | 只有部分機器之間有硬體一致性 | 怎麼改寫現有的索引，才會正確又快 | 延伸 |
| [cxlalloc](https://doi.org/10.1145/3779212.3790149)，2026 | CXL 的記憶體配置器 | 裝置不一定支援硬體一致性時，怎麼同步、怎麼從當機恢復 | 延伸 |
| [AEP](https://doi.org/10.1145/3767295.3803602)，2026 | 保護不能中斷的操作 | 由 kernel 延後結束程式，讓關鍵的操作先做完 | 延伸 |

#### ⑤ 硬體和協定

| 論文 | 主題 | 關注的重點 | 來源 |
|---|---|---|---|
| [Formalising CXL Cache Coherence](https://doi.org/10.1145/3676641.3715999)，2025 | 證明 CXL.cache 協定正確 | 把規格寫成可以證明的模型，找出規格不清楚或不準確的地方 | 引用 |
| [vCXLGen](https://doi.org/10.1145/3779212.3790245)，2026 | 連接不同架構的機器 | 自動產生並驗證轉接的硬體，讓不同的一致性規則能一起運作 | 延伸 |
| [DIKTAMO](https://arxiv.org/abs/2602.08271)，2026，預印本 | 讓硬體直接撐過機器當機 | 寫入時同時送給其他節點留紀錄，當機後用紀錄恢復；代價是變慢 | 延伸 |

只想再讀一兩篇的話，可以這樣選：

- 想懂方法怎麼來的：Jaaru。
- 想先把故障的種類弄清楚：Barely Distributed and Almost Persistent。
- 想知道最近的進展：Coherence Writes Back What Surviving Hosts See 和 SMMOCC。前者說有些 flush 可以省，**和「每次都 flush 才安全」的直覺不同**，適合和 [[Q4]]、[[Q6]] 對照著讀。

整理的方式和限制：2026 年 12 月 20 日查了 CXLMC 的參考文獻、引用它和相關論文的清單、arXiv，以及網路搜尋。除了 CXLMC，其他論文只讀了摘要，沒有讀全文，所以表裡寫的是它們自己說的重點，沒有評斷做得好不好。SMMOCC 只看到搜尋結果裡的摘要片段，LEGOLAS 和 x86 持久性語意主要依 CXLMC 的描述。這不是完整的文獻回顧。
--- confuse
這些工具可以互相取代 | 找的錯不同：有的找少 flush，有的找執行順序的錯，有的檢查硬體協定
Intel 的持久性記憶體 Optane 停產了，這些研究就沒用了 | 方法可以搬到 CXL，CXLMC 就是一個例子
證明過協定正確，程式就不會錯 | 協定正確，程式還是可能少了 flush
預印本和正式發表的論文一樣可靠 | 預印本還沒有經過審查，結論要保留一點
