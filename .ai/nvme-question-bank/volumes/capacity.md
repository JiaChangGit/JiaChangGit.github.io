slug: capacity
zh: 容量：從整個裝置分到每個 namespace
en: Capacity: from the whole device down to a namespace
intro-zh: 容量可以先分成幾大塊，再從裡面切出 namespace。這一冊每題只講一件事，先認識各層，再看怎麼查、怎麼分、分完會改變什麼。
intro-en: Capacity can first be divided into large parts, and namespaces are cut from those. Each question here covers one thing: what the layers are, how to look them up, how to divide them, and what changes afterwards.

=== 256
zh: NVM Set、Endurance Group 和 namespace，誰包含誰？
en: NVM Set, Endurance Group and namespace: which contains which?
--- zh
Endurance Group 裡有 NVM Set，NVM Set 裡有 namespace。一個 namespace 完整地放在一個 Set 裡，一個 Set 只屬於一個 Group。

兩層各管一件事。Endurance Group 是一起計算磨損的範圍，NVM Set 是把資料分開放，減少互相干擾。

兩層都是選配的。沒有 NVM Set 時，namespace 直接從 Endurance Group 或整個裝置取得容量。
--- en
An Endurance Group contains NVM Sets, and an NVM Set contains namespaces. A namespace lies wholly in one Set, and a Set belongs to a single Group.

Each layer has one job. An Endurance Group is the range over which wear is managed together. An NVM Set keeps data apart so that uses disturb each other less.

Both layers are optional. Without NVM Sets a namespace takes its capacity directly from an Endurance Group or from the whole device.
--- figures
B §3.2.3 F69 83 | 整張圖 | Group 包含 Set，Set 包含 namespace
B §3.2.2 80 | 第一段 | namespace 不能跨 Set
B §3.2.3 82 | 第一段和第二段 | 磨損在哪個範圍一起管理
--- explain
像一棟大樓，Group 是樓層，Set 是房間，namespace 是櫃子：

```draw 760 230 | Endurance Group Y 裡有 NVM Set A 和 B，Endurance Group Z 裡只有 NVM Set C。每個 Set 裡放 namespace，也可以有還沒分配的空間。
box g1 10 40 480 170 ""
text 24 62 "Endurance Group Y" start
box s1 26 76 220 118 "" soft
text 40 98 "NVM Set A" start
box n1 40 112 90 60 "NS 1"
box n2 140 112 90 60 "NS 2"
box s2 256 76 218 118 "" soft
text 270 98 "NVM Set B" start
box n3 270 112 90 60 "NS 3"
box u 370 112 90 60 "未分配" dash
box g2 506 40 244 170 ""
text 520 62 "Endurance Group Z" start
box s3 522 76 212 118 "" soft
text 536 98 "NVM Set C" start
box n4 536 112 90 60 "NS 4"
caption 依 Base 2.4 Figure 69 改畫。
```

Set A 和 Set B 在同一個 Group，所以磨損一起管理。寫得很兇的 Set A，也會用到 Set B 那邊的壽命。
--- confuse
NVM Set 包含 Endurance Group | 反過來，Group 在外層
一個 namespace 可以分散在兩個 NVM Set | 規格不允許

=== 257
zh: 想知道有哪些 Set 和 Group，要去哪裡查？
en: Where do you find out which Sets and Groups exist?
--- zh
用 Identify 讀兩份清單。NVM Set List 直接附上每個 Set 的容量。Endurance Group List 只有編號，容量和健康要再讀 Endurance Group Information log。

CTRATT 先說明支不支援這兩種功能，不支援時，相關的欄位一律是 0。

編號不一定連續，所以要照清單走，不要從 1 數到最大值。
--- en
Read two lists with Identify. The NVM Set List already carries the capacity of each Set. The Endurance Group List has only numbers, and capacity and health come from the Endurance Group Information log.

CTRATT first tells whether either feature is supported. If not, the fields concerned are always 0.

The numbers need not be consecutive, so follow the list instead of counting from 1 to the maximum.
--- figures
B §5.2.14.2.4 F344 389 | 整張表 | 有哪些 Set，各有多大
B §5.2.14.2.16 F353 397 | 整張表 | 有哪些 Endurance Group
B §5.2.13.1.10 F225 238-239 | TEGCAP 和 UEGCAP | 一個 Group 的總容量和剩餘容量
--- explain
| 想知道 | 先讀 | 再讀 |
|---|---|---|
| 有哪些 NVM Set、還剩多少 | NVM Set List | 不用 |
| 有哪些 Endurance Group | Endurance Group List | 每一組的 Endurance Group Information log |
| 某個 namespace 屬於誰 | 它的 Identify Namespace，看 NVMSETID 和 ENDGID | 不用 |

NSETIDMAX 和 ENDGIDMAX 說的是最大的合法編號，不是現在有幾個。
--- confuse
ENDGIDMAX 是 8，就有 8 個 Group | 它只是編號的上限
讀到 NVMSETID 是 0，表示屬於第 0 個 Set | 0 不是合法的編號，表示沒有這項資訊

=== 258 259
zh: 建立 namespace 時，怎麼指定要放在哪裡？
en: How do you choose the place of a new namespace?
--- zh
在建立的資料裡填 ENDGID 和 NVMSETID。兩個都填，就放在那個 Group 裡的那個 Set；只填 Group，由 controller 選 Set。

只填 Set 沒填 Group，或 Set 不在那個 Group 裡，會得到 Invalid Field in Command。

建立之後就不能搬家。要換位置，只能刪掉重建。
--- en
Fill in ENDGID and NVMSETID in the create data. With both, the namespace goes into that Set of that Group. With only the Group, the controller picks the Set.

A Set without a Group, or a Set that is not in that Group, brings Invalid Field in Command.

A namespace cannot move afterwards. Another place means deleting it and creating it again.
--- figures
B §8.1.17 661 | NVM Set Identifier 和 Endurance Group Identifier 的幾種組合 | 每一種填法的結果
B §3.2.2 80 | 第一段 | namespace 固定在一個 Set 裡
--- explain
| ENDGID | NVMSETID | 結果 |
|---|---|---|
| 填了 | 填了，而且在這個 Group 裡 | 放在指定的 Set |
| 填了 | 0 | controller 在這個 Group 裡選一個 Set |
| 0 | 0 | 兩個都由 controller 選 |
| 0 | 填了 | Invalid Field in Command |
| 填了 | 填了，但不在這個 Group 裡 | Invalid Field in Command |

最後兩列的錯誤相同，所以收到它時，兩個欄位要一起檢查。
--- confuse
只填 NVMSETID 就夠了，反正 Set 只屬於一個 Group | 規格要求同時填 ENDGID
之後可以用命令把 namespace 搬到別的 Set | 只能刪除再建立

=== 260
zh: Endurance Group 的健康資料，和 SMART 有什麼不同？
en: How does Endurance Group health differ from SMART?
--- zh
範圍不同。SMART 看整個 controller，Endurance Group Information 只看一個 Group。某一組快用完時，SMART 可能還看不出來。

裝置分成好幾組之後，每一組的寫入量不同，磨損也不同，所以要分開記。

它還多了一個 SMART 沒有的數字。MUW 包含 controller 自己搬移資料的寫入，和 DUW 比較，就知道內部多寫了多少。
--- en
The range differs. SMART covers the whole controller, and Endurance Group Information covers one Group. When one Group is nearly worn out, SMART may not show it.

Once a device is divided, each Group is written differently and wears differently, so it is recorded separately.

It also has a number that SMART lacks. MUW includes the writes the controller makes to move data, and comparing it with DUW shows how much was written internally.
--- figures
B §5.2.13.1.10 F225 238-239 | AVSP、PUSED、DUW、MUW | 這一組的備用空間、磨損和寫入量
B §5.2.13.1.3 F213 222 | EGCWS 欄位 | SMART 怎麼轉達某一組的警告
--- explain
兩份資料的欄位名稱很像，讀的時候先確認是哪一份，再確認是哪一組：

```draw 760 140 | 左邊 SMART 對應整個 controller，右邊 Endurance Group Information 每組各一份。
box a 20 30 260 80 "SMART\n整個 controller 一份" soft
box b 330 30 190 80 "Endurance Group 1\n自己一份" accent
box c 540 30 190 80 "Endurance Group 2\n自己一份" accent
caption 依 Base 2.4 §5.2.13.1.3 和 §5.2.13.1.10 整理。
```

SMART 的 EGCWS 可以當作入口。它說明「至少有一組出現這種警告」，是哪一組，還要一組一組去看。
--- confuse
SMART 沒有警告，每一組就都健康 | 要看 EGCWS，或逐組讀取
DUW 就是儲存媒體實際寫入的量 | 那是 MUW，DUW 不含內部搬移

=== 261
zh: 某一組快用完了，怎麼收到通知？
en: How do you get notified that one Group is wearing out?
--- zh
要設定兩個地方。先指定這一組的哪些警告要通知，再開啟 Asynchronous Event Configuration 裡的 Endurance Group 那一項。

事件只說「有幾組出事了」。要再讀 Endurance Group Event Aggregate，才知道是哪幾組。

最後讀那一組的 Endurance Group Information，才算確認。只讀彙整的清單，項目不會消失。
--- en
Set it up in two places. Choose which warnings of this Group should notify, and switch on the Endurance Group item in Asynchronous Event Configuration.

The event says only that something happened. Endurance Group Event Aggregate then names the Groups.

Reading Endurance Group Information of that Group is what confirms it. Reading only the aggregate list leaves the entry in place.
--- figures
B §3.2.3.1 84 | 整節 | 設定、通知和確認的順序
B §5.2.30.1.17 F493 478 | EGCW 和 ENDGID 欄位 | 哪一組的哪些警告要通知
B §5.2.13.1.15 270 | 第二段 | 項目什麼時候加入、什麼時候移除
--- explain
收到之後依序做三件事：

1. 讀 Endurance Group Event Aggregate，拿到有狀況的組別清單。
2. 逐組讀 Endurance Group Information，看警告是哪一種。
3. 讀的時候不要保留事件，也就是 RAE 填 0，這一組才會從清單移除。

第 2 步常被省略。省略之後，清單上的項目一直都在，看起來像事件沒有處理。
--- confuse
讀過彙整清單就算處理完 | 要讀每一組自己的 log 才會移除
開啟事件設定一次，所有的組都會通知 | 每一組要分開設定

=== 262
zh: 還剩多少容量可以用，該看哪個數字？
en: Which number shows the capacity still available?
--- zh
看你要建立的東西放在哪一層。要在 NVM Set 裡建 namespace，看那個 Set 的剩餘容量；只有 Endurance Group 時，看 UEGCAP；兩者都沒有，看 UNVMCAP。

每一層都有自己的剩餘容量，已經分給下一層的，就不再算在上一層的剩餘裡。

所以 UNVMCAP 是 0，不代表不能再建 namespace。
--- en
It depends on the layer the new object goes into. For a namespace in an NVM Set, look at what that Set has left. With only Endurance Groups, look at UEGCAP, and without either, at UNVMCAP.

Each layer has its own remainder. What was handed to the layer below no longer counts as free above.

So UNVMCAP of 0 does not mean that no namespace can be created.
--- figures
B §3.8.3 F89 129 | Namespace 那幾列和附註 3 到 6 | 哪一種支援情況，看哪一個數字
B §5.2.14.2.1 F338 358 | UNVMCAP 欄位 | 還沒分配出去的總量
B §5.2.13.1.10 F225 239 | UEGCAP 欄位 | 一個 Group 的剩餘量
--- explain
像零用錢。爸媽把錢全部分給兩個小孩之後，爸媽手上是 0，小孩手上還有錢可以花：

```draw 760 150 | 三層的剩餘容量。整個裝置 UNVMCAP 為 0，因為已經全部分給 Endurance Group。Group 的 UEGCAP 也是 0，因為分給了 NVM Set。NVM Set 還有剩餘，可以建立 namespace。
box a 20 40 210 70 "整個裝置\nUNVMCAP=0" 
line 230 75 266 75 arrow muted
box b 270 40 210 70 "Endurance Group\nUEGCAP=0"
line 480 75 516 75 arrow muted
box c 520 40 220 70 "NVM Set\n還有剩餘，可以建立" accent
caption 示意圖，依 Base 2.4 §3.8 和 Figure 89 整理。
```

要看哪一層，由裝置支援什麼決定，Figure 89 整理成一張表。兩種分組都不支援、但有多個 domain 時，看的是那個 domain 自己的剩餘容量，不是 UNVMCAP。
--- confuse
UNVMCAP 是 0，裝置就滿了 | 剩餘可能在某個 Group 或 Set 裡
UEGCAP 是 0，這一組就沒有空間 | 0 也可能表示沒有回報

=== 263 266
zh: 刪除 namespace 之後，容量回到哪裡？
en: Where does the capacity go when a namespace is deleted?
--- zh
回到它原本所在的那一層。從 NVM Set 切出來的，就回到那個 Set 的剩餘容量，不會直接回到整個裝置。

建立時從哪一層扣，刪除時就加回哪一層，所以上面幾層的數字不會變。

實際增加的量可能比 namespace 的大小多一點，因為 controller 會用自己的單位分配。
--- en
Back to the layer it came from. What was cut from an NVM Set returns to the free capacity of that Set, not straight to the whole device.

Creation subtracts from a layer and deletion adds to the same one, so the numbers above do not change.

The gain may be slightly more than the size of the namespace, because the controller allocates in units of its own.
--- figures
B §3.8.3 F89 129 | 附註 1 | 建立和刪除會改變哪一層的數字
B §5.2.14.2.4 F345 389 | 未分配容量的欄位 | NVM Set 還剩多少
B §8.1.4 595 | 建立和刪除 NVM Set 的段落 | Set 的建立和刪除影響哪一層
--- explain
建立或刪除之後，重新讀這幾個地方，舊的數字就不能再用：

| 動過什麼 | 要重新讀 |
|---|---|
| namespace | 它所在那一層的剩餘容量，以及 namespace 清單 |
| NVM Set | NVM Set List，以及所在 Group 的 UEGCAP |
| Endurance Group | Endurance Group List，以及 UNVMCAP |

建立或刪除 NVM Set 時，UNVMCAP 不會改變，這是規格明白寫的。
--- confuse
刪掉 namespace，UNVMCAP 就會增加 | 有 NVM Set 或 Endurance Group 時，加回的是那一層
容量數字對不上，是韌體算錯 | 先考慮分配單位造成的進位

=== 264 267
zh: Endurance Group 和 NVM Set 可以自己建立或刪除嗎？
en: Can the host create and delete Endurance Groups and NVM Sets?
--- zh
支援 Capacity Management 才可以，而且有兩種形式。一種是從廠商準備好的配置裡選一種，另一種是自己指定容量，一個一個建立。

規格列出的典型順序是由外往內建立，由內往外刪除。

支援刪除的裝置，刪除外層會連裡面的一起刪掉。刪一個 Endurance Group，裡面的 NVM Set 和 namespace 全部消失，不會先問你。
--- en
Only with Capacity Management, which comes in two forms. One picks a configuration prepared by the vendor. The other creates Groups and Sets one at a time with a capacity you choose.

The typical order is to build from the outside in and take apart from the inside out.

Where deletion is supported, deleting an outer layer deletes everything in it. Delete an Endurance Group and its NVM Sets and namespaces are gone, without any question asked.
--- figures
B §5.2.3 F162 191-192 | 每一種操作 | 能做什麼，刪除時會連帶刪掉什麼
B §8.1.4.2 596 | 整節 | 從固定配置裡選
B §8.1.4.3 596-597 | 兩組典型的順序 | 建立和刪除的先後
--- explain
刪除命令沒有確認步驟，**送出之前先看裡面還有沒有 namespace。**

選擇固定配置時也一樣要小心。想換成另一種配置，要先清除目前的配置，而清除會刪掉這個 domain 裡所有的 namespace、Set 和 Group。

重設之後這些配置還在不在？規格沒有專門用一段說明。它們和 namespace 一樣屬於整個 subsystem，不是某個 controller 的暫時狀態，由此推測會保留，但這不是規格的條文。要確認的話，重設後再讀一次清單。
--- confuse
Group 裡還有 namespace 時，刪除會被拒絕 | 會直接一起刪除
換另一種固定配置，可以直接選新的 | 要先清除現在的配置，否則會被拒絕

=== 265
zh: 建立失敗，是容量不夠還是編號用完了？
en: Creation failed. Was it capacity or identifiers?
--- zh
看 Status。Insufficient Capacity 是空間不夠；Identifier Unavailable 是數量到了上限，空間可能還很多。

兩種情況的處理方式不同。空間不夠就減少容量或刪除別的，編號用完只能刪掉既有的。

空間不夠時，支援 Error Information 的裝置會記下最大可以建立多少，不用自己一直試。
--- en
Look at the status. Insufficient Capacity means too little space. Identifier Unavailable means that the number of objects is at its limit, though plenty of space may remain.

They call for different actions. For space, ask for less or delete something. For identifiers, the only way is to delete an existing one.

When space is short, a device that supports Error Information records there the largest size that could be created, so there is no need to keep trying.
--- figures
B §5.2.3 F165 195 | 兩種 Status | 各代表缺少什麼
B §5.2.3.2 193-194 | Endurance Group 的條件和處理 | 和哪幾個數字比較
B §5.2.3.3 194 | NVM Set 的條件和處理 | 和 UEGCAP 比較
--- explain
同樣是容量不夠，還有一個容易漏掉的條件。建立 Endurance Group 時，除了剩餘容量，也要看 MEGCAP，它是單一 Group 的上限。所以可能出現「剩下 10 TB，要 6 TB 卻失敗」，因為一組最多只能 4 TB。

這裡說的是 Endurance Group 和 NVM Set。建立 namespace 時用的是另外的 Status，見 [[Q159]]。
--- confuse
Insufficient Capacity 表示裝置滿了 | 也可能是超過單一 Group 的上限
Identifier Unavailable 表示編號填錯 | 編號由 controller 分配，這裡說的是用完了
