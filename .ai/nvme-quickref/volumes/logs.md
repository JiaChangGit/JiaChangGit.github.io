slug: logs
zh: 健康、事件與診斷紀錄
en: Health, Events and Diagnostic Logs
intro-zh: log 裡的數字有三種：現在的狀態、從出廠累計到現在的數量，以及某個時間留下的快照。這一冊練習先分清楚是哪一種，再決定能說什麼。
intro-en: A number in a log is one of three things: a present state, a count since manufacture, or a snapshot taken at some time. This volume practises telling them apart before drawing a conclusion.

=== logs-01
zh: Percentage Used 超過 100，是不是已經不能用了？
en: Percentage Used is over 100. Is the drive finished?
--- zh
不是。它是壽命的估計，規格允許超過 100。能不能用，要看其他欄位和實際的讀寫。

在 Figure 213 裡把三種資訊分開看：Critical Warning 是現在的警告，Available Spare 是剩下的備用空間，Percentage Used 是估計用掉多少壽命。

不要把它們合成一個健康分數，原因會不見。
--- en
No. It is an estimate of wear, and the specification lets it pass 100. Whether the drive works is told by other fields and by actual I/O.

Keep three things in Figure 213 apart: Critical Warning is a present warning, Available Spare is the spare capacity left, and Percentage Used is the estimated wear.

Merged into one health score, the reason disappears.
--- figures
B213 221 | Critical Warning | 現在有哪些警告，每個 bit 是不同的原因
B213 221 | Available Spare、Available Spare Threshold | 備用空間剩多少、低於多少要警告
B213 221 | Percentage Used | 估計的壽命，可以超過 100
B213 223 | Media and Data Integrity Errors | 有沒有真的發生過救不回來的錯誤
--- explain
監控畫面一個大大的紅字，寫著 120%。值班的人要決定今晚要不要換碟：

```draw 760 250 | 把一份 SMART 拆成四個問題。現在有沒有警告，備用空間夠不夠，壽命估計用了多少，有沒有發生過資料錯誤。每個問題看不同的欄位。
box a 10 40 175 100 "① 現在有警告嗎？\nCritical Warning" accent
box b 200 40 175 100 "② 備用空間\n還夠嗎？\nAvailable Spare" soft
box c 390 40 175 100 "③ 壽命用了多少？\nPercentage Used" soft
box d 580 40 170 100 "④ 出過錯嗎？\nMedia Errors" soft
text 97 170 "今晚要處理" middle accent
text 287 170 "和門檻比" middle muted
text 477 170 "安排更換的時間" middle muted
text 665 170 "看有沒有增加" middle muted
caption 依 Base 2.4 Figure 213 整理。
```

先看 ①。它每個 bit 代表一種原因，例如備用空間太少、溫度超出範圍。有設定，再去看對應的細節。

② 要和旁邊的門檻一起讀，單獨一個數字沒有意義。③ 只適合用來安排更換的時間，超過 100 表示用得比預估的壽命久，不表示壞了。

**這張圖沒有一個欄位能直接回答「還能不能用」**，要把四個答案和實際的讀寫放在一起判斷。觀念見 [[Q196]] 和 [[Q197]]。
--- confuse
120% 表示壞了 | 是超過預估的壽命
Critical Warning 是一個等級 | 它的每個 bit 是不同的原因
Available Spare 低就一定會失敗 | 要和門檻比，它是提醒

=== logs-02
zh: Data Units Written 的差值，能算出精確的寫入量嗎？
en: Does the difference in Data Units Written give the exact amount written?
--- zh
不能，只能知道大概。它以一大塊為單位，而且會進位，所以前後兩次各有一點誤差。

Figure 213 說明它的單位，也說明怎麼取整。想知道某一筆命令寫了多少，要看命令的 NLB 和 LBA 的大小。

它是 Host 寫了多少，不是 NAND 實際寫了多少。
--- en
No, only roughly. It counts in large units and rounds up, so each of the two readings carries a small error.

Figure 213 gives the unit and the rounding. For one command, use its NLB and the LBA size instead.

It is what the host wrote, not what was written to the NAND.
--- figures
B213 222 | Data Units Written | 單位是什麼、怎麼取整
B213 223 | Host Write Commands | 同一段時間有幾筆寫入命令
N71 | NLB | 一筆寫入有多長
N125 | LBADS | 一個 LBA 有多大
--- explain
監控程式每分鐘讀一次 SMART，用差值畫出寫入速度。流量小的時候，圖形不是 0 就是突然跳一格：

```draw 760 240 | 上面是實際寫入量，平滑增加。下面是 Data Units Written，像樓梯一樣，累積到一個單位才跳一格。兩次讀取的差值，可能比實際多一格或少一格。
text 10 60 "① 實際寫入" start strong
line 140 96 740 30 accent
text 10 160 "② 欄位的值" start strong
line 140 190 290 190
line 290 190 290 166
line 290 166 440 166
line 440 166 440 142
line 440 142 590 142
line 590 142 590 118
line 590 118 740 118
line 260 20 260 206 dash muted
line 610 20 610 206 dash muted
text 260 226 "第一次讀" middle muted
text 610 226 "第二次讀" middle muted
caption 依 Base 2.4 Figure 213 的 Data Units Written 說明繪製，比例只是示意。
```

① 是慢慢增加的，② 卻是一格一格跳。兩次讀取剛好落在跳動的前後，差值就會多算或少算一格。讀取的間隔拉長，誤差占的比例就變小。

拿差值除以 Host Write Commands 的差值，可以得到平均大小，但這也只是估計，看不出每一筆有多大。

要精確的數字，就看命令本身：NLB 乘上 LBA 的大小。寫入 NAND 的量還包含 controller 自己搬動的資料，不在這兩個欄位裡。怎麼用 SMART 看忙不忙，見 [[Q198]]。
--- confuse
單位是 byte 或 LBA | 是更大的單位，看欄位的說明
差值就是精確的寫入量 | 兩次讀取都經過取整
它等於 NAND 的寫入量 | 只算 Host 寫的

=== logs-03
zh: 讀 SMART 時填了 NSID，就會得到那個 namespace 的資料嗎？
en: Does naming an NSID return the SMART data of that namespace?
--- zh
不會。這一版規格的 SMART 沒有任何 namespace 專屬的內容。controller 就算接受 NSID，讀到的也和整個 controller 的一樣。

能不能填 NSID，看 Figure 338 的 LPA；讀到的是誰的資料，看 §5.2.13.1.3 表格前面的說明。

把它複製給每個 namespace 再加起來，同一份量就會重複計算。
--- en
No. This revision defines nothing in SMART that is specific to a namespace. Even a controller that accepts an NSID returns the same data as for the whole controller.

Whether an NSID may be given is in LPA of Figure 338. Whose data is returned is explained in §5.2.13.1.3, before the table.

Copying it to every namespace and adding it up counts the same amount several times.
--- figures
B338 355-356 | LPA 的 SMARTS | 可不可以填某個 namespace 的 NSID
B §5.2.13.1.3 220 | 表格前面的說明 | 不支援時填了會怎樣；支援時內容為什麼還是一樣
B225 | 整張表 | 想要分得比較細，可以看 Endurance Group 的統計
--- explain
報表上四個 namespace 的寫入量一模一樣，加起來是實際的四倍。程式每次都填了不同的 NSID，也都成功：

```draw 760 260 | 填了 namespace 的 NSID 之後的兩種結果。LPA 的 SMARTS 為 0，命令被拒絕。為 1，命令成功，但內容和整個 controller 的一樣。想要分得細，改讀 Endurance Group 的 log。
box a 10 80 180 80 "① LPA 的 SMARTS\n接受 NSID 嗎？" accent
line 190 100 256 58 arrow
line 190 140 256 182 arrow
box b 260 26 220 64 "不接受：命令失敗\nInvalid Field in Command"
box c 260 150 220 64 "② 接受：命令成功" soft
line 480 182 526 182 arrow
box d 530 150 220 64 "③ 內容和整個\ncontroller 一樣" accent
text 640 46 "想分得細一點：" middle muted
text 640 68 "改讀 Endurance Group" middle muted
caption 依 Base 2.4 §5.2.13.1.3 和 Figure 338 整理。
```

程式走的是 ②，每次都成功，所以沒有人懷疑。問題在 ③：規格在表格前面用一句話說明，這一版沒有定義 namespace 專屬的資訊。**只看 Figure 213 的表格，不會看到這句話。**

這是讀圖表的一個習慣：表格前面的幾段，常常寫著「什麼時候適用」和「說的是誰」，不要直接跳到表格。

想要比整體更細，可以讀 Endurance Group 的統計。它是一整組的數字，裡面可能有好幾個 namespace，一樣不能當成單一 namespace 的。怎麼指定對象，見 [[Q74]]；兩份資料的差別，見 [[Q260]]。
--- confuse
命令成功，就是那個 namespace 的資料 | 內容和整個 controller 的一樣
LPA 說支援，就有各自的統計 | 只表示可以填 NSID
Endurance Group 的數字就是 namespace 的 | 一組裡可能有好幾個

=== logs-04
zh: 兩個 namespace 都發出警告，是兩個問題還是同一個？
en: Two namespaces raise a warning. Is it two problems or one?
--- zh
看它們是不是在同一個 Endurance Group。在同一組，警告就只有一個來源。

先從 Identify 讀每個 namespace 的 ENDGID，再用這個編號去讀 Endurance Group 的 log。編號填在 LSI，不是 NSID。

把 NSID 填到 LSI，會讀到另一組的資料。
--- en
See whether they belong to the same Endurance Group. If so, there is one source.

Read ENDGID of each namespace from Identify, then the Endurance Group log with that number. The number goes into LSI, not NSID.

An NSID in LSI returns the data of another group.
--- figures
N123 92 | ENDGID | 這個 namespace 在哪一組
B205 | LSI | 讀 log 時，用它指定哪一組
B225 238 | Critical Warning、Percentage Used | 那一組的狀況
--- explain
系統在半夜送出兩封警告信，分別說兩個 namespace 的壽命快到了。要準備換兩顆，還是一顆？

```draw 760 250 | 兩個 namespace 的 ENDGID 相同，指到同一個 Endurance Group，所以警告只有一個來源。讀 log 時，把 ENDGID 填到 LSI。
box a 10 30 200 60 "① namespace 2\nENDGID 是 3" soft
box b 10 130 200 60 "① namespace 9\nENDGID 是 3" soft
line 210 60 296 100 arrow
line 210 160 296 120 arrow
box c 300 76 200 70 "② LSI 填 3，\n讀一次 log"
line 500 111 546 111 arrow
box d 550 76 200 70 "③ 第 3 組的警告\n只有一個來源" accent
text 400 214 "兩封信說的是同一件事" middle accent
caption 編號是舉例，依 Figure 123、Figure 205 和 Figure 225 整理。
```

① 的 ENDGID 相同，就知道背後是同一組媒體。報告應該寫「第 3 組有警告，影響兩個 namespace」，不是兩個故障。

② 最容易填錯。LSI 在不同的 log 有不同的用途，在這份 log 是組的編號。填成 NSID，命令可能成功，讀到的卻是別組。

③ 的結果也不能推到其他組。想知道別組好不好，要各自去讀。分組的觀念見 [[Q256]]，收到通知的方式見 [[Q261]]。
--- confuse
兩個警告就是兩個故障 | 先看是不是同一組
LSI 要填 NSID | 在這份 log 要填 Endurance Group 的編號
一組有警告，整顆都有問題 | 每一組分開看

=== logs-05
zh: 自我測試沒有在跑，畫面為什麼還有進度和故障位置？
en: No self-test is running. Why are a progress and a failing LBA still shown?
--- zh
因為那些欄位現在沒有意義，畫面不該顯示它們。有沒有在跑、結果有沒有效，要先看控制它們的欄位。

進度要先看 Figure 218 的目前動作；故障位置要先看 Figure 219 的有效位元，還有結果代碼。

欄位裡是 0，也可能只是沒有填，不代表 LBA 0 壞了。
--- en
Because those fields mean nothing at the moment and should not be shown. Other fields say whether a test is running and whether a result is valid.

For the progress, read the current operation in Figure 218 first. For the failing LBA, read the valid bits and the result code in Figure 219.

A 0 may simply be unfilled. It does not mean that LBA 0 is bad.
--- figures
B218 | 目前的動作、完成的百分比 | 沒有在跑的時候，百分比沒有意義
B219 231 | DSTR | 最近一次的結果：通過、失敗，還是被中止
B219 231 | VDINFO | 後面哪些欄位有效
B219 232 | FLBA | 失敗的位置，要有效才能看
--- explain
工具同時顯示「測試卡在 45%」和「LBA 0 故障」，客戶要求換貨。打開原始資料，兩句都是錯的：

```draw 760 260 | 兩組先後關係。左邊，先看目前動作，有在跑才看進度。右邊，先看結果代碼，再看有效位元，有效才看故障位置。
text 10 28 "進度" start strong
box a 10 40 160 70 "① 目前的動作\n有在跑嗎？" accent
line 170 75 206 75 arrow
box b 210 40 150 70 "完成百分比" soft
text 92 138 "沒有在跑：不要看" middle muted
text 400 28 "結果" start strong
box c 400 40 160 70 "② DSTR\n是失敗嗎？" accent
line 480 110 480 146 arrow
box d 400 150 160 70 "③ VDINFO\n位置有效嗎？" accent
line 560 185 596 185 arrow
box e 600 150 150 70 "FLBA" soft
text 576 72 "被中止：不是失敗" start muted
text 480 246 "無效：不要看" middle muted
caption 依 Base 2.4 Figure 218 和 Figure 219 整理。
```

① 說沒有在跑，百分比就是上一次留下來的，不是卡住。

② 的結果代碼有好幾種。被重設或被 Host 中止，都不是 0，但也不是測試失敗。把「不是 0」全部當成失敗，就會多出一堆假的故障。

③ 說 FLBA 無效，裡面的 0 就只是空的。NSID 和 Status 也各有自己的有效位元，要一個一個看。**讀這種圖，永遠先找「這個欄位什麼時候有效」。** 觀念見 [[Q152]]、[[Q153]] 和 [[Q155]]。
--- confuse
百分比停住，就是測試卡住了 | 先看有沒有在跑
結果不是 0，就是失敗 | 可能是被中止
FLBA 是 0，表示 LBA 0 壞了 | 要先看有效位元

=== logs-06
zh: Telemetry 分段讀完，怎麼知道是同一次的資料？
en: Telemetry was read in parts. How can one tell they belong together?
--- zh
比對開頭的世代編號。讀之前記下來，讀完再看一次，一樣才能當成同一份。

編號和各區的範圍都在 Figure 223 的開頭。分段讀的時候，還要注意 RAE，不要在中途讓 controller 以為你已經讀完。

編號變了，就全部重讀，不要只換掉後面幾段。
--- en
Compare the generation number in the header. Note it before reading and check it again afterwards. Only if it is unchanged do the parts belong together.

The number and the extent of each area are in the header in Figure 223. While reading in parts, mind RAE, so that the controller does not think you are done.

If the number changed, read everything again and do not replace only the last parts.
--- figures
B223 237 | Data Generation Number | 這份資料是第幾次產生的
B223 237 | Data Available | 有沒有資料可以讀
B223 | 各個 Data Area 的最後一塊 | 每一區到哪裡為止
B204 | RAE | 讀完之後，要不要保留這個事件
--- explain
收集工具分十段讀完，交給廠商分析，廠商回覆「內容前後對不上」。每一段都讀取成功，問題在哪裡？

```draw 760 250 | 讀取的過程。先讀開頭，記下世代編號；再分段讀資料；最後重讀開頭，比較編號。相同才是同一份，不同就要從頭再讀。
box a 10 50 160 80 "① 讀開頭\n記下世代編號" accent
line 170 90 196 90 arrow
box b 200 50 220 80 "② 分段讀資料\n保留事件（RAE）" soft
line 420 90 446 90 arrow
box c 450 50 140 80 "③ 再讀開頭\n編號一樣嗎？" accent
line 590 90 616 90 arrow
box d 620 50 130 80 "一樣：\n是同一份" soft
line 520 130 520 180
line 520 180 90 180
line 90 180 90 134 arrow
text 305 204 "不一樣：中途換了新的，全部重讀" middle accent
caption 依 Base 2.4 Figure 223 整理。
```

十段之間，controller 可能又產生一份新的。前幾段是舊的，後幾段是新的，每一段都成功，合起來卻是兩次的內容。

② 的範圍從開頭的「最後一塊」算出來。各個區域是累積的，後面的區包含前面的區。所以要收多少，先決定收到哪一區，見 [[Q344]]。

RAE 決定讀完一段之後，事件算不算處理過。太早算處理過，controller 就可以換成新的內容。讀到一半改變的觀念見 [[Q77]]。
--- confuse
每一段都讀成功，合起來就是對的 | 要比對世代編號
編號變了，只要重讀後面幾段 | 全部都要重讀
內容可以照規格逐項解碼 | 規格只定義開頭，資料由廠商決定

=== logs-07
zh: Persistent Event Log 的第二筆，為什麼總是對不準？
en: Why is the second entry of the Persistent Event Log always misplaced?
--- zh
每一筆的長度不一樣，要用這一筆的開頭算出下一筆在哪裡。開頭有多長、內容有多長，分別是兩個欄位。

看 Figure 234 的 EHL 和 EL。EL 已經包含廠商資料（VSIL），不要再加一次。整份的開頭和總長度看 Figure 233。

讀之前還要先建立 context，動作在 Figure 232。
--- en
The entries differ in length, so each header tells where the next entry starts. The length of the header and the length of the content are two fields.

They are EHL and EL in Figure 234. EL already includes the vendor part, VSIL, which must not be added again. The log header and its total length are in Figure 233.

A context has to be established before reading, with the actions in Figure 232.
--- figures
B232 | ACT | 建立、讀取和釋放 context 的動作
B233 247 | TLL、TNEV | 整份多長、總共幾筆
B234 249 | EHL | 這一筆的開頭有多長
B234 250 | EL、VSIL | 內容多長；其中多少是廠商資料
--- explain
解析器的第一筆都正確，從第二筆開始全是亂碼。換另一顆碟，又變成第三筆才壞：

```draw 760 250 | 一筆事件的組成。開頭長度由 EHL 決定；後面的內容長度是 EL，裡面依序是廠商資料和事件內容。開頭加上內容，就是下一筆的起點。
box a 10 60 200 60 "① 這一筆的開頭" soft
box b 210 60 130 60 "② 廠商資料" dash
box c 340 60 220 60 "③ 事件內容" accent
box d 580 60 170 60 "下一筆的開頭" soft
line 10 146 206 146 arrow muted
text 110 170 "由 EHL 決定" middle muted
line 210 146 556 146 arrow accent
text 385 170 "EL：包含 ② 和 ③" middle accent
text 275 46 "長度是 VSIL" middle muted
text 380 220 "開頭 + EL = 下一筆的起點，不要再加 VSIL" middle
caption 依 Base 2.4 Figure 234 整理。
```

換了碟就壞在不同的地方，是因為 ② 有的有、有的沒有。把 ② 多加一次，只有遇到有廠商資料的那一筆才會錯位。

EHL 記的不是整個開頭的長度，它沒有算最前面的幾個 byte，要照 Figure 234 的說明加回去。

走訪的時候，每一筆都要檢查有沒有超過 TLL。**錯位之後讀到的種類和長度，看起來也可能像正常的數字**，所以要靠總長度和筆數確認。怎麼確定讀完整，見 [[Q213]]；Command Sequence Error 見 [[Q206]]。
--- confuse
每一筆一樣長 | 要用這一筆的開頭算
EL 再加上 VSIL，才是全部 | EL 已經包含 VSIL
EHL 就是整個開頭的長度 | 沒有包含最前面幾個 byte
只要能讀到，就不用管 context | 要先建立，讀完要釋放

=== figures
B221 | Host 要求產生的 Telemetry 的開頭：各區到哪裡為止、是第幾次產生。和 controller 自己產生的那一份對照著看。 | The header of host-initiated telemetry: where each area ends and which generation it is. Compare it with the controller-initiated one.
B236 | 事件種類的對照表，每一種指到自己的內容格式。 | The list of event types, each pointing to the format of its content.
P75 | 眼圖量測的開頭：有沒有量完、總共幾筆。 | The header of the eye opening measurement: whether it is finished and how many descriptors follow.
P76 | 一個 lane 的眼圖結果：有沒有成功、眼睛的四個邊在哪裡。 | The result of one lane: whether the measurement succeeded and where the four edges of the eye are.
B208 | 讀 log 的起點用 byte 還是用第幾筆，以及屬於哪個 command set。分段讀的方法見 [[command-05]]。 | Whether the start of a log read is a byte position or an index, and which command set it belongs to. See [[command-05]].
B211 | 每一份 log 有沒有支援、起點能不能用第幾筆。用法見 [[identify-07]]。 | Whether each log page is supported and whether its start may be an index. See [[identify-07]].
B212 | 一筆錯誤紀錄：哪一個命令、錯在哪個 byte 和 bit。用法見 [[command-02]]。 | One error entry: which command, and which byte and bit were wrong. See [[command-02]].
B217 | 每個命令有沒有支援、執行後可能影響什麼。用法見 [[command-06]]。 | Whether each command is supported and what it may affect. See [[command-06]].
