slug: memory
zh: HMB、CMB 與 PMR：記憶體借來借去
en: HMB, CMB and PMR: memory lent in both directions
intro-zh: 命令、資料和 queue 通常放在 Host 的記憶體。NVMe 另外有三種選配的安排，有的讓 controller 借用 Host 的記憶體，有的讓 Host 使用 controller 的記憶體。這一冊每題用一張主圖說明，文字照著圖上的編號走。
intro-en: Commands, data and queues usually live in host memory. NVMe adds three optional arrangements. One lets the controller borrow host memory, and the others let the host use memory on the controller. Each question here is told by one main figure, and the text follows its numbers.

=== 223 236
zh: HMB、CMB 和 PMR，到底是誰的記憶體、給誰用？
en: HMB, CMB and PMR: whose memory is it, and who uses it?
--- zh
HMB 是 Host 的記憶體，借給 controller 獨用。CMB 和 PMR 都在 controller 這一邊，開放給 Host 和命令使用，差別是 PMR 斷電後內容還在。

會有三種，是因為要解決的問題不同。HMB 補 controller 的記憶體不足，CMB 減少來回搬運，PMR 提供斷電也不會消失的記憶體。

名稱的第一個字就是線索。H 是 Host 的，C 是 controller 的，P 是 persistent，也就是會保留。
--- en
HMB is host memory lent to the controller for its own use. CMB and PMR are on the controller side and open to the host and its commands. The difference is that PMR keeps its contents without power.

There are three because the problems differ. HMB helps a controller with little memory, CMB saves trips back and forth, and PMR offers memory that survives a power loss.

The first letter is the clue. H belongs to the host, C to the controller, and P means persistent.
--- answer
HMB 是 Host 的記憶體，借給 controller 獨用。CMB 和 PMR 都在 controller 這一邊，開放給 Host 和命令使用，差別是 PMR 斷電後內容還在，CMB 沒有這種保證。

三種要解決的問題不同：HMB 補 controller 的記憶體不足，CMB 減少來回搬運，PMR 提供斷電也不會消失的記憶體。都是選配的，要先確認支援。
--- figures
B §8.2.4 744 | 第一段 | HMB 是 Host 的記憶體，只給 controller 用
B §8.2.1 742 | 前三段 | CMB 在 controller 上，可以有哪些用途
B §8.2.5 745 | 第一段，和 The contents of data written 開頭的那段 | PMR 在 controller 上，內容會保留
B §3.1.4 F36 55-56 | CMBS 和 PMRS 位元 | 有沒有 CMB 和 PMR
B §5.2.14.2.1 F338 357 | HMPRE 欄位 | 不是 0 就有支援 HMB
--- explain
規格表上寫著「支援 HMB、CMB」，採購問這兩個是不是指 SSD 多了記憶體。只對了一半，因為其中一個用的是主機的記憶體。先看它們在哪裡，再看箭頭從誰出發：

```draw 760 340 | 左邊是 Host 的記憶體，裡面劃出一塊 HMB，由 controller 使用。右邊是 controller，裡面有 CMB 和 PMR，由 Host 和命令使用。重設後，HMB 要重新提供，CMB 內容不保證，PMR 內容還在。
box h 10 40 300 250 ""
text 160 28 "Host 這一邊" middle
box c 450 40 300 250 ""
text 600 28 "controller 這一邊" middle
box m1 30 60 260 90 "① HMB\nHost 借出去的一塊\n重設後要重新提供" soft
box m2 470 60 260 90 "② CMB\n一般的讀寫記憶體\n重設後內容不保證" soft
box m3 470 180 260 90 "③ PMR\n斷電也會保留\n重設後內容還在" accent
box o 30 180 260 90 "其他記憶體\n平常的 queue 和資料在這裡" dash
line 466 85 296 85 arrow accent
text 380 76 "controller 使用" middle
line 314 200 400 200 muted
line 400 200 400 125 muted
line 400 125 466 125 arrow muted
line 314 225 466 225 arrow muted
text 380 246 "Host 使用" middle
text 380 318 "箭頭從使用的人出發，指向那塊記憶體" middle muted
caption 依 Base 2.4 §8.2.1、§8.2.4 和 §8.2.5 繪製。CMB 在 Function Level Reset 和 Controller Reset 後內容是 undefined。
```

① controller 自己的記憶體不夠時，可以請 Host 借一塊。借出去之後 Host 不應該再動它，controller 拿來放什麼由廠商決定。沒有借到也沒關係，規格要求 controller 在沒有 HMB 的時候仍然要正常工作。

② CMB 把方向反過來。Host 可以把命令直接寫進 controller 的記憶體，controller 就不必再跨過 PCIe 來拿。哪些東西可以放進去，由 controller 宣告。

③ PMR 也在 controller 上，多了一個特性，斷電之後內容還在。適合放那些「寫進去就希望不要消失」的資料。

三種都是選配的，要先確認有沒有支援，再談怎麼使用。
--- confuse
HMB 是裝置上的記憶體 | 它在 Host 這一邊，只是借給 controller 用
沒有 HMB，controller 就不能工作 | 規格要求它仍然要正常運作，只是可能比較慢
CMB 和 PMR 只差名稱 | PMR 就緒時寫入的內容會跨過斷電保留，CMB 沒有這種保證
Host 借出 HMB 之後，還可以拿來放自己的東西 | 停用之前，這塊只給 controller 用

=== 224 225
zh: Host 要怎麼把記憶體借給 controller？給得不合要求會怎樣？
en: How does the host lend memory, and what if it does not match the request?
--- zh
Host 把零散的記憶體寫成一張清單，每一列是一個位址和長度，再用 Set Features 把清單的位置交給 controller。

想要多少看 HMPRE，最少希望有多少看 HMMIN。用清單是因為 Host 不一定找得到一整塊連續的空間。

太零碎或列數太多，不一定會失敗，controller 可能只是用不到那些部分。清單的列數填 0 才會被拒絕。
--- en
The host writes scattered pieces of memory into a list, an address and a length per entry, and hands over the place of that list with Set Features.

HMPRE tells how much is wanted and HMMIN the least that is asked for. A list is used because the host may not find one unbroken area.

Pieces that are too small, or too many of them, need not cause a failure; the controller may simply leave them unused. A list with zero entries is what gets refused.
--- answer
Host 把零散的記憶體寫成一張清單，每一列是一個位址和長度，再用 Set Features 把清單的位置、列數和總大小交給 controller。想要多少看 HMPRE，最少希望有多少看 HMMIN。

太零碎或列數太多，不一定會失敗，controller 可能只是用不到那些部分。列數填 0 會得到 Invalid Field in Command；已經啟用又啟用一次，會得到 Command Sequence Error。
--- figures
B §5.2.14.2.1 F338 357 | HMPRE 和 HMMIN 欄位 | 希望多大，最少要多少
B §5.2.14.2.1 F338 362 | HMMINDS 和 HMMAXD 欄位 | 一塊最小多少才有用，最多用幾列
B §5.2.30.2.3 F546-551 517-518 | HSIZE、HMDLEC、BSIZE、BADD | 總共多大、清單幾列、每一列寫什麼
B §8.2.4 744 | 第二段 | 超出限制時，記憶體可能沒有完全用到
B §5.2.30.2.3 515 | 第五段 | 已經啟用時再啟用，會得到什麼
--- explain
沒有內建 DRAM 的 SSD 裝進筆電，隨機讀取比規格表慢很多。查下去，Host 根本沒有把記憶體借給它。把記憶體借出去，像整理一張「這些位置給你用」的單子：

```draw 760 350 | 由左到右。controller 在 Identify 說明需求；Host 從記憶體找出三塊不相連的空間；寫成三列的清單；Set Features 把清單的位置、列數和總大小交給 controller。
box a 10 30 170 110 "① 看需求\nHMPRE 想要多少\nHMMIN 最少多少" soft
box mem 230 30 150 270 ""
text 305 322 "Host 的記憶體" middle muted
box p1 240 44 130 40 "找到的一塊"
box p2 240 128 130 60 "找到的一塊"
box p3 240 244 130 40 "找到的一塊"
text 305 112 "② 可以不相連" middle muted
box l 430 60 140 180 ""
text 500 50 "③ 清單" middle
box l1 438 70 124 46 "位址、長度" soft
box l2 438 126 124 46 "位址、長度" soft
box l3 438 182 124 46 "位址、長度" soft
line 434 93 374 66 arrow muted
line 434 149 374 157 arrow muted
line 434 205 374 260 arrow muted
box s 620 90 130 120 "④ Set Features\n清單在哪裡\n共幾列\n總共多大" accent
line 616 150 576 150 arrow accent
caption 依 Base 2.4 §5.2.30.2.3 的 Figure 546 到 Figure 551 繪製。
```

① Host 先看 controller 要多少。HMPRE 是希望的大小，0 表示根本不支援。HMMIN 是最少希望有多少，0 表示在 HMPRE 以內，給多少都好。

② Host 去找可以長時間不動的記憶體。每一塊自己要連續，並且對齊 memory page，塊和塊之間不需要相連。

③ 每一塊寫成清單的一列。長度寫 0 的那一列，controller 會略過。

④ 最後告訴 controller 清單在哪裡、有幾列、總共多大。從這一刻起，清單和它指到的記憶體都不能再改。

給得不理想時，結果分成兩種。HMMINDS 和 HMMAXD 說明「太小的塊、太多的列我用不到」，違反它們，命令可能照樣成功，只是有些記憶體白白借出去。清單列數填 0，或在已經啟用時又啟用一次，才會失敗，分別得到 Invalid Field in Command 和 Command Sequence Error。
--- confuse
HMB 一定要是一整塊連續的記憶體 | 可以分成很多塊，用清單描述
命令成功，表示借出去的全部都用到了 | 太小或超過列數上限的部分，controller 可以不用
想改大小，再送一次啟用就好 | 已經啟用時會得到 Command Sequence Error，要先停用
HMPRE 是 0，表示要多少都可以 | 0 表示不支援 HMB

=== 226 227
zh: 借出去的 HMB，什麼時候才能拿回來？重設之後呢？
en: When may the host take HMB back, and what about after a reset?
--- zh
送出停用 HMB 的 Set Features，等它的 CQE 回來，才能動那塊記憶體。在那之前，controller 可能還在裡面讀寫。

controller 可能把需要的資料放在 HMB，收到停用的要求後，要先拿回來才回覆。

重設之後 HMB 就不再有效，Host 要重新提供。如果內容完全沒有動過，可以把 MR 設成 1，告訴 controller 這是原來那一塊。
--- en
Send the Set Features that disables HMB and touch the memory only after its CQE arrives. Until then the controller may still be using it.

The controller may keep data it needs there, so it fetches that data back before it answers.

After a reset HMB is no longer in effect and has to be provided again. If nothing in it was changed, setting MR to 1 tells the controller that it is the same memory.
--- answer
送出停用 HMB 的 Set Features，等它的 CQE 回來，才能動那塊記憶體。在那之前，controller 可能還在裡面讀寫，或正在把需要的資料拿回去。

重設之後 HMB 就不再有效，Host 要重新提供。如果大小、清單和內容完全沒有動過，可以把 MR 設成 1，告訴 controller 這是原來那一塊；有任何改變，就不能設。
--- figures
B §5.2.30.2.3 515 | 第三段到第六段 | 停用之前不能寫，CQE 回來才代表安全
B §5.2.30.2.3 F545 516 | MR 和 EHM 位元 | 啟用、停用，以及交回原來那塊的條件
B §8.2.4 744-745 | 第三段到最後一段 | 關機前要收回，重設後要重新提供，突然移除也不能掉資料
--- explain
系統準備進入睡眠，驅動程式先把 HMB 的記憶體還給作業系統，再通知 SSD。喚醒之後，另一個程式的資料莫名其妙被改掉了。順序反了。把 HMB 想成借出去的抽屜，要拿回來，得先等對方把東西清走：

```draw 760 256 | 時間由左到右。Host 啟用 HMB 後，controller 獨用這塊記憶體。Host 送出停用命令，controller 先把需要的資料取回，再回覆 CQE。CQE 之前 Host 不能動，之後才可以收回。
text 10 44 "Host" start
text 10 214 "controller" start
line 100 40 740 40 arrow muted
line 100 210 740 210 arrow muted
box z1 130 84 400 80 "" soft
text 235 120 "這塊記憶體\n只給 controller 使用" middle
text 436 130 "Host 還不能動" middle accent
box z2 560 84 180 80 "Host 可以拿回來" 
line 130 40 130 206 arrow accent
text 136 28 "① 啟用" start
line 340 40 340 206 arrow accent
text 340 28 "② 要求停用" middle
text 430 240 "③ 把需要的資料拿回去" middle
line 345 222 515 222 accent
line 545 210 545 44 arrow accent
text 545 28 "④ CQE" middle
caption 依 Base 2.4 §5.2.30.2.3 和 §8.2.4 繪製。
```

① 啟用成功之後，Host 不可以寫入這塊記憶體，也不可以改清單。

② Host 想拿回記憶體時，先送停用的命令。準備關機或進入 Runtime D3 之前，規格也建議這樣做。

③ controller 可能有資料還在裡面，要先取回。這一步花多少時間由 controller 決定。

④ CQE 回來，才表示它不會再碰這塊記憶體。

如果 Host 在 ④ 之前就拿去做別的事，controller 可能讀到被改過的內容，或把資料寫到已經屬於別人的地方。規格禁止 Host 這樣做，所以出了問題，要先查 Host。

重設會跳過上面的步驟。controller 不會記得之前借過什麼，HMB 要重新啟用。Host 如果把同一塊原封不動交回去，MR 設成 1，大小、清單位置、清單內容和裡面的資料都要和之前相同，controller 才能接著用。有任何改變，就當成新的一塊，MR 設成 0。

突然拔除裝置時沒有人能走這個流程。規格把責任放在 controller，使用 HMB 的期間就算突然被移除，也不能因此遺失或弄壞資料。
--- confuse
停用命令送出去，就可以把記憶體收回 | 要等 CQE
重設後 HMB 會自動恢復 | Host 要重新提供
MR 設成 1 一定比較快，所以都設成 1 | 內容有任何改變就不能設，否則 controller 會用到錯的資料
突然斷電時，HMB 裡的資料遺失是正常的 | 規格要求 controller 在突然移除時不能遺失或弄壞資料

=== 228 229 230
zh: 把 queue 或資料放進 CMB 有什麼好處？放錯會怎樣？
en: Why place a queue or data in CMB, and what if it is placed wrongly?
--- zh
好處是少跨一次 PCIe。SQ 放在 CMB 時，Host 直接把命令寫到 controller 身邊，它不用再來 Host 的記憶體讀。

能放什麼看 CMBSZ，queue、PRP List 或 SGL、讀取的資料、寫入的資料，各用一個位元宣告。位置看 CMBLOC，兩者要先設定 CMBMSC 的 CRE 才看得到。

違反使用規則時，相關的命令會得到 Invalid Use of Controller Memory Buffer。
--- en
It saves one trip across PCIe. With the SQ in CMB, the host writes commands right next to the controller, which no longer has to read them from host memory.

CMBSZ tells what may go in, with separate bits for queues, for PRP Lists or SGLs, for read data and for write data. CMBLOC gives the place. Both show values only after CRE in CMBMSC is set.

When the rules are broken, the command concerned gets Invalid Use of Controller Memory Buffer.
--- answer
好處是少跨一次 PCIe。SQ 放在 CMB 時，Host 直接把命令寫到 controller 身邊，它不用再來 Host 的記憶體讀。能放什麼看 CMBSZ，每一種用途各用一個位元宣告；位置看 CMBLOC，兩者要先設定 CRE 才看得到。

違反使用規則時，相關的命令會得到 Invalid Use of Controller Memory Buffer。在不支援時硬放 PRP List 或 SGL，結果則是 undefined。
--- figures
B §8.2.1 742-743 | Submission Queues in host memory 開頭的那段 | 為什麼放進 CMB 會比較快
B §3.1.4 F48 68-69 | SQS、CQS、LISTS、RDS、WDS | 每一種東西能不能放
B §3.1.4 F47 67-68 | CQMMS、CDPCILS、CDMMMS、BIR、OFST | 能不能一半放裡面一半放外面，以及它在哪裡
B §3.1.4 F52 70-71 | CRE 和 CMSE 位元 | 怎麼打開 CMB
B §8.2.1 744 | If the requirements 開頭的那段 | 違反規則時的 Status
--- explain
小筆隨機寫入的延遲想再降一點，有人建議把 SQ 搬到 CMB。同樣是送一筆命令，SQ 放的位置不同，路徑就不同：

```draw 760 360 | 上下兩種情況。上面 SQ 在 Host 記憶體：Host 寫入命令，寫 Doorbell，controller 再跨過 PCIe 把命令讀回來。下面 SQ 在 CMB：Host 把命令直接寫進 controller，寫 Doorbell，controller 在自己這邊讀取。
line 400 30 400 344 dash muted
text 400 20 "PCIe" middle muted
text 10 50 "SQ 在 Host 記憶體" start
box h1 30 70 270 86 "Host\nSQ 在這裡，① 寫入命令"
box c1 500 70 230 86 "controller"
line 300 92 496 92 arrow
text 408 86 "② Doorbell" start
line 496 134 304 134 arrow accent
text 408 128 "③ 過來讀命令" start
text 10 210 "SQ 在 CMB" start
box h2 30 230 270 86 "Host"
box c2 500 230 230 86 "controller\nSQ 在 CMB，③ 就近讀取" soft
line 300 252 496 252 arrow accent
text 408 246 "① 寫入命令" start
line 300 294 496 294 arrow
text 408 288 "② Doorbell" start
caption 依 Base 2.4 §8.2.1 的說明繪製。
```

兩邊的步驟數看起來一樣，差別在方向。上面的 ③ 是一來一回，controller 要先發出讀取要求，再等資料送來。下面的 ① 只有單向寫入，寫完就走。PRP List、SGL 和小量的寫入資料也是同樣的道理。

放進去之前，有三件事要確認。

第一，能不能放。CMBSZ 為每一種用途各準備一個位元，SQ 可以放，不代表 CQ 也可以。

第二，能不能混著放。預設的規則是「要就全部在裡面，要就全部在外面」，例如同一個 queue、同一筆命令的資料。PRP List 或 SGL 想放在 CMB，送出它的命令也要在 CMB 的 SQ 裡。controller 可以用 CMBLOC 的位元宣告它不要求這些限制。

第三，順序要對。Host 必須先把命令需要的內容都寫進 CMB，再寫 Doorbell，controller 才不會讀到寫了一半的東西。
--- confuse
有 CMB，就什麼都可以放 | 每一種用途分開宣告
CMBSZ 讀到 0，表示沒有 CMB | 也可能只是 CRE 還沒設定，支援與否先看 CAP.CMBS
放錯一定會得到 Invalid Use of Controller Memory Buffer | 在不支援時硬放 PRP List 或 SGL，Figure 48 寫的是 undefined
資料放在 CMB 就等於寫進儲存媒體 | 它只是一般的讀寫記憶體

=== 231
zh: 重設之後，CMB 的設定和內容還在嗎？
en: After a reset, are the settings and contents of CMB still there?
--- zh
設定和內容要分開看。Controller Reset 和 FLR 之後，CMBMSC 的設定會保留，CMB 裡的內容卻是 undefined。

設定會保留，是為了虛擬機。裡面的舊版驅動程式不認識這個暫存器，重設時不能讓它被清掉。

所以重設後不能接著使用舊的內容。要放 queue，就要重新初始化，尤其是 CQ 的 Phase Tag。
--- en
Settings and contents have to be told apart. After a Controller Reset or an FLR the settings in CMBMSC remain, but the contents of CMB are undefined.

The settings are kept for the sake of virtual machines. An older driver inside does not know this register, so a reset must not wipe it.

Old contents cannot be used after a reset. A queue placed there has to be initialized again, above all the Phase Tag of a CQ.
--- answer
設定和內容要分開看。Controller Reset 和 FLR 之後，CMBMSC 的設定會保留，CMB 裡的內容卻是 undefined。換成其他種類的重設，連設定也不保留。

所以重設後不能接著使用舊的內容。要放 queue，就要重新初始化，尤其是 CQ 的 Phase Tag。把 CMSE 從關改成開的時候，內容也會變成 undefined。
--- figures
B §8.2.1 742 | 最後一段和下面的兩項 | 哪兩種重設會保留 CMBMSC，原因是什麼
B §8.2.1 743 | The contents of the Controller Memory Buffer are undefined 開頭的那段 | 哪三種情況內容不能相信
B §3.1.4 F52 70-71 | CBA、CMSE、CRE | 保留下來的是哪些設定
B §3.7.2 122-123 | 例外清單 | 其他重設不在保留的名單裡
--- explain
重設之後，驅動程式發現 CMB 還在原來的位置，就直接接著用裡面的 CQ，結果處理了一堆早就完成的命令。把 CMB 想成一個房間，門牌是設定，房間裡的東西是內容。重設之後，門牌還掛著，裡面卻不知道變成什麼樣子：

```draw 760 290 | 重設前後對照。上排是設定 CMBMSC，Controller Reset 和 FLR 之後保留。下排是 CMB 的內容，重設後是 undefined，Host 要重新初始化才能使用。
line 300 20 300 240 dash accent
text 300 262 "① 重設" middle accent
text 300 282 "Controller Reset 或 FLR" middle muted
text 10 66 "設定" start
text 10 86 "CMBMSC" start muted
box a1 100 46 190 50 "位址、已啟用"
box a2 312 46 430 50 "② 還在，位址、已啟用" soft
text 10 176 "內容" start
box b1 100 146 190 70 "queue、資料"
box b2 312 146 190 70 "③ undefined" dash
line 504 181 540 181 arrow accent
box b3 546 146 196 70 "④ Host 重新初始化\n才能再使用" accent
caption 依 Base 2.4 §8.2.1 和 §3.7.2 繪製。其他種類的重設會把 CMBMSC 也清掉。
```

① 這張圖說的是 Controller Reset 和 FLR。換成 Conventional Reset 或 NVM Subsystem Reset，CMBMSC 不在保留的名單裡，連門牌也要重新掛上。

② 設定保留的理由很具體。controller 交給虛擬機使用時，Host 先把 CMB 設定好，但虛擬機裡可能是不認識 CMBMSC 的舊版驅動程式。如果它每次重設都清掉這個設定，CMB 就無法使用了。

③ 內容 undefined 的意思是，讀出來什麼都有可能，包括看起來像原來的資料。不能因為讀到正確的值，就推論它有保留。

④ 重設已經刪除所有 I/O queue，所以本來就要重新建立。放在 CMB 的 CQ，Host 必須先初始化，Phase Tag 才能正確使用。沒有做的話，裡面碰巧的內容可能被當成新的結果，這和 Host 記憶體裡的 CQ 是一樣的道理（[[Q26]]）。

還有一個不是重設、卻有相同效果的時刻。Host 把 CMSE 從關改成開的時候，內容也會變成 undefined，所以要先開啟，再寫入。
--- confuse
CMBMSC 還在，內容也就還在 | 兩者分開看，內容是 undefined
重設後讀到原來的資料，表示可以相信 | undefined 包括碰巧一樣
先把資料寫進 CMB，再打開 CMSE | 打開的那一刻內容會變成 undefined
所有重設都會保留 CMBMSC | 只有 Controller Reset 和 FLR

=== 232 233 234
zh: PMR 什麼時候才能讀寫？太早寫進去會怎樣？
en: When may PMR be read and written, and what if it is written too early?
--- zh
先把 PMRCTL 的 EN 設成 1，等 PMRSTS 的 NRDY 變成 0，才可以讀寫。停用時反過來，清除 EN 之後等 NRDY 變成 1。

要等，是因為裝置需要時間把上次保存的內容拿回來，或在停用時把內容存好。

太早寫最危險。PCIe 的寫入看起來成功，內容卻沒有改變，而且沒有任何錯誤回報。
--- en
Set EN in PMRCTL to 1 and wait until NRDY in PMRSTS becomes 0 before reading or writing. Disabling goes the other way: clear EN, then wait for NRDY to become 1.

The wait is there because the device needs time to bring back what it saved, or to save it when disabling.

Writing too early is the worst case. The PCIe write appears to succeed, yet nothing changes and no error is reported.
--- answer
先把 PMRCTL 的 EN 設成 1，等 PMRSTS 的 NRDY 變成 0，才可以讀寫。停用時反過來，先確認之前的寫入都保存了，清除 EN，再等 NRDY 變成 1。

太早寫最危險：寫入看起來成功，內容卻沒有改變，而且沒有任何錯誤回報。使用 PMR 不需要先啟用 controller。
--- figures
B §3.1.4 F59 74 | EN 位元 | 啟用和停用的要求
B §3.1.4 F60 75 | NRDY 位元 | 什麼時候才真的可以用
B §3.1.4 F58 73-74 | PMRTO 和 PMRWBM 欄位 | 至少等多久；怎麼確認寫入已經保存
B §8.2.5 746 | The host enables the PMR 開頭的那段和下面兩項 | 沒有就緒時，讀和寫各會怎樣
--- explain
開機後馬上把記錄寫進 PMR，程式沒有收到任何錯誤，之後讀回來卻是舊的內容。PMR 像一間會自動整理的倉庫，開門和關門都要等它整理完：

```draw 760 340 | 四個階段繞成一圈。停用，Host 設定 EN；準備中，等 NRDY 變成 0；就緒，可以讀寫，Host 清除 EN；收尾中，等 NRDY 變成 1，回到停用。只有就緒時讀寫有效。
box a 20 40 200 80 "① 停用\nEN=0、NRDY=1"
box b 540 40 200 80 "② 準備中\nEN=1、NRDY=1" dash
box c 540 220 200 80 "③ 就緒\nEN=1、NRDY=0" accent
box d 20 220 200 80 "④ 收尾中\nEN=0、NRDY=0" dash
line 220 80 536 80 arrow accent
text 380 70 "Host 設定 EN" middle
line 640 120 640 216 arrow
text 630 172 "拿回保存的內容" end
line 540 260 224 260 arrow accent
text 380 250 "確認寫入已保存，再清除 EN" middle
line 120 220 120 124 arrow
text 130 172 "把內容存好" start
text 380 290 "只有 ③ 的讀寫有效" middle accent
caption 依 Base 2.4 Figure 59、Figure 60 和 §8.2.5 繪製。PMR 不需要先啟用 controller。
```

① 停用時，PMR 不處理讀寫。想使用它，不必先啟用 controller，這和一般命令不同。

② 設定 EN 之後還不能用。規格建議 Host 至少等 PMRTO 那麼久，再看 NRDY 有沒有改變。這段時間內的讀取會成功但內容不可信，寫入也會成功但什麼都沒存進去。**沒有就緒時的寫入不會報錯，這是 PMR 最容易出事的地方。**

③ NRDY 變成 0 之後，讀寫才有效。寫完想確定資料真的保存了，要用 controller 宣告的確認方式，可能是讀一次 PMRSTS，或讀一次 PMR 裡的任何位址，PMRWBM 說明支援哪一種。

④ 停用前，先用同樣的方式確認之前的寫入都完成了，再清除 EN，並等 NRDY 變成 1。這個先後順序是從前面的規則推出來的，規格沒有列成一份停用步驟。

發生錯誤時看 PMRSTS 的 ERR。它一旦不是 0，就會維持到 PCI function 重設為止，所以之後每次讀到的錯誤，可能都是同一次留下的。
--- confuse
EN 設成 1 就可以寫 | 要等 NRDY 變成 0
寫入沒有報錯，表示存進去了 | 沒有就緒時，寫入也會成功完成，但內容不變
要先啟用 controller 才能用 PMR | 不需要
Doorbell 寫得進去，PMR 也就可以放 queue | 把 queue、PRP 或 SGL 放進 PMR，不在規格的範圍內，controller 可以拒絕

=== 235
zh: 斷電之後，怎麼知道 PMR 的資料真的還在？
en: After a power loss, how do you know the data in PMR is really intact?
--- zh
重新啟用 PMR，等它就緒，再看 PMRSTS 的 HSTS。它會說明正常、還原可能有問題、變成唯讀，或已經不可靠。

規格保證的是「就緒期間寫入的資料」會保留。斷電前還沒確認保存的最後幾筆，不能假設都在。

沒有就緒時 HSTS 固定是 0，看起來像正常，所以一定要先等就緒再看。
--- en
Enable PMR again, wait until it is ready, then read HSTS in PMRSTS. It tells whether all is normal, the restore may be faulty, the region is read-only, or it has become unreliable.

What the specification promises to keep is data written while PMR was ready. The last writes before the power loss, if not confirmed as saved, cannot be assumed to be there.

HSTS is always 0 while PMR is not ready, which looks like normal, so wait for readiness first.
--- answer
重新啟用 PMR，等它就緒，再看 PMRSTS 的 HSTS。它會說明正常、還原可能有問題、變成唯讀，或已經不可靠。沒有就緒時 HSTS 固定是 0，看起來像正常，所以一定要先等就緒。

規格保證的是「就緒期間寫入、而且確認過已經保存的資料」。斷電前還沒確認的最後幾筆，不能假設都在。
--- figures
B §8.2.5 745-746 | The contents of data written 開頭的那段 | 哪些資料會跨過斷電、重設和停用
B §3.1.4 F60 75 | HSTS 欄位的四種值 | 還原之後健不健康
B §3.1.4 F58 74 | PMRWBM 欄位 | 怎麼確認前面的寫入已經保存
B §8.2.5 746 | When the PMR becomes read-only 開頭的那段 | 變成唯讀或不可靠時，怎麼通知
--- explain
資料庫把交易紀錄寫進 PMR，然後停電了。恢復供電之後，哪些紀錄可以相信？答案分成斷電前和恢復後兩段：

```draw 760 340 | 時間由左到右。斷電前寫入 A 並確認保存，再寫入 B 但還沒確認。斷電。恢復後啟用 PMR，等就緒，看 HSTS。A 可以相信，B 不確定。
line 410 20 410 250 dash accent
text 410 272 "斷電" middle accent
box a 10 40 110 56 "① 寫入 A"
line 120 68 134 68 arrow
box b 138 40 130 56 "② 確認保存" soft
line 268 68 282 68 arrow
box c 286 40 112 56 "③ 寫入 B\n還沒確認" dash
box d 430 40 140 56 "④ 啟用 PMR\n等 NRDY=0"
line 570 68 586 68 arrow
box e 590 40 150 56 "⑤ 看 HSTS" accent
text 10 150 "A" start
box a2 40 130 700 34 "確認過，會保留" soft
text 10 210 "B" start
box b2 290 190 108 34 "可能還在途中" 
box b3 424 190 316 34 "不確定，要用其他方法檢查" dash
text 740 312 "正常、還原錯誤、唯讀、不可靠" end
line 665 96 665 126 muted
line 665 168 665 186 muted
line 665 228 665 292 arrow muted
caption 依 Base 2.4 §8.2.5、Figure 58 和 Figure 60 繪製。
```

①② 寫入之後要多做一個動作，確認它已經保存。寫進 PCIe 不等於已經到達不會消失的地方，中間可能還有緩衝。

③ 沒有確認就斷電的資料，可能在，也可能不在。

④ 恢復供電後，Host 要重新設定 EN 並等就緒。讀取太早，看到的內容不可信。

⑤ 就緒之後看 HSTS：

| HSTS | 意思 | 可以怎麼想 |
|---|---|---|
| Normal Operation | 運作正常 | 確認過的資料可以使用 |
| Restore Error | 現在運作正常，但還原的內容可能不對 | 舊資料要另外檢查 |
| Read Only | 只能讀，讀到的是最後寫入的內容 | 先把資料搬走 |
| Unreliable | 讀寫都可能出錯，也可能不再保留 | 不要再相信它 |

變成唯讀或不可靠時，SMART 的 Critical Warning 也會出現對應的警告，可以觸發事件通知。通知可能晚一點才到，所以收到之後，要把最後一次確認正常之後的操作都當成可疑的。
--- confuse
寫入完成，斷電後就一定還在 | 要用 PMRWBM 說明的方式確認過才算
HSTS 是 0，表示一切正常 | 沒有就緒時固定是 0，要先看 NRDY
Sanitize 不會影響 PMR | 整個 subsystem 的 Sanitize 也會清掉 PMR 的資料
Restore Error 表示 PMR 壞了不能用 | 它現在運作正常，問題在於還原的舊內容可能不對
