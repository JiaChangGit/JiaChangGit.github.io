"""Base specification chapters 1 and 2 in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def round_trip(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('讀一次檔案', 'One read')
    caption = t('圖 1　一次讀取的來回。命令和結果都放在佇列裡，主機和控制器各自去拿；②的門鈴只是通知，裡面沒有命令。',
                'Figure 1. The round trip of one read. Commands and results lie in queues and each side fetches them. The doorbell in ② is only a signal and does not contain the command.')
    return figure(title, caption, [
        rect(6, 10, 128, 290, 'command'), text(70, 36, t('主機', 'Host'), size=17, weight=700),
        rect(286, 10, 128, 290, 'object'), text(350, 36, t('控制器', 'Controller'), size=17, weight=700),
        rect(18, 76, 104, 44, 'decision'), text(70, 95, t('提交佇列', 'Submission'), size=13, weight=700), text(70, 112, 'SQ', size=12), rect(18, 238, 104, 44, 'success'), text(70, 257, t('完成佇列', 'Completion'), size=13, weight=700), text(70, 274, 'CQ', size=12),
        text(70, 66, t('① 寫下命令', '① write it'), size=13),
        line([(134, 60), (286, 60)]), text(210, 53, t('② 按門鈴', '② doorbell'), size=13),
        line([(286, 108), (122, 108)]), text(210, 101, t('③ 來拿命令', '③ fetch'), size=13),
        text(350, 176, t('④ 讀 namespace', '④ read the'), size=13), text(350, 194, t('把資料送回', 'namespace'), size=13),
        line([(286, 186), (134, 186)]), text(210, 179, t('資料', 'data'), size=13),
        line([(286, 260), (122, 260)]), text(210, 253, t('⑤ 放下結果', '⑤ result'), size=13)], 312)


def family():
    return figure('規格怎麼分工', '圖 2　三份規格各管一部分。讀寫命令的意思在 Command Set，共同的規則在 Base，怎麼送到裝置在 Transport。框的位置不代表呼叫順序。', [
        rect(90, 10, 240, 50, 'command'), text(210, 31, 'I/O Command Set', size=15, weight=700), text(210, 50, '讀、寫是什麼意思', size=13),
        rect(90, 72, 240, 50, 'object'), text(210, 93, 'Base', size=15, weight=700), text(210, 112, '佇列、管理命令、共同規則', size=13),
        rect(90, 134, 240, 50, 'decision'), text(210, 155, 'Transport', size=15, weight=700), text(210, 174, '經過 PCIe 怎麼送', size=13)], 196)


def containers():
    return figure('一層包一層', '圖 3　裝置裡的儲存空間，從外到內。多數 SSD 每一層只有一個，看起來就像沒有分層。', [
        rect(6, 10, 408, 208), text(210, 32, 'NVM subsystem：整顆裝置', size=14, weight=700),
        rect(20, 44, 380, 164, 'decision'), text(210, 65, 'domain：有自己電源和狀態的部分', size=14, weight=700),
        rect(34, 76, 352, 122, 'object'), text(210, 97, 'Endurance Group：一起計算磨損', size=14, weight=700),
        rect(48, 108, 324, 80, 'command'), text(210, 129, 'NVM Set：彼此分開的一塊', size=14, weight=700),
        rect(62, 140, 140, 38, 'success'), text(132, 164, 'namespace 1', size=13), rect(218, 140, 140, 38, 'success'), text(288, 164, 'namespace 2', size=13)], 230)


REPORT = {
    'id': 'base-ch1-2',
    'summary': '第一次讀 NVMe 規格的入門：哪一份規格管什麼、命令怎麼來回、儲存空間怎麼分層、數字怎麼讀。',
    'intro': ('你按下「開啟檔案」，作業系統請 SSD 讀一段資料，幾十微秒後就拿到了。中間主機和 SSD 說的就是 NVMe。規格有好幾百頁，第一次翻常常不知道從哪裡開始。這篇講規格第 1、2 章：先看一次讀取怎麼來回，再認識規格怎麼分工、儲存空間怎麼分層，最後是讀數字的規則。',
              'You open a file, the operating system asks the SSD for data, and it arrives some tens of microseconds later. The language between them is NVMe. The specification has hundreds of pages, and it is hard to know where to begin. This report covers chapters 1 and 2: the round trip of one read, how the specifications share the work, how storage is layered, and how to read the numbers.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('命令和結果都放在佇列裡', '主機把命令放進一條佇列，控制器自己來拿；做完把結果放進另一條。',
              'Commands and results lie in queues', 'The host puts a command into one queue, the controller fetches it and puts the result into another.'),
             ('讀寫的對象是 namespace', 'namespace 是一塊格式化好的空間，控制器是通往它的入口。兩個不是同一個東西。',
              'I/O is aimed at a namespace', 'A namespace is formatted space; a controller is the way to it. They are not the same thing.'),
             ('先看單位，再讀數字', '同一個 3，可能是 3，也可能是 4；可能是 bytes，也可能是 4 bytes 一組。',
              'Units before numbers', 'A 3 may mean three or four, bytes or groups of 4 bytes.')],
    'why_heading': ('一次讀取的來回', 'The round trip of one read'),
    'why': [('看圖 1。主機和控制器之間有兩條佇列，都放在記憶體裡。①主機把命令寫進提交佇列（Submission Queue，SQ），②寫一個叫 doorbell 的暫存器，告訴控制器「有新命令」。③控制器來拿命令，④讀出資料，直接寫到主機指定的記憶體，⑤最後把結果寫進完成佇列（Completion Queue，CQ）。',
             'See Figure 1. Two queues in memory connect host and controller. The host writes a command into the Submission Queue (SQ) ① and writes a register called the doorbell to say that there is something new ②. The controller fetches the command ③, reads the data and writes it straight into the memory the host named ④, and finally puts the result into the Completion Queue (CQ) ⑤.'),
            ('這樣做的好處是不用一來一往地等。主機可以一次放很多命令，控制器也可以同時做好幾個，先做完的先回報。',
             'This way nobody has to wait for each step. The host can queue many commands at once, and the controller may work on several and report whichever finishes first.')],
    'picture': round_trip,
    'modules': {
        'family': {
            'title': ('哪一份規格管什麼', 'Which specification covers what'),
            'lead': ('NVMe 不是一份規格，是一家。最常用三份：共同規則看 Base，讀寫命令看 I/O Command Set，PCIe 上怎麼送看 Transport。',
                     'NVMe is a family of specifications. Three matter most: Base for the common rules, an I/O Command Set for reads and writes, and a Transport for the way over PCIe.'),
            'headers': ('想查的事|看哪一份|例子', 'What you look for|Which one|Example'),
            'rows': [('佇列、管理命令、紀錄、設定 | Base | 怎麼更新韌體', 'Queues, admin commands, logs, features | Base | How to update firmware'),
                     ('讀寫命令、區塊格式 | I/O Command Set | Read 命令的欄位', 'I/O commands, block formats | I/O Command Set | The fields of Read'),
                     ('暫存器放在哪、中斷怎麼送 | PCIe Transport | 門鈴的位址', 'Where registers are, how interrupts work | PCIe Transport | The address of a doorbell')],
            'caption': ('先找對規格', 'Finding the right specification'),
            'example': ('想知道 Read 命令要填什麼：欄位的意思在 NVM Command Set，命令共同的格式在 Base，命令放在哪裡的記憶體、怎麼通知控制器，則要看 PCIe Transport。',
                        'To fill in a Read command: the meaning of its fields is in the NVM Command Set, the common format in Base, and the way it reaches the controller in the PCIe Transport.'),
            'reading': ('規格的 Figure 1 說的是「哪份規格適用於哪裡」，不是誰呼叫誰。', 'Figure 1 of the specification shows where each document applies, not who calls whom.'),
            'picture': family,
            'course': ('翻規格之前先知道的事', [
                ('三份各管一塊', '看圖 2。Base 寫共同的規則；不同種類的儲存有不同的 I/O Command Set，一般 SSD 用的是 NVM Command Set；不同的連線方式有不同的 Transport，電腦裡的 SSD 用 PCIe。'),
                ('要求有強弱', 'shall 是一定要；should 是強烈建議；may 是可以，沒有偏好。翻譯或轉述時不要換掉，差一個字，意思就變了。'),
                ('保留的欄位', 'reserved 是留給以後用的，寫的時候要填 0。讀到不是 0，也不要自己猜意思。'),
                ('選用不等於隨便做', 'optional 的功能可以不做；但只要做了，就要照規格做。')],
                '先問這件事歸誰管，再去翻那一份。'),
            'names': [('共同的規格 | NVM Express Base Specification | 這篇講它的第 1、2 章', 'The common specification | NVM Express Base Specification | Chapters 1 and 2 are covered here'),
                      ('一定、建議、可以 | shall、should、may | 要求的強弱', 'Must, recommended, allowed | shall, should, may | The strength of a requirement'),
                      ('保留、選用 | reserved、optional | 保留的要填 0', 'Set aside, optional | reserved, optional | Reserved fields are cleared to zero')],
        },
        'objects': {
            'title': ('儲存空間怎麼分層，怎麼走進去', 'How storage is layered and reached'),
            'lead': ('一顆 SSD 裡，從外到內可以分好幾層，最裡面才是 namespace，也就是作業系統看到的磁碟。控制器是走進去的門，一顆 SSD 可以有好幾扇。',
                     'Inside an SSD there may be several layers; the innermost is the namespace, which the operating system sees as a disk. A controller is a door to it, and an SSD may have several doors.'),
            'headers': ('用法|誰、經過什麼、到哪裡|為了什麼', 'Arrangement|Who, through what, to where|Purpose'),
            'rows': [('多路徑（multi-path I/O） | 一台主機，兩條獨立的路，同一個 namespace | 一條斷了還有另一條', 'Multi-path I/O | One host, two independent paths, one namespace | One path may fail'),
                     ('共用（namespace sharing） | 兩台主機，不同的控制器，同一個 namespace | 一起使用同一份資料', 'Namespace sharing | Two hosts, different controllers, one namespace | Both use the same data'),
                     ('虛擬化（SR-IOV） | 一個裝置變成好幾個功能 | 分給不同的虛擬機', 'Virtualization (SR-IOV) | One device appears as several functions | One for each virtual machine')],
            'caption': ('三種常見的接法', 'Three common arrangements'),
            'example': ('兩台主機各接一個控制器，都能用 5 號 namespace。資料只有一份，在兩邊的編號都是 5。兩台同時寫，順序要自己協調，裝置不管。',
                        'Two hosts, each with its own controller, both use namespace 5. There is only one set of data, and its number is 5 on both sides. If both write, they must agree on the order themselves.'),
            'reading': ('看圖時把「包含」和「通往」分開：分層圖講誰裝在誰裡面，路徑圖講從哪裡走進去。', 'Separate “contains” from “leads to”: one kind of figure shows layers, the other shows paths.'),
            'picture': containers,
            'course': ('認識這幾個名詞', [
                ('從外到內', '看圖 3。NVM subsystem 是整顆裝置。domain 是有自己電源和狀態的部分。Endurance Group 一起計算磨損。NVM Set 是裡面彼此分開的一塊。最裡面是 namespace。'),
                ('多數 SSD 很單純', '一般 SSD 每一層只有一個，不支援分層的裝置甚至不會提到它們。先知道有這些名詞就好。'),
                ('namespace 編號只是代號', '命令裡用編號（NSID）指名 namespace。編號不是 namespace 本身，就像門牌不是房子。共用的 namespace，在每個控制器上的編號必須一樣。'),
                ('兩條路不等於兩份', '多路徑和共用都需要至少兩個控制器，但資料只有一份。'),
                ('每條路可能不一樣快', '從不同的控制器走，速度或可用狀態可能不同。控制器會回報，主機照著選路。')],
                '控制器是門，namespace 是房間，編號是門牌。'),
            'names': [('整顆裝置 | NVM subsystem | 裡面有控制器、連接埠和儲存媒體', 'The whole device | NVM subsystem | Controllers, ports, and media'),
                      ('儲存的分層 | domain、Endurance Group、NVM Set、namespace | 從外到內', 'The layers | domain, Endurance Group, NVM Set, namespace | From outside to inside'),
                      ('寫入時指定放哪裡的分法 | Reclaim Group、Reclaim Unit | 搭配 Flexible Data Placement，和 NVM Set 二選一', 'Placement chosen at write time | Reclaim Group, Reclaim Unit | With Flexible Data Placement, instead of NVM Sets'),
                      ('每條路不一樣 | asymmetric controller behavior | 第 2.4.2 節', 'Paths that differ | asymmetric controller behavior | Section 2.4.2')],
        },
        'queues': {
            'title': ('兩條佇列，一來一回', 'Two queues, there and back'),
            'lead': ('命令走提交佇列（SQ），結果走完成佇列（CQ）。管理用的一對一定有；讀寫用的可以開很多，好幾條提交佇列也可以共用一條完成佇列。',
                     'Commands use the Submission Queue (SQ), results the Completion Queue (CQ). The pair for administration always exists; for I/O there may be many, and several submission queues may share one completion queue.'),
            'headers': ('佇列|怎麼配對|用途', 'Queues|How they are paired|Used for'),
            'rows': [('管理用（Admin） | 一定是一對一 | 設定、查詢、建立其他佇列', 'Admin | Always one to one | Settings, queries, creating other queues'),
                     ('讀寫用（I/O），一對一 | 每個處理器核心一對 | 各做各的，不用搶', 'I/O, one to one | One pair per processor core | No waiting for each other'),
                     ('讀寫用，多對一 | 幾條提交佇列共用一條完成佇列 | 由同一個程式收結果', 'I/O, many to one | Several submission queues, one completion queue | One program collects the results')],
            'caption': ('佇列的配法', 'How queues are paired'),
            'example': ('3 號和 4 號提交佇列都送出編號 5 的命令，結果都回到同一條完成佇列。只看「命令 5 完成了」分不出是哪一個，要連佇列編號一起看。',
                        'Submission queues 3 and 4 both send a command numbered 5, and both results arrive in the same completion queue. “Command 5 is done” is not enough; the queue number tells which one.'),
            'reading': ('比較規格的 Figure 6 和 Figure 7：差別只在讀寫用的完成佇列有沒有共用。', 'Compare Figures 6 and 7: they differ only in whether an I/O completion queue is shared.'),
            'course': ('佇列怎麼運作', [
                ('佇列是一個圈', '佇列是一塊固定大小的記憶體，用到尾端就繞回開頭，叫 circular buffer。主機從尾端（tail）放進去，控制器從頭端（head）拿走。'),
                ('門鈴只是通知', '主機寫門鈴（doorbell），說的是「尾端現在到哪裡」。命令本身在佇列裡，不在門鈴裡。一次放好幾個，按一次就好。'),
                ('拿的順序和完成的順序', '控制器照順序拿命令，但可以不照順序做。先送的不一定先完成。'),
                ('怎麼認出是哪個命令', '結果上面寫著佇列編號（SQID）和命令編號（CID），兩個合起來才不會認錯。'),
                ('怎麼知道是新的結果', '每筆結果有一個 Phase Tag，繞一圈就反過來一次。主機看它就知道這筆是新的，不必去問控制器。')],
                '放命令、按門鈴、等結果，三件事不要混在一起。'),
            'names': [('提交佇列、完成佇列 | Submission Queue（SQ）、Completion Queue（CQ） | 在 PCIe 上放在記憶體裡', 'The two queues | Submission Queue (SQ), Completion Queue (CQ) | In memory when PCIe is used'),
                      ('一筆命令、一筆結果 | SQE、CQE | 命令固定 64 bytes', 'One command, one result | SQE, CQE | A command has 64 bytes'),
                      ('認出是哪個命令 | SQID、CID | 兩個一起看', 'Identifying a command | SQID, CID | Both together'),
                      ('資料放在哪裡 | PRP、SGL | 兩種寫法', 'Where the data is | PRP, SGL | Two ways to describe it')],
        },
        'numbers': {
            'title': ('讀數字之前，先看三件事', 'Three checks before reading a number'),
            'lead': ('規格裡的數字，要先看用哪種進位寫、單位是什麼、從 0 還是從 1 算起。三個都對，數字才有意義。',
                     'For every number in the specification, check the number base, the unit, and whether counting starts at zero or one.'),
            'headers': ('寫法|是多少|怎麼看出來', 'Written as|Value|How to tell'),
            'rows': [('1000 | 一千 | 後面沒有字母，是十進位', '1000 | One thousand | No letter: decimal'),
                     ('1000b | 八 | b 是二進位', '1000b | Eight | b: binary'),
                     ('1000h | 四千零九十六 | h 是十六進位', '1000h | Four thousand ninety-six | h: hexadecimal'),
                     ('從 0 算起的 3 | 四 | 欄位說明寫著 0’s based', '3, counted from zero | Four | The field says 0’s based')],
            'caption': ('同樣幾個字，差很多', 'The same digits, different values'),
            'example': ('自己算的例子：要讀 512 bytes，欄位以 4 bytes 為單位、從 0 算起。512 除以 4 是 128，再減 1，填 127。忘了減 1，就會多讀 4 bytes。',
                        'A worked example: 512 bytes are to be read, and the field counts units of 4 bytes from zero. 512 divided by 4 is 128; minus 1 gives 127. Forgetting the minus 1 reads 4 bytes too many.'),
            'reading': ('先找欄位說明裡的單位和 0’s based 字樣，再去換算。', 'Look for the unit and the words “0’s based” in the description before converting.'),
            'course': ('讀數字的順序', [
                ('先看後綴', '結尾是 h 是十六進位，結尾是 b 是二進位，都沒有是十進位。太長的會用底線分組，底線沒有意義。'),
                ('再看單位', '常見的有 byte、word（2 bytes）、dword（4 bytes）、區塊、KiB。同一個 8，單位不同，差很多。'),
                ('再看從哪裡算起', '沒有特別說，就是從 1 算起，寫多少是多少。寫 0’s based 的，要加 1。這種寫法沒辦法表示「沒有」。'),
                ('KB 和 KiB 不同', 'KB 是 1,000，KiB 是 1,024。越大差越多：1 TB 和 1 TiB 差了將近一成。'),
                ('第幾個，和離多遠', 'index 是第幾項，offset 是離開頭多遠。每項 8 bytes 的話，第 2 項的 offset 是 16。')],
                '進位、單位、從哪裡算起，三個都看過再換算。'),
            'names': [('從 0 算起 | 0’s based value | 0 代表 1', 'Counted from zero | 0’s based value | Zero stands for one'),
                      ('4 bytes 一組 | dword | 規格裡最常見的單位', 'A group of 4 bytes | dword | The most common unit'),
                      ('十進位、二進位的容量單位 | KB、MB、GB；KiB、MiB、GiB | 1,000 的倍數；1,024 的倍數', 'Decimal and binary units | KB, MB, GB; KiB, MiB, GiB | Powers of 1,000; powers of 1,024')],
        },
    },
    'claims': {
        'FAMILY': ('Base 規格定義共同的 NVMe 協定，Transport 規格說明怎麼搭配某種連線，I/O Command Set 規格擴充命令和資料結構。規格的 Figure 1 表示彼此的適用關係，不是階層，也不是協定堆疊。',
                   'The Base Specification defines the common NVMe protocol, a Transport Specification binds it to one kind of connection, and an I/O Command Set Specification adds commands and data structures. Figure 1 shows how they apply to each other, not a hierarchy or a protocol stack.'),
        'KEYWORDS': ('mandatory、may、optional、reserved、shall、should 在規格裡各有固定的意思。shall 是必須，should 是強烈建議，may 是可以、沒有偏好；轉述時不能互換。',
                     'The words mandatory, may, optional, reserved, shall, and should have fixed meanings. Shall is a requirement, should a strong recommendation, may a free choice; they must not be exchanged when quoting.'),
        'NUMBERS': ('十六進位的數字用 h 結尾，二進位用 b 結尾，其他是十進位。大小有十進位單位（k、M、G）和二進位單位（Ki、Mi、Gi），倍率不同。沒有特別說明時，數值是從 1 算起。',
                    'Hexadecimal numbers end with h, binary ones with b, and all others are decimal. Sizes use decimal units (k, M, G) or binary units (Ki, Mi, Gi) with different factors. Values are 1-based unless stated otherwise.'),
        'DWORD': ('NVMe 用 byte、word、dword 描述欄位的位置：一個 word 是 2 bytes，一個 dword 是 4 bytes。解讀欄位前，先確認 byte 和 bit 的編號。',
                  'NVMe describes field positions with bytes, words, and dwords: a word has 2 bytes, a dword 4 bytes. Check the numbering of bytes and bits before decoding a field.'),
        'QUEUE': ('在 PCIe 上，提交佇列和完成佇列都放在記憶體裡。多條讀寫用的提交佇列可以共用一條完成佇列；管理用的提交佇列和完成佇列永遠是一對一。',
                  'Over PCIe, submission and completion queues are allocated in memory. Several I/O submission queues may use the same completion queue; the admin queues are always paired one to one.'),
        'STORAGE': ('儲存模型的層級：每個 domain 屬於一個 NVM subsystem，每個 Endurance Group 屬於一個 domain，裡面是 NVM Set 或 Reclaim Group，再裡面是 namespace。主機經過控制器存取的格式化空間，就是 namespace。',
                    'In the storage model every domain belongs to one NVM subsystem and every Endurance Group to one domain; it contains NVM Sets or Reclaim Groups, and these contain namespaces. A namespace is the formatted space a host accesses through a controller.'),
        'COMMANDSET': ('讀寫命令對 namespace 操作，每個 namespace 只屬於一套 I/O Command Set，建立時決定，之後不能改。Base 定義共同的機制，各套命令的意思由各自的規格定義。',
                       'I/O commands work on namespaces. Every namespace belongs to exactly one I/O Command Set, chosen at creation and fixed for its lifetime. Base defines the common mechanism; each command set specification defines its own commands.'),
        'SUBSYSTEM': ('控制器、連接埠、namespace 和 PCI Function 是不同的東西。NSID 是控制器用來指名 namespace 的代號，不是 namespace 本身。一個共用的 namespace，在所有看得到它的控制器上，NSID 必須相同。',
                      'Controllers, ports, namespaces, and PCI Functions are different things. An NSID is the handle by which a controller refers to a namespace, not the namespace itself. The NSID of a shared namespace must be the same in all controllers that have access to it.'),
        'MULTIPATH': ('multi-path I/O 是一台主機到同一個 namespace 有兩條以上完全獨立的路。namespace sharing 是兩台以上的主機，用不同的控制器存取同一個 namespace。兩者都需要至少兩個控制器；主機之間怎麼協調，不在規格範圍。',
                      'Multi-path I/O means two or more completely independent paths from one host to a namespace. Namespace sharing means that two or more hosts access the same namespace through different controllers. Both need at least two controllers; how the hosts coordinate is outside the specification.'),
        'ASYMMETRY': ('同一個 namespace，從不同的控制器存取，特性（例如速度）可能不同，要看裝置內部的配置或走哪個控制器。這種裝置可以用 Asymmetric Namespace Access 回報，讓主機選路。',
                      'Access to the same namespace may have different characteristics, such as speed, depending on the configuration of the device or on the controller used. Such devices may support Asymmetric Namespace Access reporting, from which the host can choose a path.'),
    },
    'questions': {
        'spec-family': ('想完整了解一次讀取，為什麼要翻三份規格？', 'Why do you need three specifications to understand one read?',
                        '因為分工不同：命令的意思在 NVM Command Set，佇列和共同格式在 Base，經過 PCIe 怎麼送在 Transport。', 'Because they share the work: the meaning of the command is in the NVM Command Set, queues and common formats are in Base, and the way over PCIe is in the Transport.'),
        'queue-doorbell': ('主機按門鈴的時候，命令在哪裡？', 'Where is the command when the host writes the doorbell?',
                           '已經在提交佇列裡了。門鈴只說尾端移到哪裡，控制器知道之後，再自己去佇列拿。', 'Already in the submission queue. The doorbell only says how far the tail has moved; the controller then fetches the command.'),
        'shared-namespace': ('兩個控制器都看得到同一個 namespace，資料有兩份嗎？', 'Two controllers see the same namespace. Are there two copies of the data?',
                             '沒有，只有一份。控制器是入口，兩個入口通到同一個空間。', 'No, only one. Controllers are entrances, and both lead to the same space.'),
        'units': ('長度欄位寫 3，就是 3 bytes 嗎？', 'A length field contains 3. Does it mean 3 bytes?',
                  '不一定。如果單位是 dword、從 0 算起，3 代表 4 個 dword，也就是 16 bytes。要先看欄位說明。', 'Not necessarily. If it counts dwords from zero, 3 means four dwords, or 16 bytes. Read the description first.'),
    },
}
