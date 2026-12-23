"""Base specification chapter 3 in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def life(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('控制器的一天', 'A day in the life of a controller')
    caption = t('圖 1　從開機到關機。右邊是主機要等到的訊號：②等到 RDY 變成 1 才能送命令，④等到「關機完成」才能斷電。',
                'Figure 1. From start to power-off. The right side shows the signal to wait for: RDY must become one after ② before commands are sent, and shutdown must be reported complete after ④ before power is removed.')
    steps = [(t('① 設定', '① Configure'), t('管理用佇列放哪裡', 'where the admin queues are'), t('先等 RDY＝0', 'first RDY = 0'), 'command'), (t('② 啟用', '② Enable'), t('打開 EN', 'switch on EN'), t('等 RDY＝1', 'wait: RDY = 1'), 'command'),
             (t('③ 工作', '③ Work'), t('建立佇列，讀寫資料', 'create queues, do I/O'), t('每個命令的結果', 'result of each command'), 'object'), (t('④ 準備關機', '④ Prepare shutdown'), t('停止送命令，通知控制器', 'stop I/O, notify'), t('等 SHST＝完成', 'wait: complete'), 'decision'),
             (t('⑤ 斷電', '⑤ Power off'), '', '', 'success')]
    out = []
    for i, (name, note, wait, role) in enumerate(steps):
        y = 8 + i * 72
        out += [rect(6, y, 236, 50, role), text(124, y + (22 if note else 31), name, size=15, weight=700)]
        if note:
            out += [text(124, y + 41, note, size=13), text(256, y + 31, wait, size=13, anchor='start'), line([(124, y + 50), (124, y + 72)])]
    return figure(title, caption, out, 356)


def ring():
    out = [text(6, 22, '空的：頭和尾在同一格', size=14, anchor='start', weight=700), text(6, 122, '滿的：四格只放三個命令', size=14, anchor='start', weight=700)]
    for i in range(4):
        out += [rect(6 + i * 102, 34, 102, 40), rect(6 + i * 102, 134, 102, 40, 'object' if i == 3 else 'command'), text(57 + i * 102, 59, '空', size=13), text(57 + i * 102, 159, '空' if i == 3 else f'命令 {i + 1}', size=13)]
    return figure('怎麼分辨空的和滿的', '圖 2　主機從尾（tail）放，控制器從頭（head）拿。如果四格全部放滿，頭和尾又會在同一格，看起來跟空的一樣，所以一定留一格。', out + [
        text(57, 92, '頭、尾', size=13), text(57, 192, '頭', size=13), text(363, 192, '尾', size=13)], 204)


def scopes():
    return figure('重設影響多大', '圖 3　越外面影響越大。重設一條佇列，別人沒感覺；重設整顆裝置，每個控制器都要重新開始。', [
        rect(6, 10, 408, 150, 'decision'), text(210, 32, '整顆裝置：NVM Subsystem Reset', size=14, weight=700),
        rect(20, 44, 282, 104), text(161, 65, '一個控制器：Controller Level Reset', size=13, weight=700),
        rect(34, 78, 254, 56, 'command'), text(161, 101, '一條讀寫佇列', size=14, weight=700), text(161, 121, 'Queue Level Reset', size=13),
        rect(312, 44, 90, 104), text(357, 100, '其他控制器', size=13)], 172)


REPORT = {
    'id': 'base-ch3',
    'summary': 'NVMe 控制器從開機、工作到關機的過程，加上佇列、重設、容量和 Keep Alive 的基本觀念。',
    'intro': ('電腦開機時，作業系統要先叫醒 SSD，才能讀出第一個檔案；關機時，也不能說斷電就斷電。中間 SSD 還可能沒有回應，需要重設。規格的第 3 章講的就是控制器從開機到關機的一生。這篇照時間順序講，再補上佇列怎麼排隊、記憶體和容量怎麼分。',
              'When a computer starts, the operating system must wake the SSD before it can read the first file; when it shuts down, power cannot simply be cut. In between the SSD may stop responding and need a reset. Chapter 3 of the specification covers this life of a controller. This report follows it in order of time and adds how queues take turns and how memory and capacity are divided.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('每一步都要等到回應', '主機改設定之後，要等控制器說「好了」才能做下一步。只等固定的秒數，遲早會出錯。',
              'Every step waits for an answer', 'After changing a setting the host waits until the controller says it is done. Waiting a fixed time will fail sooner or later.'),
             ('送出的順序，不是完成的順序', '控制器可以同時做很多命令，先做完的先回報。有先後關係的，主機要自己等。',
              'Order of sending is not order of finishing', 'A controller works on many commands at once and reports whichever finishes first. If order matters, the host must wait.'),
             ('重設有大有小', '重設一條佇列、一個控制器、整顆裝置，影響的範圍不同。先選小的。',
              'Resets differ in size', 'Resetting a queue, a controller, or the whole device affects different things. Try the small one first.')],
    'why_heading': ('從開機到關機', 'From start to shutdown'),
    'why': [('看圖 1。主機和控制器用兩個暫存器對話：CC（Controller Configuration）由主機寫，CSTS（Controller Status）由控制器回報。①先設定管理用佇列放在哪裡，②打開 EN，等 RDY 變成 1，③這時才能送命令，建立讀寫用的佇列，開始工作。',
             'See Figure 1. Host and controller talk through two registers: the host writes CC (Controller Configuration), the controller answers in CSTS (Controller Status). The host first says where the admin queues are ①, switches on EN and waits until RDY is one ②. Only now can it send commands, create I/O queues, and work ③.'),
            ('④關機時，主機先停止送命令，再用 SHN 通知控制器。控制器把還在暫存區的資料寫好，才在 SHST 回報完成。⑤這時斷電最安全。直接拔掉電源，控制器就沒有機會收尾。',
             'To shut down, the host stops sending commands and notifies the controller with SHN ④. The controller finishes what it still holds and reports completion in SHST. Now it is safe to remove power ⑤. Pulling the plug leaves the controller no chance to finish.')],
    'picture': life,
    'modules': {
        'identity': {
            'title': ('先認識這個控制器', 'Getting to know the controller'),
            'lead': ('控制器有不同種類，能做的事不同。先看種類，再逐項看支援哪些命令，不要因為有管理用佇列就以為它能讀寫資料。',
                     'Controllers come in several types with different abilities. Look at the type first, then at each command; having admin queues does not mean that it can do I/O.'),
            'headers': ('種類|能做什麼|不能推論什麼', 'Type|What it can do|What not to conclude'),
            'rows': [('讀寫用（I/O controller） | 讀寫資料，也可能支援管理命令 | 每個選用命令都有', 'I/O controller | I/O, and possibly management | That every optional command exists'),
                     ('管理用（Administrative controller） | 只做管理 | 有管理用佇列，所以能讀寫', 'Administrative controller | Management only | That admin queues imply I/O')],
            'caption': ('兩種控制器', 'Two types of controller'),
            'example': ('連到一個管理用的控制器，建立管理用佇列、查詢資訊都成功，卻找不到任何可以讀寫的 namespace。這不是壞掉，是它本來就不做讀寫。',
                        'You connect to an Administrative controller. Admin queues and queries work, but there is no namespace to read or write. Nothing is broken; it does not do I/O.'),
            'reading': ('規格的支援表要看三件事：哪一列（命令）、哪一欄（控制器種類）、註腳寫什麼。', 'In a support table check the row (command), the column (controller type), and the footnotes.'),
            'course': ('讀懂「支援」兩個字', [
                ('種類寫在哪裡', '控制器的自我介紹（Identify Controller）裡有 CNTRLTYPE，直接說它是哪一種。'),
                ('M 和 O', '支援表裡 M 是必須有，O 是可以沒有，P 是不准有。同一個命令，對不同種類的控制器可能不同。'),
                ('PCIe 上的控制器是固定的', '經過 PCIe 的控制器是 static：控制器編號和存起來的設定，重設之後還在。'),
                ('支援不等於準備好了', '支援是「能不能做」，準備好是「現在能不能做」。開機時要兩個都確認。')],
                '先看種類，再看命令，最後看現在準備好了沒有。'),
            'names': [('控制器的種類 | CNTRLTYPE：I/O controller、Administrative controller | Identify Controller', 'The type of controller | CNTRLTYPE: I/O controller, Administrative controller | Identify Controller'),
                      ('固定的控制器 | static controller model | PCIe 上只有這一種', 'Fixed controllers | static controller model | The only one over PCIe'),
                      ('必須、選用、不准 | M、O、P | 支援表裡的縮寫', 'Must, optional, not allowed | M, O, P | Letters used in the support tables')],
        },
        'properties-init': {
            'title': ('開機：從設定到準備好', 'Start: from settings to ready'),
            'lead': ('主機讀控制器的能力（CAP），照著填好設定（CC），打開 EN，再等 CSTS 裡的 RDY 變成 1。順序不能換。',
                     'The host reads the abilities (CAP), fills in the settings (CC) to match, switches on EN, and waits until RDY in CSTS is one. The order is fixed.'),
            'headers': ('暫存器|誰寫的|說什麼', 'Register|Written by|What it says'),
            'rows': [('CAP | 控制器 | 我能做到哪裡', 'CAP | Controller | What it is able to do'),
                     ('AQA、ASQ、ACQ | 主機 | 管理用佇列多長、放在哪裡', 'AQA, ASQ, ACQ | Host | How long the admin queues are, and where'),
                     ('CC | 主機 | 選用的設定，還有 EN 開關', 'CC | Host | The chosen settings and the EN switch'),
                     ('CSTS | 控制器 | 準備好了沒、有沒有出事', 'CSTS | Controller | Whether it is ready or in trouble')],
            'caption': ('開機時用到的暫存器', 'Registers used at start'),
            'example': ('主機打開 EN，等了 2 秒還沒有準備好。先別急著重設：看控制器說最多要等多久，也看 CFS 有沒有變成 1。如果它說 10 秒，2 秒還在範圍內。',
                        'EN has been on for two seconds and the controller is not ready. Do not reset yet: see how long the controller says it may take, and whether CFS is one. If it says ten seconds, two are fine.'),
            'reading': ('照時間讀：先讀 CAP，再寫 AQA、ASQ、ACQ 和 CC，最後看 CSTS。', 'Read in order of time: CAP, then AQA, ASQ, ACQ, and CC, and finally CSTS.'),
            'course': ('開機的步驟', [
                ('先確定上一次結束了', '等 RDY 變成 0，表示上一次的重設做完了，才開始設定。'),
                ('設定管理用佇列', '這兩條佇列不能用命令建立，因為還沒有佇列可以送命令。所以它們的位置直接寫在暫存器裡。'),
                ('打開 EN，等 RDY', '最多等多久，控制器寫在暫存器裡（CRTO，舊一點的看 CAP）。超過了，才算有問題。'),
                ('準備好有兩種', '一種等儲存媒體也好了才說準備好；另一種先說準備好，管理命令可以先做，讀寫命令暫時可能得到「還沒好，等一下再試」。'),
                ('接著建立讀寫用的佇列', '先建立完成佇列，再建立提交佇列。反過來不行，因為提交佇列要指定結果放哪裡。')],
                '每一步都等到控制器的回應，再做下一步。'),
            'names': [('能力、設定、狀態 | CAP、CC、CSTS | 三個最常看的暫存器', 'Abilities, settings, state | CAP, CC, CSTS | The three registers used most'),
                      ('管理用佇列 | AQA、ASQ、ACQ | EN 打開之前寫好', 'The admin queues | AQA, ASQ, ACQ | Written before EN is switched on'),
                      ('最多等多久 | CRTO：CRWMT、CRIMT | 較舊的控制器看 CAP 裡的 Timeout', 'The longest wait | CRTO: CRWMT, CRIMT | Older controllers: Timeout in CAP'),
                      ('不等儲存媒體 | CRIME，Controller Ready Independent of Media | 1 表示採用', 'Not waiting for the media | CRIME, Controller Ready Independent of Media | One selects it')],
        },
        'queue-arbitration': {
            'title': ('排隊：佇列怎麼用，誰先做', 'Queues: how they work and who goes first'),
            'lead': ('提交佇列是一圈格子，主機從尾巴放，控制器從頭拿。有很多條時，控制器要決定先從哪一條拿，叫做 arbitration。',
                     'A submission queue is a ring of slots: the host adds at the tail, the controller takes from the head. With several queues, arbitration decides which one is served next.'),
            'headers': ('輪流的方式|怎麼決定|要小心什麼', 'How turns are taken|How it decides|What to watch for'),
            'rows': [('輪流（Round Robin） | 每條佇列輪一次 | 一定要支援，也是最常用的', 'Round Robin | Every queue gets its turn | Always supported, most common'),
                     ('加權，外加緊急 | 管理用最先，緊急的其次，其他照權重 | 緊急的太多，其他會一直輪不到', 'Weighted, with urgent class | Admin first, then urgent, the rest by weight | Too much urgent work starves the rest')],
            'caption': ('兩種輪流的方式', 'Two ways of taking turns'),
            'example': ('先送一個寫入，馬上再送同一個位置的讀取。兩個可能同時在做，讀到的可能是舊資料。要讀到新的，主機得等寫入回報完成，再送讀取。',
                        'A write is sent, and right after it a read of the same location. Both may be in progress at once and the read may return old data. To get the new data, wait for the write to complete before sending the read.'),
            'reading': ('看佇列的圖，先找頭和尾；看輪流的圖，先找誰的優先權最高。', 'In queue figures find head and tail first; in arbitration figures find the highest priority first.'),
            'picture': ring,
            'course': ('佇列的幾個規則', [
                ('空的和滿的', '看圖 2。頭和尾在同一格是空的；再放一個就會追上頭，就是滿的。所以四格的佇列，最多放三個命令。'),
                ('輪到誰，跟誰先完成無關', '控制器先從這條佇列拿，不代表這個命令先做完。每個命令花的時間不同。'),
                ('優先權屬於佇列', '不能指定某個命令優先，只能把它放進優先權比較高的佇列。'),
                ('兩個命令綁在一起', '有一種 fused 命令，兩個必須連著放、一起做，例如「先比較，一樣才寫入」。除此之外，順序都由主機自己管。')],
                '有先後關係，就等前一個完成。'),
            'names': [('頭、尾 | head、tail | 控制器從頭拿，主機從尾放', 'Head and tail | head, tail | The controller takes, the host adds'),
                      ('輪流的方式 | Round Robin、Weighted Round Robin with Urgent Priority Class | 主機在 CC 裡用 AMS 選', 'Taking turns | Round Robin, Weighted Round Robin with Urgent Priority Class | Selected with AMS in CC'),
                      ('一次最多拿幾個 | Arbitration Burst | 輪到時可以連拿的數量', 'How many per turn | Arbitration Burst | The number taken in one turn'),
                      ('綁在一起的命令 | fused operation | 選用的功能', 'Joined commands | fused operation | Optional')],
        },
        'memory-capacity': {
            'title': ('控制器裡的記憶體，不是儲存容量', 'Controller memory is not storage capacity'),
            'lead': ('控制器可能有一塊主機也能存取的記憶體，可以拿來放佇列或資料。它跟你買的 1 TB 是兩回事。儲存容量則要一層一層看。',
                     'A controller may offer memory that the host can access, for queues or data. It has nothing to do with the terabyte you bought. Storage capacity is counted layer by layer.'),
            'headers': ('哪一種|用來做什麼|斷電之後', 'What|Used for|After a power loss'),
            'rows': [('CMB | 放佇列或等著傳送的資料 | 不保證還在', 'CMB | Queues, or data on its way | Contents may be lost'),
                     ('PMR | 放需要留著的資料 | 內容還在', 'PMR | Data that must survive | Contents remain'),
                     ('namespace 的容量 | 存檔案 | 內容還在', 'Capacity of a namespace | Files | Contents remain')],
            'caption': ('三種空間', 'Three kinds of space'),
            'example': ('裝置總容量還有 200 GB 沒分配，但建立 namespace 還是失敗。因為那 200 GB 分在兩個 NVM Set 裡，每個只剩 100 GB，而一個 namespace 不能跨兩個。',
                        'The device has 200 GB unallocated, yet creating a namespace fails. The space lies in two NVM Sets with 100 GB each, and a namespace cannot span both.'),
            'reading': ('比較兩個容量之前，先看它們是不是同一層。', 'Before comparing two capacities, check that they belong to the same layer.'),
            'course': ('分清楚幾種空間', [
                ('CMB：借你用的工作台', '主機可以把佇列直接放在控制器裡，少走一趟。能放什麼，要看控制器說支援哪些。'),
                ('PMR：斷電也不會忘的筆記本', '寫進去的內容斷電後還在。用之前要確認它已經打開、準備好，而且沒有錯誤。'),
                ('容量是一層一層的', '整顆裝置、domain、Endurance Group、NVM Set、namespace，每一層有自己的總量和剩下的量。支援到哪一層，就從那一層分配。'),
                ('編號 0 和全部是 F', 'namespace 編號 0 不能用；全部是 F 的編號代表「所有 namespace」，不是某一個。')],
                '先問是哪一種空間、哪一層，再看數字。'),
            'names': [('控制器裡的記憶體 | CMB、PMR | 都是選用的', 'Memory in the controller | CMB, PMR | Both optional'),
                      ('裝置的總量、剩下的 | TNVMCAP、UNVMCAP | Identify Controller', 'Total and unallocated | TNVMCAP, UNVMCAP | Identify Controller'),
                      ('存在的、接上的 | allocated、active | namespace 編號的兩種狀態', 'Existing, attached | allocated, active | Two properties of a namespace number'),
                      ('所有 namespace | NSID＝FFFFFFFFh | 不是每個命令都接受', 'All namespaces | NSID = FFFFFFFFh | Not accepted by every command')],
        },
        'lifecycle': {
            'title': ('關機、重設，和「你還在嗎」', 'Shutdown, reset, and “are you still there?”'),
            'lead': ('關機是好好收尾，重設是重新開始，Keep Alive 是定期確認對方還在。三個都會讓命令停下來，但原因和處理方法不同。',
                     'A shutdown finishes properly, a reset starts over, and Keep Alive regularly checks that the other side is there. All three stop commands, for different reasons and with different consequences.'),
            'headers': ('發生什麼|目的|之後要做什麼', 'What happens|Purpose|What comes next'),
            'rows': [('正常關機 | 斷電前收尾 | 等到回報完成再斷電', 'Normal shutdown | Finish before power-off | Wait for completion, then power off'),
                     ('重設一個控制器 | 讓它重新開始 | 重新啟用，重建讀寫用佇列', 'Reset of a controller | Start over | Enable again, recreate I/O queues'),
                     ('重設整顆裝置 | 處理嚴重的錯誤 | 每個控制器都要重來', 'Reset of the device | Recover from a serious error | Every controller starts over'),
                     ('Keep Alive 時間到 | 發現對方不見了 | 控制器停下來，需要重設', 'Keep Alive timeout | Notice that the other side is gone | The controller stops and needs a reset')],
            'caption': ('讓命令停下來的四件事', 'Four things that stop commands'),
            'example': ('關機時送出通知，等了 1 秒沒完成就斷電，結果下次開機變慢。控制器其實有說它需要多久（RTD3E）；照它說的等，就不會變成不正常斷電。',
                        'The host notifies the controller, waits one second, and cuts the power; the next start is slow. The controller had said how long it needs (RTD3E). Waiting that long avoids an unsafe shutdown.'),
            'reading': ('先問影響多大，再問哪些東西還在。', 'Ask how much is affected, then what survives.'),
            'picture': scopes,
            'course': ('收尾和重來', [
                ('正常關機的順序', '停止送新命令、等做完的回來、刪掉讀寫用佇列、用 SHN 通知，等 SHST 說完成。來不及的時候，可以要求「快速關機」。'),
                ('重設控制器會失去什麼', '看圖 3。做到一半的命令停掉，讀寫用佇列全部刪除，大部分設定回到開機時的樣子。主機自己關掉 EN 的那種，會留下管理用佇列的設定。'),
                ('重設一條佇列', '只有一條出問題，就刪掉它再重建，其他佇列照常工作。'),
                ('Keep Alive', '設定之後，主機要在時間到之前送一個 Keep Alive 命令。建議每隔一半的時間送一次，留一點餘裕。有的控制器把別的命令也算進去，這段時間有別的命令做完，就可以不送。'),
                ('會影響別人的動作', '更新韌體、清除資料、重設整顆裝置，會影響同一顆裝置的其他使用者。這種叫 privileged action，動手前先確認。')],
                '先選影響最小的方法，並確認哪些東西要重建。'),
            'names': [('通知關機、回報進度 | CC.SHN、CSTS.SHST | 主機寫、控制器回報', 'Announce and report a shutdown | CC.SHN, CSTS.SHST | Written by host, by controller'),
                      ('三種大小的重設 | NVM Subsystem Reset、Controller Level Reset、Queue Level Reset | 由大到小', 'Three sizes of reset | NVM Subsystem Reset, Controller Level Reset, Queue Level Reset | From large to small'),
                      ('確認對方還在 | Keep Alive，KATO、KATT | 時間到，CFS 會變成 1', 'Checking for life | Keep Alive, KATO, KATT | At the timeout CFS becomes one'),
                      ('整顆裝置一起關機 | NVM Subsystem Shutdown | 選用的功能', 'Shutdown of the whole device | NVM Subsystem Shutdown | Optional')],
        },
    },
    'claims': {
        'STATIC': ('PCIe 上的控制器（memory-based controller）必須只支援 static controller model：控制器編號、存起來的設定等狀態，在 Controller Level Reset 之後還在。',
                   'Controllers over PCIe (memory-based controllers) must support only the static controller model: state such as the controller ID and saved features is preserved across a Controller Level Reset.'),
        'TYPES': ('這裡講兩種控制器。I/O controller 能存取使用者的資料，也可能支援管理命令；Administrative controller 提供管理，不支援存取使用者資料的命令。兩種都有一組管理用的提交佇列和完成佇列。',
                  'Two types matter here. An I/O controller gives access to user data and may support management. An Administrative controller provides management and does not support I/O commands that access user data. Both have one Admin Submission Queue and one Admin Completion Queue.'),
        'ORDER': ('除了 fused 命令，控制器處理命令和回報完成都沒有先後的保證，同一條佇列裡也一樣。有順序需求時，由主機自己負責。',
                  'Except for fused operations there are no ordering restrictions on processing or completion, not even within one queue. A host that needs an order is responsible for enforcing it.'),
        'PROPERTY': ('主機必須用規定的寬度，從暫存器（property）的開頭存取，除非傳輸規格另有說明。保留的 bits 讀出來是 0；一次存取不可以跨兩個暫存器。',
                     'The host must access a property with the width specified for it and at its beginning, unless a transport specification says otherwise. Reserved bits read as 0h, and one access must not touch two properties.'),
        'NAMESPACE': ('NSID 0h 無效，FFFFFFFFh 代表全部。1 到 NN（Number of Namespaces）是有效的編號，其中有對應 namespace 的叫 allocated，接到這個控制器的叫 active。用了沒接上的編號，通常得到 Invalid Field in Command；用了無效的編號，得到 Invalid Namespace or Format。',
                      'NSID 0h is invalid, and FFFFFFFFh stands for all. Numbers from 1 to NN (Number of Namespaces) are valid; those with an existing namespace are allocated, those attached to this controller are active. An inactive number normally ends with Invalid Field in Command, an invalid one with Invalid Namespace or Format.'),
        'MEDIA': ('NVM Set 是和其他 NVM Set 分開的一批儲存空間；Endurance Group 是一起管理耐久度的一批；Reclaim Group 由一個以上的 Reclaim Unit 組成，搭配 Flexible Data Placement。這些都是選用的，要從 Identify 和紀錄確認有沒有支援。',
                  'An NVM Set is a collection of storage separate from other NVM Sets; an Endurance Group is a collection whose endurance is managed together; a Reclaim Group consists of one or more Reclaim Units and belongs to Flexible Data Placement. All are optional; Identify data and logs tell what is supported.'),
        'DOMAIN': ('domain 是共用狀態（例如電源狀態和容量資訊）的最小單位，彼此之間是故障和通訊的邊界。裝置支援多個 domain 時，每個都必須有在裝置內唯一的編號；不支援時，編號是 0h。',
                   'A domain is the smallest unit that shares state, such as power state and capacity information; its boundaries are fault and communication boundaries. If multiple domains are supported, each must have an identifier unique in the subsystem; otherwise the identifier is 0h.'),
        'QUEUE': ('PCIe 上的佇列是記憶體裡的一圈格子，用 head 和 tail 記住位置。head 等於 tail 是空的；head 等於 tail 加一是滿的，所以最多放「格數減一」個。主機要先建立完成佇列，再建立使用它的提交佇列，之後用 doorbell 告訴控制器進度。',
                  'Over PCIe a queue is a ring of slots in memory with a head and a tail. It is empty when head equals tail and full when head is one more than tail, so it holds one entry less than its size. The host creates a completion queue before the submission queues that use it and reports progress through doorbells.'),
        'PROCESS': ('處理命令有四件不同的事：順序、fused 和不可分割（atomic）的操作、從哪條佇列拿（arbitration），以及還沒完成的命令。優先權屬於提交佇列，不是個別命令。選到的順序，不代表完成的順序。',
                    'Four things are separate in command processing: order, fused and atomic operations, arbitration between queues, and outstanding commands. Priority belongs to the submission queue, not to a command. The order of selection does not imply the order of completion.'),
        'INIT': ('PCIe 上的開機步驟：等 CSTS.RDY 變成 0；設定 AQA、ASQ、ACQ；在 CC 選擇命令集、輪流方式和記憶體頁大小；把 CC.EN 設成 1；等 CSTS.RDY 變成 1；再用 Identify 了解控制器，建立讀寫用佇列。最久要等多久，由 CRTO（較舊的控制器是 CAP.TO）說明。',
                 'Initialization over PCIe: wait until CSTS.RDY is zero; set AQA, ASQ, and ACQ; select command sets, arbitration, and memory page size in CC; set CC.EN to one; wait until CSTS.RDY is one; then use Identify and create I/O queues. CRTO, or CAP.TO on older controllers, gives the longest wait.'),
        'SHUTDOWN': ('主機寫 CC.SHN 通知正常或快速（abrupt）關機，控制器用 CSTS.SHST 回報進行中或完成。建議主機至少等 RTD3E 說的時間，沒有說就至少 1 秒。整顆裝置的 NVM Subsystem Shutdown 是另一種範圍更大的功能，CSTS.ST 會說現在是哪一種。',
                     'The host writes CC.SHN for a normal or an abrupt shutdown, and the controller reports progress and completion in CSTS.SHST. The host should wait at least the time in RTD3E, or one second if none is given. NVM Subsystem Shutdown covers more controllers; CSTS.ST tells which kind is in progress.'),
        'RESET': ('NVM Subsystem Reset 影響整顆裝置，或其中一個 domain。Controller Level Reset 停掉一個控制器的命令、刪除讀寫用佇列、重設管理用佇列，RDY 變成 0；其中由主機清除 CC.EN 造成的那一種，會保留 AQA、ASQ、ACQ 等設定。重設一條讀寫用佇列，則是刪除後重建。',
                  'An NVM Subsystem Reset affects the whole device or one domain. A Controller Level Reset stops the commands of one controller, deletes its I/O queues, resets the admin queues, and clears RDY; when it is caused by clearing CC.EN, settings such as AQA, ASQ, and ACQ are kept. Resetting one I/O queue means deleting and recreating it.'),
        'CAPACITY': ('容量可以分別回報給整個 NVM subsystem、domain、Endurance Group、NVM Set 和 namespace，支援哪幾層由裝置決定。建立東西時，看的是它上一層剩下多少；不同層的數字不能直接比較。',
                     'Capacity may be reported for the NVM subsystem, domains, Endurance Groups, NVM Sets, and namespaces, depending on what is supported. When something is created, the unallocated capacity of the layer above it counts; numbers of different layers cannot be compared directly.'),
        'KEEPALIVE': ('KATO 設定時間，控制器採用的時間叫 KATT。控制器在 KATT 內沒有收到該有的動靜，就停止處理命令，並把 CSTS.CFS 設成 1。主機應該每隔 KATT 的一半送一次 Keep Alive。有的控制器把其他命令也算成動靜（Traffic Based Keep Alive）。',
                      'KATO sets the time; the time in effect is called KATT. If the expected sign of life is missing for KATT, the controller stops processing commands and sets CSTS.CFS to one. The host should send Keep Alive every half KATT. Some controllers also count other commands (Traffic Based Keep Alive).'),
        'FIRMWARE': ('privileged action 是會影響到這個控制器以外的動作，例如清除資料、鎖定、重設整顆裝置。更新韌體分成傳送、放進位置並選擇換上的方式，以及可能需要的重設，也會影響共用韌體的其他控制器。',
                     'A privileged action affects more than this controller and its namespaces, for example sanitize, lockdown, or a subsystem reset. A firmware update consists of sending the image, storing it with a choice of activation, and possibly a reset; it also affects other controllers that share the firmware.'),
    },
    'questions': {
        'ready': ('控制器說支援某個功能，現在就能用了嗎？', 'The controller supports a feature. Can it be used right now?',
                  '不一定。支援是能力，還要等開機完成、RDY 變成 1，有的功能還要先打開。', 'Not necessarily. Support is an ability; the controller must also have started, RDY must be one, and some features must be enabled first.'),
        'queue-order': ('同一條佇列裡先送的命令，一定先完成嗎？', 'Does the command sent first in a queue finish first?',
                        '不一定。控制器可以同時做好幾個，先做完的先回報。有先後關係，主機要等前一個完成再送。', 'Not necessarily. Several commands may be in progress, and whichever finishes first is reported first. If order matters, wait for completion before sending the next.'),
        'shutdown-reset': ('都會停下來，關機和重設差在哪裡？', 'Both stop the controller. How do shutdown and reset differ?',
                           '關機是收尾：把該寫的寫好，回報完成，準備斷電。重設是重新開始：丟掉做到一半的命令，清掉佇列。', 'A shutdown finishes: it writes what must be written and reports that power may go. A reset starts over: it drops unfinished commands and removes the queues.'),
        'memory-regions': ('控制器有 64 MB 的 CMB，可以多存 64 MB 的檔案嗎？', 'A controller has 64 MB of CMB. Can you store 64 MB more files?',
                           '不行。CMB 是工作用的記憶體，斷電後不保證還在，也不能當磁碟用讀寫命令存取。', 'No. CMB is working memory. Its contents may not survive a power loss, and it is not storage addressed by I/O commands.'),
    },
}
