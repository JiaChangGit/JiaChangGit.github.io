"""Host Memory Buffer in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def loan_story(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('一塊主機記憶體借出去，再收回來', 'Host memory is lent and taken back')
    caption = t('圖 1　一塊主機記憶體借出去，再收回來。粗綠框的期間由控制器專用，主機不能改裡面的內容；要到⑤完成回報，主機才能再用。',
                'Figure 1. Host memory is lent to the controller and taken back. During the thick green period it belongs to the controller alone, and the host must not change it. Only the completion in ⑤ returns it to the host.')
    rows = [(t('① 說想借多少', '① Says how much'), 'right'), (t('② 準備記憶體和清單', '② Prepares memory and a list'), 'left'), (t('③ 借出去', '③ Lends it'), 'left'),
            (t('④ 說要收回', '④ Asks for it back'), 'left'), (t('⑤ 拿回需要的，再回報', '⑤ Saves what it needs, reports'), 'right')]
    ys = [40, 100, 160, 296, 356]
    out = [text(104, 24, t('主機', 'Host'), size=16, weight=700), text(316, 24, t('控制器', 'Controller'), size=16, weight=700)]
    for (label, side), y in zip(rows, ys):
        x = 6 if side == 'left' else 218
        out.append(rect(x, y, 196, 44, 'command' if side == 'left' else 'object'))
        out.append(text(x + 98, y + 28, label, size=13 if en else 14, weight=700))
    out += [line([(218, 62), (104, 62), (104, 100)]), line([(104, 144), (104, 160)]), line([(202, 182), (316, 182), (316, 220)]),
            rect(6, 220, 408, 56, 'success', True), text(210, 244, t('控制器專用', 'Used only by the controller'), size=15, weight=700), text(210, 264, t('主機不能寫，也不能拿去做別的事', 'The host must not write or reuse it'), size=13),
            line([(104, 276), (104, 296)]), line([(202, 318), (316, 318), (316, 356)]), line([(218, 378), (104, 378), (104, 416)]),
            rect(6, 416, 408, 44), text(210, 443, t('主機可以改內容，或拿去做別的事', 'The host may change it or use it for something else'), size=14)]
    return figure(title, caption, out, 472)


def scattered_list():
    out = [text(72, 24, '清單', size=16, weight=700), text(320, 24, '主機記憶體', size=16, weight=700)]
    for i in range(3):
        out += [rect(6, 38 + i * 54, 132, 44, 'command'), text(72, 65 + i * 54, f'第 {i + 1} 段在哪、多長', size=13)]
    for i, (name, role, height) in enumerate([('借出的第 2 段', 'success', 40), ('主機自己在用', 'object', 40), ('借出的第 1 段', 'success', 56), ('主機自己在用', 'object', 30), ('借出的第 3 段', 'success', 30)]):
        y = 38 + sum([40, 40, 56, 30, 30][:i])
        out += [rect(240, y, 160, height, role), text(320, y + height / 2 + 5, name, size=13)]
    out += [line([(138, 60), (176, 60), (176, 146), (240, 146)]), line([(138, 114), (206, 114), (206, 58), (240, 58)]), line([(138, 168), (190, 168), (190, 219), (240, 219)])]
    return figure('清單寫著每一段在哪裡、有多長', '圖 2　借出去的記憶體不必連在一起。清單寫著每一段從哪裡開始、有多長；清單本身要放在連續的一塊，而且也屬於借出去的東西，主機不能改。', out, 246)


def after_reset():
    return figure('重設或睡醒之後，怎麼再借一次', '圖 3　重設或睡醒之後，控制器已經不記得那塊記憶體，主機要再借一次。只有完全沒變，才能說「這是剛才那一塊」。', [
        rect(60, 6, 300, 44), text(210, 33, '控制器不記得借過什麼了', size=15, weight=700), line([(210, 50), (210, 78)]),
        rect(30, 78, 360, 58, 'decision'), text(210, 103, '還是同一塊，內容也沒動過？', size=15, weight=700), text(210, 124, '大小、清單位置、清單內容、記憶體內容都一樣', size=13),
        line([(104, 136), (104, 174)]), text(96, 160, '都一樣', size=13, anchor='end'), line([(316, 136), (316, 174)]), text(324, 160, '有一項不同', size=13, anchor='start'),
        rect(6, 174, 196, 58, 'success'), text(104, 198, '「還給你，剛才那一塊」', size=14, weight=700), text(104, 219, '控制器可以直接接著用', size=13),
        rect(218, 174, 196, 58), text(316, 198, '「這是一塊新的」', size=14, weight=700), text(316, 219, '控制器從頭準備內容', size=13)], 244)


REPORT = {
    'id': 'base-hmb-emulation',
    'summary': 'SSD 向主機借一塊記憶體來用：怎麼借、借的期間誰能動、怎麼收回。',
    'intro': ('平價的筆電 SSD 常常沒有自己的大記憶體。控制器要查「資料放在哪裡」的對照表時，得去比較慢的快閃記憶體裡找。主機的記憶體通常有剩，於是 SSD 開口借一塊。Host Memory Buffer（HMB）規定的就是這筆借貸：借多少、放在哪裡、借的期間誰能動、什麼時候還。',
              'Low-cost laptop SSDs often have no large memory of their own. To look up where data is stored, the controller has to search a table in the slower flash. The host usually has memory to spare, so the SSD asks to borrow some. Host Memory Buffer (HMB) sets the rules of this loan: how much, where it is, who may touch it meanwhile, and when it is returned.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('借出去就不能動', '記憶體雖然在主機這邊，借出去之後由控制器專用，主機不能寫。要收回，得先說一聲，等控制器回報。',
              'Lent memory must not be touched', 'The memory sits in the host, but once lent it belongs to the controller alone. To get it back, the host asks and waits for the answer.'),
             ('用一張清單說明借了哪些', '借出去的記憶體可以分散在好幾段，清單寫著每一段在哪裡、多長。',
              'A list says what was lent', 'The memory may be scattered over several ranges; a list gives the place and length of each.'),
             ('重設之後要再借一次', '控制器重設之後不記得借過什麼。主機要重新借，並說清楚這是原來那一塊，還是新的。',
              'After a reset it is lent again', 'A reset makes the controller forget the loan. The host lends again and says whether this is the same memory as before or a new one.')],
    'why_heading': ('一次借貸的經過', 'How one loan goes'),
    'why': [('圖 1 是整個過程。控制器①先說想要多少、最少要多少，主機②準備記憶體和清單，③用一個命令借出去。從這時起由控制器專用。主機想拿回來時④送出停用的命令，控制器⑤先把還需要的資料拿走，再回報完成。早一步都不行：④送出去但⑤還沒回來時，控制器可能還在讀寫。',
             'Figure 1 shows the whole path. The controller says how much it would like and how much it needs at least ①; the host prepares memory and a list ② and lends them with one command ③. From then on the controller alone uses it. To get it back, the host sends a command to disable it ④; the controller first saves what it still needs and then reports completion ⑤. Between ④ and ⑤ the controller may still be reading and writing.'),
            ('借不到也沒關係。規格要求控制器就算一點都借不到，也必須正常工作，只是可能比較慢。所以主機可以少借，也可以不借。控制器拿這塊記憶體做什麼，規格沒有規定，由廠商決定。',
             'Nothing breaks if the host lends nothing. The controller must work correctly without any host memory, only perhaps more slowly, so the host may lend less or nothing. What the controller does with the memory is up to the manufacturer.')],
    'picture': loan_story,
    'modules': {
        'hmb-ownership-lifecycle': {
            'title': ('借的期間，誰可以動', 'Who may touch the memory'),
            'lead': ('同一塊記憶體，不同階段屬於不同的人。分界點不是「命令送出去」，而是「命令完成回報」。',
                     'The same memory belongs to different sides at different times. The dividing line is the completion of the command, not the moment it is sent.'),
            'headers': ('什麼時候|誰可以用|要等到什麼', 'When|Who may use it|What to wait for'),
            'rows': [('還沒借出去 | 主機 | 主機把記憶體和清單準備好', 'Before lending | The host | The host has prepared the memory and the list'),
                     ('借出去的命令完成之後 | 只有控制器 | 主機要收回時，送停用的命令', 'After the lending command completes | Only the controller | The host sends the disable command'),
                     ('停用的命令送出，還沒完成 | 控制器可能還在用 | 等停用命令完成', 'Disable sent but not complete | The controller may still use it | Completion of the disable command'),
                     ('停用的命令完成之後 | 主機 | 可以改內容，也可以拿去做別的事', 'After the disable command completes | The host | It may be changed or reused')],
            'caption': ('不同階段由誰使用', 'Who uses the memory at each stage'),
            'example': ('主機記憶體快不夠了，想把借出去的拿回來。送出停用命令後就急著把那塊給別的程式用，控制器這時還在寫，別的程式的資料就壞了。要等停用命令完成才能動手。',
                        'The host is short of memory and wants the lent part back. If it gives the memory to another program right after sending the disable command, the controller may still be writing and will damage that program’s data. Wait for the disable command to complete.'),
            'reading': ('看時間軸時，先找兩個完成回報：借出去的完成、停用的完成。中間那一段，主機都不能動。', 'On the time line, find two completions: of lending and of disabling. Between them the host must not touch the memory.'),
            'course': ('從借出到收回', [
                ('控制器先開口', '控制器的自我介紹（Identify Controller）裡寫著想借多少（HMPRE）、最少要多少（HMMIN）。HMPRE 是 0，表示它不支援借記憶體；HMMIN 是 0，表示沒有最少的要求。主機看自己有多少餘裕，決定借不借。'),
                ('借出去之後不能寫', '借出去用的是 Set Features 命令，裡面的 EHM 設為 1。命令一完成，那塊記憶體和清單就由控制器專用。不只是「最好不要動」，規格直接禁止主機寫入。控制器自己負責把內容準備好，主機不用先清空。'),
                ('不能重複借', '已經借出去了，再送一次借出的命令會被拒絕。想換大小，要先停用，再重新借。反過來，本來就沒借，送停用的命令會成功，但什麼事也沒發生。'),
                ('收回要等回報', '停用是同一個命令，EHM 設為 0。送出後，控制器可能還有重要的東西放在裡面，要先拿走。它回報完成，才是告訴主機「可以動了」。'),
                ('突然被拔掉也不能掉資料', '借的期間裝置如果突然被移除（surprise removal），規格要求控制器保證使用者資料不會遺失或損壞。所以控制器不能把唯一一份重要資料只放在借來的記憶體裡。')],
                '兩個完成回報之間，那塊記憶體都不是主機的。'),
            'names': [('借記憶體這個功能 | Host Memory Buffer（HMB） | 用 Set Features 0Dh 設定', 'The loan of memory | Host Memory Buffer (HMB) | Controlled with Set Features 0Dh'),
                      ('想借多少、最少要多少 | HMPRE、HMMIN | 在 Identify Controller 裡；HMPRE 是 0 表示不支援', 'Preferred and minimum size | HMPRE, HMMIN | In Identify Controller; HMPRE zero means not supported'),
                      ('借出去、停用 | EHM | 1 是借出，0 是停用', 'Lend, disable | EHM | One lends, zero disables'),
                      ('已經借了又再借 | Command Sequence Error | 被拒絕的狀態碼', 'Lending twice | Command Sequence Error | Status of the rejected command')],
        },
        'hmb-command-math': {
            'title': ('用清單說明借了哪幾段', 'A list of the lent ranges'),
            'lead': ('主機很難找到一大塊連續的空記憶體，所以可以分成好幾段。清單裡每一項寫一段：從哪裡開始、有多長。',
                     'A large contiguous block is hard to find, so the host may lend several ranges. Each item in the list describes one: where it starts and how long it is.'),
            'headers': ('要告訴控制器的事|用什麼單位|要注意什麼', 'What the controller is told|Unit|Watch out for'),
            'rows': [('總共借多少 | 主機設定的記憶體頁 | 和「想借多少」的單位可能不同', 'Total size | Memory pages as set by the host | May differ from the unit of the preferred size'),
                     ('清單放在哪裡 | 記憶體位址 | 清單本身要連續，而且對齊', 'Where the list is | A memory address | The list must be contiguous and aligned'),
                     ('清單有幾項 | 直接算個數 | 不可以是 0', 'Number of items | A plain count | Must not be zero'),
                     ('每一段在哪、多長 | 記憶體頁 | 起點要對齊一頁；長度 0 的那項會被略過', 'Place and length of each range | Memory pages | Must start at a page; an item of length zero is ignored')],
            'caption': ('借出去時要說清楚的四件事', 'Four things to state when lending'),
            'example': ('控制器想借 256 KiB。主機找不到連續的一整塊，但找到兩段各 128 KiB。清單就寫兩項，總大小填兩段加起來的頁數。',
                        'The controller would like 256 KiB. The host has no such block but finds two ranges of 128 KiB. The list has two items, and the total size is the number of pages in both.'),
            'reading': ('先分清楚清單和記憶體本身：命令裡寫的是清單的位置，清單裡寫的才是每一段記憶體的位置。', 'Keep the list and the memory apart: the command gives the place of the list, and the list gives the place of each range.'),
            'picture': scattered_list,
            'course': ('把分散的記憶體借出去', [
                ('先看控制器的限制', '有些控制器太小的段用不上（HMMINDS），或只認得前幾項（HMMAXD）。超過限制不一定會失敗，但多借的部分可能白白浪費。'),
                ('一項寫一段', '看圖 2。規格把這份清單叫 Host Memory Descriptor List（HMDL），一項叫一個 descriptor。每一項寫起點（BADD）和長度（BSIZE），長度以主機的記憶體頁為單位，起點也要剛好在一頁的開頭。長度寫 0 的那一項，控制器會略過。'),
                ('清單要放在一起', '各段記憶體可以分散，清單自己卻必須連續。借出去的命令只給清單的位置和項數（HMDLEC），控制器再照著清單去找。'),
                ('單位有兩種，不要混', '控制器說「想借多少」時，固定用 4 KiB 當單位；主機說「借了多少」（HSIZE）時，用的是主機在 MPS 設定的頁。兩者剛好相同時不會出錯，主機改用比較大的頁時，就會算成好幾倍。')],
                '先把每一段換成 bytes 加起來，確認和總大小一致，再送出命令。'),
            'names': [('清單 | Host Memory Descriptor List（HMDL） | 位址要對齊 16 bytes', 'The list | Host Memory Descriptor List (HMDL) | Aligned to 16 bytes'),
                      ('清單有幾項 | HMDLEC | 填實際個數', 'Number of items | HMDLEC | The plain count'),
                      ('總共借多少 | HSIZE | 以 CC.MPS 設定的頁為單位', 'Total size | HSIZE | In pages as set by CC.MPS'),
                      ('一段的起點、長度 | BADD、BSIZE | 每項 16 bytes', 'Start and length of a range | BADD, BSIZE | 16 bytes per item'),
                      ('一段至少多大、最多幾項 | HMMINDS、HMMAXD | 控制器的限制', 'Smallest range, most items | HMMINDS, HMMAXD | Limits of the controller')],
        },
        'hmb-reset-power': {
            'title': ('重設、睡眠之後怎麼辦', 'After a reset or sleep'),
            'lead': ('控制器重設之後，不記得借過哪塊記憶體，主機要再借一次。如果內容完全沒變，可以說「還給你」，控制器就不用從頭準備。',
                     'After a reset the controller does not remember the loan, and the host has to lend again. If nothing has changed, the host can say that it returns the same memory, and the controller need not start over.'),
            'headers': ('情況|主機怎麼做|控制器怎麼看這塊記憶體', 'Situation|What the host does|How the controller sees the memory'),
            'rows': [('重設之後，內容完全沒動 | 再借一次，說「還給你」 | 可以接著用原來的內容', 'After a reset, nothing changed | Lend again and say it is returned | May go on with the old contents'),
                     ('重設之後，有任何一項變了 | 再借一次，說「這是新的」 | 內容不可信，從頭準備', 'After a reset, something changed | Lend again and say it is new | Contents undefined; start over'),
                     ('主機要讓裝置斷電睡眠 | 先停用，睡醒再借 | 看主機說是還的還是新的', 'The device will lose power in sleep | Disable first, lend again afterwards | Depends on what the host says'),
                     ('想在省電時少動用主機記憶體 | 打開「省電時不要用」 | 省電期間不碰，少數管理工作例外', 'Keep the memory quiet in low power | Turn on the restriction | Not used in low power, except for some admin work')],
            'caption': ('重設和省電時的處理', 'Handling resets and low power'),
            'example': ('睡醒之後，主機把同樣的記憶體再借一次，內容也沒變，只是清單搬到別的位置。這樣就不能說「還給你」，因為清單的位置也必須一樣；要當成新的借。',
                        'After waking up, the host lends the same memory with the same contents, but the list has moved. It cannot say that the memory is returned, because the place of the list must match as well; it has to be lent as new.'),
            'reading': ('先分開兩件事：「主機設定了不要用」和「現在正好不能用」。前者是設定，後者要看裝置當下是不是在省電。', 'Keep two things apart: the restriction has been set, and it is in effect right now. The second depends on whether the device is in a low power state.'),
            'picture': after_reset,
            'course': ('再借一次，和省電時的限制', [
                ('重設之後，借貸就結束了', '控制器不會跨過重設記住那塊記憶體。主機在重設完成後，應該再借一次，不然 SSD 雖然照常工作，但可能比較慢。'),
                ('「還給你」的條件很嚴', '看圖 3。大小、清單的位置、清單的內容、記憶體裡的內容，都要和控制器最後看到的完全相同。「還給你」要把 MR 設為 1。差一項，就要說是新的，控制器才會重新準備。說錯了，控制器會拿錯的內容當真。'),
                ('斷電睡眠之前先收回', '裝置在主機運作中被關掉電源，叫 Runtime D3（RTD3）。規格建議主機先停用，睡醒後再借一次，並說明內容有沒有動過。'),
                ('省電時不要用主機記憶體', '控制器省電時還去讀寫主機記憶體，主機那邊就沒辦法一起休息。這種省電狀態規格叫 non-operational power state。主機可以要求（HMNARE）：我讓你進入省電狀態之後，就不要碰那塊記憶體。裝置要支援才能這樣要求（HMBR），管理命令需要時仍然可以碰。如果是控制器自己決定進入省電，就不受這個限制，但應該盡量少用。'),
                ('設定和現況是兩件事', '讀回設定時會看到兩個記號：一個說「有打開這個限制」（HMNARE），一個說「現在正在限制」（HMNAR）。裝置醒著的時候，第二個不會亮，不是設定失敗。')],
                '只有四樣都沒變，才能說「還給你」；不確定，就當成新的借。'),
            'names': [('還給你、這是新的 | MR | 1 是還，0 是新的', 'Returned or new | MR | One is returned, zero is new'),
                      ('省電時不要用（設定） | HMNARE | 裝置用 HMBR 說它支不支援', 'Not in low power (setting) | HMNARE | HMBR says whether it is supported'),
                      ('現在正在限制（現況） | HMNAR | 用 Get Features 讀', 'In effect now (status) | HMNAR | Read with Get Features'),
                      ('省電狀態 | non-operational power state | 不能處理讀寫命令的狀態', 'Low power state | non-operational power state | I/O commands are not processed in it'),
                      ('斷電睡眠 | Runtime D3（RTD3） | 主機還在運作，裝置先關電', 'Sleep without power | Runtime D3 (RTD3) | The device is off while the host runs')],
        },
        'encoded-boundary-safety': {
            'title': ('另外兩個小功能：門鈴間距和廠商命令', 'Two small extras: doorbell spacing and vendor commands'),
            'lead': ('這兩個功能和 HMB 沒有直接關係，放在一起是因為都要小心長度怎麼算。第一次讀可以跳過這一節。',
                     'These two are not part of HMB. They are here because both need care with lengths. You may skip this section on a first reading.'),
            'headers': ('功能|給誰用|長度怎麼算', 'Feature|Who needs it|How the length is counted'),
            'rows': [('門鈴的間距 | 用軟體假裝成 SSD 的人 | 是 2 的次方，不是直接乘', 'Doorbell spacing | Software that pretends to be an SSD | A power of two, not a plain factor'),
                     ('廠商命令的資料長度 | 寫工具送廠商命令的人 | 直接是個數，不用加 1', 'Data length of vendor commands | Tools that send vendor commands | A plain count; nothing is added'),
                     ('廠商命令的附加資料長度 | 同上 | 分開算，也不用加 1', 'Metadata length of vendor commands | The same | Counted apart; nothing is added')],
            'caption': ('兩個功能的長度算法', 'How the two features count lengths'),
            'example': ('NVMe 很多長度欄位從 0 算起，填 0 代表 1 個。廠商命令的長度剛好相反，填多少就是多少。照習慣加 1，就會多傳 4 bytes，寫到別人的記憶體。',
                        'Many NVMe length fields count from zero, so that zero means one. The length of a vendor command does not: the value is the count. Adding one out of habit transfers 4 bytes too many into someone else’s memory.'),
            'reading': ('每看到一個長度欄位，先找它旁邊有沒有寫「0’s based」。有寫才需要加 1。', 'For every length field, look for “0’s based” first. Only then is one added.'),
            'course': ('為什麼要有這兩個功能', [
                ('門鈴為什麼要隔開', '主機把命令放好之後，會寫一個叫門鈴（doorbell）的暫存器，通知控制器有新工作。真的 SSD 用硬體處理，門鈴緊緊排在一起就好。用軟體模擬時，要靠程式一直盯著門鈴，每個隔開一點，程式才盯得有效率。所以規格允許控制器說「我的門鈴要隔多遠」（DSTRD，stride 是間距的意思）。真的硬體應該填 0，也就是不用隔開。'),
                ('廠商自己的命令', '廠商可以加自己的命令。規格提供一個標準格式，讓主機看得懂資料有多長（NDT）、附加資料有多長（NDM），才能事先檢查緩衝區夠不夠大。要不要用這個格式，由廠商決定。'),
                ('先確認裝置用標準格式', '管理命令和讀寫命令各有一個記號，說明廠商命令是不是照標準格式。兩個要分開看；沒有亮，就不能拿欄位裡的數字當長度。')],
                '看到長度欄位，先確認單位和從幾開始算，再配置記憶體。'),
            'names': [('門鈴的間距 | CAP.DSTRD | 間距是 2 的（2＋DSTRD）次方 bytes', 'Doorbell spacing | CAP.DSTRD | 2 to the power (2 + DSTRD) bytes'),
                      ('廠商命令的資料、附加資料長度 | NDT、NDM | 每個單位 4 bytes，不用加 1', 'Data and metadata length of vendor commands | NDT, NDM | Units of 4 bytes; nothing is added'),
                      ('管理類、讀寫類是否照標準格式 | AVSCC 的 VSCF、ICSVSCC 的 SNVSCF | 要分開看', 'Standard format for admin and I/O commands | VSCF in AVSCC, SNVSCF in ICSVSCC | Check them separately')],
        },
    },
    'claims': {
        'HMB-CAPABILITY': ('HMPRE 是控制器想借多少，0 表示不支援；HMMIN 是最少要多少，兩個都以 4 KiB 為單位。HMMINDS 是一段至少要多大，HMMAXD 是清單最多幾項。主機可能給得少，也可能不給；就算完全沒有，控制器也必須正常工作。',
                           'HMPRE is the preferred size and HMMIN the minimum, both in units of 4 KiB; HMPRE zero means not supported. HMMINDS is the smallest useful range and HMMAXD the largest number of items. The host may offer less or nothing; the controller must work properly without host memory.'),
        'HMB-OWNERSHIP': ('借出去的命令（Set Features）成功完成後，主機不可以寫入清單，也不可以寫入清單描述的任何一段記憶體，直到停用為止。這是規格的禁止事項，不只是效能建議。',
                          'After the Set Features command that enables the buffer completes successfully, the host must not write to the descriptor list or to any memory it describes until the buffer has been disabled. This is a prohibition, not a performance hint.'),
        'HMB-SET-COMMAND': ('用 Set Features 0Dh 設定。CDW11 放借出或停用（EHM）、是不是還原來那一塊（MR）、省電時不要用（HMNARE）；CDW12 是總大小（HSIZE）；CDW13、14 是清單位址的低、高 32 位元；CDW15 是項數（HMDLEC）。清單位址必須對齊 16 bytes；項數是 0，必須回報 Invalid Field in Command。',
                            'Set Features 0Dh controls the buffer. CDW11 holds enable (EHM), returned memory (MR), and the low-power restriction (HMNARE); CDW12 is the total size (HSIZE); CDW13 and 14 are the low and high halves of the list address; CDW15 is the number of items (HMDLEC). The list address must be 16-byte aligned, and zero items must end with Invalid Field in Command.'),
        'HMB-DESCRIPTORS': ('清單是連續的一串，每項 16 bytes。BADD 是一段的起點，必須對齊主機設定的記憶體頁（CC.MPS）；BSIZE 是長度，用同樣的頁當單位。BSIZE 是 0 的那一項，控制器必須略過。總大小 HSIZE 應該和各段加起來相符。',
                            'The list is contiguous, with 16 bytes per item. BADD is the start of a range, aligned to the memory page set in CC.MPS; BSIZE is its length in the same pages. The controller must ignore an item with BSIZE zero. HSIZE should match the sum of the ranges.'),
        'HMB-NUMERIC': ('自己算的例子：記憶體頁是 4 KiB（CC.MPS＝0），借 64 頁就是 256 KiB。分成兩段各 32 頁，HMDLEC 填 2，兩段加起來正好 64 頁。清單位址是 00000012_34567000h 時，CDW13 放低的一半 34567000h，CDW14 放高的一半 00000012h。',
                        'A worked example: with 4 KiB pages (CC.MPS zero), 64 pages are 256 KiB. Two ranges of 32 pages need HMDLEC 2 and add up to 64 pages. For the list address 00000012_34567000h, CDW13 holds the low half 34567000h and CDW14 the high half 00000012h.'),
        'HMB-SEQUENCE': ('已經借出去時再借一次，必須以 Command Sequence Error 中止。沒有借出去時送停用，會成功但不做任何事。停用時，控制器應該先把需要的資料拿回去再回報；完成回報出現，才表示主機可以安全地修改內容。',
                         'Enabling an enabled buffer must be aborted with Command Sequence Error; disabling a disabled one succeeds without any action. When disabling, the controller should retrieve what it needs before it posts the completion, and that completion tells the host that the contents may be changed safely.'),
        'HMB-GET': ('用 Get Features 0Dh 讀回設定：完成項目的 DW0 有是否借出（EHM）、是否打開省電限制（HMNARE）、現在是否正在限制（HMNAR）；資料緩衝區回傳大小、清單位址和項數。查詢「支援哪些能力」（SEL＝011b）時，不會回傳這些。',
                    'Get Features 0Dh reads the setting back: DW0 of the completion shows whether the buffer is enabled (EHM), whether the low-power restriction is enabled (HMNARE), and whether it is in effect now (HMNAR); the data buffer returns the size, the list address, and the number of items. A query for supported capabilities (SEL 011b) does not return them.'),
        'HMB-NONOP': ('省電時不要用（HMNARE）要控制器支援（CTRATT 的 HMBR＝1）才能打開。打開後，主機讓控制器進入省電狀態時，控制器不可以碰那塊記憶體，直到回到可以工作的狀態；處理管理命令和它引發的背景工作例外。HMNAR 表示現在是不是真的在限制。另一項省電設定 NOPPME 不影響它。',
                      'The restriction (HMNARE) can be enabled only when the controller supports it (HMBR in CTRATT). After the host puts the controller into a non-operational power state, it must not access the buffer until it is operational again, except for admin commands and the background work they start. HMNAR shows whether the restriction is in effect now. The setting NOPPME does not affect it.'),
        'HMB-RESET-RTD3': ('控制器重設之後，不會記得借來的記憶體，主機應該在重設完成後再借一次。MR＝1 表示還原來那一塊：大小、清單位址、清單內容、記憶體內容都必須和停用前控制器最後看到的完全相同。關機或 Runtime D3 之前，主機應該先收回；恢復後再決定用不用 MR。',
                           'The loan does not survive a Controller Level Reset; the host should provide the memory again when the reset completes. MR one returns the earlier memory: size, list address, list contents, and buffer contents must be exactly as the controller last saw them before it was disabled. Before a shutdown or Runtime D3 the host should take the memory back, and afterwards choose whether MR applies.'),
        'HMB-SURPRISE': ('借用期間裝置突然被移除，控制器必須保證使用者資料不會遺失或損壞。這不表示借來的記憶體斷電後還在，而是控制器不能依賴主機一定會先好好收回。',
                         'If the device is removed by surprise while the buffer is in use, the controller must ensure that no data is lost or corrupted. The buffer itself is not persistent; the controller just cannot depend on an orderly release.'),
        'DOORBELL-STRIDE': ('門鈴的間距是 2 的（2＋CAP.DSTRD）次方 bytes，所以 DSTRD 是 0、2、4 時，分別是 4、16、64 bytes。拉開間距是為了讓軟體模擬的控制器，每個門鈴各占一條快取線；硬體裝置應該是 0。',
                            'The doorbell spacing is 2 to the power (2 + CAP.DSTRD) bytes: 4, 16, and 64 bytes for DSTRD 0, 2, and 4. A wider spacing lets a software controller keep each doorbell in its own cache line; hardware is expected to use zero.'),
        'VENDOR-GATE': ('廠商命令要不要照標準格式，由廠商決定。AVSCC 的 VSCF 說管理類的廠商命令是不是照標準格式，ICSVSCC 的 SNVSCF 說讀寫類的是不是。兩個要分開看，不能從一個推論另一個。',
                        'The standard format for vendor-specific commands is optional. VSCF in AVSCC covers vendor-specific admin commands, and SNVSCF in ICSVSCC covers the I/O ones. Check them separately; one does not imply the other.'),
        'VENDOR-FORMAT': ('標準格式（Figure 94）保留共同的欄位，並規定 CDW10 是資料長度（NDT）、CDW11 是附加資料長度（NDM）。不使用 NSID 的命令，NSID 必須清為 0。使用時，編號不合法必須回報 Invalid Namespace or Format；合法但沒有啟用時怎麼處理，由廠商決定。',
                          'The standard format (Figure 94) keeps the common fields and defines CDW10 as the data length (NDT) and CDW11 as the metadata length (NDM). NSID must be zero when unused. If it is used, an invalid number must end with Invalid Namespace or Format; the behavior for an inactive one is vendor specific.'),
        'VENDOR-LENGTH': ('NDT 和 NDM 是實際的個數，每個 4 bytes，不是從 0 算起。例如 NDT＝256 就是 1,024 bytes。驅動程式可以用它們檢查緩衝區夠不夠大；但要先確認這類命令照標準格式。',
                          'NDT and NDM are plain counts of 4-byte units, not zero-based; NDT 256, for example, is 1,024 bytes. A driver can use them to check its buffers, after making sure that this kind of command follows the standard format.'),
    },
    'questions': {
        '1': ('借給 SSD 的那塊記憶體，主機臨時有急用，可以先拿來用嗎？', 'The host suddenly needs the memory it has lent to the SSD. May it simply use it?',
              '不行。要先送出停用的命令，等它完成回報，才能動那塊記憶體。記憶體在主機這邊，不代表現在歸主機用。', 'No. It must send the disable command and wait for its completion before touching the memory. That the memory sits in the host does not mean that it is the host’s at the moment.'),
        '2': ('知道清單有 4 項，就知道總共借了多少嗎？', 'The list has 4 items. Do you know how much was lent?',
              '還不知道。4 只是段數，每一段長度可以不同。要把每一段的長度加起來，再看主機的一頁是多大。', 'Not yet. Four is only the number of ranges, and each may have a different length. Add up the lengths and take the page size of the host into account.'),
    },
}
