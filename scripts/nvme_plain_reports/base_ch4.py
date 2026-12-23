"""Base specification chapter 4 in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def letters(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('一筆命令和它的結果', 'A command and its result')
    caption = t('圖 1　命令固定 64 bytes，結果是 16 bytes。結果裡的佇列編號和命令編號，說明它回答的是哪一筆命令。',
                'Figure 1. A command has 64 bytes, a result 16. The queue number and command number in the result say which command it answers.')
    rows = [(t('要做什麼，和命令編號', 'What to do, and its number'), 'CDW0'), (t('對哪個 namespace', 'Which namespace'), 'NSID'), (t('資料在記憶體哪裡', 'Where the data is'), 'DPTR'), (t('這種命令自己的欄位', 'Fields of this command'), 'CDW10–15')]
    out = [text(6, 22, t('命令（主機寫）', 'Command (written by the host)'), size=15, anchor='start', weight=700)]
    for i, (name, code) in enumerate(rows):
        out += [rect(6, 32 + i * 40, 408, 40, 'command'), text(20, 57 + i * 40, name, size=14, anchor='start'), text(400, 57 + i * 40, code, size=13, anchor='end')]
    out += [line([(210, 192), (210, 226)]), text(222, 214, t('控制器做完', 'done'), size=13, anchor='start'), text(6, 246, t('結果（控制器寫）', 'Result (written by the controller)'), size=15, anchor='start', weight=700)]
    for i, (name, code) in enumerate([(t('是哪一筆命令', 'Which command'), 'SQID ＋ CID'), (t('成功還是失敗', 'Success or failure'), 'SCT、SC' if not en else 'SCT, SC'), (t('這是不是新的結果', 'Whether this result is new'), 'Phase Tag')]):
        out += [rect(6, 256 + i * 40, 408, 40, 'success'), text(20, 281 + i * 40, name, size=14, anchor='start'), text(400, 281 + i * 40, code, size=13, anchor='end')]
    return figure(title, caption, out, 386)


def phase():
    out = []
    for row, (label, values) in enumerate([('第一圈寫到一半', '1 1 0 0'), ('第二圈寫到一半', '0 0 1 1')]):
        y = 10 + row * 92
        out.append(text(6, y + 14, label, size=14, anchor='start', weight=700))
        for i, value in enumerate(values.split()):
            new = i < 2
            out += [rect(6 + i * 102, y + 24, 102, 42, 'success' if new else 'object'), text(57 + i * 102, y + 43, value, size=15, weight=700), text(57 + i * 102, y + 60, '新的' if new else '舊的', size=12)]
    return figure('Phase Tag 每一圈反過來', '圖 2　四格的完成佇列。第一圈寫 1，第二圈寫 0。主機知道這一圈該看到哪個值，不一樣就是還沒寫到。', out, 184)


def pages():
    out = []
    for i, (name, note) in enumerate([('第 1 頁', '從中間開始'), ('第 2 頁', '從頁首開始'), ('第 3 頁', '從頁首開始')]):
        y = 10 + i * 62
        out += [rect(222, y, 192, 48)]
        out.append(rect(270 if i == 0 else 222, y, 144 if i == 0 else (192 if i == 1 else 80), 48, 'command'))
        out += [text(342 if i == 0 else 318, y + 29, name, size=13, weight=700)] if i < 2 else [text(262, y + 29, name, size=13, weight=700)]
    return figure('資料跨過三頁', '圖 3　頁不必連在一起，所以每一頁都要說清楚在哪裡。命令只有兩格：第一格直接指向第 1 頁，第二格指向一張清單。藍色是資料。', out + [
        rect(6, 10, 92, 48, 'decision'), text(52, 39, 'PRP1', size=14, weight=700), line([(98, 34), (270, 34)]),
        rect(6, 98, 92, 48, 'decision'), text(52, 127, 'PRP2', size=14, weight=700), line([(98, 122), (124, 122)]),
        rect(124, 76, 62, 104), text(155, 98, '清單', size=13, weight=700), line([(186, 98), (222, 98)]), line([(186, 158), (222, 158)])], 196)


def pieces():
    return figure('SGL 每一段寫明長度', '圖 4　12 KiB 的資料放在兩個地方。SGL 的每一項都寫「從哪裡開始、多長」。', [
        rect(6, 10, 180, 48, 'decision'), text(96, 39, '第 1 項：8 KiB', size=14, weight=700), line([(186, 34), (224, 34)]), rect(224, 10, 190, 48, 'command'), text(319, 39, '8 KiB 的資料', size=13),
        rect(6, 72, 180, 48, 'decision'), text(96, 101, '第 2 項：4 KiB', size=14, weight=700), line([(186, 96), (224, 96)]), rect(224, 72, 95, 48, 'command'), text(271, 101, '4 KiB', size=13)], 132)


REPORT = {
    'id': 'base-ch4',
    'summary': 'NVMe 命令和結果長什麼樣子：64 bytes 的命令、16 bytes 的結果、資料放在哪裡，以及識別碼怎麼看。',
    'intro': ('主機寫一筆命令給 SSD，就像填一張固定格式的單子：要做什麼、對哪個 namespace、資料放在記憶體哪裡。SSD 做完，也回一張小單子：是哪一筆、成功還是失敗。規格的第 4 章就是這兩張單子的格式。看懂它，後面每個命令就只剩自己的幾格要看。',
              'Sending a command to an SSD is like filling in a form with fixed fields: what to do, on which namespace, where the data is in memory. When it is done the SSD returns a small form: which command, success or failure. Chapter 4 of the specification defines these two forms. Once you know them, every command only adds a few fields of its own.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('命令的前面都一樣', '每種命令的共同欄位在同樣的位置，後面幾格才是自己的。',
              'All commands start alike', 'Common fields are always in the same place; only the last few belong to one command.'),
             ('先看是不是新的，再看成不成功', '完成佇列會重複使用，舊的結果還留在格子裡。先認出新的，再看內容。',
              'First new, then good', 'Slots of the completion queue are reused and old results stay in them. Recognize a new one before reading it.'),
             ('資料的位置有兩種寫法', 'PRP 一頁一頁寫，SGL 一段一段寫。命令會說明用的是哪一種。',
              'Data is described in two ways', 'PRP lists pages, SGL lists pieces. The command says which one is used.')],
    'why_heading': ('一張單子去，一張單子回', 'One form out, one form back'),
    'why': [('看圖 1。命令（Submission Queue Entry，SQE）固定 64 bytes。前面是每種命令都有的：做什麼、命令編號、對哪個 namespace、資料在哪裡。後面留給這種命令自己用，例如讀取的起點和長度。',
             'See Figure 1. A command (Submission Queue Entry, SQE) always has 64 bytes. The first part is common to all: what to do, the command number, the namespace, where the data is. The rest belongs to the command, such as start and length of a read.'),
            ('結果（Completion Queue Entry，CQE）是 16 bytes。因為完成的順序可能和送出的不同，結果一定要寫明回答的是哪一筆：哪條佇列、哪個編號。',
             'A result (Completion Queue Entry, CQE) has 16 bytes. Because results may arrive in a different order, each says which command it answers: which queue and which number.')],
    'picture': letters,
    'modules': {
        'sqe': {
            'title': ('命令的格式', 'The format of a command'),
            'lead': ('命令是固定大小的一張單子。先填共同的欄位，再填這種命令自己的欄位；用不到的填 0。',
                     'A command is a form of fixed size. Fill in the common fields, then those of the command itself, and clear the rest to zero.'),
            'headers': ('欄位|主機填什麼|注意什麼', 'Field|What the host writes|What to watch for'),
            'rows': [('OPC | 做什麼，例如讀或寫 | 管理命令和讀寫命令各有一套號碼', 'OPC | What to do, such as read or write | Admin and I/O commands have separate numbers'),
                     ('CID | 命令編號 | 同一條佇列裡，還沒完成的不能重複', 'CID | The number of the command | Not reused in a queue while outstanding'),
                     ('NSID | 對哪個 namespace | 用不到就填 0', 'NSID | Which namespace | Zero if not used'),
                     ('DPTR | 資料在記憶體哪裡 | 先說明用 PRP 還是 SGL', 'DPTR | Where the data is | State whether PRP or SGL is used'),
                     ('CDW10 到 CDW15 | 這種命令自己的欄位 | 換一種命令，意思就不同', 'CDW10 to CDW15 | Fields of this command | Different for every command')],
            'caption': ('主要的欄位', 'The main fields'),
            'example': ('要讀 1 號 namespace 的資料：做什麼＝讀，編號＝7，namespace＝1，資料放到某個記憶體位址，再填起點和長度。其他欄位都是 0。',
                        'To read from namespace 1: operation read, number 7, namespace 1, a memory address for the data, then start and length. Everything else is zero.'),
            'reading': ('先找共同欄位的位置，再去看那個命令自己的那一頁。', 'Find the common fields first, then turn to the page of the command.'),
            'course': ('填一筆命令', [
                ('編號是主機自己取的', '控制器不管編號是多少，只在結果裡原樣寫回來。主機靠它找回是哪一筆。'),
                ('不同佇列可以用同樣的編號', '所以找回命令時，要用「佇列編號加命令編號」。'),
                ('全部是 F 的編號不要用', '錯誤紀錄用這個值表示「不屬於任何命令」，拿來當編號會分不清楚。'),
                ('填完整筆，再按門鈴', '控制器收到通知就會來拿。還沒填完就通知，它會拿到一半的命令。')],
                '共同欄位、自己的欄位、按門鈴，照這個順序。'),
            'names': [('一筆命令 | SQE | 64 bytes', 'One command | SQE | 64 bytes'),
                      ('前 4 bytes | CDW0：OPC、FUSE、PSDT、CID | 做什麼、是不是綁在一起、資料寫法、編號', 'The first 4 bytes | CDW0: OPC, FUSE, PSDT, CID | Operation, fused or not, data format, number'),
                      ('資料、中繼資料的位置 | DPTR、MPTR | 不是每個命令都用到', 'Where data and metadata are | DPTR, MPTR | Not used by every command')],
        },
        'cqe-status': {
            'title': ('結果的格式：先認新舊，再看成敗', 'The format of a result: new first, then good or bad'),
            'lead': ('完成佇列的格子會一圈一圈重複使用。主機先看 Phase Tag 認出新的結果，再用編號找回命令，最後看成功還是失敗。',
                     'Slots of the completion queue are used again and again. The host recognizes a new result by its Phase Tag, finds the command by its numbers, and then checks success or failure.'),
            'headers': ('欄位|回答什麼|容易看錯', 'Field|What it answers|Common mistake'),
            'rows': [('Phase Tag | 這一格是不是新的 | 以為 1 就是新的；每一圈會反過來', 'Phase Tag | Is this slot new? | Taking one for new; it flips every lap'),
                     ('SQID、CID | 是哪一筆命令 | 只看編號，不看佇列', 'SQID, CID | Which command? | Looking at the number only'),
                     ('SCT、SC | 成功，或哪一種錯誤 | 只看 SC；同一個數字在不同種類意思不同', 'SCT, SC | Success, or which error? | Reading SC alone; its meaning depends on SCT'),
                     ('DNR | 重送有沒有用 | 當成硬體壞了', 'DNR | Is a retry useful? | Taking it for broken hardware')],
            'caption': ('看結果的順序', 'The order of reading a result'),
            'example': ('收到一筆失敗：先看種類是「一般錯誤」，再看代碼是「欄位填錯」，而且 DNR 是 1。重送同樣的命令還是會失敗，應該去檢查填了什麼。',
                        'A command fails: the type is generic, the code says invalid field, and DNR is one. Sending the same command again will fail again; check what was filled in.'),
            'reading': ('錯誤代碼要兩個一起讀：先查 SCT 是哪一張表，再到那張表查 SC。', 'Read error codes in pairs: SCT selects the table, SC is looked up in it.'),
            'picture': phase,
            'course': ('讀一筆結果', [
                ('第一步：是不是新的', '看圖 2。主機開始前把全部格子清成 0，控制器第一圈寫 1，第二圈寫 0，一直反過來。跟這一圈該有的值相同，才是新的。'),
                ('第二步：是哪一筆', '用佇列編號（SQID）和命令編號（CID）找回當初送的命令。'),
                ('第三步：成功還是失敗', '全部是 0 就是成功。不是 0，先看種類（SCT）：一般的、這種命令專有的、儲存媒體或資料的、路徑的。'),
                ('第四步：要不要重送', 'DNR 是 0 可以再試；是 1，同樣的命令送到這顆裝置的任何控制器，預期都會失敗。'),
                ('最後：說「我看完了」', '主機寫完成佇列的門鈴，控制器才知道這些格子可以再用。')],
                '新的、哪一筆、成敗、重送，照順序看。'),
            'names': [('一筆結果 | CQE | 至少 16 bytes', 'One result | CQE | At least 16 bytes'),
                      ('錯誤的種類、代碼 | SCT、SC | 要一起讀', 'Type and code of an error | SCT, SC | Read together'),
                      ('要不要重送、等多久 | DNR、CRD | CRD 要先打開功能才有效', 'Retry or not, and when | DNR, CRD | CRD must be enabled to be valid'),
                      ('拿到哪裡了 | SQHD | 提交佇列空出來的格子', 'How far it got | SQHD | Free slots in the submission queue')],
        },
        'prp': {
            'title': ('PRP：一頁一頁寫', 'PRP: one page at a time'),
            'lead': ('資料在程式看來是連續的，在實體記憶體裡卻可能分散在好幾頁。PRP 的做法是每一頁寫一個位址。',
                     'Data that looks contiguous to a program may be scattered over many pages of physical memory. PRP gives one address for every page.'),
            'headers': ('資料有多長|第二格（PRP2）放什麼', 'Length of the data|What PRP2 holds'),
            'rows': [('在一頁以內 | 不用', 'Within one page | Nothing'), ('跨到第二頁 | 第二頁的位址', 'Into a second page | The address of the second page'), ('超過兩頁 | 一張清單的位址，清單裡是其他各頁', 'More than two pages | The address of a list with the other pages')],
            'caption': ('PRP2 有三種意思', 'Three meanings of PRP2'),
            'example': ('自己算的例子：一頁 4 KiB，資料 8 KiB，從第一頁的中間開始。第一頁放得下 2 KiB，第二頁 4 KiB，還剩 2 KiB 在第三頁。所以要用清單，雖然資料只有兩頁那麼多。',
                        'A worked example: pages of 4 KiB, 8 KiB of data, starting in the middle of the first page. The first page holds 2 KiB, the second 4 KiB, and 2 KiB remain for a third. A list is needed although the data would fit into two pages.'),
            'reading': ('先算第一頁能放多少，再決定 PRP2 是位址還是清單。', 'Work out what fits into the first page, then decide whether PRP2 is data or a list.'),
            'picture': pages,
            'course': ('PRP 的規則', [
                ('只有第一個可以從中間開始', '看圖 3。第一頁可以從頁的中間開始，後面每一頁都必須從頁首開始。'),
                ('清單也可能不只一張', '一張清單放在一頁裡。放不下，最後一項就指向下一張清單。'),
                ('頁的大小是主機設定的', '開機時寫在 CC 裡的 MPS。換了大小，同一筆資料需要的頁數就不同。'),
                ('常見的錯', '把清單當成資料，或把資料當成清單。兩種都會讀寫到不該碰的記憶體。')],
                '先算第一頁剩多少，再數還要幾頁。'),
            'names': [('一頁的位址 | PRP，Physical Region Page | 固定 8 bytes', 'The address of a page | PRP, Physical Region Page | Always 8 bytes'),
                      ('命令裡的兩格 | PRP1、PRP2 | 放在 DPTR', 'The two fields in a command | PRP1, PRP2 | In DPTR'),
                      ('其他各頁的清單 | PRP List | 超過兩頁才需要', 'The list of further pages | PRP List | Needed beyond two pages')],
        },
        'sgl': {
            'title': ('SGL：一段一段寫', 'SGL: one piece at a time'),
            'lead': ('SGL 的每一項寫明「從哪裡開始、多長」。每段可以不一樣長，也不用對齊到頁。',
                     'Every entry of an SGL states where a piece begins and how long it is. Pieces may differ in length and need not start at a page.'),
            'headers': ('種類|這一項指向什麼|什麼時候用', 'Kind|What the entry points to|When it is used'),
            'rows': [('Data Block | 一段資料 | 最常用', 'Data Block | One piece of data | Most common'),
                     ('Segment、Last Segment | 下一張清單，不是資料 | 一張放不下', 'Segment, Last Segment | The next list, not data | When one list is too short'),
                     ('Bit Bucket | 沒有記憶體 | 讀出來但不要的部分', 'Bit Bucket | No memory | Data that is read but not wanted')],
            'caption': ('三種常見的項目', 'Three common kinds of entry'),
            'example': ('讀 12 KiB，前 8 KiB 放到一個地方，後 4 KiB 放到另一個地方，兩項就寫完。同樣的事用 PRP，要寫三頁。',
                        'Read 12 KiB, the first 8 KiB into one place and the last 4 KiB into another: two entries are enough. PRP would need three pages.'),
            'reading': ('先看這一項是哪一種，再看位址；不然會把清單當成資料。', 'See what kind of entry it is before following its address, or a list may be taken for data.'),
            'picture': pieces,
            'course': ('SGL 的規則', [
                ('和 PRP 怎麼選', '命令裡的 PSDT 說明用哪一種。在 PCIe 上，管理命令一定用 PRP；讀寫命令可以用 SGL，前提是控制器支援。'),
                ('總長度要夠', '各段加起來，不能比命令要傳的少。少了，命令會失敗。'),
                ('有的控制器要求對齊', '有些只接受 4 bytes 的倍數，Identify Controller 會說明。'),
                ('項目太多會變慢', '控制器會建議最多幾項，超過也能用，但可能比較慢。')],
                '先看種類，再看位址和長度。'),
            'names': [('一整份描述 | SGL，Scatter Gather List | 由一項以上組成', 'The whole description | SGL, Scatter Gather List | One or more entries'),
                      ('一項 | SGL descriptor | 固定 16 bytes', 'One entry | SGL descriptor | Always 16 bytes'),
                      ('用哪一種寫法 | PSDT | 00b 是 PRP，01b 和 10b 是 SGL', 'Which format is used | PSDT | 00b PRP, 01b and 10b SGL')],
        },
        'identity-text': {
            'title': ('設定值、識別碼和清單', 'Settings, identifiers, and lists'),
            'lead': ('同一個設定可能有三個值，同一個 namespace 可能有好幾種識別碼。先分清楚自己看到的是哪一個。',
                     'A setting may have three values, and a namespace several identifiers. First find out which one you are looking at.'),
            'headers': ('識別碼|認的是什麼|長度', 'Identifier|What it identifies|Length'),
            'rows': [('SN | 這一顆裝置 | 20 個字元', 'SN | This one device | 20 characters'), ('MN | 型號，同型號都一樣 | 40 個字元', 'MN | The model, the same for all of its kind | 40 characters'),
                     ('NSID | 這顆裝置裡的 namespace | 4 bytes', 'NSID | A namespace within this device | 4 bytes'), ('EUI64、NGUID、UUID | 全世界唯一的 namespace | 8、16、16 bytes', 'EUI64, NGUID, UUID | A namespace, unique in the world | 8, 16, and 16 bytes')],
            'caption': ('常見的識別碼', 'Common identifiers'),
            'example': ('兩條路都看到 1 號 namespace，是同一個嗎？只看編號不知道。比對 NGUID 或 UUID，一樣才是同一個。',
                        'Two paths both show namespace 1. Is it the same one? The number does not tell. Compare NGUID or UUID; only if they agree is it the same.'),
            'reading': ('看識別碼先問：在多大的範圍裡不會重複？', 'For every identifier ask: within what range is it unique?'),
            'course': ('幾個容易弄混的地方', [
                ('設定有三個值', '預設值（default）是出廠的，不能改。目前值（current）是現在用的。保存值（saved）重設後還在。只改目前值，重設之後就回到保存值或預設值。'),
                ('bytes 的順序不同', '有的識別碼低位在前，有的高位在前。同一個公司編號，放在不同欄位，bytes 的順序可能相反。'),
                ('兩種清單', '控制器清單開頭會說有幾個；namespace 清單沒有，看到 0 就是結束。'),
                ('文字當成 bytes', '名稱用 UTF-8，一個中文字是 3 bytes。收到之後直接存、直接比，不要自己轉換。')],
                '先確認是哪一個值、哪一種識別碼，再比較。'),
            'names': [('三種設定值 | default、saved、current | 支不支援保存，看 SSFS', 'Three values of a setting | default, saved, current | SSFS tells whether saving is supported'),
                      ('廠商編號 | VID、SSVID | PCI-SIG 分配，各 2 bytes', 'Vendor numbers | VID, SSVID | Assigned by the PCI-SIG, 2 bytes each'),
                      ('控制器清單、namespace 清單 | Controller List（NUMCIDS）、Namespace List | 最多 2,047 個；沒有數量欄位', 'The two lists | Controller List (NUMCIDS), Namespace List | Up to 2,047; no count field')],
        },
    },
    'claims': {
        'SQE': ('管理命令和讀寫命令共用同一種格式，固定 64 bytes。CDW0、NSID、中繼資料和資料的位址在固定位置，CDW10 到 CDW15 由每個命令自己定義。',
                'Admin and I/O commands share one format of 64 bytes. CDW0, NSID, and the metadata and data pointers have fixed places; CDW10 to CDW15 are defined by each command.'),
        'CID': ('CID 加上提交佇列的編號，才能唯一認出一筆命令。FFFFh 應該避免使用，因為錯誤紀錄用這個值表示「錯誤不屬於任何特定命令」。',
                'The CID together with the submission queue identifier identifies a command uniquely. The value FFFFh should not be used, because the Error Information log uses it for errors that belong to no particular command.'),
        'PSDT': ('CDW0 裡的 PSDT 說明資料位址用 PRP（00b）還是 SGL（01b、10b）。在 PCIe 上，管理命令必須用 PRP。',
                 'PSDT in CDW0 says whether the data pointer holds PRPs (00b) or SGLs (01b, 10b). Over PCIe, admin commands must use PRPs.'),
        'CQE': ('CQE 至少 16 bytes。如果控制器分好幾次寫入，Phase Tag 必須在最後一次才寫，這樣主機看到新的 Phase Tag 時，整筆結果已經完整。',
                'A CQE has at least 16 bytes. If the controller writes it in several steps, the Phase Tag must be updated in the last one, so that a host that sees the new tag finds a complete result.'),
        'STATUS': ('先看 Status Code Type（SCT）決定是哪一類，再看 Status Code（SC）。全部是 0h 就是成功。DNR＝1 表示同一筆命令重送，預期會失敗；CRD 說重送前要等多久，要先打開功能才有效；M＝1 表示錯誤紀錄裡有更多資訊。',
                   'Status Code Type (SCT) selects the category, then Status Code (SC) gives the result. A status of 0h means success. DNR one means that the same command is expected to fail again; CRD gives the retry delay if that feature is enabled; M one means that the Error Information log has more.'),
        'PHASE': ('主機先把每一格的 Phase Tag 清成 0。控制器第一次寫滿一圈時寫 1，繞回第 0 格之後寫 0，每繞一圈反過來一次。主機看到預期的值，就知道這是新的結果；用完之後寫 Completion Queue Head Doorbell，把格子還給控制器。',
                  'The host first clears the Phase Tag of every slot to zero. In its first pass the controller writes one, after wrapping to slot 0 it writes zero, and so on, inverting on every wrap. The expected value marks a new result. After consuming it the host writes the Completion Queue Head Doorbell to release the slots.'),
        'PRP': ('PRP 是固定 8 bytes 的項目，指向一頁實體記憶體，頁的大小由 CC.MPS 決定。第一個可以從頁的中間開始，起點必須是 4 bytes 的倍數；之後指向資料的項目，在頁裡的位移必須是 0h。',
                'A PRP entry has a fixed size of 8 bytes and points to one page of physical memory; the page size is set in CC.MPS. The first may start inside the page at a multiple of 4 bytes; for the following data entries the offset within the page must be 0h.'),
        'SGL': ('SGL 用一個以上的項目描述資料，每項說明種類、位址和長度。各段加起來的長度，必須大於或等於要傳的長度；不夠時，控制器必須以 Data SGL Length Invalid（或中繼資料的對應錯誤）中止命令。',
                'An SGL describes the data with one or more descriptors, each with a type, an address, and a length. Its total length must be equal to or exceed the requested transfer length; otherwise the controller must abort the command with Data SGL Length Invalid, or the matching error for metadata.'),
        'FEATURE': ('支援保存（SSFS＝1）時，每個設定有 default、saved、current 三個值；default 不能改。能保存的設定，重設後回到 saved，沒有 saved 就回到 default。設定的範圍比重設的範圍大時（例如整顆裝置的設定，只重設一個控制器），值不變。',
                    'If saving is supported (SSFS one), a feature has default, saved, and current values; the default cannot be changed. After a reset a saveable feature returns to its saved value, or to the default if there is none. If the scope of the feature is larger than that of the reset, for example the whole device against one controller, the value does not change.'),
        'IDENTIFIER': ('VID、SSVID 由 PCI-SIG 分配；SN、MN 是廠商給的 ASCII 文字；OUI 由 IEEE 分配；EUI64 是 8 bytes，NGUID 和 UUID 是 16 bytes。來源、長度、bytes 的順序都不同，不能互換。規格的這一節是說明性的（informative）。',
                       'VID and SSVID are assigned by the PCI-SIG; SN and MN are ASCII text from the vendor; the OUI comes from the IEEE; EUI64 has 8 bytes, NGUID and UUID have 16. Origin, length, and byte order differ, so they are not interchangeable. This section of the specification is informative.'),
        'LISTS': ('Controller List 開頭用 NUMCIDS 說有幾個，後面是由小到大的 16-bit 控制器編號，最多 2,047 個。Namespace List 沒有數量欄位，直接是由小到大的 32-bit NSID。沒用到的項目都是 0。',
                  'A Controller List begins with NUMCIDS, the number of entries, followed by up to 2,047 16-bit controller identifiers in ascending order. A Namespace List has no count and consists of 32-bit NSIDs in ascending order. Unused entries are zero.'),
        'UTF8': ('主機和控制器把 NVMe 裡的 UTF-8 文字當成一串 bytes 來存和比較，不做和文字有關的處理。正規化（normalization）這類處理，可以在使用者輸入的時候做；經過 NVMe 收到之後就不應該再做。',
                 'Hosts and controllers store and compare UTF-8 strings used by NVMe as plain bytes, without text processing. Processing such as normalization may take place when a string is entered, but should not take place when it is received through NVMe.'),
    },
    'questions': {
        'command-id': ('兩條提交佇列都送出編號 5 的命令，怎麼分辨結果？', 'Two submission queues each send a command numbered 5. How do you tell the results apart?',
                       '看結果裡的 SQID。佇列編號加命令編號，才是完整的身分。', 'By the SQID in the result. Queue number and command number together identify it.'),
        'phase-status': ('Phase Tag 是預期的值，表示命令成功了嗎？', 'The Phase Tag has the expected value. Did the command succeed?',
                         '只表示這是新的結果。成功還是失敗，要看 SCT 和 SC。', 'It only means that the result is new. Success or failure is in SCT and SC.'),
        'prp-offset': ('資料從第一頁的中間開始，為什麼第二頁不能接著算？', 'Data begins in the middle of page one. Why not simply continue counting into page two?',
                       '因為兩頁在實體記憶體裡不一定相鄰。第二頁在哪裡，要另外寫。', 'Because the two pages need not be neighbors in physical memory. The second page needs its own address.'),
        'pointer-format': ('讀 DPTR 之前，為什麼要先看 PSDT？', 'Why look at PSDT before reading DPTR?',
                           '同樣 16 bytes，可能是兩個頁位址（PRP），也可能是一個 SGL 項目。PSDT 說明是哪一種。', 'The same 16 bytes may be two page addresses (PRP) or one SGL entry. PSDT says which.'),
    },
}
