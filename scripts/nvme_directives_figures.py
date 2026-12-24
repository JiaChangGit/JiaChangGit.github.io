"""Every selected figure has its own takeaway/example and a shared field home."""

EXAMPLES = {}
GUIDES = {}
MEMBERS = {}


def example(n, takeaway, worked, en, source='base'):
    EXAMPLES[source, n] = dict(takeaway=takeaway, example=worked, en=en)


def group(key, title, relation, numbers, *rows, source='base'):
    ident = 'streams-' + key
    GUIDES[ident] = dict(id=ident, title=title, relation=relation, headers=['表裡寫的', '意思', '容易看錯的地方'], rows=list(rows))
    for n in numbers:
        MEMBERS[source, n] = ident


def token(f):
    return ('base' if f['source_id'] == 'NVME-BASE-2.4' else 'nvm', int(f['number']))


def lesson(f):
    return EXAMPLES[token(f)]


def guide(f):
    return GUIDES[MEMBERS[token(f)]]


example(36, '這一格告訴你裝置用的「最小記憶體頁」有多大。算一次最多能傳多少，要用它當單位。',
 '最小頁是 4 KiB，MDTS 填 5，就是 4 KiB 乘 32，一次最多傳 128 KiB。頁的大小和 logical block 的大小剛好一樣時，很容易以為是同一件事。',
 'CAP.MPSMIN supplies the minimum memory-page unit used by MDTS.')
group('page-unit', '記憶體頁和 logical block 是兩種單位',
 '這張表很長，這裡只看 MPSMIN 一格，用來算一次最多能傳多少。', [36],
 ('CAP bits 51:48：MPSMIN', '最小的記憶體頁有多大：2 的（12+MPSMIN）次方 bytes。填 0 就是 4096 bytes。', 'MDTS 不是 0 的時候，用這個頁當單位去乘。'),
 ('頁的大小和 logical block 的大小', '頁用在記憶體和傳輸上限。logical block 用在寫入的位置和長度。', '這一篇的例子兩種都是 4096 bytes，只是剛好一樣。'))
example(143, '管理 Directive 的命令只有兩個：一個送出要求，一個拿回資料。',
 '看到 1Ah，只知道是 Directive Receive。要查支援、查參數，還是要資源，得再看命令裡的類型和動作。',
 'The Admin opcode table identifies Directive Send/Receive; DTYPE and DOPER still select the operation.')
group('opcodes', '兩個命令，入口在 Admin 命令表',
 '這張表列出全部的 Admin 命令。這裡只看 Directive Send 和 Directive Receive 兩列。', [143],
 ('19h 和 1Ah', '19h 是 Directive Send，1Ah 是 Directive Receive。', '用 Receive 不一定會收到資料。例如要資源（Allocate Resources），結果放在完成通知裡，沒有另外傳資料。'),
 ('要不要填 NSID、一定要支援嗎', '兩個都要填 NSID。能填什麼，由每個動作規定。有沒有支援，要看裝置有沒有說支援 Directives。', 'FFFFFFFFh 是「全部」。查支援哪些類型時不能填，打開 Streams 時可以填。'))


example(702, 'Directive 有好幾種類型。這一篇用到兩種：Identify 負責查詢和開關，Streams 負責把資料分組。',
 '想知道裝置有沒有 Streams，要問的是 Identify，不是 Streams。先問過、打開了，才輪到 Streams。',
 'Directive Type selects the exchange: Identify 00h manages capabilities and Streams 01h carries grouping information.')
example(703, '寫入命令裡的 DSPEC 是什麼意思，要看 DTYPE。DTYPE 選了 Streams，DSPEC 才是串流編號。',
 '兩筆寫入的 DSPEC 都填 40。第一筆選了 Streams，資料歸到第 40 條串流。第二筆沒有選，40 就沒有作用。',
 'The I/O DTYPE determines whether DSPEC is a Stream Identifier or has no directive meaning.')
group('types', '先看類型，才知道後面的數字是什麼',
 '一張是所有類型，一張是寫入命令裡怎麼填。表裡列出來，不代表你的裝置支援，也不代表已經打開。', [702, 703],
 ('管理命令的 DTYPE：00h、01h', '00h 是 Identify，01h 是 Streams。後面的 DSPEC 和 DOPER 要照類型解讀。', '同樣是動作 01h，類型不同，做的事就不同。'),
 ('讀寫命令的 DTYPE：4 bits', '00h 是不用 Directive，01h 是用 Streams。只有 4 bits，上面的 4 bits 當成 0。', '管理命令的類型有 8 bits，位置也不同，不能直接照抄。'),
 ('讀寫命令的 DSPEC', '選了 Streams 時，0001h 到 FFFFh 是串流編號。填 0，就當成沒有用 Directive。', '編號 1000 不是寫 1000 個 block。'),
 ('02h、03h 到 0Eh、0Fh', '02h 是 Data Placement，這一篇不講。03h 到 0Eh 保留。0Fh 由廠商自己定義。', '知道有這些值就好，不能推論裝置支援。'))

example(93, '每個命令都是 64 bytes，固定的位置放固定的東西：是什麼命令、對哪個 namespace、資料放哪裡、其他設定。',
 '說「CDW11 在第 44 個 byte」，指的是它在命令裡的位置。資料放在主機記憶體的哪裡，是 DPTR 說的，兩個是不同的地方。',
 'The common command format separates command identity, namespace, data pointers, and command-specific controls.')
example(181, '用 Receive 拿資料時，這一格寫「放到主機記憶體的哪裡」。',
 '想查 Streams 的參數，先準備 32 bytes 的空間，把位址填在這裡。成功之後，再到那塊空間去看答案。',
 'Directive Receive DPTR identifies the host destination for returned data.')
example(182, 'Receive 的這一格寫要拿多長，算的是有幾個 4-byte，再減 1。',
 '查支援哪些類型，回覆分成三段。只拿前 32 bytes，就只看得到「支援什麼」，看不到「打開了什麼」。',
 'Directive Receive NUMD encodes the requested Dword count minus one.')
example(183, 'Receive 的這一格選類型和動作。DSPEC 用不用得到，看是哪一個動作。',
 '想看現在開了哪些串流，DSPEC 用不到，填 0 就好。它不是「從第幾條開始列」。',
 'Receive CDW11 selects the directive and operation; DSPEC usage depends on that operation.')
example(184, 'Send 的這一格寫「資料從主機記憶體的哪裡拿」，有資料要送的時候才用得到。',
 '打開 Streams、釋放一條串流、釋放資源，這三個動作都沒有資料要送。命令裡有這一格，不代表一定要準備一份資料。',
 'Directive Send DPTR is a host-source pointer only when the selected operation transfers a buffer.')
example(185, 'Send 的這一格寫資料有多長，算法和 Receive 一樣。沒有資料要送的動作，不會用到。',
 '要送 16 bytes，就填 3。這只是示範怎麼算，這一篇用到的 Send 動作都不用送資料。',
 'Send NUMD defines buffered-transfer length; the operation decides whether any transfer occurs.')
example(186, 'Send 的這一格選類型、動作，有些動作還要在 DSPEC 填編號。',
 '「釋放第 7 條串流」要填 7。「釋放全部資源」不用填要還幾個，它一次還全部。',
 'Send CDW11 combines directive type, operation, and any operation-specific DSPEC value.')
group('envelope', '兩個命令共用的格式',
 '這幾張表只說每一格放在哪裡。有沒有資料要傳、資料長什麼樣子，由後面每一個動作規定。', [93, 181, 182, 183, 184, 185, 186],
 ('OPC、CID、NSID', 'OPC 在 CDW0 的 bits 7:0，說是什麼命令。CID 在 bits 31:16，是這筆命令的編號。NSID 在 CDW1，說對哪個 namespace。', '同一個 namespace 可以同時有好幾筆命令，用 CID 分辨。'),
 ('DPTR：CDW6 到 CDW9', '有資料要傳時，主機記憶體的位址。走 PCIe 的 Admin 命令用 PRP 這種寫法。', '準備的空間，要放得下 NUMD 說的長度。'),
 ('NUMD：CDW10 bits 31:0', '有幾個 4-byte，再減 1。Receive 要的比資料長，也不會多拿到東西。', '填 3 是 16 bytes。Streams 的參數有 32 bytes，這樣只拿到一半。'),
 ('CDW11：DSPEC bits 31:16，DTYPE bits 15:8，DOPER bits 7:0', 'DTYPE 是類型，DOPER 是動作，DSPEC 看動作需不需要。', '釋放第 7 條串流是 00070101h。'),
 ('CDW12、CDW13，和其他保留的位置', '有些動作會用到 CDW12，格式各不相同。沒有用到的保留。', '打開 Streams 的 CDW12，和要資源的 CDW12，是兩種格式。'))

example(537, '主機要告訴裝置「我是誰」。這一格選身分的長度：64 bits 或 128 bits。',
 '裝置說兩種長度都支援。第一個控制器已經用了 64 bits 的身分，第二個控制器想改用 128 bits，還是會被拒絕，因為格式要一致。',
 'EXHID selects Host Identifier width, subject to supported widths and subsystem consistency.')
example(538, '真正的身分放在這裡。短的只用前面 8 bytes，長的用全部 16 bytes。',
 '一台主機接了兩個控制器，兩邊填一樣的身分，裝置就知道是同一台主機。兩邊都填 0，不會被當成同一台。',
 'HOSTID carries the identity: the lower eight bytes in 64-bit mode or all sixteen in extended mode.')
example(197, '讀身分的時候，答案會放到這一格指的記憶體。',
 '讀完只看完成通知，會找不到身分。身分在你準備的那塊記憶體裡。',
 'Get Features DPTR identifies the buffer used to return HOSTID for value queries.')
example(198, '這一格選要讀哪一種設定，還有要問現在的值，或是「能不能改、能不能存」。',
 '問現在的值，拿到的是身分。問能不能存，拿到的是幾個「是或不是」。兩種答案的格式不同。',
 'Get Features CDW10 selects the Feature Identifier and the requested value/capability class.')
example(199, '這一格用來選廠商自己的定義，和主機的身分沒有關係。',
 '名字裡都有「識別」的意思，但是主機的身分不填在這裡。這一篇都填 0，就是不選。',
 'Get Features UIDX selects an associated UUID when applicable; it is not the Host Identifier.')
example(201, '問能力的時候，回來三個「是或不是」：能不能改、是不是每個 namespace 各自設定、能不能存。',
 '「能不能存」是 0，意思是斷電後不會留著，不是說現在的身分是 0。',
 'With SEL=3, CQE DW0 reports Feature capabilities rather than the numeric HOSTID.')
example(463, '設定身分的時候，這一格指出身分放在主機記憶體的哪裡。',
 '先把身分寫進一塊記憶體，再把位址填在這裡。長度要和 Figure 537 選的一樣。',
 'Set Features DPTR locates the host-supplied HOSTID data.')
example(464, '這一格選要改哪一種設定，還有要不要存起來。主機的身分不能存。',
 '身分設定成功，之後斷電再開機，身分就沒了，要重新設定。',
 'Set Features SV requests saving, but Host Identifier is not a saveable Feature.')
example(465, '改設定的時候，也有一格用來選廠商的定義，這裡一樣填 0。',
 '這一格填 0、身分長度那一格填 1，意思是「不選廠商的定義，用 128 bits 的身分」。兩個數字在不同的位置，不能對調。',
 'Set Features UIDX selects UUID association separately from EXHID width selection.')
group('hostid', '告訴裝置「我是哪一台主機」',
 '身分用一種叫 Host Identifier 的設定（FID 81h）。讀和改用的是共用的命令，這裡只看會用到的幾格。', [197, 198, 199, 201, 463, 464, 465, 537, 538],
 ('FID：CDW10 bits 7:0；讀的時候 SEL：bits 10:8', 'FID 填 81h。SEL 填 0 問現在的，1 問預設的，2 問存起來的，3 問能力。', '這個設定沒有「存起來的值」。'),
 ('改的時候 SV：CDW10 bit 31；UIDX：CDW14 bits 6:0', 'SV 是要不要存，這裡填 0。UIDX 填 0，不選廠商的定義。', '身分不放在 CDW10。'),
 ('問能力時的 DW0：CHANG bit 2、NSSPEC bit 1、SVBL bit 0', '能不能改、是不是每個 namespace 各自設定、能不能存。', '這是能力，不能用來判斷身分設定了沒有。'),
 ('EXHID：CDW11 bit 0', '0 是 64 bits，1 是 128 bits。bits 31:1 保留。', '要用 128 bits，先看裝置有沒有支援（HIDS）。已經有別的控制器設定過，格式也要一致。'),
 ('HOSTID：bytes 15:0', '64 bits 的只用 bytes 7:0，其他保留。128 bits 的用整格。', '已經設定成別的身分（不是 0），就不能直接改成另一個，會得到 Command Sequence Error。'),
 ('填 0、填一樣的值、斷電之後', '0 是沒有身分，不會和別的控制器算成同一台主機。填一樣而且不是 0，才算同一台。走 PCIe 的裝置一開始是 0，而且不能存。', '先用 0 要了資源，之後才設定身分，那些資源不會自動變成這個身分的。'))

example(338, '三個能力要分開看：有沒有 Directives、能不能用長的身分、一次最多傳多少。',
 '裝置說支援 Directives，不等於支援 Streams。還要再問一次 Identify，才知道有哪些類型。',
 'DIRS, HIDS, and MDTS independently describe Directives support, 128-bit identity support, and maximum transfer size.')
group('capabilities', '四格能力，說的都是「能不能」',
 '這張表有好幾頁。這裡只看這一篇會用到的四格。', [338],
 ('OACS：bytes 257:256，DIRS bit 5', '1 是支援 Directives，也就一定有 Send、Receive 和 Identify 這個類型。', 'Streams 要另外查。'),
 ('CTRATT：bytes 99:96，HIDS bit 0', '1 是可以用 128 bits 的身分。', '可以用，不代表已經設定了。'),
 ('CTRATT 的 RHII bit 18', '1 是使用 reservation（多台主機搶同一個 namespace 時的規則）之前，一定要先有不是 0 的身分。0 是沒有回報這個要求。', '這是 reservation 的規則。Streams 看的是另一格 SRNZID（Figure 712）。'),
 ('MDTS：byte 77', '一次最多傳多少：最小的頁，乘 2 的 MDTS 次方。0 是沒有這個上限。', '頁有多大，要看 Figure 36。'))

example(704, 'Identify 只有兩個動作：查詢，和打開或關掉。兩個的編號都是 01h，用不同的命令分辨。',
 '想查，用 Receive。想打開，用 Send。只說「動作 01h」，還不知道是哪一個。',
 'For the Identify Directive, DOPER=01h means Return Parameters on Receive and Enable Directive on Send.')
example(705, '回覆分成三段：支援哪些、打開了哪些、重設之後會不會留著。',
 'Streams 支援，但還沒打開：第一段是 1，第二段是 0。第三段一直是 0，表示每次重設之後都要再打開一次。',
 'Supported, Enabled, and persistence across resets are three independent bit vectors.')
example(706, '打開 Streams 時，這一格寫「要動哪一種」和「開還是關」。',
 '要動的是 Streams，但是外面的命令寫的是 Identify，因為開關由 Identify 負責。兩個地方都有類型，意思不一樣。',
 'Enable CDW12 selects the target directive and ENDIR while the outer command uses the Identify Directive.')
example(707, '打開的時候，可能因為資源不夠而失敗。',
 '裝置說支援 Streams，打開時卻得到 7Fh。這不是不支援，是現在沒有足夠的資源。',
 'Stream Resource Allocation Failed can report insufficient resources while enabling Streams.')
group('enable', '先查支援，再打開',
 '查詢會拿到 4096 bytes，前面三段各 32 bytes，每一段用同樣的位置代表同樣的類型。', [704, 705, 706, 707],
 ('bytes 31:0、63:32、95:64', '依序是支援哪些、打開了哪些、控制器重設之後會不會留著。bytes 4095:96 保留。', '只讀 64 bytes，看不到第三段。'),
 ('每一段的 bit 0 和 bit 1', 'bit 0 是 Identify，永遠支援、永遠開著。bit 1 是 Streams，支援和打開分開回報；重設之後一定不會留著。', '位置從每一段的開頭算，不是從整份資料的開頭。'),
 ('每一段的 bit 2 和 bit 15', 'bit 2 是 Data Placement，支援的話，重設之後一定會留著。bit 15 是廠商自己的類型，會不會留著由廠商回報。其他保留。', '別種類型的規則不能套到 Streams。'),
 ('Identify 的第三段是 0', '因為主機本來就不能關掉它，沒有狀態要留。', '不是重設後就不能用。'),
 ('打開的命令：CDW11 和 CDW12', 'CDW11 是 00000001h，選 Identify 的「打開或關掉」。CDW12 的 bits 15:8 寫要動哪一種，bit 0（ENDIR）1 是開、0 是關。', '打開 Streams 是 00000101h。沒有資料要傳。bits 31:16 和 bits 7:1 保留。'),
 ('NSID、主機的身分、SRNZID', '打開是對一個 namespace。身分相同而且不是 0 的其他控制器，也一起生效。NSID 填 FFFFFFFFh 是整個 NVM subsystem。', 'SRNZID 是 1 的話，身分還是 0 就打開，會得到 Host Identifier Not Initialized。'),
 ('不成功的時候', '類型不支援，或是想開關 Identify 自己，會得到 Invalid Field in Command。資源不夠，可能得到 7Fh。', '同一個數字在不同命令有不同意思，要先看是哪個命令失敗。'))

example(212, '出錯的時候，這一格指出是命令裡的哪個位置有問題。',
 '打開 Streams 被拒絕，錯誤紀錄寫 44。這是命令裡的第 44 個 byte，不是資料的第 44 個 block。',
 'Parameter Error Location identifies a command-field byte/bit location, not a data LBA.')
group('error-location', '用位置找回是哪一格填錯',
 '錯誤紀錄有很多欄，這裡只看「錯在哪裡」這一格。', [212],
 ('PEL：bytes 15:14', '出錯的那一格，從哪個 byte、哪個 bit 開始。和特定命令無關的錯誤，一定是 FFFFh。', '先確認這筆紀錄說的是你送的那個命令。'),
 ('BYTLOC bits 7:0，BITLOC bits 10:8', '前面是第幾個 byte，後面是那個 byte 裡的第幾個 bit。bits 15:11 保留。', 'DOPER 在 CDW11 的開頭，CDW11 從第 44 個 byte 開始，所以寫成 002Ch。'),
 ('什麼時候會指到 DOPER', 'namespace 所在的群組已經打開 Flexible Data Placement，就一定不能再打開 Streams。因為這個原因留下錯誤紀錄時，指的就是 DOPER。', '兩種把資料分組的方法，不能同時用。'))

example(708, '這張圖是大小的關係：好幾個小單位組成一個大單位，一條串流又由好幾個大單位組成。',
 '圖上只畫了第一個和最後一個，中間用點點帶過，表示中間還有好幾個一樣大的單位。規格沒有要求一次全部寫滿。',
 'A stream-granularity unit contains multiple SWS units, and a complete stream can span multiple granularity units.')
group('sizes', '寫多大最好：小單位和大單位',
 '圖上沒有位址，也沒有時間，只有大小。真正的數字要看 Figure 712。', [708],
 ('SWS 組成 Stream Granularity', 'SWS 是每次寫入最適合的大小，用 logical block 算。SGS 是一個大單位裡有幾個 SWS。', 'SWS 是 8 個 block、SGS 是 4，大單位就是 32 個 block。'),
 ('Stream Granularity 組成一條串流', '一條串流可以有很多個大單位，用很多筆寫入慢慢加上去。', '串流沒有規定要一次寫完。'),
 ('寫入看小單位，釋放看大單位', '寫入的起點和長度，對齊 SWS 比較好。要把空間還給裝置（deallocate）時，對齊大單位比較好。', '對齊了小單位，不一定也對齊大單位。'))

example(709, 'Streams 有五個管理動作：查參數、看開了哪些、要資源、釋放一條、釋放全部資源。',
 '想知道現在開了哪幾條，用「看狀態」。想先替自己留幾個位置，用「要資源」。兩個都是 Receive，只差動作編號。',
 'The five Streams management operations are selected by command direction and DOPER.')
example(711, '7Fh 是「沒有資源可以給你」。',
 '要 4 個專用的資源，可能得到兩種結果。一種是失敗，回 7Fh。另一種是成功，但給你 0 個，意思是你可以用大家共用的。',
 'Streams status 7Fh reports failure to allocate exclusive resources with no subsystem resources available.')
example(712, '這份回覆有好幾個數量，每一個數的東西都不一樣：上限、共用的、你專用的、已經打開的。',
 '共用的寫 5，已經打開的寫 2。這 5 個包含那 2 個，不是另外還有 5 個空位。',
 'Return Parameters separates subsystem limits and pool usage, host-visible allocation, and size hints.')
example(714, '這一格寫想要幾個專用的資源。要幾個就寫幾，不用減 1。',
 '很多欄位都要減 1，寫習慣了，想要 4 個就填 3。這裡會真的只要到 3 個。',
 'NSR is the direct requested allocation count, not a zero-based count.')
example(715, '真正給了幾個，寫在完成通知裡，可能比你要的少。',
 '要 4 個，命令成功，但是只給了 3 個。只看「成功」就以為有 4 個，之後會不夠用。',
 'Allocation CQE DW0.NSA reports the actual grant rather than echoing NSR.')
group('resources', '專用的、共用的、已經打開的',
 '查參數會拿到 32 bytes。每個數量先看清楚：說的是整個 NVM subsystem，還是一個 namespace。', [709, 711, 712, 714, 715],
 ('MSL bytes 1:0、NSSA bytes 3:2、NSSO bytes 5:4', 'MSL 是整個 NVM subsystem 最多同時開幾條。NSSA 是沒有被專用、大家可以用的有幾個。NSSO 是用共用的資源開了幾條。', 'NSSA 不會因為有人打開就變少。'),
 ('NSSC byte 6：SRNZID bit 1，SSID bit 0', 'SRNZID 是 1，要先有身分才能打開。SSID 是 1，不同主機的同一個編號可以算同一條；是 0 就各算各的。', '兩個 bit 說的是兩件事。bits 7:2 保留。'),
 ('SWS bytes 19:16、SGS bytes 21:20', '最適合的寫入大小，和一個大單位有幾個 SWS。', 'namespace 重新格式化成另一種格式，SWS 可能會變。'),
 ('NSA bytes 23:22、NSO bytes 25:24', 'NSA 是這個 namespace 專用的有幾個，0 就是沒有專用的，可以用共用的。NSO 是這個 namespace 開了幾條。', '剛要到資源、還沒寫入，NSA 是 3、NSO 是 0，很正常。SSID 決定算不算其他主機的。'),
 ('NSID 填 FFFFFFFFh 去查', '整個 NVM subsystem 的數字照樣回報。每個 namespace 都相同的值可以回報，其他和 namespace 有關的都是 0。', '這時候 NSA 是 0，不代表沒有任何 namespace 有專用的資源。'),
 ('要幾個 NSR：CDW12 bits 15:0；給幾個 NSA：完成通知 DW0 bits 15:0', '都是直接寫數量，給的可能比較少。兩邊的 bits 31:16 都保留。', '沒有另外傳資料，答案就在完成通知裡。'),
 ('已經有了，還想要更多', '不能直接再要，會得到 Invalid Field in Command。應該先全部釋放，再要新的總數。', '從 3 個變成 5 個，不是再要 2 個。'),
 ('Reserved', 'bytes 15:7 和 bytes 31:26 保留。', '這裡如果有數字，不是多出來的功能。'))

example(710, '四條路都用編號 1。算不算同一條串流，看是不是同一個 namespace、是不是同一台主機，和裝置允不允許共用。',
 '圖上有三台主機、四個控制器。不允許共用時，三台主機就是三條串流。允許共用時，四條路全部算同一條。',
 'Figure 710 groups equal stream numbers by namespace, nonzero Host Identifier, and SSID.')
group('sharing', '同一個編號，什麼時候算同一條',
 '圖上每一條路都連到同一個 namespace。控制器有幾個，和串流有幾條沒有關係。', [710],
 ('主機 A，接控制器 1 和 2', '兩邊的身分一樣，而且不是 0，所以是同一台主機。同一個編號就是同一條串流。', '從兩個控制器各寫一筆，資料還是歸在一起。'),
 ('主機 B 和 C，接控制器 3 和 4', '身分不同，要看 SSID。0 是各算各的，1 是同一個編號就算同一條。', '這是裝置的能力，不是主機可以選的。'),
 ('換 namespace，或是身分是 0', '不同的 namespace，編號一樣也不是同一條。身分是 0，也不會和別人共用。', '就算 SSID 是 1，這兩個條件還是要成立。'))

example(70, '寫入命令的這一格是「寫到哪裡」，和串流編號無關。',
 '從第 128 個 block 開始寫，標成第 7 條串流。資料還是寫在第 128 個，不會跑到第 7 個。',
 'Write SLBA specifies the destination start independently of the Stream Identifier.', source='nvm')
example(71, '這一格同時放了 Directive 的類型，和要寫幾個 block。',
 '最後的數字是 7，意思是寫 8 個 block，因為這裡要減 1。它不是第 7 條串流。',
 'Write CDW12 separates directive type, command extension selection, and zero-based block count.', source='nvm')
example(72, '這一格的前半段放串流編號，後面是另外的提示，例如資料會不會常常改。',
 '後面的提示全部填 0，只是「沒有特別要說的」。前面的串流編號照樣有效。',
 'For CETYPE=0, Write CDW13 places DSPEC in the upper sixteen bits, independently of DSM attributes.', source='nvm')
group('write', '寫入命令：寫到哪裡、寫多少、歸到哪一條',
 '這裡只看寫入命令裡和 Streams 有關的幾格。寫入命令的其他功能不在這一篇。', [70, 71, 72],
 ('SLBA：CDW10 和 CDW11', '從第幾個 block 開始寫。CDW10 是後半部分，CDW11 是前半部分。', '從 128 開始寫 8 個，就是 128 到 135。'),
 ('CDW12：DTYPE bits 23:20，CETYPE bits 19:16，NLB bits 15:0', 'DTYPE 填 1 是用 Streams。CETYPE 這裡填 0。NLB 是幾個 block，再減 1。', '用 Streams 寫 8 個 block，是 00100007h。'),
 ('CDW13：DSPEC bits 31:16，DSM bits 7:0', 'DSPEC 是串流編號。DSM 是另外的提示。bits 15:8 保留。', '第 7 條串流、沒有提示，是 00070000h。DSM 和 Dataset Management 命令是兩回事。'),
 ('DSM 裡面：INCPRS bit 7、SEQREQ bit 6、AL bits 5:4、AF bits 3:0', '依序是：1 表示資料壓不小、1 表示是一連串寫入的一部分、預計多快要用到、多常存取。0 是沒有說。', '怎麼填都不會改變資料歸到哪一條串流。'),
 ('FUA：CDW12 bit 30', '1 是要等資料真的寫進不怕斷電的地方才算完成。', '這和 Streams 無關。用了 Streams，不保證順序，也不保證已經存好。'), source='nvm')

example(713, '先寫開了幾條，後面照編號從小到大，一個一個列出來。',
 '開了三條：7、40、1000。最大的編號是 1000，不代表開了 1000 條。',
 'Get Status returns an open count followed by numerically sorted Stream Identifiers.')
group('status', '現在開了哪幾條',
 'SID1、SID2 的 1 和 2 是「清單裡的第幾個」，不是串流編號。', [713],
 ('OSC：bytes 1:0', '現在開了幾條。', '算不算其他主機開的，看 SSID。'),
 ('SIDk：從 byte 2×k 開始', '第 k 個打開的串流編號，每個 2 bytes，從小排到大。最多 65,535 個。', '第 3 個從 byte 6 開始，和它的編號是多少無關。'),
 ('只讀前面一段', '整份最長 131072 bytes，可以只讀需要的長度。長度以 4 bytes 為單位。', '先看 OSC，才知道讀到的是不是全部。要放 4 個編號，至少讀 12 bytes。'),
 ('NSID 填 FFFFFFFFh', '列出用共用資源打開的串流。不同 namespace 都有同一個編號時，只列一次。', '看不出是哪個 namespace 開的，要一個一個查。'))
