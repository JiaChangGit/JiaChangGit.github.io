"""FDP figure lessons; each figure has a distinct takeaway and worked reading."""
EXAMPLES = {}
GUIDES = {}
MEMBERS = {}


def example(n, takeaway, worked, en, source='base'):
    EXAMPLES[source,n] = dict(takeaway=takeaway, example=worked, en=en)


def group(key, title, relation, numbers, *rows, source='base'):
    ident = 'fdp-'+key
    GUIDES[ident] = dict(id=ident,title=title,relation=relation,headers=['表裡寫的', '意思', '容易看錯的地方'], rows=list(rows))
    for n in numbers:
        MEMBERS[source,n] = ident


def token(f):
    return ('base' if f['source_id']=='NVME-BASE-2.4' else 'nvm',int(f['number']))


def lesson(f):
    return EXAMPLES[token(f)]


def guide(f):
    return GUIDES[MEMBERS[token(f)]]


example(70,'一個把手（Reclaim Unit Handle，RUH）在每一組空間裡，各指著一塊正在寫的。',
 '圖上每個把手橫跨所有的組，在每一組都連到一塊。4 組、4 個把手，就有 16 塊正在寫。這不是說整顆只有 16 塊，其他的在旁邊等著用。',
 'Each RUH references one RU per Reclaim Group, not one global media unit.')
example(730,'主機給的編號裡有兩個數字：第幾組，和表的第幾項。查表之後，才知道是哪個把手。',
 '表的第 1 項寫的是最後一個把手。所以「第 1 項」不是「1 號把手」，要先查這個 namespace 的表。',
 'NSID chooses the mapping, PID supplies RGID and PHNDL, and PHNDL selects the RUH.')
group('model','從主機的編號，走到真正寫的那一塊','兩張圖畫的是誰包含誰、誰指著誰，不是晶片真正的電路。Reclaim Unit（RU）是一塊一起回收的空間，Reclaim Group（RG）是一組 RU。',[70,730],
 ('Endurance Group → RG → RU','最外面是一起算壽命的一群，裡面分成好幾組（RG），每組有很多塊（RU）。','組的編號從 0 開始，4 組就是 0 到 3。'),
 ('RUH 0 到 NRUH-1','把手。每個把手在每一組各指著一塊。一塊最多被一個把手指著。','同一個把手，在第 1 組和第 2 組指的是不同塊。'),
 ('NSID → PHNDL → RUHID','用 namespace 找到它的表，用 PHNDL 找到表的第幾項，內容就是把手的編號（RUHID）。','表寫 [1,3]，第 1 項是 3 號把手。'),
 ('寫滿以後，箭頭換位置','把手改指同一組裡一塊空的。主機用的編號可以不變。','原來那一塊的資料還在。'))

example(731,'第一種把手：剛寫的時候分開，之後控制器搬資料，可以把不同把手的資料放到同一塊。',
 '圖的右邊，X、Y、Z 三個把手的舊資料被搬進同一塊。左邊新寫的資料還是各寫各的，沒有混在一起。',
 'Initially Isolated data from different RUHs may be combined during relocation within one RG.')
example(732,'第二種把手：連搬資料的時候，也只能和同一個把手的資料放在一起。',
 'X 的資料搬到 α，Y 搬到 β，Z 搬到 γ，箭頭沒有合在一起。資料還是會被搬，只是搬完仍然分開。',
 'Persistently Isolated data may move, but destination RUs preserve separation by originating RUH.')
example(295,'每個把手都寫著自己是哪一種。',
 '寫 1 是第一種，搬的時候可以混。寫 2 是第二種，搬完還是分開。這個 2 和編號怎麼切沒有關係，那是另外一格。',
 'RUHT controls isolation after relocation, not the PID bit layout.')
group('isolation','搬資料的時候，會不會混在一起','控制器為了清空一塊，會先把還有用的資料搬走（garbage collection）。α、β、γ 是圖上替目的地取的名字，命令裡沒有這些值。',[295,731,732],
 ('RUHT：byte 0','1h 是 Initially Isolated：剛寫時分開，搬的時候可以和同一種把手的資料放在一起。2h 是 Persistently Isolated：搬完也只能和同一個把手的資料在一起。','0h 和 3h 到 BFh 保留。C0h 到 FFh 由廠商定義，不能當成 1 或 2。'),
 ('bytes 3:1','保留。每一筆把手的說明共 4 bytes。','第 i 個把手，在這份配置的第 64+4×i 個 byte。'),
 ('只在同一組裡搬','兩種都一樣，不會搬到別的組。','分開是以把手為單位。兩個 namespace 用同一個把手，資料還是會在同一塊。'),
 ('圖上的三種塊','正在寫的、以前寫的（Previous RU）、搬過去的。','控制器搬資料，不是主機又寫了一次。'))

example(293,'一份清單，列出這群空間可以用哪幾種配置。每一種的長度可能不一樣。',
 '有兩種配置，第一種長 80 bytes，那第二種就從第 96 個 byte 開始。要選第二種，填的是 1，不是 96。',
 'The configuration list has a total size, zero-based count encoding, and variable-sized indexed descriptors.')
example(294,'一種配置，說明能不能用、分幾組、有幾個把手、一塊多大。',
 '4 組、4 個把手、一塊 1 GiB。這個 1 GiB 是一塊的大小，不是整群的容量。',
 'A configuration separates availability, PID layout, resource counts, and nominal sizes.')
group('configuration','有哪幾種配置可以選','先看清單有幾種，再一種一種往下讀。每一種都寫著自己有多長，加上去就是下一種的起點。',[293,294],
 ('清單開頭：NUMFDPC bytes 1:0、VER byte 2、SZE bytes 7:4','NUMFDPC 是有幾種配置，減 1。VER 一定是 0。SZE 是整份的長度。byte 3 和 bytes 15:8 保留。','NUMFDPC 是 1，就是 2 種。'),
 ('DSZE bytes 1:0','這一種配置的說明有多長，補齊的部分也算。','用它找下一種從哪裡開始。'),
 ('FDPA byte 2','bit 7（FDPCV）1 才能用，0 是現在不能用，主機應該跳過。bit 4（FDPVWC）有沒有揮發性的寫入快取，也就是斷電會消失的那種。bits 3:0（RGIF）編號裡有幾個 bit 拿來選組。bits 6:5 保留。','超過一組時，RGIF 一定不是 0。'),
 ('NRG bytes 7:4、NRUH bytes 9:8','有幾組、有幾個把手。直接寫數量，都不會是 0。','把手橫跨每一組，不能和組數相加。'),
 ('MAXPIDS bytes 11:10','一次最多可以更新幾個編號，減 1。一定小於組數乘把手數。','寫 7，一次最多 8 個。'),
 ('NNS bytes 15:12','用這種配置，最多可以建幾個 namespace。MNAN 不是 0 時不會超過 MNAN；是 0 時不會超過 NN。','和把手有幾個是兩回事。'),
 ('RUNS bytes 23:16、ERUTL bytes 27:24','RUNS 是一塊大約多大，單位 byte。ERUTL 是估計一塊最多可以被指著幾秒，過了控制器就可以換一塊。','ERUTL 是 0 表示沒有回報，不是 0 秒。bytes 63:28 保留。'),
 ('把手清單從 byte 64 開始，VSS byte 3、VS、PAD','每個把手 4 bytes，照編號從小到大。後面可以有廠商自己的資料（長度寫在 VSS），最後補 0，補到 8 的倍數。','3 個把手加 1 byte 廠商資料是 77，補成 80。'))

example(296,'只有一組，而且沒有留位置給「第幾組」時，整個編號就是「表的第幾項」。',
 '編號是 3，就是表的第 3 項。前面的 0 只是數字比較小，不是「第 0 組」。',
 'With one RG and RGIF=0, all sixteen PID bits encode PHNDL.')
example(297,'分成好幾組時，編號前面幾個 bit 是第幾組，後面是表的第幾項。',
 '配置說前面 2 個 bit 選組。編號 8001h 拆開，就是第 2 組、第 1 項。要先看配置，才知道從哪裡切。',
 'RGIF selects the width of the high RGID bits; the remaining low bits encode PHNDL.')
group('pid','把一個編號拆成兩個數字','這個編號叫 Placement Identifier（PID），寫入時附在命令裡。怎麼拆，看目前用的配置。',[296,297],
 ('RGIF 是 0，而且只有一組','整個編號就是 PHNDL，也就是表的第幾項。','編號 3 不是 3 號把手。'),
 ('RGIF 不是 0','最前面 RGIF 個 bit 是第幾組（RGID），剩下的是 PHNDL。','RGIF 是 2：前 2 個 bit 選組，後 14 個 bit 是第幾項。'),
 ('第幾組可以填多少','要比組數小。只有一組的時候，控制器一定不理會這一段。','有 3 組，位置放得下 0 到 3，但填 3 就超過了。'),
 ('第幾項可以填多少','這個 namespace 的表裡真的有的才行。','表只有兩項，就只能填 0 和 1，不管位置放得下多大的數字。'))

example(499,'打開這個功能時，先說是哪一群空間。',
 '填 2，是第 2 群（Endurance Group）。要用哪一種配置，填在下一格。',
 'FID 1Dh CDW11 selects ENDGID, not NSID or the configuration index.')
example(500,'這一格選用哪一種配置，還有開或關。',
 '選清單裡的第二種（編號從 0 算，填 1），並且打開，是 00000101h。打開 Directive 的命令裡，也可能看到一樣的數字，但是意思完全不同。',
 'FDPE and FDPCIDX select FDP state; the Save bit is in common CDW10.')
group('feature','打開 FDP','這是一個設定（FID 1Dh），以一整群空間為單位。',[499,500],
 ('CDW11 bits 15:0：ENDGID','要設定哪一群。bits 31:16 保留。','不是 namespace 的編號。'),
 ('CDW12：FDPCIDX bits 15:8，FDPE bit 0','FDPCIDX 選清單的第幾種配置，從 0 開始。FDPE 1 是開、0 是關。bits 31:16 和 bits 7:1 保留。','選的那一種，要標示為可以用。'),
 ('什麼時候才能改','要求存起來（SV 填 1），而且這一群還沒有任何 namespace。','已經有 namespace 還想改成不同的值，會得到 Command Sequence Error。一開始是關著的。'),
 ('讀目前的設定','SEL 不是 3 的話，答案的格式和 Figure 500 一樣，放在完成通知的 DW0。','SEL 是 3 時問的是能力，格式不同。'),
 ('改成功之後','事件紀錄和統計都清掉。和資料格式有關的 Identify 欄位也可能變。','不能拿改之前的統計和之後的相減。'))

example(650,'查詢狀態時，這一格寫「放到主機記憶體的哪裡」。',
 '先準備一塊放得下答案的記憶體，把位址填在這裡。答案不在命令裡，也不在這一格。',
 'Receive DPTR points to the host buffer that receives status.')
example(651,'這一格選要查什麼。1 是查這個 namespace 每一項、每一組的狀態。',
 '表有 2 項、空間有 4 組，會回來 8 筆。填 0 是什麼都不做，不是查第 0 項。',
 'Receive MO=01h requests each namespace PHNDL across all RGs.')
example(652,'這一格寫要拿多長的資料，算的是有幾個 4-byte，再減 1。',
 '答案有 272 bytes，就填 67。它不是有幾筆狀態。',
 'Receive NUMD encodes four-byte transfer units minus one.')
example(653,'答案的開頭寫有幾筆，後面每 32 bytes 是一筆。',
 '寫著 8 筆，開頭 16 bytes，加上 8 個 32 bytes，一共 272 bytes。只讀 16 bytes，只知道有幾筆，看不到內容。',
 'RUH Status has a descriptor count and a sixteen-byte header; NVM defines each descriptor.')
group('receive','查：每一項在每一組，現在怎麼樣','這個命令叫 I/O Management Receive。每一筆的內容，在下一組說明。',[650,651,652,653],
 ('DPTR；CDW10 的 MO bits 7:0','DPTR 是答案要放到哪裡。MO 填 1 是查狀態，0 是什麼都不做，FFh 由廠商定義，其他保留。','同樣是 1，在 Send 命令裡是另一個動作。'),
 ('CDW10 的 MOS bits 31:16、bits 15:8','查狀態用不到 MOS，和 bits 15:8 一樣保留。','不能用它指定只查某一組。'),
 ('CDW11：NUMD','有幾個 4-byte，再減 1。要的比答案長，後面補 0。','要的比較短，就只拿到前面一段。'),
 ('NRUHSD：bytes 15:14','有幾筆，直接寫數量。bytes 13:0 保留。','第 i 筆從第 16+32×i 個 byte 開始。'),
 ('不能查的時候，和答案的時間','NSID 填 0 或 FFFFFFFFh、FDP 沒打開，都會失敗。每一筆是處理到那一筆時的狀態，正在進行的寫入不一定算進去。','查到還剩多少，不會替你保留。'))

example(21,'每一筆說：這個編號對到哪個把手、大約還能寫多久、還能寫多少。',
 '還有 20 秒、還能寫 6 個 block。時間和空間各算各的，哪一個先到，都可能換一塊。',
 'NVM status separates PID mapping, remaining seconds, and writable logical blocks.',source='nvm')
group('status-fields','一筆狀態，32 bytes','排列的順序是先照第幾項，同一項裡再照第幾組。所以同一個把手在各組的狀態會排在一起。',[21],
 ('PID bytes 1:0、RUHID bytes 3:2','PID 是主機寫入時用的編號。RUHID 是查表之後的把手。','兩個數字不用一樣。'),
 ('EARUTR：bytes 7:4','現在指著的這一塊，估計還可以用幾秒。0 是沒有回報。','配置裡的 ERUTL 是最長可以多久，這裡是還剩多久。'),
 ('RUAMW：bytes 15:8','現在這一塊還能寫幾個 logical block。','換算成 bytes，可能比一塊的大小（RUNS）多，也可能少。'),
 ('Reserved；數字會變','bytes 31:16 保留。Reset 或 Flush 之後，RUAMW 可能變，也可能不變。','只當成當下的參考。'),source='nvm')

example(654,'更新的時候，這一格寫「清單在主機記憶體的哪裡」。',
 '查詢是裝置把答案寫過來，更新是裝置來拿清單。同一格，方向相反。',
 'Send DPTR points to the host-supplied PID list, reversing Receive’s direction.')
example(655,'這一格的 1 是「更新」：讓把手換到新的一塊。',
 '同樣填 1，用 Receive 命令是查狀態，用 Send 命令是換一塊。要先看是哪個命令。',
 'Send MO=01h means Update, whereas Receive MO=01h means Status.')
example(656,'一次要更新幾個編號，寫在這裡，要減 1。',
 '更新 2 個就填 1，和前一格合起來是 00010001h。一次最多幾個，看目前的配置。',
 'Update NPID is the zero-based count inside MOS, bounded by the active configuration.')
example(657,'清單很單純，一個接一個，每個編號 2 bytes。',
 '兩個編號 8000h 和 8001h，在記憶體裡是 00 80 01 80。數字小的那一半放在前面，和我們寫數字的順序相反。',
 'Each two-byte Update entry is a PID; it is not a status descriptor.')
group('send','換：讓把手指到新的一塊','這個命令叫 I/O Management Send。用在「這一批寫完了，下一批想從新的一塊開始」。',[654,655,656,657],
 ('CDW10：MO bits 7:0，MOS bits 31:16','MO 填 1 是更新，0 是什麼都不做，FFh 由廠商定義。更新時，MOS 整段就是 NPID。bits 15:8 保留。','這個命令沒有另外一格寫長度。'),
 ('NPID','清單有幾個，減 1。不能超過 MAXPIDS，也不能超過組數乘把手數。','MAXPIDS 是 7，一次最多 8 個。'),
 ('DPTR 指的清單','每個編號 2 bytes，第 i 個從第 2×i 個 byte 開始。','2 個編號一共 4 bytes。'),
 ('原來那一塊','已經寫過資料，一定換到另一塊空的。還是空的，可以換也可以不換。','舊資料還在，沒有被刪掉。'),
 ('填錯，或和寫入撞在一起','編號不對或太多，會得到 Invalid Field in Command。失敗時，可能已經有一部分換好了。','和更新同時進行的寫入，寫到舊的或新的都有可能。想分清楚，先等寫入做完再更新。'))

example(298,'一份清單，第幾筆就是幾號把手。',
 '第 3 筆就是 3 號把手，寫著它有沒有人用。它從第 32 個 byte 開始，32 和 3 不要弄混。',
 'Usage entries are indexed by RUHID and are eight bytes each.')
example(299,'每一筆只說這個把手是誰選的：沒人用、主機選的、控制器選的。',
 '寫 2 是控制器選的。就算有 5 個 namespace 共用，還是寫 2，它不是在數有幾個。',
 'RUHA values classify allocation origin rather than count namespaces.')
group('usage','哪些把手有人用，是誰選的','這份紀錄（LID 21h）不會告訴你還剩多少空間，也不會說有沒有清過。',[298,299],
 ('NRUH bytes 1:0，bytes 7:2 保留','有幾個把手，直接寫數量，不會是 0。','4 就是 0 到 3 號。'),
 ('每筆 8 bytes，從 byte 8 開始','第 i 筆從第 8+8×i 個 byte 開始。第一個 byte 是 RUHA，後面 7 個保留。','不能拿 byte 的位置當把手編號。'),
 ('RUHA：0、1、2','0 沒有 namespace 用，1 是建 namespace 時主機指定的，2 是控制器選的。其他保留。','整份清單最多只有一筆是 2。'),
 ('查哪一群','用 LSI 填 Endurance Group 編號。FDP 打開時，NSID 保留。沒打開，會得到 FDP Disabled。','不能只查一個 namespace 用了哪些。'))

example(300,'三個累積的數字：主機寫了多少、真正寫進媒體多少、清掉多少。',
 '這段期間主機寫 100 GiB，媒體寫了 150 GiB，表示控制器自己多搬了一些，是 1.5 倍。清掉的 200 GiB 不能加進去算。',
 'Three 128-bit counters separately track host writes, all media writes, and erasures.')
group('statistics','量有沒有用：比較兩個時間點','單位是 byte，連 metadata 也算。要看的是兩次讀數的差，不是單獨一次的數字。',[300],
 ('HBMW：bytes 15:0','主機要求寫的量。控制器自己搬的不算。','不只算有傳資料的命令，見下面。'),
 ('MBMW bytes 31:16、MBE bytes 47:32','MBMW 是真正寫進媒體的量，主機的和控制器的都算。MBE 是清掉的量。','控制器搬資料，只會讓 MBMW 變多。'),
 ('加到最大、什麼時候歸零','加到最大就停住，不會從 0 重來。改變 FDP 設定（FID 1Dh）會歸零，更新韌體不會。bytes 63:48 保留。','前後換過配置，就不能相減。'),
 ('哪些命令算主機寫的','NVM 命令集是所有寫入類的命令，再加上 Write Zeroes 和 Write Uncorrectable。','Write Zeroes 沒有傳資料過去，還是要算。'),
 ('怎麼算倍數','MBMW 增加的量，除以 HBMW 增加的量。要同一群、同一種配置，而且主機真的有寫。','拿結束時的總數直接除，會把以前的也算進去。'))

example(501,'問「支援哪些事件」，完成通知會說答案有幾項。',
 '寫著 3，是有 3 種事件可以選，每種 2 bytes，一共 6 bytes。不是發生了 3 件事。',
 'Get FDP Events CQE NOET counts returned supported-type descriptors.')
example(502,'這一格選要設定哪個把手，還有清單裡有幾種事件。',
 '要對表的第 1 項設定 3 種事件，是 00030001h。只是查詢的話，「幾種」那一段不會用到。',
 'CDW11 selects PHNDL and, on Set, the number of event types.')
example(503,'一個開關，管這次清單裡的全部事件。',
 '清單寫了兩種事件，這一格填 1，兩種一起打開。想開一種、關一種，要分兩次做。',
 'FDPEE controls the supplied event-type list, not FDP configuration enablement.')
example(504,'設定的時候，清單每個 byte 是一種事件。',
 '三種事件就是 3 個 byte：00 03 80。不要照查詢時的答案，每種寫成 2 bytes。',
 'Set uses one byte per event type rather than Get’s two-byte descriptors.')
example(505,'查詢的答案，每種事件用 2 bytes，照事件編號從小到大。',
 '00 01 03 00 80 01 要兩個兩個看：00h 打開、03h 關著、80h 打開。',
 'Get returns sorted two-byte supported-type entries containing a type and attributes.')
example(506,'每一種的第二個 byte，說現在有沒有打開。',
 '03 00 是「支援 03h，但現在關著」。清單裡沒有的事件，是裝置不支援，和關著不一樣。',
 'A supported descriptor’s FDPEE reports enablement of that specific event type.')
group('event-feature','選哪些事要記下來','這個設定（FID 1Eh）用 namespace 和表的第幾項找到把手。兩個 namespace 用同一個把手，設定也是共用的。',[501,502,503,504,505,506],
 ('完成通知 DW0：NOET bits 7:0','查詢時，支援幾種事件，直接寫數量。bits 31:8 保留。','每種 2 bytes，不是 1 byte。'),
 ('CDW11：NOET bits 23:16，PHNDL bits 15:0','PHNDL 選表的第幾項，查詢和設定都要填。NOET 是清單有幾種，設定時才用到。bits 31:24 保留。','第幾項填錯，兩種命令都會得到 Invalid Field in Command。'),
 ('CDW12：FDPEE bit 0','1 是打開清單裡的事件，0 是關掉。查詢時不會用到。bits 31:1 保留。','和打開 FDP 的 FDPE 只差一個字母，不是同一格。'),
 ('設定每種 1 byte，查詢每種 2 bytes','設定只送事件編號。查詢的第一個 byte 是事件編號，第二個 byte 的 bit 0 是有沒有打開，其餘保留。','兩種格式不能混用。'),
 ('能不能存、什麼時候不能用','這個設定可以存。FDP 沒打開時，查詢和設定都會被拒絕。','替一個 namespace 改了，共用把手的另一個 namespace 也會跟著變。'))

example(301,'讀事件時，先選要看哪一類：主機造成的，或是控制器造成的。',
 '一次只能看一類，兩類都要就讀兩次。這裡只有一個 bit，不能填事件編號去找某一種。',
 'The request FDPET bit selects host versus controller events, not a particular ETYP.')
example(302,'開頭寫有幾筆，後面照發生的先後列出。',
 '第二筆的時間比第一筆小，順序還是對的。時鐘可能中間重設過，所以不要自己照時間重排。',
 'FDP Events has a sixty-four-byte header and records in occurrence order.')
example(303,'每一筆先說發生什麼事，再說哪些欄位可以信。',
 'namespace 那一格寫 0，前面卻標示「沒有這項資訊」。意思是沒有回報，不是第 0 個 namespace。',
 'Event identifier fields are meaningful only under their associated validity flags.')
group('events','一筆紀錄怎麼讀','這份紀錄（LID 23h）每筆 64 bytes。先看是哪種事件，再看哪些欄位有效，最後才讀內容。',[301,302,303],
 ('CDW10：FDPET bit 8','1 看主機造成的，0 看控制器造成的。bits 14:9 保留。用 LSI 選哪一群空間。','兩次讀到的不是同一個時間點。'),
 ('NUMFDPE：bytes 3:0','有幾筆，直接寫數量。bytes 63:4 保留。第 i 筆從第 64+64×i 個 byte 開始。','整份 4096 bytes，最多放 63 筆。'),
 ('ETYP：byte 0','00h 還沒寫滿，主機就換了一塊。01h 時間到了還沒寫滿，控制器換了一塊。02h 重設讓把手換了一塊。03h 主機給的編號不對。80h 控制器搬了用第一種把手（Initially Isolated）寫的資料。81h 控制器自己讓把手換了一塊。','70h 到 7Fh 和 F0h 到 FFh 由廠商定義，其他保留。'),
 ('FDPEF：byte 1，PIV bit 0、NSIDV bit 1、LV bit 2','三個「有沒有效」：PID、namespace、位置（第幾組和哪個把手）。bits 7:3 保留。','是 0 就不要看那一欄。'),
 ('PID bytes 3:2、NSID bytes 15:12','和這件事有關的編號和 namespace。NSID 無效時一定是 0。','02h 這種事件，兩欄都保留。03h 的 PID 是主機當初送的那個錯的編號。'),
 ('ETMSP bytes 11:4、ETSP bytes 31:16','ETMSP 是時間。ETSP 是某些事件的補充，80h 會用到。','00h 到 03h 和 81h 都用不到 ETSP。'),
 ('RGID bytes 33:32、RUHID bytes 35:34','第幾組、哪個把手。無效時一定是 0。','03h 的時候，寫的是控制器後來改用的位置，所以和主機給的編號對不起來是正常的。'),
 ('bytes 39:36 保留，VS bytes 63:40','VS 是廠商自己的資料，任何事件都可能有。','廠商沒有說明，就不要猜。'),
 ('放滿了怎麼辦','丟掉最舊的。','找不到某件事，可能是沒打開、被丟掉了，或是改過配置所以清空了。'))

example(116,'控制器搬資料的事件，補充說明搬了多少，還有其中一個位置。',
 '寫著搬了 8 個 block、位置 100。100 只是其中一個，不是範圍起點，不能當成 100 到 107。',
 'Media Reallocated reports a moved count and one example LBA, not a contiguous range.',source='nvm')
group('media-event','搬資料事件（80h）的補充','這 16 bytes 放在前一張表的 ETSP 裡，也就是整筆的第 16 個 byte 開始。下面的位置從這 16 bytes 的開頭算。',[116],
 ('SEF byte 0：LBAV bit 0','1 才可以看 LBA。bits 7:1 和 byte 1 保留。','只管 LBA 這一欄。'),
 ('NLBAM：bytes 3:2','搬了幾個 block，直接寫數量。0 是沒有回報，FFFFh 是 65,535 個或更多。','不是有幾筆事件。'),
 ('LBA：bytes 11:4','被搬的其中一個位置。LBAV 是 0 時，這裡一定是 0，不要看。','看不出全部搬了哪些。外面那一層的 PID 有效的話，是當初寫入時用的編號。'),
 ('Reserved bytes 15:12；外面那一層的有效位','bytes 15:12 保留。PID 和 namespace 有沒有效，還是看前一張表。','LBA 有效，不代表 namespace 也有效。'),source='nvm')

# Necessary references are scoped field slices, not additional full chapters.
example(93,'命令是命令，資料是資料，放在不同的地方。DPTR 說資料在哪裡。',
 '更新用的編號清單放在主機記憶體。如果把編號填進 CDW10，會被當成動作和數量，變成另一個意思。',
 'Command fields and the host buffer are separate; DPTR connects them.')
group('command-envelope','先分清楚說的是命令裡，還是資料裡','每個命令 64 bytes。這裡只看會用到的幾格。',[93],
 ('NSID bytes 7:4、DPTR bytes 39:24','NSID 是哪個 namespace。DPTR 是主機記憶體的位址，有 PRP 和 SGL 兩種寫法，由 CDW0 的 PSDT 說是哪一種。','查詢時是答案要放的地方，更新時是清單所在的地方。'),
 ('CDW 的位置','第 k 個 CDW 從第 4×k 個 byte 開始。CDW10 在 40，CDW11 在 44。','CDW10 的 bit 8，在命令的第 41 個 byte。'),
 ('數字放進記憶體的順序','數字小的那一半放前面（little-endian）。','8001h 存成 01 80。圖上從左到右的順序，不是記憶體的順序。'))

example(186,'打開 FDP 之後，每個 namespace 還要打開 Directive，寫入時才能附上編號。',
 '外面的命令選 Identify 的「打開或關掉」，裡面那一格才寫要打開 Data Placement。',
 'Directive Send CDW11 selects the outer operation; CDW12 separately selects the enable target.')
example(705,'一份回覆，分三段說 Data Placement：支不支援、打開了沒、重設之後會不會留著。',
 '支援是 1，打開是 0，那寫入時附編號還沒有用。重設後會留著的是「打開」這件事，把手指到哪一塊還是可能變。',
 'Data Placement support, enablement and reset persistence occupy separate vectors.')
example(706,'這一格寫要打開哪一種 Directive。2 是 Data Placement。',
 '打開是 00000201h，關掉是 00000200h。如果只填 1，會變成想改 Identify 自己，那是不行的。',
 'Enable target DTYPE=02h and ENDIR=1 encode CDW12=00000201h.')
group('directive-fields','替一個 namespace 打開 Data Placement','Directive 是寫入時附上提示的方法，FDP 用的那一種叫 Data Placement。Identify 負責查詢和開關。',[186,705,706],
 ('CDW11：DSPEC bits 31:16，DTYPE bits 15:8，DOPER bits 7:0','DTYPE 填 0 是 Identify，DOPER 填 1 是打開或關掉。DSPEC 用不到。','Data Placement 自己沒有 Send 或 Receive 的動作。'),
 ('CDW12：DTYPE bits 15:8，ENDIR bit 0','DTYPE 填 2，選 Data Placement。ENDIR 1 開、0 關。其他保留。','兩個地方都叫 DTYPE，一個是誰來做，一個是對誰做。'),
 ('回覆的 bytes 31:0、63:32、95:64','支援、打開了、重設後會留著。Data Placement 都在每一段的 bit 2。','要讀到 96 bytes，三段才都看得到。'),
 ('NSID 和主機的身分','不能填 FFFFFFFFh，要一個一個 namespace 打開。身分相同而且不是 0 的控制器，對共用的 namespace 一起生效。','打開 FDP 是一整群，打開 Directive 是一個 namespace。'),
 ('其餘的部分','這一篇只看 bit 2。bytes 4095:96 保留。','其他 bit 是別種 Directive。'))

example(198,'讀設定時，選要問現在的、預設的、存起來的，或是能力。',
 '想知道 FDP 開了沒，問現在的（0）。問能力（3）只會知道這個設定能不能改、能不能存。',
 'Get Features SEL distinguishes current, default, saved values and supported capabilities.')
example(201,'問能力的答案，是三個「是或不是」。',
 '「可以存」是 1，只表示這個設定能存，不表示 FDP 已經打開。',
 'SEL=3 CQE reports capabilities such as saveability, not the feature’s active value.')
example(464,'改設定時，選要改哪一種，還有要不要存起來。',
 '改 FDP 設定一定要同時要求存起來，所以是 8000001Dh。漏了最前面那個 bit，就不能改。',
 'Set Features puts SV in CDW10 bit31, separate from the low-byte FID.')
group('feature-envelope','讀設定和改設定，共用的格式','這裡只看 FID 1Dh（打開 FDP）和 1Eh（選事件）用得到的部分。',[198,201,464],
 ('讀：CDW10 的 FID bits 7:0、SEL bits 10:8','SEL 填 0 現在的，1 預設的，2 存起來的，3 能力。其他保留。','1Dh 的答案在完成通知，1Eh 的答案在你準備的記憶體。'),
 ('改：CDW10 的 FID bits 7:0、SV bit 31','SV 填 1 是要求存起來。','1Dh 要改值，SV 一定要是 1。'),
 ('問能力的答案：bit 0、1、2','能不能存、是不是每個 namespace 各自設定、能不能改。其他保留。','真正的範圍還要看這個設定自己的規定。'))

example(204,'讀紀錄時，這一格選哪一種紀錄、看哪一類事件、讀多長。',
 '讀 4096 bytes 的 FDP 事件、只看主機造成的，是 03FF0123h。這幾件事全部擠在同一格。',
 'Get Log Page CDW10 selects LID, log-specific options, and the low transfer count.')
example(205,'這一格的前半段選哪一群空間，後半段是長度的一部分。',
 '選第 2 群是 00020000h。寫成 00000002h，變成要讀很長的資料，而不是第 2 群。',
 'Get Log Page CDW11 places LSI above NUMDU.')
example(206,'從第幾個 byte 開始讀。',
 '第二種配置從第 96 個 byte 開始，這裡就填 96。之後要選用它，填的是 1。兩個數字用在不同的地方。',
 'LPOL is the low offset word, distinct from a configuration-list index.')
example(207,'起點的另一半，數字很大時才用到。',
 'FDP 的紀錄都不大，這一格填 0。',
 'LPOU is the high word of the same offset, not another length.')
example(208,'選起點用 byte 算，還是用第幾筆算。',
 '這一篇都用 byte 算。所以填 96 是第 96 個 byte，不是第 96 筆。',
 'OT selects the offset type; this report’s byte-offset examples use OT=0.')
example(224,'FDP 的四種紀錄，都用這一格選要看哪一群空間。',
 '圖上寫 bits 15:0，說的是在 LSI 裡面的位置。放進命令，它在 CDW11 的前半段。',
 'The four FDP logs use LSI.ENDGID to select their Endurance Group.')
group('log-envelope','讀紀錄的命令，共用的格式','FDP 有四種紀錄：20h 配置、21h 把手的使用情形、22h 統計、23h 事件。都用 Get Log Page 讀。',[204,205,206,207,208,224],
 ('CDW10：LID bits 7:0、LSP bits 14:8、RAE bit 15、NUMDL bits 31:16','LID 選哪一種。讀事件時，LSP 最低的 bit 選哪一類。NUMDL 是長度的一部分。','4096 bytes 是 1024 個 4-byte，減 1 填 1023。'),
 ('CDW11：LSI bits 31:16、NUMDU bits 15:0','LSI 填哪一群空間。NUMDU 是長度的另一半。','只改 LSI，不會影響長度。'),
 ('CDW12 的 LPOL、CDW13 的 LPOU','兩格合起來是起點，單位是 byte，要對齊 4 bytes。','不是第幾筆。'),
 ('CDW14：OT bit 23、CSI bits 31:24、UIDX bits 6:0','這一篇全部填 0。其他保留。','OT 填 1 才是用第幾筆算，這一篇不用。'),
 ('DPTR、NSID','DPTR 是答案要放到哪裡。讀 21h 到 23h，FDP 打開時 NSID 保留。','查一群空間，不是查一個 namespace。'))

example(270,'一張表列出每個設定有沒有支援、會影響誰。用設定的編號找位置。',
 '1Dh 是 29，每筆 4 bytes，所以在第 116 個 byte。116 是位置，不是設定的編號。',
 'FID Effects entries sit at FID×4 and separately report support and effects.')
example(271,'每個設定會影響的範圍不一樣，這一格說是哪一種範圍。',
 '打開 FDP 影響一整群空間。選事件影響一個把手，連共用它的別的 namespace 也算。',
 'Feature scope can identify an Endurance Group or RUH instead of a namespace.')
group('effects','有沒有支援，會影響到哪裡','支援 FDP 的裝置，一定也有這份紀錄。這裡只看 1Dh 和 1Eh 兩筆。',[270,271],
 ('第幾個 byte','設定的編號乘 4。1Dh 在 116，1Eh 在 120。','1Dh 是十六進位，等於 29。'),
 ('FSUPP bit 0、FSP bits 31:20','FSUPP 是有沒有支援。FSP 是影響的範圍，只會有一個 bit 是 1；全部是 0 就是沒有回報。','支援，不代表現在打開了。'),
 ('FSP 裡的 EGSCPE bit 3、RUHS bit 7','一整群空間，和一個把手。在整格裡是 bit 23 和 bit 27。','bit 3 和 bit 7 是從 FSP 的開頭算。'))

example(338,'一張很長的能力表，FDP 只用到其中幾格。',
 '「支援 FDP」是 1，只表示這個裝置做得到。有沒有打開，要去讀設定。',
 'FDPS, SSFS, VWCP and namespace limits answer different capability questions.')
group('controller','五格能力','這張表有好幾頁，這裡只列 FDP 用得到的。',[338],
 ('CTRATT：bytes 99:96，FDPS bit 19','1 是支援 FDP。支援 Fixed Capacity Management 的話，這裡一定是 0。','不是 FDP 的開關。'),
 ('ONCS：bytes 521:520，NVMDSMSV bit 2','1 是支援 Dataset Management，而且限制另外寫在別的欄位。0 的話，要看那三個限制是不是 0，才知道支不支援。','限制寫 0，不能直接當成沒有上限。'),
 ('ONCS：bytes 521:520，SSFS bit 4','1 是支援進階的讀法和存法。','改 FDP 設定時要用到「存起來」。'),
 ('VWC：byte 525，VWCP bit 0','控制器有沒有揮發性的寫入快取。只要有一種 FDP 配置帶快取，這裡就一定是 1。','某一個 namespace 可以說自己沒有，見 Figure 346。'),
 ('MNAN bytes 543:540、NN bytes 519:516','最多支援幾個 namespace。MNAN 是 0 時，不會超過 NN。NN 是有效編號的最大值。','和把手有幾個無關。'))
example(346,'一個 namespace 可以說：我沒有揮發性的寫入快取。',
 '控制器說有快取，這個 namespace 說沒有，以 namespace 為準。',
 'VWCNP identifies a namespace without a volatile write cache despite controller-level advertising.')
group('cache','資料會不會還在快取裡','快取有三個地方在說：FDP 的配置、控制器、namespace。',[346],
 ('NSFEAT：byte 0，VWCNP bit 5','1 是這個 namespace 沒有揮發性的寫入快取，不用再看控制器怎麼說。0 是要看控制器的 VWCP。','0 不等於有快取。'),
 ('和 Flush 的關係','沒有快取，或快取沒打開，Flush 就沒有東西要做。','把手換到新的一塊，不等於做過 Flush。'))

example(480,'時間有兩個部分：數字，和這個數字從哪裡開始算。',
 '一筆寫 500，是重設之後過了約半秒。另一筆的數字大很多，因為主機設定過時間。兩個不能直接比大小。',
 'The eight-byte event timestamp includes a value and origin attributes, not one sortable integer.')
group('timestamp','事件的時間怎麼看','時間放在事件的 bytes 11:4。下面的位置從這 8 bytes 的開頭算。',[480],
 ('TSTMP：bytes 5:0','經過幾毫秒。從重設開始算，或是從主機設定的時間往上加。','在整筆事件裡是 bytes 9:4。'),
 ('TSTMPS：byte 6，TSTMPO bits 3:1，SYNC bit 0','TSTMPO 是 0，從重設開始算；是 1，用主機設定的時間。SYNC 是 1，中間可能停過。bits 7:4 保留。','SYNC 是 1，不是「已經對好時間」。'),
 ('byte 7 保留；清單的順序','事件照發生的先後排，不照時間數字排。','保留原本的順序。'))

example(134,'建立 namespace 時，給它一張表：第 0 項是哪個把手、第 1 項是哪個把手。',
 '清單寫 01 00 03 00，是第 0 項用 1 號、第 1 項用 3 號。只有兩項，沒有第 3 項。',
 'Namespace PHNDLs are list indices whose two-byte values are RUHIDs.',source='nvm')
group('namespace-fields','建 namespace 時，順便決定用哪些把手','這張表很長，這裡只看和 FDP 有關的幾格。',[134],
 ('ENDGID：bytes 103:102','放在哪一群空間。要用 NVM 命令集。','那一群有沒有打開 FDP，和下面的清單要對得起來。'),
 ('NPHNDLS：bytes 393:392','清單有幾項，直接寫數量。最多是把手數和 128 裡比較小的那個。0 是讓控制器選一個。','不用減 1。'),
 ('清單：從 byte 512 開始','每項 2 bytes，內容是把手的編號，要比把手數小，也不能重複。','寫了兩次 1 號，會得到 Invalid Placement Handle List。'),
 ('控制器選的，和主機選的','讓控制器選的 namespace，都共用同一個把手。主機不能再指定那一個。','沒有剩下的可以選，就會失敗，不會偷偷用別人的。'),
 ('兩個 namespace 共用把手','資料格式要是同一種（Format Index 相同），不然會得到 Invalid Format。','block 一樣大還不夠。FDP 的群裡也不能用 NVM Set。'),source='nvm')

example(70,'寫入的位置，和放在哪一塊，是分開的兩件事。',
 '從第 128 個 block 開始寫，附上「第 2 組」。位置還是 128，不會因為選了第 2 組而改變。',
 'Write SLBA is the logical starting address, independent of PID RGID.',source='nvm')
example(71,'這一格寫幾個 block，還有用的是哪一種 Directive。',
 '寫 8 個 block、用 Data Placement，是 00200007h。最後的 7 是 8 減 1。',
 'Write CDW12 separately encodes NLB, CETYPE and DTYPE.',source='nvm')
example(72,'編號（PID）放在這一格的前半段。',
 '編號 8001h 放進去是 80010000h。放到後半段，就變成別的提示了。',
 'For CETYPE=0, Write CDW13 carries DSPEC in its high sixteen bits.',source='nvm')
group('write-fields','寫入命令：寫到哪裡、寫多少、放在哪一塊','這裡只看一般的寫入，也就是 CETYPE 是 0 的時候。',[70,71,72],
 ('SLBA：CDW10 和 CDW11','從第幾個 block 開始。CDW10 是後半部分，CDW11 是前半部分。','和放在哪一組沒有關係。'),
 ('CDW12：NLB bits 15:0、CETYPE bits 19:16、DTYPE bits 23:20','NLB 是幾個 block，減 1。DTYPE 填 2 是用 Data Placement。','沒有填 2，後面的編號就沒有作用。'),
 ('CDW13：DSPEC bits 31:16、DSM bits 7:0','DSPEC 放編號。DSM 是另外的提示。bits 15:8 保留。','DSM 填 0 就好，不用跟著填編號。'),
 ('FUA：CDW12 bit 30','1 是資料真的寫進不怕斷電的地方，才算完成。','FDP 沒有改變這個規則。填 0 時，完成了也可能還在快取裡。'),source='nvm')

example(45,'告訴裝置「這些資料不用了」時，先寫有幾段，要減 1。',
 '有兩段不連續的資料，這裡填 1。它不是有幾個 block，也不是有幾個把手。',
 'DSM NR encodes the number of sixteen-byte ranges minus one.',source='nvm')
example(46,'這一格的一個 bit，表示「這些範圍可以還給裝置」。',
 '填了這個 bit，裝置就知道那些資料可以丟。它不會讓把手換一塊，也不保證馬上清掉。',
 'DSM AD marks deallocation ranges rather than switching an RUH.',source='nvm')
example(47,'每一段各寫自己的起點和長度。',
 '第一段從 100 開始、8 個 block，第二段從 1000 開始、4 個。長度直接寫，和寫入命令要減 1 不同。',
 'Each DSM range has its own SLBA and directly encoded block length.',source='nvm')
example(129,'一次可以說多少，有三個上限：幾段、一段多長、總共多長。',
 '總共最多 10 個 block。兩段是 8 個和 4 個，每段都沒超過，加起來 12 個就超過了，要分兩次。',
 'DSM limits independently bound range count, per-range size and total command size.',source='nvm')
group('deallocation','資料不用了，告訴裝置','這個命令叫 Dataset Management。它是建議，裝置不一定馬上處理。',[45,46,47,129],
 ('CDW10：NR bits 7:0；CDW11：AD bit 2','NR 是有幾段，減 1，最多 256 段。AD 是 1，表示這些範圍可以還給裝置。','只填 AD 的話，CDW11 是 4。'),
 ('每一段 16 bytes：CATTR bytes 3:0、LLB bytes 7:4、SLBA bytes 15:8','LLB 是幾個 block，直接寫數量。SLBA 是起點。CATTR 是另外的提示，這裡填 0。','LLB 不用減 1。'),
 ('DMRL byte 3、DMRSL bytes 7:4、DMSL bytes 15:8','最多幾段、一段最多幾個 block、總共最多幾個 block。超過的話，NVMDSMSV=1 是超過的部分不處理，NVMDSMSV=0 是整個命令失敗。','寫 0 的時候要看 NVMDSMSV。NVMDSMSV=1 是沒有回報這個上限，NVMDSMSV=0 是不支援這個命令。'),
 ('和清掉資料的關係','裝置知道哪些不用了，回收時就可以少搬。','不保證馬上回收，也不等於安全清除（Sanitize）。把手已經換到新的一塊，舊資料的範圍還是要說。'),source='nvm')
