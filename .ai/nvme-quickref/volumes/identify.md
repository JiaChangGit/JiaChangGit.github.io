slug: identify
zh: Identify、Namespace 與資料格式
en: Identify, Namespaces and Data Formats
intro-zh: Identify 能問到的資料很多，數字也長得很像。這一冊練習先選對要問的結構，再分清楚一個數字是上限、現在的數量，還是編號。
intro-en: Identify answers many questions, and its numbers look alike. This volume practises choosing the right structure first, and then telling a limit, a present count and an identifier apart.

=== identify-01
zh: 最多還能建立幾個 namespace，要看哪些數字？
en: How many more namespaces can be created, and which numbers tell?
--- zh
用數量的上限減掉已經建立的數量。上限看 MNAN，已經建立的看 Allocated 清單。NN 是編號的最大值，不是數量。

MNAN、MAXCNA 和 NN 都在 Figure 338；兩種清單用 Figure 336 的 CNS 選擇。

有名額不代表一定建得起來，還要看剩下的容量。
--- en
Take the limit on the count and subtract the namespaces that exist. The limit is MNAN and the existing ones are in the Allocated list. NN is the largest identifier, not a count.

MNAN, MAXCNA and NN are in Figure 338. The two lists are selected with a CNS value from Figure 336.

A free place does not promise success. The remaining capacity counts too.
--- figures
B338 370 | NN | NSID 最大可以到多少
B338 378 | MNAN、MAXCNA | 整個 subsystem 最多幾個；這個 controller 最多能附加幾個
B336 | Active 和 Allocated 清單的 CNS | 已經建立的有哪些；附加在這個 controller 的有哪些
B446 447 | SEL | 建立、刪除，或恢復成預設的設定，是同一個命令的不同動作
N134 | NSZE、NCAP | 建立時還要填大小和容量
--- explain
管理程式把 NN 顯示成「最多可建立的數量」，使用者建到一半就失敗了。這三個數字要分開看：

```draw 760 250 | 三個數字的分別。NN 是編號的上限，編號可以不連續。MNAN 是整個 subsystem 可以有幾個。MAXCNA 是一個 controller 可以附加幾個。已建立的數量要從清單數出來。
box a 10 40 230 90 "① NN\n編號最大到多少" dash
box b 265 40 230 90 "② MNAN\n整個 subsystem\n最多幾個" accent
box c 520 40 230 90 "③ MAXCNA\n這個 controller\n最多附加幾個" soft
text 125 160 "不是數量，可以跳號" middle muted
line 380 130 380 166 arrow
text 380 188 "減掉 Allocated 清單的數量" middle accent
line 635 130 635 166 arrow
text 635 188 "減掉 Active 清單的數量" middle muted
caption 依 Base 2.4 Figure 338 和 Figure 336 整理。
```

要回答「還能建立幾個」，用 ② 減掉 Allocated 清單的數量。要回答「這個 controller 還能附加幾個」，用 ③ 減掉 Active 清單的數量。建立和附加是兩個步驟，兩個答案可能不一樣。

② 有一個例外：MNAN 是 0，表示 controller 沒有另外回報上限，這時才用 NN 當依據，不是「沒有限制」。

名額夠了，再看容量。N134 的 NSZE 和 NCAP 是建立時要填的，沒有足夠的容量，一樣會失敗，見 [[Q158]] 和 [[Q265]]。
--- confuse
NN 就是可以建立的數量 | NN 是編號的最大值
MNAN 是 0，表示沒有限制 | 表示沒有另外回報，改看 NN
能建立，就能附加到這個 controller | 附加有自己的上限 MAXCNA
有名額就一定建得成 | 還要看容量和格式

=== identify-02
zh: namespace 明明存在，為什麼這個 controller 看不到？
en: The namespace exists. Why can this controller not see it?
--- zh
它存在，但沒有附加到這個 controller。Allocated 清單列出所有建立過的，Active 清單只列出附加到這個 controller 的。

用 Figure 336 的 CNS 分別讀兩份清單。想知道它附加在哪裡，再讀這個 namespace 附加的 controller 清單。

只看 Active 清單，會把沒有附加誤判成資料不見了。
--- en
It exists but is not attached to this controller. The Allocated list holds every created namespace, and the Active list only those attached here.

Read both lists with the CNS values in Figure 336. The list of controllers attached to that namespace shows where it is.

With the Active list alone, a detached namespace looks like lost data.
--- figures
B336 | Active Namespace ID list | 附加在這個 controller 的
B336 | Allocated Namespace ID list | 整個 subsystem 裡建立過的
B336 | 附加到某個 namespace 的 controller 清單 | 它現在附加在哪裡
B443 | SEL | 附加和分離用哪個命令做
--- explain
盤點時發現少了一個 namespace，有人開始準備資料救援。先別急，多讀一份清單就知道：

```draw 760 250 | 三份清單。Allocated 清單有 2、9、27。Active 清單有 2、9。27 在前者不在後者，表示存在但沒有附加到這個 controller。再讀 27 的 controller 清單，看它附加在哪裡。
box a 10 40 220 90 "① Allocated 清單\n2、9、27" soft
box b 270 40 220 90 "② Active 清單\n2、9" soft
box c 530 40 220 90 "③ 27 的\ncontroller 清單" accent
line 230 85 266 85 muted
line 490 85 526 85 arrow
text 250 164 "27 在 ① 不在 ②：存在，但沒有附加" middle accent
text 640 164 "有：附加在別台" middle
text 640 188 "空的：沒有附加給任何人" middle
caption 編號是舉例，依 Base 2.4 Figure 336 整理。
```

① 和 ② 比一比，就知道 27 還在，只是這個 controller 沒有附加它。**不在 Active 清單，不等於不存在。**

③ 回答下一個問題：它在別的 controller 那裡，還是建立之後一直沒有附加。兩種情況的處理不同，見 [[Q160]]。

讀清單還有一個陷阱。一次回傳的數量有上限，namespace 很多時，要用最後一個 NSID 接著往下讀。只讀第一次的結果，後面的也會「看不到」。兩份清單的觀念見 [[Q45]]。
--- confuse
Active 清單沒有，就是被刪除了 | 可能只是沒有附加到這個 controller
一次就能讀到全部的 namespace | 數量多時要接著讀
換一個 controller 讀，Active 清單會一樣 | 每個 controller 各有自己的

=== identify-03
zh: 重開機之後 NSID 變了，怎麼確認是同一份資料？
en: The NSID changed after a restart. How can one tell it is the same data?
--- zh
比對 namespace 的識別碼，例如 UUID，不要比 NSID 或容量。NSID 是命令用的編號，可能會變。

讀 Namespace Identification Descriptor list，用 Figure 342 的欄位先看種類和長度，再取出識別碼。

識別碼相同，表示是同一個 namespace，不表示裡面的資料沒有改過。
--- en
Compare an identifier of the namespace, such as its UUID, not the NSID or the size. An NSID is a number for commands and may change.

Read the Namespace Identification Descriptor list. Figure 342 gives the type and length of each entry before the identifier itself.

Equal identifiers mean the same namespace. They do not mean that its data is unchanged.
--- figures
B336 | Namespace Identification Descriptor list 的 CNS | 要讀哪一份結構
B342 | NIDT | 這一筆是哪一種識別碼
B342 | NIDL、NID | 識別碼多長、從哪裡開始
B346 391 | UIDREUSE | 舊的識別碼會不會給新的 namespace 再用
--- explain
開機前資料在 NSID 3，開機後 3 不見了，多了一個 9，大小完全相同。可以直接掛載嗎？

```draw 760 240 | 一份識別碼清單由好幾筆組成，每一筆依序是種類、長度、識別碼。先看種類找到 UUID，再依長度取出內容，比較開機前後。
text 10 30 "Namespace Identification Descriptor list" start strong
box a 10 46 110 60 "① NIDT\n種類" soft
box b 124 46 110 60 "② NIDL\n長度" soft
box c 238 46 180 60 "③ NID\n識別碼" accent
box d 440 46 150 60 "下一筆：種類……" dash
box e 594 46 156 60 "……" dash
line 328 106 328 146 arrow accent
text 328 168 "開機前後比這個" middle accent
text 120 168 "不要把這兩格一起比" middle muted
caption 依 Base 2.4 Figure 342 整理。
```

先看 ① 找到想要的種類，再用 ② 知道要取多長，③ 才是真正的識別碼。把整筆連同 ① 和 ② 一起當成識別碼，兩個工具讀出來的結果就會不同。

有些裝置沒有 UUID，只有 NGUID 或 EUI64。這時要看 Figure 346 的 UIDREUSE：如果識別碼可能重複使用，刪掉再建立的新 namespace，也可能拿到舊的識別碼。

都沒有識別碼時，只靠大小相同，不能下結論。該選哪一種識別碼，見 [[Q340]]。
--- confuse
NSID 一樣，就是同一個 namespace | NSID 是編號，可能重新分配
大小一樣，應該就是同一個 | 大小不能證明身分
UUID 一樣，資料就沒有被改過 | 只證明是同一個 namespace
識別碼永遠不會重複 | 要看 UIDREUSE

=== identify-04
zh: NSZE、NCAP、NUSE 三個數字，各在說什麼？
en: What do NSZE, NCAP and NUSE each describe?
--- zh
NSZE 是位址的範圍，NCAP 是最多能配置多少，NUSE 是現在配置了多少。三個是同一個 namespace 的三種看法，不能相加。

三個都在 Figure 123，單位是 LBA。一個 LBA 多大，要從 FLBAS 找到現在用的格式，再看 Figure 125 的 LBADS。

NUSE 不是檔案系統的已用空間。
--- en
NSZE is the range of addresses, NCAP the most that can be allocated and NUSE what is allocated now. They are three views of one namespace and must not be added.

All three are in Figure 123 and count LBAs. The size of an LBA comes from the format chosen in FLBAS, read in LBADS of Figure 125.

NUSE is not the space used by a file system.
--- figures
N123 85 | NSZE、NCAP、NUSE | 位址範圍、可配置的上限、目前配置的數量
N123 86 | FLBAS | 現在用的是第幾種格式
N125 | LBADS、MS | 那種格式的 LBA 多大、有沒有 metadata
--- explain
容量報表把三個數字加起來，比實體容量還大。其實它們是同一塊空間，由大到小：

```draw 760 240 | 三條長度不同的橫條。NSZE 最長，是位址的範圍。NCAP 較短，是最多能配置的數量。NUSE 最短，是目前配置的數量。三條從同一個起點開始，互相包含。
text 130 53 "① NSZE" end strong
box a 142 30 600 38 "位址從 0 到 NSZE 減一" soft
text 130 107 "② NCAP" end strong
box b 142 84 400 38 "最多可以配置這麼多" soft
text 130 161 "③ NUSE" end strong
box c 142 138 180 38 "現在配置了這麼多" accent
text 560 108 "超過就沒有空間" start muted
text 340 162 "寫入會增加，deallocate 可能減少" start muted
caption 依 NVM Command Set 1.3 Figure 123 整理，長度只是示意。
```

① 大於 ② 的 namespace，表示位址範圍比能配置的還大，這就是 thin provisioning。這種情況下，位址還沒用完，寫入也可能因為超過 ② 而失敗。

③ 由 controller 計算。檔案系統刪了檔案，沒有 deallocate，③ 就不會變小；配置的單位也可能比一個 LBA 大。所以要問「檔案還能存多少」，要去問檔案系統。

三個數字都是 LBA 的數量。換算大小之前，一定要先從 FLBAS 找到格式，再看 LBADS。大小和容量為什麼分開，見 [[Q158]]；剩餘容量看哪裡，見 [[Q262]]。
--- confuse
三個數字可以相加 | 是同一個 namespace 的三種看法
NSZE 是最後一個 LBA 的編號 | 是數量，最後一個編號要少一
NUSE 就是檔案用掉的空間 | 它是 controller 配置的數量
單位是 byte | 是 LBA，大小看格式

=== identify-05
zh: 資料長度沒有超過，為什麼還是碰到 MDTS？
en: The data is not too long. Why is MDTS still exceeded?
--- zh
可能是 metadata 也算進去了。metadata 和資料放在一起傳時，要看 CTRATT 的 MEM，才知道 MDTS 算不算它。

上限在 Figure 338 的 MDTS，單位是 CAP.MPSMIN 的頁大小（Figure 36）。每個 LBA 的 metadata 看 Figure 125 的 MS。

MDTS 用的是 MPSMIN，不是 Host 在 CC 選的頁大小。
--- en
Metadata may be counted as well. When it travels with the data, MEM in CTRATT says whether MDTS includes it.

The limit is MDTS in Figure 338, in units of the CAP.MPSMIN page size of Figure 36. The metadata per LBA is MS in Figure 125.

MDTS is based on MPSMIN, not on the page size the host chose in CC.
--- figures
B338 342 | MDTS | 一筆命令最多傳多少
B338 344-345 | CTRATT 的 MEM | 算 MDTS 時，包不包含 metadata
B36 56 | MPSMIN | MDTS 的單位
N123 86 | FLBAS | 用哪一種格式；metadata 是不是和資料放在一起
N125 | LBADS、MS | 每個 LBA 的資料和 metadata 各多大
--- explain
同一個程式，在沒有 metadata 的碟上正常，換到有 metadata 的碟就被拒絕。資料的長度一點都沒有變：

```draw 760 240 | 一筆傳輸由資料和 metadata 組成。MEM 為 0 時，兩者加起來和 MDTS 比較，可能超過。MEM 為 1 時，只拿資料和 MDTS 比較。
text 130 64 "① MEM=0" end strong
box a 142 40 400 40 "資料" soft
box b 546 40 130 40 "metadata" accent
line 562 24 562 96 dash
text 562 18 "MDTS" middle muted
text 690 64 "超過" start accent
text 130 150 "② MEM=1" end strong
box c 142 126 400 40 "資料" soft
box d 546 126 130 40 "不計入" dash
line 562 110 562 182 dash
text 690 150 "沒有超過" start muted
text 380 218 "虛線是同一個上限" middle muted
caption 依 Base 2.4 Figure 338 的 MDTS 和 CTRATT 整理，長度只是示意。
```

① 和 ② 的資料一樣長，上限也一樣，差別只在 MEM。所以看到 MDTS，要順便翻到 CTRATT，兩個欄位隔了好幾頁。

另一個常見的錯是單位。MDTS 的單位是 controller 支援的最小頁，寫在 CAP.MPSMIN。Host 在 CC 選了比較大的頁，上限不會跟著變大。

MDTS 是 0，表示這個欄位沒有設上限，不表示每種命令都能無限長，個別命令可能還有自己的限制。觀念見 [[Q321]]。
--- confuse
MDTS 只看資料的長度 | 要看 MEM，metadata 可能也算
CC.MPS 選大一點，上限就變大 | 單位是 MPSMIN
MDTS 是 0，表示不能傳 | 表示這裡沒有設上限

=== identify-06
zh: 限制的欄位是 0，是沒有限制，還是不支援？
en: A limit field is 0. Does it mean no limit or no support?
--- zh
要先看支援不支援，再看限制。以 Dataset Management 為例，ONCS 的 bit 說有支援，限制欄位的 0 才是「沒有回報限制」。

支援看 Figure 338 的 ONCS，限制看 Figure 129 的 DMRL、DMRSL 和 DMSL。

0 在每個欄位的意思不同，一定要看那一列的說明。
--- en
Check support first and limits second. For Dataset Management, a limit of 0 means that no limit is reported only once ONCS shows support.

Support is in ONCS of Figure 338. The limits are DMRL, DMRSL and DMSL in Figure 129.

The meaning of 0 differs from field to field, so read the text of that row.
--- figures
B338 371-372 | ONCS 的 NVMDSMSV | 這個命令有沒有支援，以及限制欄位怎麼解讀
N129 104-105 | DMRL、DMRSL、DMSL | 一次能給幾個範圍、每個多長、總共多長
N47 | 一個範圍的格式 | 限制的是哪些數字
--- explain
兩台裝置的三個限制都是 0。一台能用 Dataset Management，另一台不能。同樣是 0，為什麼？

```draw 760 250 | 判斷順序。先看 ONCS 的 NVMDSMSV。為 1 表示支援，這時限制欄位是 0 表示沒有回報限制。為 0 時，要看三個限制欄位是不是都不是 0，全部是 0 就是不支援。
box a 10 90 190 70 "① NVMDSMSV\n是多少？" accent
line 200 110 256 64 arrow
line 200 140 256 188 arrow
box b 260 30 210 64 "是 1：有支援"
box c 260 156 210 64 "是 0：再看三個\n限制欄位"
line 470 62 526 62 arrow
line 470 188 526 188 arrow
box d 530 30 220 64 "② 限制是 0：\n沒有回報限制" soft
box e 530 156 220 64 "③ 全部是 0：\n不支援" soft
caption 依 Base 2.4 Figure 338 的 ONCS 和 NVM Command Set 1.3 Figure 129 整理。
```

② 和 ③ 的限制欄位一模一樣，差別在 ①。所以工具只看限制欄位，一定會猜錯其中一台。

會有兩種判斷方式，是因為舊的裝置沒有 NVMDSMSV 這個 bit，要靠限制欄位不是 0 來表示支援。讀規格時看到「cleared to 0 而且……」這種句子，後面的條件不能省略。

確定支援以後，每個範圍還是要照 Figure 47 的格式填，也要在 namespace 的範圍裡。
--- confuse
0 就是不支援 | 要先看支援的 bit
0 就是沒有限制 | 在某些欄位是「沒有回報」，意思依欄位而定
兩台的欄位一樣，行為就一樣 | 還要比支援的 bit

=== identify-07
zh: 軟體認得這份 log，controller 就一定有嗎？
en: The software knows a log page. Does the controller have it?
--- zh
不一定。軟體認得的是規格裡的名稱，controller 有沒有做，要看 Supported Log Pages。

讀 Supported Log Pages 這份 log，用 Figure 211 的 LSUPP 看目標那一項。支援之後，才去看那份 log 自己要填什麼。

支援不代表裡面有資料。沒有事件、還沒產生、不支援，是三件事。
--- en
Not necessarily. The software knows names from the specification. Whether this controller implements one is shown in Supported Log Pages.

Read that log and look at LSUPP of the wanted entry in Figure 211. Only then see which fields the log itself needs.

Support does not mean content. No event, not yet created and not supported are three different things.
--- figures
B211 218 | LSUPP | 這份 log 有沒有支援
B211 218 | IOS | 起點能不能用第幾筆資料來算
B204 | LID、LSP、RAE | 讀取時，共同的部分怎麼填
B205 | LSI | 有些 log 要指定對象
B208 | OT、CSI | 起點的單位；屬於哪個 command set
--- explain
工具的選單列出二十幾份 log，點下去有一半得到錯誤。使用者以為碟壞了：

```draw 760 240 | 三步。先看支援，不支援就不要送。支援之後，依那份 log 的規則填欄位。讀回來以後，再分清楚是空的還是還沒產生。
box a 10 50 220 90 "① 有沒有支援？\nLSUPP" accent
line 230 95 266 95 arrow
box b 270 50 220 90 "② 欄位怎麼填？\n對象、動作、長度" soft
line 490 95 526 95 arrow
box c 530 50 220 90 "③ 裡面有東西嗎？\n空的、還沒產生" soft
text 120 170 "不支援：不要顯示" middle muted
text 380 170 "填錯：是自己的問題" middle muted
text 640 170 "空的：是正常結果" middle muted
caption 依 Base 2.4 Figure 211 和 §5.2.13 整理。
```

① 是 controller 自己的回答，和軟體會不會解碼無關。選單應該先讀這一份，再決定要顯示哪些。

② 失敗時，錯在命令，不在 log。每份 log 要的欄位不同，共同的圖只告訴你欄位在哪裡，要填什麼得看那份 log 自己的章節。

③ 最容易寫錯報告。**空的紀錄是正常的結果，不是讀取失敗**，畫面上要和「不支援」分開。觀念見 [[Q69]]，該看哪一份見 [[Q71]]。
--- confuse
規格有這份 log，每台都讀得到 | 要看 LSUPP
支援就一定有資料 | 可能還沒有發生過
讀不到就是不支援 | 也可能是欄位填錯

=== figures
B333 | Identify 命令的 Dword 10。CNS 決定要哪一種結構，CNTID 只有部分 CNS 會用到。 | Dword 10 of Identify. CNS chooses the structure, and CNTID is used by some CNS values only.
N127 | 和 NVM Command Set 有關的 namespace 資料：保護資訊的能力、Storage Tag，以及延伸的 LBA 格式。 | Namespace data of the NVM Command Set: protection information capabilities, the Storage Tag and the extended LBA formats.
N128 | 一種延伸 LBA 格式的細節：保護資訊用多長的 Guard，Storage Tag 占多少。 | The details of one extended LBA format: the width of the Guard and the size of the Storage Tag.
