"""Telemetry in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def collect_story(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('一份快照從產生到交給廠商', 'A snapshot from its creation to the manufacturer')
    caption = t('圖 1　一份快照從產生到交給廠商。實線是每次都做的事，虛線是編號變了就整份重讀。第 ⑤ 步只有控制器自己存的那一份才需要。',
                'Figure 1. A snapshot from its creation to the manufacturer. Solid arrows are always taken; the dashed one means reading everything again because the number changed. Step ⑤ is needed only for the snapshot the controller saved by itself.')
    out = [rect(6, 10, 196, 62, 'command'), text(104, 37, t('① 主機要求存一份', '① Host asks for one'), size=15, weight=700), text(104, 58, t('例如系統剛當掉', 'e.g. after a crash'), size=13),
           rect(218, 10, 196, 62, 'command'), text(316, 37, t('① 控制器自己存', '① Controller saves one'), size=15, weight=700), text(316, 58, t('它覺得不對勁時', 'when something looks wrong'), size=13),
           line([(104, 72), (104, 104)]), line([(316, 72), (316, 104)]),
           rect(6, 104, 408, 50, 'success'), text(210, 135, t('裝置裡的快照，附一個編號', 'A snapshot in the device, with a number'), size=16, weight=700),
           line([(210, 154), (210, 186)])]
    steps = [t('② 讀表頭，記下編號', '② Read the header, note the number'), t('③ 分段讀出內容', '③ Read the contents piece by piece'),
             t('④ 再讀一次表頭，編號一樣嗎？', '④ Read the header again: same number?'), t('⑤ 告訴控制器讀完了', '⑤ Tell the controller it was read'),
             t('⑥ 交給廠商分析', '⑥ Send it to the manufacturer')]
    for i, step in enumerate(steps):
        y = 186 + i * 74
        out += [rect(60, y, 300, 46, 'decision' if i == 2 else 'object'), text(210, y + 29, step, size=15)]
        if i < 4:
            out.append(line([(210, y + 46), (210, y + 74)]))
    out += [text(220, 398, t('一樣', 'same'), size=13, anchor='start'),
            line([(60, 357), (24, 357), (24, 209), (60, 209)], True), text(30, 290, t('變了', 'no'), size=13, anchor='start')]
    return figure(title, caption, out, 540)


def areas():
    out = [text(6, 22, '1 號區塊', size=13, anchor='start'), line([(34, 30), (34, 48)])]
    for i, (name, width, note) in enumerate([('小', 90, ''), ('中', 200, ''), ('大', 380, '')]):
        y = 50 + i * 58
        out += [rect(34, y, width, 44, 'success' if i == 0 else 'object'), text(46, y + 28, f'{name}的一份', size=15, anchor='start', weight=700)]
        if i:
            previous = (90, 200)[i - 1]
            out.append(line([(34 + previous, y), (34 + previous, y + 44)], True, tip=False))
    out.append(text(34, 244, '虛線左邊的內容，和上一份完全相同', size=14, anchor='start'))
    return figure('三份資料都從同一個起點開始', '圖 2　三份資料都從 1 號區塊開始，大的那份已經包含小的。長度只是示意，實際多長由廠商決定。', out, 258)


def torn_read():
    out = [text(6, 26, '裝置裡的快照', size=14, anchor='start', weight=700),
           rect(6, 38, 238, 46, 'success'), text(125, 67, '編號 42', size=16),
           rect(252, 38, 162, 46, 'decision'), text(333, 67, '編號 43', size=16),
           text(6, 200, '主機讀到的', size=14, anchor='start', weight=700)]
    for i, (name, role) in enumerate([('表頭 42', 'success'), ('第一段', 'success'), ('第二段', 'decision'), ('表頭 43', 'decision')]):
        x = 6 + i * 104
        out += [rect(x, 130, 96, 46, role), text(x + 48, 159, name, size=14), line([(x + 48, 84), (x + 48, 130)])]
    out.append(text(6, 228, '第一段和第二段不是同一份，整批丟掉重讀', size=14, anchor='start'))
    return figure('讀到一半，快照被換掉', '圖 3　讀到一半，快照被換成新的一份。只看內容看不出來；再讀一次表頭，發現編號從 42 變成 43，才知道要重讀。', out, 242)


REPORT = {
    'id': 'base-telemetry',
    'summary': 'SSD 出問題時，把內部狀態拍成快照，完整讀出來交給廠商分析。',
    'intro': ('一台伺服器突然當掉，重開之後又一切正常。管理員懷疑是 SSD，可是出事當下裝置裡面是什麼狀況，外面看不到，重開後也不見了。Telemetry 就是為這種時候準備的：把裝置內部的狀態存成一份快照，讓主機讀出來，交給廠商分析。',
              'A server crashes, and after a restart everything looks normal. The administrator suspects the SSD, but what happened inside it cannot be seen from outside, and the evidence may be gone. Telemetry exists for this moment: the device keeps a snapshot of its internal state, the host reads it out, and the manufacturer analyses it.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('快照有兩種來源', '主機可以要求裝置現在就存一份；控制器自己覺得不對勁時，也會主動存。兩種放在不同的紀錄裡，分開讀。',
              'Snapshots come from two sides', 'The host can ask for one now, and the controller can save one by itself when something looks wrong. They are kept in two separate logs.'),
             ('資料分成小、中、大', '小份用來分辨是哪一種問題，大份才有足夠的細節找原因。大份已經包含小份，不用兩份都讀。',
              'The data comes small, medium, and large', 'The small part tells one problem from another; the large part has enough detail to find the cause. A larger part already contains the smaller ones.'),
             ('要確定讀到的是同一份', '快照很大，要分很多次讀。讀到一半，它可能被換成新的一份，所以前後各看一次編號。',
              'Make sure it is one snapshot', 'A snapshot is large and is read in many pieces. It may be replaced halfway, so the number is checked before and after.')],
    'why_heading': ('從出事到交給廠商', 'From the incident to the manufacturer'),
    'why': [('圖 1 是整個過程。①快照產生後，主機②先讀開頭的表頭，知道有多少資料、編號是多少，再③一段一段讀出內容。讀完④回頭再看一次編號：一樣，手上的資料才是完整的一份；變了，就整份重讀。控制器自己存的那一份，最後還要⑤告訴它「我讀完了」。',
             'Figure 1 shows the whole path. Once a snapshot exists ①, the host reads the header ② to learn how much data there is and which number it has, then reads the contents piece by piece ③. Afterwards it looks at the number again ④: if it is the same, the data is one complete snapshot; if not, everything is read again. For a snapshot the controller saved by itself, the host finally says that it has finished ⑤.'),
            ('快照的內容只有廠商看得懂。規格規定的是怎麼產生、怎麼讀、怎麼確認完整，沒有規定裡面寫什麼。所以主機的工作是把它完整地帶出來⑥，不是自己解讀。',
             'Only the manufacturer can interpret the contents. The specification defines how a snapshot is created, read, and checked, not what it says. The host’s job is therefore to bring it out whole ⑥, not to interpret it.')],
    'picture': collect_story,
    'modules': {
        'telemetry-layout': {
            'title': ('小、中、大三份怎麼排', 'How the small, medium, and large parts are arranged'),
            'lead': ('三份資料都從同一個起點開始，差別只在讀到哪裡為止。表頭寫著每一份的最後一塊是幾號，讀到那裡就好。',
                     'All parts start at the same place and differ only in where they end. The header gives the number of the last block of each part; read up to there.'),
            'headers': ('讀哪一份|用來做什麼|從哪裡讀到哪裡', 'Which part|What it is for|From where to where'),
            'rows': [('小 | 分辨這次和以前是不是同一種問題 | 1 號區塊到小份的最後一塊', 'Small | Tell whether this is the same problem as before | Block 1 to the last block of the small part'),
                     ('中 | 找出問題出在哪裡 | 1 號區塊到中份的最後一塊', 'Medium | Find where the problem comes from | Block 1 to the last block of the medium part'),
                     ('大 | 中份還不夠時，補上更多細節 | 1 號區塊到大份的最後一塊', 'Large | Add detail when the medium part is not enough | Block 1 to the last block of the large part'),
                     ('特大（不一定有） | 最完整的一份 | 主機和控制器都支援才有', 'Extra large (optional) | The most complete set | Only when both host and controller support it')],
            'caption': ('四種份量各做什麼用', 'What each part is for'),
            'example': ('規格舉的例子：小份到 65 號，中份到 1,000 號，大份到 30,000 號。想要大份，就從 1 號讀到 30,000 號，讀一次就好；前 65 塊就是小份，不用另外再讀。',
                        'The specification gives this example: the small part ends at block 65, the medium one at 1,000, and the large one at 30,000. To get the large part, read blocks 1 to 30,000 once; its first 65 blocks are the small part.'),
            'reading': ('看圖時先找 1 號區塊，每一份都從那裡開始；再看每一份停在幾號。後面的圖表裡，「Last Block」就是停下來的那一塊的編號，那一塊也要讀。',
                        'Find block 1 first, because every part starts there; then see where each part stops. “Last Block” in the figures is the number of that final block, which is included.'),
            'picture': areas,
            'course': ('要讀多少，看表頭就知道', [
                ('先讀表頭', '紀錄的第一塊是表頭（header），大小固定，沒有快照的時候也讀得到。它說明每一份資料到幾號為止，也放著這份快照的編號。後面的內容多長，每一次都可能不同，所以不要用上一次的長度。'),
                ('大份裡面已經有小份', '看圖 2。小、中、大在規格裡叫 Telemetry Data Area 1、2、3。它們都從 1 號區塊開始，只是停的地方不同；停在哪裡，寫在表頭的 Last Block 欄位。中份開頭那一段就是小份，大份開頭那一段就是中份。所以想要大份，直接從頭讀到大份的最後一塊；把三份的長度加起來，反而會算錯。'),
                ('有的份可能是空的', '控制器不一定每一份都有內容。小份停在 0 號，表示它是空的。大份和中份停在同一塊，表示大份沒有比中份多出東西，讀中份就夠了。'),
                ('特大份要雙方都同意', '第四份是後來才加的。控制器要有這個能力（DA4S），主機也要先告訴控制器「我認得第四份」（ETDAS），它才算數。只有一方支援，就讀到大份為止。'),
                ('一塊一塊讀', '起點和長度都要剛好是整數塊，不然命令會失敗。超過最後一塊再往後讀，控制器仍然會給你資料，但那些內容沒有意義，不要存進檔案。')],
                '想要最完整的資料，就讀表頭，找到最後一份有內容的，從 1 號一路讀到它的最後一塊。'),
            'names': [('主機要求存的那一份紀錄 | Telemetry Host-Initiated log page，07h | 用 Get Log Page 命令讀', 'The log with the snapshot the host asked for | Telemetry Host-Initiated log page, 07h | Read with Get Log Page'),
                      ('控制器自己存的那一份紀錄 | Telemetry Controller-Initiated log page，08h | 用 Get Log Page 命令讀', 'The log with the snapshot the controller saved | Telemetry Controller-Initiated log page, 08h | Read with Get Log Page'),
                      ('小、中、大、特大 | Telemetry Data Area 1、2、3、4 | 大小由廠商決定，每次可能不同', 'Small, medium, large, extra large | Telemetry Data Area 1, 2, 3, 4 | The manufacturer decides the size; it may change every time'),
                      ('一塊 | Telemetry Data Block | 512 bytes；表頭是 0 號', 'One block | Telemetry Data Block | 512 bytes; the header is block 0'),
                      ('這一份停在幾號 | Data Area n Last Block | 最後那一塊也算在內', 'Where a part ends | Data Area n Last Block | The final block is included'),
                      ('控制器有沒有快照、有沒有第四份 | LPA 的 TS、DA4S | 在 Identify Controller 裡', 'Whether the controller has snapshots and a fourth part | TS and DA4S in LPA | In Identify Controller'),
                      ('主機說「我認得第四份」 | ETDAS | 用 Set Features 設定 Host Behavior Support', 'The host says it knows the fourth part | ETDAS | Set through the Host Behavior Support feature')],
        },
        'telemetry-capture': {
            'title': ('存一份，讀出來，確認是同一份', 'Take one, read it, and check that it is one'),
            'lead': ('主機要的那一份，由主機決定什麼時候存；控制器自己存的那一份，由控制器決定，主機等通知再去讀。讀的方法一樣：分段讀，前後核對編號。',
                     'The host decides when its own snapshot is taken; the controller decides when it saves one, and the host reads it after a notice. Both are read the same way: in pieces, with the number checked before and after.'),
            'headers': ('主機要做的事|作用|要小心什麼', 'What the host does|Effect|Watch out for'),
            'rows': [('要求存一份新的 | 舊的那份被蓋掉 | 只在第一次讀的時候要求，後面分段讀不要再要求', 'Ask for a new snapshot | The previous one is replaced | Ask only on the first read, not on the following pieces'),
                     ('限制存到哪一份 | 只要小份，就比較快 | 先看控制器支不支援這個選擇', 'Limit how much is saved | Less to read when only the small part is needed | Check first that the controller supports the choice'),
                     ('讀的時候保留通知 | 控制器知道還沒讀完 | 這不會擋住別人來讀', 'Keep the notice while reading | The controller knows reading is not finished | It does not stop others from reading'),
                     ('最後告訴控制器讀完了 | 「有新資料」的記號清掉 | 快照本身還在，不是刪除', 'Say that reading is finished | The “new data” mark is cleared | The snapshot stays; this does not delete it')],
            'caption': ('讀一份快照時，主機做的四件事', 'Four things the host does while reading a snapshot'),
            'example': ('開始讀的時候編號是 42，讀完再看變成 43。中間已經換成新的一份，手上的資料一半舊、一半新，要整批丟掉重讀。',
                        'The number is 42 at the start and 43 at the end. The snapshot was replaced in between, so the data is half old and half new; discard it and read again.'),
            'reading': ('看圖時先分清楚誰決定存快照：主機那一份是命令要來的，控制器那一份是它自己存、再發通知。通知只說「有新資料」，內容仍然要主機自己讀。',
                        'Find out first who decided to take the snapshot: the host’s was requested by a command, and the controller saves its own and then sends a notice. The notice only says that there is new data; the host still has to read it.'),
            'picture': torn_read,
            'course': ('讀到一半被換掉怎麼辦', [
                ('先決定要哪一份', '系統剛當掉，想留下現在的狀態，就由主機要求存一份，這種叫 host-initiated，放在編號（LID）07h 的紀錄。如果是控制器通知「我這裡有新資料」，就去讀它自己存的那一份，叫 controller-initiated，在 08h。兩份各有各的紀錄和編號，不要混著比。'),
                ('要求只下一次', '「存一份新的」（CTHID）是跟著讀紀錄的命令 Get Log Page 一起送的。第一次讀表頭時帶上這個要求，後面分段讀就不要再帶；每帶一次，快照就重拍一次，前面讀的全部作廢。控制器應該很快完成，因為使用者看到當機，往往馬上就重開機。'),
                ('前後各看一次編號', '看圖 3。快照每換一次，編號就加一；主機那一份的編號叫 THDGN，控制器那一份的叫 TCDGN。讀內容之前記下編號，讀完再讀一次表頭，兩個一樣，資料才是同一份。別的主機、別的控制器都可能在這段時間要求重拍，光看內容是看不出來的。'),
                ('控制器那一份，多看一個記號', '它有一個「有新資料」的記號（TCDA）。讀完要確認記號還在；如果不見了，表示別人已經先說「我讀完了」，控制器可能隨時換上新的一份。都對了，再由自己說讀完（把 RAE 設為 0 讀一次），把記號清掉。'),
                ('讀完不等於刪掉', '清掉記號之後，快照還在裝置裡，仍然可以再讀。在 2.3 以前的規格，記號沒亮代表只有表頭、沒有內容；2.4 改了，只代表「上次讀完之後沒有更新」。讀舊文件時要注意這一點。')],
                '編號前後一樣，才能把這批資料當成一份快照，存起來交給廠商。'),
            'names': [('要求存一份新的 | CTHID | 跟著 Get Log Page 一起送', 'Ask for a new snapshot | CTHID | Sent with Get Log Page'),
                      ('最多存到哪一份 | MCDA | 控制器用 MCDAS 說它支不支援', 'The largest part to save | MCDA | MCDAS says whether the controller supports it'),
                      ('快照的編號 | THDGN（主機要的）、TCDGN（控制器存的） | 到最大值之後從 0 重新開始', 'The number of the snapshot | THDGN (host), TCDGN (controller) | Starts again from 0 after the largest value'),
                      ('「有新資料」的記號 | TCDA | 斷電後仍然記得', 'The “new data” mark | TCDA | Kept across a power cycle'),
                      ('保留通知、告訴控制器讀完了 | RAE | 設為 1 是保留，設為 0 是讀完', 'Keep the notice, or say reading is finished | RAE | One keeps it; zero says finished'),
                      ('控制器發的通知 | Telemetry Log Changed | 要先用 Asynchronous Event Configuration 打開', 'The controller’s notice | Telemetry Log Changed | Enabled first through Asynchronous Event Configuration'),
                      ('當時的狀況代號 | Reason Identifier（RID） | 由廠商定義，用來分辨問題', 'A code for the situation | Reason Identifier (RID) | Defined by the manufacturer to tell problems apart')],
        },
    },
    'claims': {
        'TEL-MODEL': ('紀錄的 0 號區塊是表頭，每塊 512 bytes。每一份資料（Data Area）都從 1 號區塊開始，所以大份包含小份，不是接在小份後面。Last Block 是最後一塊的編號，那一塊也算在內。內容的格式和大小由廠商決定。',
                      'Block 0 is the header, and every block is 512 bytes. Every Data Area starts at block 1, so a larger area contains the smaller ones instead of following them. Last Block is the number of the final block, which is included. The manufacturer defines the format and size of the contents.'),
        'TEL-CREATE': ('讀主機那一份紀錄（07h）時，把 CTHID 設為 1，控制器就存一份新的；設為 0 就不更新。MCDA 限制最多存到哪一份，也可以交給控制器決定；它只在控制器支援（MCDAS＝1）而且 CTHID＝1 時有效，否則會被忽略。',
                       'When reading the host’s log (07h), CTHID set to one makes the controller take a new snapshot; zero leaves it unchanged. MCDA limits the largest area to create, or leaves it to the controller. It applies only when the controller supports it (MCDAS is one) and CTHID is one; otherwise it is ignored.'),
        'TEL-DA4': ('控制器在 LPA 裡說它有沒有快照（TS）、有沒有第四份（DA4S）；主機要在 Host Behavior Support 裡把 ETDAS 設為 1，表示它認得第四份。兩邊都成立，第四份才算數。存第四份時，第三份也必須有內容。',
                    'The controller states in LPA whether it supports Telemetry (TS) and the fourth area (DA4S); the host sets ETDAS to one in Host Behavior Support to say that it knows the fourth area. Area 4 counts only when both are true, and creating it also requires a populated Area 3.'),
        'TEL-ALIGN': ('讀這兩種紀錄時，起點和長度都必須是 512 bytes 的倍數，否則控制器回報 Invalid Field in Command。要求的區塊，控制器都會回傳；但超過最後一份資料之後的內容，規格沒有定義。',
                      'For both logs, the offset and the length must be multiples of 512 bytes, or the command fails with Invalid Field in Command. The controller returns every block requested, but data beyond the last applicable area is undefined.'),
        'TEL-CONSISTENCY': ('主機先讀表頭記下編號，讀內容時把 RAE 設為 1，讀完再讀一次表頭比對。編號不同，就要整份重讀。控制器那一份（08h）還要確認 TCDA 沒有被別人清掉，最後用 RAE＝0 讀任何一段，表示讀完了。編號只有 8 個 bit，到最大值之後回到 0。',
                            'The host reads the header and notes the number, reads the contents with RAE set to one, then reads the header again. A different number means reading everything again. For the controller’s log (08h) it also checks that nobody has cleared TCDA, and finally reads any portion with RAE set to zero to say that it has finished. The number has eight bits and wraps to zero.'),
        'TEL-TCDA': ('在 2.4 版，TCDA＝0 表示上次讀完（RAE＝0 而且成功）之後沒有更新。第一次存快照之前，也讀得到表頭；存過之後，即使 TCDA＝0，讀到的仍然是表頭加上目前保存的內容。2.3 版以前「0 表示只有表頭」的說法不再適用。',
                     'In revision 2.4, TCDA equal to zero means no update since the last successful read with RAE set to zero. The header can be read before the first capture; after a capture, both the header and the saved state are returned even when TCDA is zero. The meaning in revision 2.3 and earlier, that zero means header only, no longer applies.'),
        'TEL-PERSIST': ('主機那一份（07h）會一直不變，直到主機再要求一次、更新韌體（Firmware Commit），或斷電後重新上電。控制器那一份（08h）的前三份資料，任何重設之後都還在；第四份在控制器重設之後可能還在，也可能不在。TCDA 和它的編號在斷電和重設之後都會保留。',
                        'The host’s snapshot (07h) stays unchanged until the host asks again, a Firmware Commit is processed, or a power-on reset occurs. In the controller’s log (08h), Areas 1 to 3 survive every reset; Area 4 may survive a Controller Level Reset. TCDA and its number survive power cycles and resets.'),
        'TEL-EVENT': ('主機要先打開 Telemetry 的通知（Asynchronous Event Configuration 的 TLN）。之後控制器有新資料，就用 Telemetry Log Changed 事件通知；也可以讀任一份紀錄的 TCDA 得知。8.1.30 節寫的參考章節 5.2.30.1.5 有誤，這項設定在同一版的 5.2.30.1.6。',
                      'The host first enables Telemetry notices (TLN in Asynchronous Event Configuration). The controller then reports new data with a Telemetry Log Changed event; TCDA in either log shows it as well. Section 8.1.30 refers to 5.2.30.1.5, but in this revision the feature is described in 5.2.30.1.6.'),
    },
    'questions': {
        '1': ('小份停在 3 號區塊，中份停在 7 號。讀中份的時候，小份要不要另外再讀一次？', 'The small part ends at block 3 and the medium part at block 7. When you read the medium part, do you also have to read the small one?',
              '不用。兩份都從 1 號開始，中份是 1 到 7 號，前 3 塊就是小份。表頭是 0 號，要另外讀。', 'No. Both start at block 1; the medium part is blocks 1 to 7, and its first three blocks are the small part. The header is block 0 and is read separately.'),
        '2': ('快照已經全部讀完了，為什麼還要再讀一次表頭？', 'All of the snapshot has been read. Why read the header once more?',
              '要確定中間沒有被換掉。編號一樣，前後讀到的才是同一份；變了就要重讀。控制器自己存的那一份，還要看「有新資料」的記號有沒有被別人清掉。', 'To be sure that it was not replaced in between. If the number is the same, the pieces belong to one snapshot; if not, read it again. For the controller’s own snapshot, also check that nobody else has cleared the “new data” mark.'),
    },
}
