"""Flexible Data Placement in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def handles(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('兩個把手，寫到兩塊', 'Two handles, two units')
    caption = t('圖 1　主機說這筆資料用哪個把手。把手指著一塊正在寫的空間；寫滿了，控制器讓它指向下一塊空的。暫存檔和照片用不同的把手，就不會混在同一塊。',
                'Figure 1. The host says which handle a write uses. A handle points to the unit being filled; when that is full, the controller points it to an empty one. Temporary files and photos use different handles and never share a unit.')
    e = [text(56, 24, t('資料', 'Data'), size=14, weight=700), text(171, 24, t('把手', 'Handle'), size=14, weight=700), text(325, 24, t('整塊回收的空間', 'Units erased as a whole'), size=14, weight=700)]
    for y, data, n, role, full in [(38, t('暫存檔', 'Temporary'), '1', 'decision', 2), (128, t('照片', 'Photos'), '3', 'success', 4)]:
        e += [rect(6, y + 12, 100, 44, role), text(56, y + 39, data, size=14), line([(106, y + 34), (136, y + 34)]), rect(136, y + 12, 70, 44, 'command'), text(171, y + 39, t(n + ' 號', 'No. ' + n), size=14),
              line([(206, y + 34), (236, y + 34)]), rect(236, y, 86, 68, 'object')]
        for j in range(4):
            if j < full:
                e.append(rect(244 + (j % 2) * 37, y + 8 + (j // 2) * 27, 33, 23, role))
        e += [rect(332, y, 82, 68, 'object'), text(373, y + 39, t('空的', 'empty'), size=13)]
    return figure(title, caption, e, 210)


def after_move():
    e = [text(210, 24, '搬資料之前：兩個把手的資料分開放', size=15, weight=700)]
    def unit(x, y, cells, w=88):
        e.append(rect(x, y, w, 46, 'object'))
        for j, c in enumerate(cells):
            role = {'A': 'decision', 'B': 'success'}.get(c)
            if role:
                e.extend([rect(x + 6 + j * 40, y + 7, 36, 32, role), text(x + 24 + j * 40, y + 28, c, size=14)])
    unit(108, 38, ['A', '']); unit(224, 38, ['B', ''])
    e.append(text(210, 112, '控制器把還有用的資料搬走之後', size=15, weight=700))
    e += [line([(200, 122), (110, 166)]), line([(220, 122), (310, 166)])]
    unit(62, 168, ['A', 'B']); e += [text(106, 240, 'Initially Isolated', size=13, weight=700), text(106, 260, '可以搬到同一塊', size=13)]
    unit(222, 168, ['A', '']); unit(318, 168, ['B', '']); e += [text(314, 240, 'Persistently Isolated', size=13, weight=700), text(314, 260, '搬完還是分開', size=13)]
    return figure('搬完之後還分不分開', '圖 2　A 和 B 是用兩個不同把手寫的資料。剛寫的時候一定分開；控制器搬資料以後，看把手是哪一種。', e, 272)


def lookup():
    return figure('一個編號怎麼變成一塊空間', '圖 3　主機給的編號裡有兩個數字。左邊選哪一組；右邊拿去查這個 namespace 的表，得到把手。兩個合起來，才知道寫到哪一塊。', [
        rect(80, 8, 260, 52, 'command'), text(210, 28, '寫入時附上的編號（PID）', size=14, weight=700), text(210, 49, '第 2 組，第 1 項', size=14),
        line([(140, 60), (90, 92)]), line([(280, 60), (310, 92)]), rect(6, 92, 168, 48, 'object'), text(90, 121, 'Reclaim Group 2', size=14),
        rect(206, 92, 208, 72, 'object'), text(310, 114, '這個 namespace 的表', size=14, weight=700), text(310, 134, '第 0 項 → 1 號把手', size=13), text(310, 153, '第 1 項 → 3 號把手', size=13),
        line([(90, 140), (150, 196)]), line([(310, 164), (270, 196)]), rect(60, 196, 300, 52, 'success'), text(210, 217, '3 號把手在第 2 組', size=14, weight=700), text(210, 238, '現在指著的那一塊', size=14)], 260)


def change_unit():
    e = []
    for x, head, note, target in [(6, '更新之前', '下一筆寫到這裡', 0), (216, '更新之後', '下一筆寫到這裡', 1)]:
        e += [text(x + 99, 24, head, size=15, weight=700), rect(x + 54, 36, 90, 38, 'command'), text(x + 99, 60, '1 號把手', size=14)]
        for i in range(2):
            u = x + 4 + i * 100
            e.append(rect(u, 118, 90, 58, 'success' if i == target else 'object'))
            e.append(text(u + 45, 143, '寫了一半' if i == 0 else '空的', size=14))
            e.append(text(u + 45, 165, '舊資料' if i == 0 else '新的一塊', size=12))
        e += [line([(x + 99, 74), (x + 49 + target * 100, 118)]), text(x + 49 + target * 100, 198, note, size=12)]
    return figure('換到新的一塊', '圖 4　更新只改「把手指到哪裡」。原來那一塊的資料還在，照樣讀得到，也沒有被清掉。', e, 210)


REPORT = {
    'id': 'base-flexible-data-placement',
    'summary': '主機決定哪些資料放在同一塊，讓會一起刪掉的資料一起回收，SSD 少搬資料。從打開功能、寫入，到量有沒有用。',
    'intro': ('一顆 SSD 同時給資料庫、暫存檔和照片用。暫存檔很快就刪掉，但它和照片混在同一塊，SSD 要清空那一塊，就得先把照片搬走。Flexible Data Placement（簡稱 FDP）讓主機自己決定哪些資料放在一起。這篇講怎麼打開、怎麼指定、怎麼看出有沒有用。',
              'One SSD serves a database, temporary files, and photos. Temporary files are deleted soon, but when they share a unit with photos, the photos must be moved before the unit can be erased. Flexible Data Placement, FDP for short, lets the host decide which data goes together. This report shows how to switch it on, how to choose a place, and how to see whether it helps.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('主機選把手，不選位置', '主機說「用 1 號把手」。真正寫到哪一塊，由控制器安排。',
              'The host picks a handle, not a place', 'The host says “use handle 1”. The controller decides which unit that is.'),
             ('一個 namespace 有自己的一張表', '主機用的編號要先查這張表，才知道是哪個把手。別的 namespace 的表不一樣。',
              'Each namespace has its own table', 'The host’s number is looked up in this table to find the handle. Another namespace has another table.'),
             ('有沒有用，要量', '比較主機寫了多少、快閃記憶體實際寫了多少。差距變小，才是真的有用。',
              'Measure whether it helps', 'Compare what the host wrote with what was really written to flash. It helps only if the gap shrinks.')],
    'why_heading': ('把會一起刪掉的放在一起', 'Keeping together what is deleted together'),
    'why': [('快閃記憶體只能整塊清除。FDP 把這樣的一塊叫 Reclaim Unit。看圖 1：暫存檔都用 1 號把手，照片都用 3 號。暫存檔全部刪掉後，那一塊裡沒有還要用的東西，可以直接清掉。',
             'Flash can only be erased in whole units, which FDP calls Reclaim Units. In Figure 1 temporary files always use handle 1 and photos handle 3. Once the temporary files are deleted, their unit holds nothing of use and can simply be erased.'),
            ('把手叫 Reclaim Unit Handle。它不是一塊固定的空間，而是「現在正在寫哪一塊」。寫滿了，控制器會自動換下一塊。',
             'The handle is called a Reclaim Unit Handle. It is not a fixed place but says which unit is being written now. When that is full, the controller moves on to the next.')],
    'picture': handles,
    'terms': {'NNS': ('Number of Namespaces Supported', '打開之後最多幾個 namespace', 'how many namespaces are allowed'), 'DSZE': ('Descriptor Size', '這一種配置的說明有多長', 'the length of one configuration'),
              'FDPEE': ('FDP Event Enable', '1 是打開，0 是關掉', 'one enables, zero disables'), 'NR': ('Number of Ranges', '有幾段資料；存的是數量減 1', 'the number of ranges, less one'),
              'LLB': ('Length in Logical Blocks', '一段有幾個 logical block', 'the length of a range in logical blocks'), 'RU': ('Reclaim Unit', '會整塊一起回收的空間', 'space that is erased as a whole'), 'RG': ('Reclaim Group', '一組 Reclaim Units', 'a group of reclaim units'),
              'PID': ('Placement Identifier', '寫入時附上的編號，說明要放哪裡', 'the number given with a write that says where to place it'),
              'MBE': ('Media Bytes Erased', '清掉了多少 bytes', 'the bytes erased'), 'LV': ('Location Valid', '這筆紀錄裡的位置能不能看', 'whether the place in this record is valid'),
              'AD': ('Attribute – Deallocate', '1 表示這段資料不要了', 'one says that the data is no longer needed'), 'MO': ('Management Operation', '要做哪一種管理動作', 'which management operation')},
    'modules': {
        'fdp-model': {
            'title': ('四個名詞，各管一件事', 'Four names for four things'),
            'lead': ('FDP 的名詞很像，先分開：一塊空間、指著它的把手、一組空間、主機用的編號。',
                     'The names in FDP look alike, so take them one at a time: a unit of space, the handle that points to it, a group of units, and the number the host uses.'),
            'headers': ('名稱|是什麼|誰決定', 'Name|What it is|Who decides'),
            'rows': [('Reclaim Unit（RU） | 會整塊一起回收的空間 | 控制器', 'Reclaim Unit (RU) | Space that is erased as a whole | Controller'), ('Reclaim Unit Handle（RUH） | 指著正在寫的那一塊 | 控制器換，主機可以要求換', 'Reclaim Unit Handle (RUH) | Points to the unit being written | Controller, or on request of the host'),
                     ('Reclaim Group（RG） | 好幾塊合成一組 | 裝置的配置', 'Reclaim Group (RG) | A group of units | The device configuration'), ('Placement Identifier（PID） | 寫入時附上的編號 | 主機', 'Placement Identifier (PID) | The number given with a write | Host')],
            'caption': ('四個名詞', 'The four names'),
            'example': ('今天寫的暫存檔和昨天寫的都用 1 號把手，但可能在不同塊，因為昨天那一塊寫滿了。',
                        'Today’s temporary files and yesterday’s both use handle 1 but may be in different units, because yesterday’s is full.'),
            'reading': ('看到 Handle，想「指著」；看到 Unit，想「一塊空間」。', 'Read “handle” as pointing and “unit” as space.'),
            'course': ('先分清楚名詞', [
                ('LBA 沒有變', '要讀寫哪個位置，還是用 LBA。FDP 只多決定資料和誰放在一起。'),
                ('讀取不用管 FDP', '讀的時候跟平常一樣，不必說是哪個把手寫的。'),
                ('範圍是一個 Endurance Group', 'Endurance Group 是一起計算磨損的一群空間。FDP 是對整群打開的。'),
                ('最重要的是主機會不會分', '全部資料都用同一個把手，等於沒有用 FDP。')],
                '先知道每個名詞指的是空間、把手還是編號。'),
            'names': [('這個功能 | Flexible Data Placement | FDPS 是 1 才支援', 'This feature | Flexible Data Placement | Supported if FDPS is 1'),
                      ('多寫了多少 | write amplification | 實際寫入除以主機寫入', 'Extra writing | write amplification | Really written divided by written by the host')],
        },
        'fdp-isolation': {
            'title': ('搬過之後，還分不分開', 'Still separate after being moved?'),
            'lead': ('不同把手寫的資料，一開始一定在不同塊。之後控制器搬資料，能不能混在一起，看把手是哪一種。',
                     'Data written with different handles always starts in different units. Whether the controller may mix it when moving depends on the kind of handle.'),
            'headers': ('把手的種類|剛寫的時候|搬過之後', 'Kind of handle|When written|After being moved'),
            'rows': [('Initially Isolated | 分開 | 可以和同種把手的資料放一起', 'Initially Isolated | Separate | May join data of other handles of the same kind'), ('Persistently Isolated | 分開 | 只能和同一個把手的資料放一起', 'Persistently Isolated | Separate | Only with data of the same handle')],
            'caption': ('兩種把手', 'Two kinds of handle'),
            'example': ('兩個客戶的資料要永遠分開放，就要用第二種，而且兩個客戶不能用同一個把手。',
                        'To keep the data of two customers apart for good, use the second kind, and give each customer a different handle.'),
            'reading': ('分「剛寫」和「搬過」兩個時間看。', 'Look at two moments: when written, and after a move.'),
            'picture': after_move,
            'course': ('兩種隔離', [
                ('分開的是把手，不是 namespace', '兩個 namespace 用同一個把手，資料照樣會放在同一塊。'),
                ('只會在同一組裡搬', '不管哪一種，控制器都只把資料搬到同一個 Reclaim Group 的另一塊。'),
                ('第二種可能比較花空間', '一塊只剩一點資料，也不能和別人的合併。這是推論，實際要看裝置。')],
                '看的是「用哪個把手寫」，不是「誰的資料」。'),
            'names': [('把手的種類 | RUHT | 1h 是 Initially Isolated，2h 是 Persistently Isolated', 'Kind of handle | RUHT | 1h Initially Isolated, 2h Persistently Isolated'),
                      ('控制器自己搬資料 | garbage collection | 把還有用的資料搬走，再清掉整塊', 'The controller moving data | garbage collection | Moves what is still needed, then erases the unit')],
        },
        'fdp-config': {
            'title': ('先看有哪些配置可以選', 'Which configurations are offered'),
            'lead': ('裝置會列出幾種配置：有幾組、幾個把手、一塊多大。主機只能從裡面選一種，不能自己訂。',
                     'The device lists configurations: how many groups, how many handles, how large a unit. The host chooses one and cannot define its own.'),
            'headers': ('想知道|看哪個', 'Question|Field'),
            'rows': [('現在能不能選 | FDPCV', 'Can it be chosen now? | FDPCV'), ('幾組、幾個把手 | NRG、NRUH', 'Groups, handles | NRG, NRUH'), ('一塊大約多大 | RUNS', 'Size of a unit | RUNS'), ('把手是哪一種 | RUHT', 'Kind of each handle | RUHT'), ('最多幾個 namespace | NNS', 'How many namespaces | NNS')],
            'caption': ('一種配置說了什麼', 'What a configuration says'),
            'example': ('一塊是 6 GB，而你的暫存檔每次只有幾 MB。很多批會塞在同一塊，還是會一起等。選配置時，把塊的大小和資料量一起看。',
                        'A unit has 6 GB and each batch of temporary files a few MB. Many batches share a unit and still wait for one another. Compare unit size with the amount of data.'),
            'reading': ('先看能不能選，再看大小，最後看把手。', 'First whether it can be chosen, then sizes, then handles.'),
            'course': ('選一種配置', [
                ('列出來的不一定能選', '有的配置現在不能用，會標明。跳過它。'),
                ('每一種的長度不同', '要照它自己寫的長度找到下一種，不能用固定的間隔。'),
                ('編號怎麼切', 'PID 有 16 bits，前面幾個是第幾組，其餘是表的第幾項。前面占幾個，由配置決定。')],
                '先看能不能選，再比大小和數量。'),
            'names': [('配置清單 | FDP Configurations，LID 20h | NUMFDPC 存的是數量減 1', 'The list | FDP Configurations, LID 20h | NUMFDPC holds one less than the number'),
                      ('最多幾個 namespace | NNS | 打開 FDP 之後的上限', 'How many namespaces | NNS | The limit once FDP is enabled'),
                      ('一種配置有多長 | DSZE | 用來找下一種', 'Length of a configuration | DSZE | Leads to the next one'),
                      ('PID 怎麼切（自己算的例子） | RGIF=2、RGID=2、PHNDL=1 | PID=8001h', 'Splitting a PID (worked example) | RGIF=2, RGID=2, PHNDL=1 | PID=8001h')],
        },
        'fdp-enable': {
            'title': ('打開 FDP，要先清空', 'Enabling FDP needs an empty group'),
            'lead': ('FDP 是對一整群空間打開的。打開之前，這群空間裡的 namespace 要全部刪掉，裡面的資料也就沒了。',
                     'FDP is enabled for a whole group of space. All namespaces in it must be deleted first, and their data goes with them.'),
            'headers': ('順序|做什麼', 'Step|What to do'),
            'rows': [('1 | 備份，刪掉這群的 namespace', '1 | Back up, delete the namespaces of the group'), ('2 | 看清單，選一種配置', '2 | Read the list and choose a configuration'), ('3 | 打開 FDP', '3 | Enable FDP'), ('4 | 重新看支援的資料格式', '4 | Look at the supported formats again'), ('5 | 建立 namespace，附上把手的表', '5 | Create namespaces with their table of handles')],
            'caption': ('打開 FDP 的順序', 'The order of steps'),
            'example': ('已經在用的 SSD 想打開 FDP。沒有先刪 namespace，命令會被拒絕，資料不會有事。要開，就得當成重新規劃整顆硬碟。',
                        'You want to enable FDP on an SSD in use. Unless the namespaces are deleted, the command is refused and the data is safe. Enabling it means planning the drive anew.'),
            'reading': ('先分清楚打開的範圍：不是一個 namespace，是一整群。', 'Note the range: not one namespace but a whole group.'),
            'course': ('打開功能', [
                ('設定會跨過斷電', '這個設定一定要保存，所以不是「試一下、重開機就還原」。'),
                ('統計和事件會歸零', '設定一改變，之前累計的寫入量和事件都清掉。'),
                ('重新看格式', '打開之後，裝置支援的資料格式可能不一樣。')],
                '清空、選配置、打開、重新看格式、再建立。'),
            'names': [('設定 | Flexible Data Placement，FID 1Dh | SV 必須是 1', 'The setting | Flexible Data Placement, FID 1Dh | SV must be 1'),
                      ('對第 2 群選第 1 種配置（自己算的例子） | CDW10=8000001Dh、CDW11=00000002h、CDW12=00000101h | SV=1；ENDGID=2；FDPCIDX=1、FDPE=1', 'Configuration 1 for group 2 (worked example) | CDW10=8000001Dh, CDW11=00000002h, CDW12=00000101h | SV=1; ENDGID=2; FDPCIDX=1, FDPE=1'),
                      ('裡面還有 namespace | Command Sequence Error | 沒有改變', 'Namespaces still exist | Command Sequence Error | Nothing changed')],
        },
        'fdp-namespace': {
            'title': ('每個 namespace 有自己的表', 'Each namespace has its own table'),
            'lead': ('建立 namespace 時，附上一張表：第 0 項用哪個把手、第 1 項用哪個。之後主機寫入時，說的是「第幾項」。',
                     'A namespace is created with a table: which handle entry 0 uses, which entry 1 uses. Later writes name the entry.'),
            'headers': ('表的第幾項|用哪個把手|拿來放', 'Entry|Handle|Used for'),
            'rows': [('0 | 1 號 | 沒有特別指定的資料', '0 | Handle 1 | Data without a stated place'), ('1 | 3 號 | 暫存檔', '1 | Handle 3 | Temporary files')],
            'caption': ('一張表的例子', 'An example table'),
            'example': ('A 的第 1 項是 3 號把手，B 的第 0 項也是 3 號。兩邊的編號不同，資料卻會放在同一塊。要看把手，不是看第幾項。',
                        'Entry 1 of A is handle 3, and entry 0 of B is handle 3 as well. The numbers differ, but the data shares units. Compare handles, not entries.'),
            'reading': ('主機說的是「第幾項」，查表才得到把手。', 'The host names an entry; the table gives the handle.'),
            'picture': lookup,
            'course': ('設計這張表', [
                ('第 0 項最常用到', '沒有指定位置的寫入，都用第 0 項。所以第 0 項要放「其他」。'),
                ('同一個把手不能出現兩次', '一張表裡，每個把手最多用一次。'),
                ('可以和別的 namespace 共用', '兩個 namespace 可以用同一個把手，但資料格式要一樣。'),
                ('不附表也可以', '控制器會自己挑一個把手當第 0 項。')],
                '先想有幾種資料，再決定表有幾項。'),
            'names': [('表的長度 | NPHNDLS | 最多 128 項，也不超過把手的數量', 'Length of the table | NPHNDLS | At most 128 and no more than the handles'),
                      ('第幾項、哪個把手 | PHNDL、RUHID | 表把前者換成後者', 'Entry, handle | PHNDL, RUHID | The table turns the first into the second'),
                      ('表不合規定 | Invalid Placement Handle List | 沒有建立', 'A bad table | Invalid Placement Handle List | Nothing is created')],
        },
        'fdp-directive': {
            'title': ('還要再打開一次，才能指定', 'A second switch before you can choose'),
            'lead': ('打開 FDP 是對整群空間。要在寫入時自己指定位置，還要對 namespace 打開「資料放置」這個提示。',
                     'Enabling FDP concerns the whole group. To name a place in writes, the Data Placement hint must also be enabled for the namespace.'),
            'headers': ('FDP|提示|寫入放到哪裡', 'FDP|Hint|Where writes go'),
            'rows': [('沒打開 | 不能打開 | 跟一般 SSD 一樣', 'Off | Cannot be enabled | As in any SSD'), ('打開 | 沒打開 | 全部用第 0 項，組由控制器選', 'On | Off | Entry 0 for all, group chosen by the controller'), ('打開 | 打開 | 用寫入時指定的', 'On | On | The place named in the write')],
            'caption': ('兩個開關', 'Two switches'),
            'example': ('FDP 打開了，寫入也帶了編號，可是資料全放在同一塊。原因是忘了第二個開關，編號被忽略。',
                        'FDP is on and writes carry numbers, but everything lands in one unit. The second switch was forgotten, and the numbers are ignored.'),
            'reading': ('兩個開關分開確認，不要看到 FDP 打開就認為編號有效。', 'Check the two switches separately; FDP being on does not mean that numbers count.'),
            'course': ('第二個開關', [
                ('一個 namespace 一個 namespace 打開', '不能一次對全部 namespace 打開。'),
                ('重設之後還在', '這一種提示在控制器重設後會保留，和 Streams 不同。'),
                ('只能打開和關掉', '這種提示沒有別的動作。查把手的狀況，用的是另一組命令。')],
                '一個開關管整群空間，一個管 namespace。'),
            'names': [('這種提示 | Data Placement Directive | DTYPE=02h', 'This hint | Data Placement Directive | DTYPE=02h'),
                      ('打開（自己算的例子） | CDW11=00000001h、CDW12=00000201h | 外面 DTYPE=00h，裡面 DTYPE=02h', 'Enable (worked example) | CDW11=00000001h, CDW12=00000201h | Outer DTYPE=00h, inner DTYPE=02h'),
                      ('沒打開 FDP | FDP Disabled | 不能打開提示', 'FDP is off | FDP Disabled | The hint cannot be enabled')],
        },
        'fdp-write': {
            'title': ('指定位置寫入', 'A write that names its place'),
            'lead': ('寫入命令多帶一個編號 PID，裡面說第幾組、表的第幾項。編號填錯了，資料還是會寫，只是放的地方由控制器挑。',
                     'The write carries a PID with a group and a table entry. If it is wrong, the data is still written, but the controller chooses the place.'),
            'headers': ('編號|資料有沒有寫|放在哪裡', 'PID|Is the data written?|Where'),
            'rows': [('正確 | 有 | 你說的那個把手', 'Valid | Yes | With the handle you named'), ('不存在 | 有 | 控制器挑一個可以用的', 'Does not exist | Yes | The controller chooses one'), ('沒有給 | 有 | 第 0 項', 'None | Yes | Entry 0')],
            'caption': ('編號對錯，差在放哪裡', 'What a wrong number changes'),
            'example': ('表只有兩項，程式卻用了第 5 項。寫入全部成功，也讀得回來，但分組沒有效果。要靠事件紀錄才看得出來。',
                        'The table has two entries and the program uses entry 5. All writes succeed and can be read, but grouping does not work. Only the event record shows it.'),
            'reading': ('寫入成功只說明資料寫好了，不說明放對地方。', 'Success says that data was written, not that it was placed as intended.'),
            'course': ('寫一筆', [
                ('LBA 照舊', '位置和長度跟平常一樣。編號只說明放在哪一塊。'),
                ('一塊寫滿了怎麼辦', '控制器自己換下一塊。一筆大的寫入可能跨兩塊，不需要主機處理。'),
                ('怎麼發現編號填錯', '事先打開「編號無效」這個事件，而且每個把手都要打開，因為不知道控制器會挑哪一個。')],
                '寫完要另外確認放對了沒有。'),
            'names': [('寫入的欄位 | DTYPE=2、DSPEC=PID | 和 LBA 分開', 'Fields of a write | DTYPE=2, DSPEC=PID | Separate from the LBA'),
                      ('寫 8 個 blocks 到 8001h（自己算的例子） | CDW12=00200007h、CDW13=80010000h | 長度填 8−1=7，PID 在 CDW13 的上半', 'Write 8 blocks with 8001h (worked example) | CDW12=00200007h, CDW13=80010000h | Length is 8−1=7; PID in the upper half of CDW13'),
                      ('編號無效的事件 | Invalid Placement Identifier，03h | 命令沒有失敗', 'The event for a bad number | Invalid Placement Identifier, 03h | The command did not fail')],
        },
        'fdp-status': {
            'title': ('這一塊還能寫多少', 'How much still fits'),
            'lead': ('可以問控制器：每個把手在每一組裡，現在這一塊還剩多少。答案是問的那一刻的情形。',
                     'You can ask how much room is left in the unit that each handle uses in each group. The answer holds for that moment.'),
            'headers': ('回報的|意思|不是', 'Reported|Meaning|Not'),
            'rows': [('還能寫幾個 blocks（RUAMW） | 現在這一塊的剩餘空間 | 整顆的剩餘空間', 'Blocks that still fit (RUAMW) | Room in the current unit | Room in the whole drive'), ('估計剩幾秒（EARUTR） | 控制器可能自己換塊之前的時間 | 寫入的期限', 'Estimated seconds (EARUTR) | Until the controller may change the unit itself | A deadline for writes')],
            'caption': ('兩個數字', 'Two numbers'),
            'example': ('剩 6 個 blocks，每個 4 KiB，就是還能寫 24 KiB。你送 32 KiB，一樣會成功，後面 8 KiB 會放到下一塊。',
                        'Six blocks of 4 KiB are left, so 24 KiB fit. If you send 32 KiB, it still succeeds; the last 8 KiB go to the next unit.'),
            'reading': ('單位是 logical block，要乘上 block 大小。', 'The unit is the logical block; multiply by its size.'),
            'course': ('查剩餘空間', [
                ('同時還有寫入在跑', '答案可能沒有算進還沒完成的寫入。'),
                ('不一定等於一塊的大小', '空的一塊，回報的可能比標示的大一點或小一點。'),
                ('重設以後要再問一次', '控制器重設可能讓把手換到別塊。')],
                '答案是「剛才」的情形，用來規劃，不要當成保證。'),
            'names': [('查詢 | I/O Management Receive，MO=01h | Reclaim Unit Handle Status', 'Asking | I/O Management Receive, MO=01h | Reclaim Unit Handle Status'),
                      ('2 項、4 組的清單有多長（自己算的例子） | 16+8×32=272 bytes | NUMD=67', 'Length for 2 entries and 4 groups (worked example) | 16+8×32=272 bytes | NUMD=67')],
        },
        'fdp-update': {
            'title': ('要求換到新的一塊', 'Asking for a fresh unit'),
            'lead': ('一批資料寫完了，下一批想從新的一塊開始，可以要求把手換到空的一塊。原來的資料不動。',
                     'When a batch is complete and the next should start in a fresh unit, ask for the handle to point to an empty one. Existing data stays where it is.'),
            'headers': ('現在這一塊|要求之後', 'Current unit|After the request'),
            'rows': [('已經寫了資料 | 一定換到空的一塊', 'Has data | Changes to an empty unit'), ('還是空的 | 可能換，也可能不換', 'Still empty | May or may not change')],
            'caption': ('要求換塊的結果', 'Result of the request'),
            'example': ('每天的紀錄檔存一批，留七天。每天開始前先換塊，七天後那一批剛好占滿自己的幾塊，刪掉就能整塊回收。',
                        'Logs are kept for seven days in daily batches. Change to a fresh unit each day, and after a week a whole batch can be reclaimed as complete units.'),
            'reading': ('換的是「之後寫到哪裡」，不是搬資料，也不是刪資料。', 'It changes where later writes go; it neither moves nor deletes data.'),
            'picture': change_unit,
            'course': ('換塊', [
                ('等前面的寫入都完成再換', '同時在跑的寫入，可能放在舊的一塊，也可能放在新的。'),
                ('編號錯了會失敗', '這裡和寫入不同：編號無效，命令會失敗。'),
                ('失敗了也可能換了一部分', '一次給好幾個編號時，失敗後要重新查狀態，不能當成都沒換。'),
                ('換太早會浪費', '一塊只寫一點就換，剩下的空間暫時用不到。')],
                '一批寫完，等完成，再換塊。'),
            'names': [('要求換塊 | I/O Management Send，MO=01h | Reclaim Unit Handle Update', 'The request | I/O Management Send, MO=01h | Reclaim Unit Handle Update'),
                      ('一次給 8000h 和 8001h（自己算的例子） | CDW10=00010001h，資料是 00 80 01 80 | NPID 填 2−1=1', 'Giving 8000h and 8001h (worked example) | CDW10=00010001h, data 00 80 01 80 | NPID is 2−1=1')],
        },
        'fdp-usage': {
            'title': ('哪些把手有人用', 'Which handles are in use'),
            'lead': ('建立下一個 namespace 之前，先看哪些把手還沒有人用。',
                     'Before creating another namespace, see which handles nobody uses yet.'),
            'headers': ('標示|意思', 'Mark|Meaning'),
            'rows': [('0 | 沒有 namespace 用', '0 | No namespace uses it'), ('1 | 主機指定的', '1 | Chosen by a host'), ('2 | 控制器挑的', '2 | Chosen by the controller')],
            'caption': ('把手的三種狀態', 'Three states of a handle'),
            'example': ('有四個把手，標示是 2、1、0、1。新的 namespace 想和別人分開，只剩 2 號（標示 0）可以用。',
                        'Four handles are marked 2, 1, 0, 1. A new namespace that wants its own can only take number 2, which is marked 0.'),
            'reading': ('這張表說的是「有沒有人用」，不是「用了多少」。', 'This list says whether a handle is used, not how much.'),
            'course': ('看使用狀況', [
                ('1 不代表只有一個', '兩個 namespace 共用同一個把手，標示還是 1。'),
                ('控制器最多挑一個', '所有沒附表的 namespace 都用同一個把手，所以標示 2 的最多一個。'),
                ('控制器挑走的，主機不能再指定', '在這群空間裡，兩種方式不能用同一個把手。')],
                '找標示是 0 的把手給新的 namespace。'),
            'names': [('這份清單 | Reclaim Unit Handle Usage，LID 21h | 每個把手一項，欄位是 RUHA', 'This list | Reclaim Unit Handle Usage, LID 21h | One entry per handle, field RUHA')],
        },
        'fdp-statistics': {
            'title': ('量看看有沒有用', 'Measuring the benefit'),
            'lead': ('主機寫了 100 GiB，快閃記憶體卻寫了 150 GiB，多的 50 GiB 是控制器搬資料。這個倍數越接近 1 越好。',
                     'The host writes 100 GiB and flash takes 150 GiB; the extra 50 GiB is data moved by the controller. The closer this ratio is to 1, the better.'),
            'headers': ('數字|算什麼|用途', 'Number|What it counts|Use'),
            'rows': [('HBMW | 主機寫的 | 分母', 'HBMW | Written by the host | Below the line'), ('MBMW | 實際寫進快閃記憶體的 | 分子', 'MBMW | Really written to flash | Above the line'), ('MBE | 清掉的 | 另外看，不放進公式', 'MBE | Erased | Separate, not in the formula')],
            'caption': ('三個累計數字', 'Three running totals'),
            'example': ('打開 FDP 前，寫 100 GiB 實際寫了 250；分組之後是 120。倍數從 2.5 降到 1.2，才能說有用。（數字是舉例。）',
                        'Before FDP, 100 GiB from the host became 250 on flash; with grouping it is 120. The ratio fell from 2.5 to 1.2, and that shows the benefit. (Made-up numbers.)'),
            'reading': ('兩個時間各讀一次，用差距來除，不要用累計值。', 'Read twice and divide the differences, not the totals.'),
            'course': ('量一段時間', [
                ('開始讀一次，結束讀一次', '中間不要改 FDP 設定，一改就歸零。'),
                ('更新韌體不會歸零', '這些數字會留著。'),
                ('主機沒有寫的時候', '分母是 0，不能算倍數。'),
                ('要跑夠久', '剛開始都寫在空的地方，還不用搬資料，倍數會太好看。')],
                '同一段時間，實際寫入除以主機寫入。'),
            'names': [('統計 | FDP Statistics，LID 22h | 以 bytes 計，每個 16 bytes 長', 'The statistics | FDP Statistics, LID 22h | In bytes, 16 bytes each'),
                      ('倍數 | write amplification factor，WAF | MBMW 的差除以 HBMW 的差', 'The ratio | write amplification factor, WAF | Difference in MBMW divided by that in HBMW')],
        },
        'fdp-events': {
            'title': ('選好要記哪些事件', 'Choosing the events to record'),
            'lead': ('編號填錯、塊沒寫滿就換了，這些事命令不會說，要靠事件。先對每個把手選好要記什麼。',
                     'A wrong number or a unit changed too early is not reported by the command, only by an event. Choose first, for each handle, what to record.'),
            'headers': ('事件|表示|誰造成的', 'Event|Meaning|Caused by'),
            'rows': [('沒寫滿就換塊 | 換得太早 | 主機要求的', 'Unit not fully written | Changed too early | The host’s request'), ('超過時間 | 一塊太久沒寫滿，控制器換了 | 主機寫太慢', 'Time limit exceeded | The controller changed a unit left unfinished | Slow writing'), ('編號無效 | PID 填錯 | 主機', 'Invalid number | A wrong PID | The host'), ('資料被搬了 | 控制器搬了資料 | 控制器', 'Media reallocated | The controller moved data | The controller')],
            'caption': ('四種常用的事件', 'Four useful events'),
            'example': ('「資料被搬了」一直出現在暫存檔的把手，表示裡面混了活得比較久的資料。這是最直接的線索。',
                        'If “media reallocated” keeps appearing for the temporary-file handle, longer-lived data is mixed in. That is the most direct clue.'),
            'reading': ('先問事件是主機造成的，還是控制器自己做的。', 'Ask whether the host or the controller caused the event.'),
            'course': ('選事件', [
                ('設定跟著把手走', '兩個 namespace 共用一個把手時，從任一邊改，兩邊都會變。'),
                ('先查支援哪些', '不同裝置能記的事件不同。'),
                ('設定不是紀錄', '這裡只是選要記什麼，發生過的事要另外讀。')],
                '每個把手都選好，再開始寫。'),
            'names': [('設定 | FDP Events，FID 1Eh | 用 PHNDL 指定，FDPEE 是開關', 'The setting | FDP Events, FID 1Eh | Selected by PHNDL; FDPEE is the switch'),
                      ('對第 1 項打開三種（自己算的例子） | CDW11=00030001h、CDW12=00000001h，資料是 00 03 80 | NOET=3，直接是數量', 'Three events for entry 1 (worked example) | CDW11=00030001h, CDW12=00000001h, data 00 03 80 | NOET=3, a plain count')],
        },
        'fdp-event-record': {
            'title': ('讀懂一筆事件', 'Reading one event'),
            'lead': ('一筆事件會說發生什麼、哪個把手、哪個 namespace。有些欄位可能沒有值，要先看「有沒有」再看數字。',
                     'An event says what happened, to which handle and which namespace. Some fields may have no value; check that before reading the number.'),
            'headers': ('先看|再看|為什麼', 'First|Then|Why'),
            'rows': [('事件種類 | 其他欄位 | 欄位的意思跟種類有關', 'The type | Other fields | Their meaning depends on it'), ('有沒有 namespace 編號 | 編號 | 0 可能是「不知道」', 'Is there a namespace number? | The number | 0 may mean “unknown”'), ('有沒有位置 | 組、把手 | 同上', 'Is there a place? | Group, handle | Same reason')],
            'caption': ('讀事件的順序', 'The order of reading'),
            'example': ('一筆「資料被搬了」說搬了 8 個 blocks，附一個 LBA 100。這只表示 100 是其中一個，不是「從 100 開始的 8 個」。',
                        'A “media reallocated” event says that 8 blocks were moved and gives LBA 100. It is one of them, not the first of eight in a row.'),
            'reading': ('順序照發生的先後，不要用時間欄位重排。', 'Events are listed in the order they occurred; do not sort them by time.'),
            'course': ('讀事件', [
                ('主機事件和控制器事件分開讀', '一次只能要一種，要各讀一次。'),
                ('滿了會丟掉最舊的', '要長期看，就定期讀出來存著。'),
                ('時間可能倒退', '重設之後，時間可能還沒設好，所以先後以清單順序為準。'),
                ('編號無效那一筆', '會同時給你填錯的編號，和控制器後來選的位置。')],
                '種類、有沒有值、數字，照這個順序。'),
            'names': [('事件紀錄 | FDP Events，LID 23h | FDPET 是 1 讀主機事件，0 讀控制器事件；每筆 64 bytes', 'The record | FDP Events, LID 23h | FDPET 1 host events, 0 controller events; 64 bytes each'),
                      ('有沒有值 | PIV、NSIDV、LV、LBAV | 1 才能看對應的欄位', 'Is there a value? | PIV, NSIDV, LV, LBAV | Read the field only if 1'),
                      ('搬了幾個 | NLBAM | FFFFh 表示至少這麼多，0 表示沒有回報', 'How many moved | NLBAM | FFFFh means at least that many, 0 not reported')],
        },
        'fdp-lifetime': {
            'title': ('刪資料，才能回收', 'Space returns only when data is dropped'),
            'lead': ('分好組只做了一半。檔案刪掉時，主機要告訴 SSD 這些 LBA 不要了，SSD 才知道整塊可以清。',
                     'Grouping is only half of it. When files are deleted, the host must tell the SSD that their LBAs are no longer needed; only then can the unit be erased.'),
            'headers': ('動作|改變什麼|資料', 'Action|What it changes|Data'),
            'rows': [('換到新的一塊 | 之後寫到哪裡 | 還在', 'Change the unit | Where later writes go | Kept'), ('告訴 SSD 不要了 | 這些 LBA 沒有用了 | 不能再用', 'Tell the SSD to drop it | These LBAs are free | No longer usable'), ('重設控制器 | 把手可能換了塊 | 還在', 'Reset the controller | Handles may point elsewhere | Kept')],
            'caption': ('三個動作不要混在一起', 'Three different actions'),
            'example': ('檔案系統沒有打開 TRIM（刪檔時通知 SSD 的功能）。FDP 分得再好，SSD 還是以為暫存檔有用，照樣會搬。',
                        'The file system does not use TRIM, which tells the SSD about deleted files. However well data is grouped, the SSD thinks the temporary files are needed and moves them.'),
            'reading': ('問「資料還要不要」和「之後寫到哪裡」，是兩件事。', '“Is the data still needed?” and “where do later writes go?” are two questions.'),
            'course': ('從寫入到回收', [
                ('主機要記得哪些 LBA 是同一批', 'SSD 不會告訴你一塊裡有哪些 LBA。'),
                ('整批一起說不要', '一批全部不要了，那一塊才會空出來。'),
                ('重設之後', '查 FDP 還在不在、事件設定、把手現在的狀況，再繼續寫。')],
                '分組、寫入、整批刪掉，三步都做，才會少搬資料。'),
            'names': [('告訴 SSD 不要了 | Dataset Management，AD=1 | 作業系統叫 TRIM 或 discard', 'Telling the SSD | Dataset Management, AD=1 | Known as TRIM or discard in operating systems'),
                      ('兩段資料：LBA 100 起 8 個、LBA 1000 起 4 個（自己算的例子） | NR=1，兩個 LLB 是 8 和 4 | NR 存數量減 1，LLB 直接是數量', 'Two ranges: 8 from LBA 100, 4 from LBA 1000 (worked example) | NR=1, LLB 8 and 4 | NR holds one less, LLB the plain count')],
        },
    },
    'claims': {
        'MODEL': ('FDP 是選用功能，讓主機把資料的使用方式和實體媒體對齊，減少 write amplification。範圍是一個 Endurance Group，由一個以上的 Reclaim Groups 和 Reclaim Unit Handles 組成。每個 RUH 在每個 Reclaim Group 指著一個 RU；RU 寫滿時，控制器讓 RUH 指向同一組裡另一個空的 RU。',
                  'FDP is an optional capability that reduces write amplification by aligning how the host uses data with the physical media. Its scope is an Endurance Group with one or more Reclaim Groups and Reclaim Unit Handles. Each RUH refers to one RU in every Reclaim Group; when an RU is full, the controller makes the RUH refer to another empty RU in the same group.'),
        'ISOLATION': ('一個 RU 最多由一個 RUH 指著，所以不同 RUH 寫入的資料一開始是分開的。控制器搬移資料時，Initially Isolated 的資料可以和其他同類型 RUH 的資料放進同一個 RU；Persistently Isolated 的只能和同一個 RUH 寫的資料放在一起。兩種都只能搬到同一個 Reclaim Group。',
                      'An RU is referenced by at most one RUH, so data written with different RUHs is initially isolated. When the controller moves data, that of Initially Isolated handles may share an RU with data of other handles of the same type; that of Persistently Isolated handles only with data written with the same RUH. Both stay in the same Reclaim Group.'),
        'CONFIG': ('LID 20h 列出這個 Endurance Group 可以套用的 FDP 配置。FDPCV＝0 的配置目前不能用，主機應該忽略。NRG 是 Reclaim Group 的數量，NRUH 是 RUH 的數量，RUNS 是 RU 的標稱大小（bytes），RGIF 是 PID 最高幾個 bits 用來放 RGID。',
                   'LID 20h lists the FDP configurations that can be applied to the Endurance Group. One with FDPCV zero is not available and should be ignored. NRG is the number of Reclaim Groups, NRUH that of RUHs, RUNS the nominal size of an RU in bytes, and RGIF the number of most significant bits of the PID that hold the RGID.'),
        'ENABLE': ('改變 FID 1Dh 之前，主機必須刪掉那個 Endurance Group 的所有 namespace；還有 namespace 時，控制器必須以 Command Sequence Error 中止。只有 SV＝1 才能改變這個值。成功改變後，FDP Events 的事件全部清除，FDP Statistics 的欄位歸零。',
                   'Before FID 1Dh is changed, the host must delete all namespaces of the Endurance Group; if any exists, the controller must abort with Command Sequence Error. The value can change only with SV one. A successful change clears all events in FDP Events and all fields of FDP Statistics.'),
        'NAMESPACE': ('建立 namespace 時，Placement Handle List 指定每個 Placement Handle 對應的 RUH，數量在 NPHNDLS。NPHNDLS＝0 時由控制器替 Placement Handle 0 選一個。同一個 RUH 不能在清單裡出現兩次；共用 RUH 的 namespace 必須有相同的資料格式。',
                      'When a namespace is created, the Placement Handle List gives the RUH of each Placement Handle; NPHNDLS is their number. With NPHNDLS zero the controller selects one for Placement Handle 0. The same RUH must not occur twice in the list, and namespaces that share an RUH must have the same user data format.'),
        'DIRECTIVE': ('主機必須對 namespace 啟用 Data Placement Directive（DTYPE=02h），寫入命令才能指定 PID。namespace 所在的 Endurance Group 沒有啟用 FDP 時，啟用命令必須以 FDP Disabled 中止。這種 Directive 沒有自己的操作，啟用用的是 Identify Directive 的 Enable Directive。',
                      'The host must enable the Data Placement Directive (DTYPE=02h) for the namespace before writes can specify a PID. If FDP is not enabled in its Endurance Group, that request must be aborted with FDP Disabled. This directive has no operations of its own; it is enabled with the Enable Directive operation of the Identify Directive.'),
        'WRITE': ('寫入命令的 DTYPE 是 02h 時，DSPEC 是 PID。PID 的 RGID 或 PHNDL 超出範圍時，控制器必須自己選一個這個 namespace 可以用的 Reclaim Group 和 RUH，並在那個 RUH 啟用了事件時產生 Invalid Placement Identifier 事件。沒有指定 Data Placement 的寫入使用 Placement Handle 0，Reclaim Group 由控制器選。',
                  'In a write with DTYPE 02h, DSPEC is the PID. If its RGID or PHNDL is out of range, the controller must select a Reclaim Group and RUH accessible to the namespace and generate the Invalid Placement Identifier event if it is enabled for that RUH. A write without Data Placement uses Placement Handle 0, and the controller selects the Reclaim Group.'),
        'STATUS': ('I/O Management Receive 的 Reclaim Unit Handle Status，依 Placement Handle、再依 Reclaim Group 的順序列出狀態。RUAMW 是目前這個 RU 還能寫的 logical block 數，可能小於或大於 RUNS 換算的數量；EARUTR 是估計的剩餘秒數，0h 表示沒有回報。',
                   'Reclaim Unit Handle Status of I/O Management Receive lists states by Placement Handle and then by Reclaim Group. RUAMW is the number of logical blocks that can still be written to the current RU and may be less or more than RUNS suggests; EARUTR is an estimate of the remaining seconds, with 0h meaning not reported.'),
        'UPDATE': ('I/O Management Send 的 Reclaim Unit Handle Update 帶一份 PID 清單。目前的 RU 已經寫過資料時，必須改指向另一個空的 RU；還是空的，可以改也可以不改。PID 無效時命令以 Invalid Field in Command 中止，而中止時 PID 可能已經更新，也可能沒有。',
                   'Reclaim Unit Handle Update of I/O Management Send carries a list of PIDs. If the current RU has been written, the PID must refer to another empty RU; if it is still empty, it may or may not change. An invalid PID aborts the command with Invalid Field in Command, and PIDs may or may not have been updated by then.'),
        'USAGE': ('LID 21h 依 RUH 編號列出使用狀況。RUHA 是 0h 表示沒有 namespace 使用，1h 表示主機用 Placement Handle List 指定，2h 表示控制器選的。清單裡最多一個 RUH 是 2h。',
                  'LID 21h lists the use of RUHs in order of their numbers. RUHA 0h means not used by a namespace, 1h specified by the host with a Placement Handle List, and 2h selected by the controller. At most one RUH in the list has 2h.'),
        'STATISTICS': ('LID 22h 的 HBMW 是主機寫入這個 Endurance Group 的使用者資料 bytes，不含控制器內部搬移；MBMW 包含主機和控制器寫的；MBE 是清除的 bytes。改變 FDP 設定時歸零，更新韌體時不會歸零。',
                       'In LID 22h, HBMW is the number of bytes of user data written by the host to the Endurance Group, without internal moves; MBMW includes writes by host and controller; MBE is the number of bytes erased. They are cleared when the FDP feature value changes and not by a firmware update.'),
        'EVENTS': ('FID 1Eh 對指定 namespace 的 Placement Handle 所對應的 RUH，啟用或停用列出的事件類型。這個 Feature 必須可以保存。RUH 由多個 namespace 共用時，從其中一個修改，會影響共用的 RUH。FDP 沒有啟用時，以 FDP Disabled 中止。',
                   'FID 1Eh enables or disables the listed event types for the RUH that belongs to a Placement Handle of the specified namespace. This Feature must be saveable. If namespaces share the RUH, a change through one of them affects the shared RUH. While FDP is disabled the command is aborted with FDP Disabled.'),
        'EVENT-RECORD': ('LID 23h 一次只回報主機事件或控制器事件，依發生順序排列，每筆 64 bytes。PIV、NSIDV、LV 說明對應的欄位有沒有值。NVM Command Set 的 Media Reallocated 事件裡，NLBAM 是搬移的 LBA 數量，LBA 是其中一個被搬的 LBA。超過能記錄的數量時，丟掉最舊的。',
                         'LID 23h reports either host events or controller events, in order of occurrence, 64 bytes each. PIV, NSIDV, and LV say whether the corresponding fields hold values. In the Media Reallocated event of the NVM Command Set, NLBAM is the number of LBAs moved and LBA is one of them. When the maximum number is reached, the oldest event is discarded.'),
        'LIFETIME': ('為了減少 write amplification，主機記錄寫進同一個 RU 的資料，再一起解除配置，例如用 AD＝1 的 Dataset Management 命令。控制器重設後，主機重新確認 FDP 設定、FDP Events 的啟用狀態，以及各 namespace 的 Placement Handles。',
                     'To reduce write amplification, the host keeps track of the data written to a whole RU and deallocates it together, for example with Dataset Management commands with AD one. After a controller reset the host determines again the FDP configuration, the enabled FDP events, and the Placement Handles of each namespace.'),
        'STATISTICS-COMMANDS': ('NVM Command Set 計入 HBMW 和 MBMW 的命令，是 User Data Out Commands、Write Zeroes 和 Write Uncorrectable。',
                                'In the NVM Command Set, the commands that count in HBMW and MBMW are the User Data Out Commands, Write Zeroes, and Write Uncorrectable.'),
    },
    'questions': {
        'fdp-mapping': ('編號說「第 2 組、第 1 項」，第 1 項對應 3 號把手。資料寫到哪裡？', 'A PID says group 2, entry 1, and entry 1 is handle 3. Where does the data go?',
                        '寫到 3 號把手在第 2 組現在指著的那一塊。實際是哪一塊，由控制器決定。', 'To the unit that handle 3 points to in group 2. Which one that is, the controller decides.'),
        'fdp-invalid': ('同一個錯誤的編號，用在寫入和換塊，結果一樣嗎？', 'Does a wrong PID have the same effect in a write and in an update?',
                        '不一樣。寫入會成功，只是控制器另挑位置；換塊會失敗。', 'No. The write succeeds with a place chosen by the controller; the update fails.'),
        'fdp-counts': ('NUMFDPC=1、NPHNDLS=2、NPID=1，各是幾個？', 'How many are meant by NUMFDPC=1, NPHNDLS=2, and NPID=1?',
                       '都是兩個。第一和第三個存的是數量減 1，中間那個直接是數量。', 'Two each. The first and third hold one less than the number, the middle one the number itself.'),
        'fdp-isolation': ('兩個客戶用同一個 Persistently Isolated 把手，資料會分開嗎？', 'Two customers use the same Persistently Isolated handle. Is their data kept apart?',
                          '不會。分開的是不同把手的資料。要給兩個客戶不同的把手。', 'No. Only data of different handles is kept apart. Give each customer a handle of their own.'),
        'fdp-event-range': ('事件說搬了 8 個 blocks，附 LBA 100。搬的是 100 到 107 嗎？', 'An event says 8 blocks were moved and gives LBA 100. Were 100 to 107 moved?',
                            '不一定。100 只是其中一個，另外 7 個在哪裡沒有說。', 'Not necessarily. 100 is one of them; the other seven are not named.'),
        'fdp-measurement': ('中途換了 FDP 配置，還能用原來的起點算倍數嗎？', 'You changed the FDP configuration halfway. Can you still use the old starting numbers?',
                            '不行，統計已經歸零。從現在重新讀一次當起點。', 'No, the statistics were cleared. Read them again as a new start.'),
    },
}
