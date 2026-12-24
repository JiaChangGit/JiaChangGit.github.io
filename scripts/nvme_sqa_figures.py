"""Focused source-figure teaching for the SQ Associations dependencies."""
EXAMPLES = {}
GUIDES = {}
MEMBERS = {}


def example(number, takeaway, worked, en):
    EXAMPLES[number] = dict(takeaway=takeaway, example=worked, en=en)


def group(key, title, relation, numbers, *rows):
    ident = 'sqa-' + key
    GUIDES[ident] = dict(id=ident, title=title, relation=relation, headers=['表裡寫的', '意思', '容易看錯的地方'], rows=list(rows))
    for number in numbers:
        MEMBERS[number] = ident


def lesson(figure):
    return EXAMPLES[int(figure['number'])]


def guide(figure):
    return GUIDES[MEMBERS[int(figure['number'])]]


example(67, '圖上的外框是 Set，框裡是 namespace。先看 namespace 在哪個框，才知道命令該放進哪一條 SQ。',
 'A1、A2、A3 三個 namespace 都在 Set A 的框裡，所以給它們的讀寫命令，可以共用同一條對應到 Set A 的 SQ。不用一個 namespace 開一條。',
 'Namespace containment determines the set an SQ should serve; completion destinations do not change storage membership.')
group('membership-fields','外框是 Set，裡面的格子是 namespace',
 '這張圖只畫儲存空間怎麼分，沒有畫 SQ 或 CQ。SQ（Submission Queue）是主機放命令的佇列，CQ（Completion Queue）是控制器放完成通知的佇列。', [67],
 ('NVM Set A／B／C','外框是 Set：把儲存空間在邏輯上分成好幾塊，每一塊是一個 Set。A、B、C 只是圖上的代稱。','真正設定的時候用編號，例如 7，不是用字母。'),
 ('NS A1～A3、B1～B2、C1','NS 就是 namespace。已經格式化、有儲存空間的 namespace，整個放在同一個 Set 裡，不會跨兩個。','每個 Set 裡的 namespace 數量可以不一樣。'),
 ('Unallocated','這個 Set 裡還沒有分給任何 namespace 的空間。','它不是另一個 Set，也不是空的 SQ，不能對它下讀寫命令。'))

example(338, '三個 bit 回答「有沒有這個功能」。它們沒有告訴你哪一條 SQ 對應到哪個 Set。',
 '一個控制器支援 Set，也支援可預測延遲模式，但是 SQA 那個 bit 是 0。這時候就算三個 bit 有兩個是 1，還是不能用 SQ 對應 Set 的功能。',
 'The three CTRATT bits report support, not a list of queue associations or the current window.')
group('capability-fields','三個 bit 都是 1，才能用這個功能',
 '這三個 bit 在 Identify Controller 回覆裡的 CTRATT（Controller Attributes）那一格，bytes 99:96。這裡只列這一篇要用的，其他 bit 各有自己的意思，不是空的。',[338],
 ('SQA（SQ Associations）：bit 8','1 是支援「把 SQ 對應到某個 Set」，0 是不支援。','1 只表示會做，不表示已經有 SQ 對應好了。'),
 ('PLM（Predictable Latency Mode）：bit 5','1 是支援可預測延遲模式。有 SQA 的控制器，這個 bit 也一定要是 1。','不能從這裡看出哪個 Set 已經打開這個模式。反過來，要用這個模式，不一定要有 SQA。'),
 ('NSETS（NVM Sets）：bit 2','1 是支援把儲存空間分成 Set。有 SQA 的控制器，這個 bit 也一定要是 1。','支援 Set，不等於支援 SQA。'),
 ('怎麼一起檢查','只看這三個 bit，三個都是 1 就可以用。','其他 bit 是 0 或 1 都沒關係，不要拿整格的數字去比。'))

example(751, '綠色和紅色是同一個 Set 在不同時間的狀態，不是兩個 Set。',
 '一個 Set 本來在「延遲可以預測」的時段，後來要整理資料，就換到另一個時段。對應到它的 SQ 沒有變，還是對應同一個 Set。',
 'DTWIN and NDWIN are successive operating windows of a set, not two different sets or fixed-duration slots.')
group('window-fields','同一個 Set，輪流在兩種時段工作',
 '時間從左往右走。圖上沒有寫時間刻度，所以不能用方塊的寬度算出一段有多久。',[751],
 ('綠色：DTWIN（Deterministic Window）','這段時間，Set 的讀寫延遲可以預測。主機要遵守讀取量、寫入量和時間的限制，才能留在這裡。','兩條 SQ 對應同一個 Set，用掉的量要合起來算。'),
 ('紅色：NDWIN（Non-Deterministic Window）','這段時間，Set 在為下一個綠色時段做準備，延遲不能預測。例如在背景整理儲存媒體。','不是壞掉，也不用把資料搬到別的 Set。'),
 ('從綠色換到紅色','三種情形會換：主機自己要求；用量超過典型值或最大值；發生 Deterministic Excursion，也就是很少見、控制器必須馬上處理的狀況。後兩種由 Set 自己換。','SQ 對應得對，命令也放對了，用量超過還是可能換過去。'),
 ('圖例和方塊寬度','顏色代表時段。規格沒有給固定的長度，也沒有給兩種時段的比例。','綠色畫得比較長，不代表它一定比較久。'))

example(333, 'CNS 選要問什麼問題，CNTID 是控制器的編號。要問某個 namespace，編號不是填在這一格。',
 '想知道第 21 個 namespace 在哪個 Set，要把 21 填在命令共同的 NSID 那一格。填到 CNTID，意思就變成「第 21 個控制器」。',
 'CNS in CDW10 chooses the question; CNTID is not a namespace identifier.')
example(334, 'CDW11 後半段的意思，看 CNS 選了什麼才知道。',
 '問 Set 清單的時候，後半段填的是「從哪個 Set 編號開始列」。改問一個 namespace 的時候，後半段沒有定義，要留 0，不能拿來指定 Set。',
 'CDW11’s low 16 bits depend on CNS; they are not a set selector for every Identify query.')
example(336, '先用 CNS 找到那一列，再看 Y 和 N：這次要不要填 namespace 編號、控制器編號和命令集。',
 '問控制器會什麼、問 Set 清單，兩種都不看 namespace 編號。問一個 namespace 的共同資料，才會看。命令裡有那一格，不表示每次都用得到。',
 'Choose the response using the CNS row, then read Y/N for whether each selector is used.')
group('identify-command-fields','同一個 Identify 命令，可以問三種問題',
 '這一篇只用到三種：控制器會什麼、有哪些 Set、一個 namespace 在哪個 Set。CDW（Command Dword）是命令裡 4 個 byte 的一格，後面的數字是第幾格。',[333,334,336],
 ('Figure 333：CNS，bits 7:0','01h 問控制器會什麼，04h 問 Set 清單，08h 問一個 namespace 的共同資料。bits 15:8 保留。','三種回答的格式都不一樣，問哪一種就照哪一種的表讀。'),
 ('Figure 333：CNTID，bits 31:16','這三種問題都用不到。主機必須填 0，控制器必須忽略它。','0 本身也是有效的控制器編號，所以看到 0，不能當成主機指定了控制器。'),
 ('Figure 334：CSI，bits 31:24','選命令集用的，這三種問題都用不到。主機應該填 0，控制器應該忽略它。','沒有填 0，控制器可以中止命令，原因是 Invalid Field in Command。'),
 ('Figure 334：CNSSID，bits 15:0','問 Set 清單時，填「從哪個編號開始」。另外兩種問題沒有定義，屬於保留。bits 23:16 也保留。','填 7 是從 7 開始往上找，不是只問 7 這一個。'),
 ('Figure 336：O／M 和 Y／N','M 是一定要支援，O 是可以不支援。Y 是這次會用到那一格，N 是不會。01h 和 08h 是 M，04h 是 O。','Set 清單標 O，但要把 SQ 對應到 Set，就需要清單裡的編號。'),
 ('NSID','只有 08h 會用到：填哪個 namespace，就回答那一個。','一次只回答一個。要知道三個 namespace 各在哪個 Set，就要問三次。'))

example(343, '填的是「從哪個 Set 編號開始」，而且包含那個編號。',
 '有 7、9、37 三個 Set，從 9 開始問，會拿到 9 和 37。接著要問後面還有沒有，就從 38 開始。編號不一定連續，下一個可能是 100。',
 'The starting identifier is an inclusive lower bound, not an entry index or page number.')
example(344, '開頭寫有幾筆，後面一筆接一筆，每筆一樣長。',
 '開頭寫 2，就只讀前兩筆。後面補的 0 不是第三個 Set。開頭寫 0，就是一筆都沒有，不是有一筆。',
 'NUMENT is a direct count; record locations use a 128-byte header and 128-byte stride.')
example(345, '一筆資料裡有三種東西：Set 的編號、速度的參考值、容量。用途不一樣，不能混用。',
 '編號 9 可以拿來建立 SQ 的對應。典型讀取時間的單位是 100 奈秒，寫 120 就是 12 微秒。容量的單位是 byte，和 SQ 要開多長沒有關係。',
 'One entry combines identity, performance references and storage capacity; the values have different uses and units.')
group('set-list-fields','先問清單，再從每一筆裡找出 Set 的編號',
 '三張表接著看：Figure 343 填從哪裡開始，Figure 344 找到每一筆的位置，Figure 345 讀一筆裡的內容。清單照編號從小排到大，只列出回答的這個控制器用得到的 Set。',[343,344,345],
 ('Figure 343：NVMSETID，CDW11 bits 15:0','從哪個編號開始列，包含它自己。','要接著問，就填上一批最後一個編號加 1。已經是最大的 FFFFh，就不要再加，不然會回到開頭。'),
 ('Figure 344：NUMENT，byte 0','這次有幾筆，0 到 31。bytes 127:1 保留。','寫多少就是多少，不用再加 1。'),
 ('Figure 344：第 i 筆的位置','i 從 0 開始數。起點是 128+i×128，每一筆長 128 bytes。','第幾筆、從哪個 byte 開始、Set 的編號，是三個不同的數字。'),
 ('Figure 345：NSETID bytes 1:0，ENDGID bytes 3:2','NSETID 是這個 Set 的編號。ENDGID 是它屬於哪個 Endurance Group，也就是一起計算壽命的一群。','bytes 的位置是從這一筆的開頭算，不是從整份清單的開頭算。'),
 ('R4KRT：bytes 11:8','隨機讀 4 KiB 的典型時間，單位 100 奈秒。例如 120×100 ns=12 μs。條件是：Set 在綠色時段，而且整個 Set 只有一個命令還沒完成。','兩條 SQ 各有一個命令沒完成，加起來就是兩個，已經不符合這個條件。'),
 ('OWS：bytes 15:12','一次寫多大最有效率，單位是 byte。0 是沒有說。','同一個 Set 裡的 namespace 格式不同、沒辦法給出共同的大小時，這一格應該是 0。它不是 SQ 可以放幾個命令。'),
 ('TNVMSC bytes 31:16，UNVMSC bytes 47:32','整個 Set 的容量，和還沒分出去的容量，單位都是 byte。','兩個相減，才是已經分出去的。'),
 ('Reserved：bytes 7:4、127:48','保留，不要拿來解讀。','下一筆從 128 bytes 之後開始，不是接在最後一個有用的欄位後面。'))

example(346, '問一個 namespace，回答裡會寫它在哪個 Set。',
 '回答寫 9，所以這個 namespace 的命令要放進對應到 Set 9 的 SQ。改成問「全部的 namespace」，這一格一定是 0，看不出誰在哪個 Set。',
 'NVMSETID for a specific active NSID supplies membership; an all-namespaces capability query does not.')
group('namespace-fields','回答裡有兩種歸屬：哪個 Set、哪個 Endurance Group',
 '這是 CNS 08h 的回答，每個命令集都通用。這裡只看兩格，再加上表裡 Reported 那一欄。',[346],
 ('先看問的是誰','要問一個正在使用中（active）的 namespace，才會有它的資料。問到沒在使用的，回來全部是 0。','全部是 0，不能當成「它在 Set 0」。'),
 ('NVMSETID：bytes 11:10','這個 namespace 在哪個 Set。控制器不支援 Set，或這個 namespace 沒有格式化好的儲存空間，就是 0。','SQ 要照這裡的 Set 編號選，不是照 namespace 的編號選。'),
 ('ENDGID：bytes 13:12','這個 namespace 屬於哪個 Endurance Group。不支援這個功能，或沒有格式化好的儲存空間，就是 0。','一個 Group 可以有好幾個 Set。Group 一樣，不代表 Set 一樣。'),
 ('Reported 欄：No','問「全部的 namespace」（NSID 填 FFFFFFFFh）時，這兩格不會回答，都是 0。','控制器不支援 Namespace Management 的話，這樣問可能直接被中止，原因是 Invalid Namespace or Format。'))

example(575, 'PRP1 寫的是「這條 SQ 放在主機記憶體哪裡」，和 namespace 的資料放在哪裡沒有關係。',
 'SQ 在記憶體裡是連續的一整塊，PRP1 就直接寫它的開頭。如果分散在好幾頁，PRP1 寫的是一張清單的位置，清單裡才寫每一頁在哪裡。',
 'PC determines whether PRP1 names contiguous queue memory or a PRP List; neither is a namespace address.')
example(576, '前半段填要放幾個命令，後半段填這條 SQ 的編號。',
 '想要第 3 條 SQ 可以放 64 個命令，前半段要填 63，因為這一格是從 0 開始算。填 64 的話，會變成 65 個。',
 'QSIZE encodes count minus one, while QID names the queue: 003F0003h creates a 64-entry SQ3.')
example(577, 'CQID 決定命令做完之後，通知送到哪一條 CQ。同一格裡還有記憶體的放法和優先順序。',
 '第 3 條 SQ 可以指定把通知送到第 2 條 CQ，兩個編號不用一樣。優先順序那兩個 bit 填 0 是最急，但控制器沒有用「加權輪流」的話，這個值會被忽略。',
 'CQID selects the completion destination; PC describes memory and QPRIO matters only under its specified arbitration mechanism.')
example(578, '把 SQ 對應到 Set，就是在建立 SQ 的時候填這一格。填 0 是不對應任何一個。',
 '清單裡有 Set 7，建立 SQ 時填 7，這條 SQ 就對應到它。填 99，但清單裡沒有，控制器會拒絕建立。',
 'NVMSETID supplies the set association at creation; zero explicitly means no specific association in this command.')
example(579, '建立失敗的原因有三種。它們說的是「建立」這件事，和之後命令放對 SQ 沒有，是兩回事。',
 '指定的 CQ 還沒建立，是一種原因。SQ 的編號已經有人用了，是另一種。填了不存在的 Set 不在這張表裡，它用的是一般的 Invalid Field in Command。',
 'Creation status values must be read with their status category and triggering fields; they do not specify later I/O routing validation.')
group('create-command-fields','建立 SQ 要回答四件事',
 '放在哪裡、放幾個命令、通知送到哪裡、對應哪個 Set。五張表照這個順序看。這裡先假設 SQ 放在主機的記憶體。',[575,576,577,578,579],
 ('Figure 575：PRP1，bits 63:0','PC 是 1，填連續記憶體的開頭；PC 是 0，填頁面清單（PRP List）的位置。兩種都要對齊記憶體的一頁，頁有多大看 CC.MPS。','頁內的偏移必須是 0，清單裡的每一項也是。不是 0 的話，控制器應該回報 PRP Offset Invalid。'),
 ('PRP List 要留多久','SQ 刪除成功，或控制器重設之前，主機必須讓清單留在原來的位置，內容也不能改。','SQ 建立成功了，清單還是不能動。改了會怎樣，規格沒有定義。'),
 ('Figure 576：QSIZE，bits 31:16','這條 SQ 可以放幾個命令，填「數量減 1」。','填 0，或超過控制器支援的大小，控制器應該中止，原因是 Invalid Queue Size。'),
 ('Figure 576：QID，bits 15:0','這條 SQ 的編號，必須在 Number of Queues 回報的範圍裡。','填 0、超過範圍，或編號已經有人用，控制器應該中止，原因是 Invalid Queue Identifier。'),
 ('Figure 577：CQID，bits 31:16','命令做完，通知送到哪一條 CQ。那條 CQ 要先建立好。','填 0 或超出範圍，一定會被中止，原因是 Invalid Queue Identifier；範圍內但還沒建立，也一定會被中止，原因是 Completion Queue Invalid。建立 SQ 這個命令自己的通知，還是送到管理用的 CQ。'),
 ('Figure 577：QPRIO，bits 2:1','優先順序：0 是 Urgent，1 是 High，2 是 Medium，3 是 Low。','控制器用的是「加權輪流，而且有 Urgent 一級」才有用，不然一定會被忽略。bits 15:3 保留。'),
 ('Figure 577：PC，bit 0','1 是 SQ 在記憶體裡連續，0 是分散在好幾頁。','控制器要求一定要連續（CAP.CQR 是 1）時填 0，控制器應該回報 Invalid Field in Command。'),
 ('Figure 578：NVMSETID，bits 15:0','這條 SQ 對應到哪個 Set。填 0，或控制器不支援 SQA，就是不對應任何一個。bits 31:16 保留。','支援 SQA，填的編號又不在清單裡，一定會被中止，原因是 Invalid Field in Command。對應好之後，主機不應該把別的 Set 的命令放進來。'),
 ('Figure 579：0h、1h、2h','0h 是 CQ 還沒建立，1h 是佇列編號無效，2h 是大小無效，或還沒先設定好 CC.IOSQES（一個命令佔多大）。','這裡的 0h 是失敗，不是成功。狀態碼要連同類別一起看。'))

SOURCES = {
 67: ('3.2.2','107','model','NVM Sets and Associated Namespaces'),
 338: ('5.2.14.2.1','370-372','support','Identify – Identify Controller Data Structure, I/O Command Set Independent'),
 751: ('8.1.21','708-709','support','Deterministic and Non-Deterministic Windows'),
 333: ('5.2.14','363','inventory','Identify – Command Dword 10'),
 334: ('5.2.14','363','inventory','Identify – Command Dword 11'),
 336: ('5.2.14','364-365','inventory','Identify – CNS Values'),
 343: ('5.2.14.2.4','414','inventory','Command Dword 11 - CNS Specific Identifier'),
 344: ('5.2.14.2.4','415','inventory','NVM Set List'),
 345: ('5.2.14.2.4','415','inventory','NVM Set Attributes Entry'),
 346: ('5.2.14.2.8','416,419','inventory','I/O Command Set Independent Identify Namespace Data Structure'),
 575: ('5.3.2','555','create','Create I/O Submission Queue – PRP Entry 1'),
 576: ('5.3.2','555','create','Create I/O Submission Queue – Command Dword 10'),
 577: ('5.3.2','555-556','create','Create I/O Submission Queue – Command Dword 11'),
 578: ('5.3.2','556','create','Create I/O Submission Queue – Command Dword 12'),
 579: ('5.3.2','556-557','create','Create I/O Submission Queue – Command Specific Status Values'),
}
