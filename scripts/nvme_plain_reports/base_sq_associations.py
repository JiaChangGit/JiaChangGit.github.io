"""SQ Associations in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def two_lanes(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('兩個服務各走各的佇列', 'Two services, each with its own queues')
    caption = t('圖 1　兩個服務各走各的佇列。①主機先查清楚資料在哪一組，②建立佇列時說好它給哪一組用，③之後照著送。虛線是送錯的情形：規格沒有要求控制器擋下來，但可預測的速度可能就沒了。',
                'Figure 1. Two services, each with its own queues. The host finds out which group holds the data ①, says at queue creation which group the queue serves ②, and then sends commands accordingly ③. The dashed arrow is a mistake: the specification does not require the controller to reject it, but predictable speed may be lost.')
    out = []
    for x, service, queues, group, role in ((6, t('線上訂單', 'Orders'), t('佇列 3、4', 'Queues 3 and 4'), t('第 7 組', 'Group 7'), 'success'),
                                            (244, t('夜間備份', 'Backup'), t('佇列 5', 'Queue 5'), t('第 9 組', 'Group 9'), 'object')):
        c = x + 85
        out += [rect(x, 10, 170, 60, 'command'), text(c, 36, service, size=16, weight=700), text(c, 57, t('① 資料在', '① data in ') + group, size=13),
                rect(x, 132, 170, 60, role), text(c, 158, queues, size=16, weight=700), text(c, 179, t('② 說好給', '② serves ') + group + t('用', ''), size=13),
                rect(x, 254, 170, 60, role), text(c, 280, group, size=16, weight=700), text(c, 301, t('SSD 裡分開的空間', 'separate space in the SSD'), size=13),
                line([(c, 70), (c, 132)]), line([(c, 192), (c, 254)]), text(c + 8, 106, '③', size=14, anchor='start', weight=700)]
    out += [line([(260, 70), (260, 96), (150, 96), (150, 132)], True), text(210, 118, t('送錯', 'wrong'), size=13)]
    return figure(title, caption, out, 326)


def windows():
    out = []
    for i, (name, role) in enumerate([('速度穩定', 'success'), ('整理', 'decision'), ('速度穩定', 'success'), ('整理', 'decision')]):
        x, w = (6, 122, 210, 326)[i], (110, 82, 110, 88)[i]
        out += [rect(x, 20, w, 50, role), text(x + w / 2, 50, name, size=14, weight=700)]
    out.append(text(6, 96, '時間 →', size=13, anchor='start'))
    return figure('可預測延遲模式的兩種時段', '圖 2　可預測延遲模式有兩種時段輪流出現。裝置可以把背景工作留到「整理」的時段做，所以「速度穩定」的時段裡讀寫時間才算得準；主機也要遵守讀寫量的限制。', out, 108)


def lookup():
    return figure('從 namespace 找到該用哪條佇列', '圖 3　從 namespace 找到該用哪條佇列。中間一定要經過「第幾組」；清單上的順序、namespace 編號、組號是三種不同的數字。', [
        rect(6, 20, 118, 64, 'command'), text(65, 46, 'namespace 21', size=14, weight=700), text(65, 67, '讀它的說明', size=12),
        line([(124, 52), (151, 52)]),
        rect(151, 20, 118, 64, 'decision'), text(210, 46, '第 9 組', size=14, weight=700), text(210, 67, '說明裡寫的組號', size=12),
        line([(269, 52), (296, 52)]),
        rect(296, 20, 118, 64, 'success'), text(355, 46, '佇列 5', size=14, weight=700), text(355, 67, '建立時說給第 9 組', size=12)], 100)


REPORT = {
    'id': 'base-sq-associations',
    'summary': '一顆 SSD 給好幾個服務共用時，先告訴控制器哪條佇列給哪一組資料用，速度比較穩定。',
    'intro': ('一顆大容量 SSD 給兩個服務共用：線上訂單怕慢，夜間備份一次寫一大堆。備份一開始，訂單就跟著變慢。有些 SSD 可以把內部分成幾組，組和組之間互不影響。SQ Associations 讓主機在建立命令佇列時多說一句「這條佇列只送第幾組的命令」，控制器就能事先安排，讓速度更穩定。',
              'Two services share one large SSD: online orders, which must not be slow, and a nightly backup that writes a lot. When the backup starts, orders slow down. Some SSDs can divide their inside into groups that do not affect each other. With SQ Associations the host adds one remark when it creates a command queue, namely which group this queue serves, so that the controller can plan ahead and keep the speed steady.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('它是提示，不是門鎖', '主機告訴控制器哪條佇列給哪一組用。送錯了不一定會被擋下，但穩定的速度可能就沒了。',
              'A hint, not a lock', 'The host says which queue serves which group. A wrong command is not necessarily rejected, but the steady speed may be lost.'),
             ('先查清楚誰在哪一組', '每個 namespace（一塊格式化好的儲存空間）屬於哪一組，要問過裝置才知道。',
              'Find out who is in which group', 'Which group a namespace (one formatted storage space) belongs to must be asked of the device.'),
             ('建立佇列時說一次', '組號在建立佇列時就填好。之後主機要記得把命令送進對的佇列。',
              'Say it once, at creation', 'The group is given when the queue is created. After that the host has to send each command to the right queue.')],
    'why_heading': ('兩個服務怎麼分開走', 'How two services are kept apart'),
    'why': [('圖 1 的主機①先問出訂單的資料在第 7 組、備份的在第 9 組，②建立佇列時說好 3 號和 4 號給第 7 組、5 號給第 9 組，③之後訂單的命令只走 3 號和 4 號，備份的只走 5 號。',
             'In Figure 1 the host learns that the orders are in group 7 and the backup in group 9 ①, creates queues 3 and 4 for group 7 and queue 5 for group 9 ②, and from then on sends order commands only through queues 3 and 4 and backup commands only through queue 5 ③.'),
            ('這個功能只有在「可預測延遲模式」打開時才有意義。那個模式不靠它也能運作，它只是讓控制器多知道一點，做得更好。',
             'This only helps while Predictable Latency Mode is enabled. That mode works without it; the hint just lets the controller do better.')],
    'picture': two_lanes,
    'modules': {
        'sqa-model': {
            'title': ('把佇列的用途先講清楚', 'Saying what a queue is for'),
            'lead': ('控制器收到命令時，只看得到它從哪條佇列來。主機事先說好每條佇列給哪一組用，控制器就能提早安排資源。',
                     'When a command arrives, the controller sees which queue it comes from. If the host has said which group each queue serves, the controller can arrange its resources in advance.'),
            'headers': ('名詞|是什麼|打個比方', 'Name|What it is|Like'),
            'rows': [('提交佇列 | 主機放命令的地方，可以有很多條 | 排隊的隊伍', 'Submission queue | Where the host puts commands; there can be many | A line of people waiting'),
                     ('組（NVM Set） | SSD 裡分開的一塊；打開可預測延遲模式後，組和組互不影響速度 | 不同的廚房', 'Group (NVM Set) | A separate part of the SSD; with Predictable Latency Mode enabled, groups do not affect each other’s speed | Separate kitchens'),
                     ('關聯 | 說好這條佇列只送某一組的命令 | 隊伍前面掛的牌子', 'Association | The agreement that a queue carries commands for one group | The sign in front of the line')],
            'caption': ('三個名詞', 'Three names'),
            'example': ('第 7 組放訂單用的兩個 namespace，第 9 組放備份用的一個。主機開三條佇列：兩條掛第 7 組的牌子，一條掛第 9 組的。同一組可以有很多條佇列，一條佇列只能掛一個牌子。',
                        'Group 7 holds two namespaces for orders and group 9 one for the backup. The host opens three queues: two marked for group 7 and one for group 9. A group may have several queues, but a queue has only one mark.'),
            'reading': ('先找出佇列、組、namespace 三種東西，再看它們之間的線代表什麼：屬於、關聯，還是送命令。', 'Find queues, groups, and namespaces first, then see what each line means: membership, association, or a command being sent.'),
            'course': ('為什麼控制器需要這句話', [
                ('平常佇列沒有分工', '主機可以開很多條提交佇列（SQ），通常一個處理器核心一條，什麼命令都往裡面送。控制器拿到一條佇列，猜不出下一個命令要找哪一組。'),
                ('說好之後，可以提早準備', '主機說明 3 號佇列只送第 7 組的命令，控制器就能把那一組的資源和這條佇列放在一起安排。組在規格裡叫 NVM Set。至於怎麼安排，規格沒有規定。'),
                ('它是選用的', '裝置可以不支援；主機也可以不用。可預測延遲模式沒有它一樣能運作。')],
                '記住一句話：這是主機給控制器的提示，不是存取權限。'),
            'names': [('這個功能 | SQ Associations | Base 2.4 第 8.1.28 節', 'This feature | SQ Associations | Section 8.1.28 of Base 2.4'),
                      ('提交佇列 | Submission Queue（SQ） | 放命令', 'Submission queue | Submission Queue (SQ) | Holds commands'),
                      ('組 | NVM Set | 每組有自己的編號', 'Group | NVM Set | Each has its own number')],
        },
        'sqa-support': {
            'title': ('裝置支不支援，現在有沒有打開', 'Supported, and switched on'),
            'lead': ('「支援」和「現在正在穩定的時段」是兩回事。裝置說支援，只代表有這個能力。',
                     'Being supported and being in a steady period right now are different things. Support only means that the device is able to do it.'),
            'headers': ('要確認什麼|為什麼|只看它夠不夠', 'What to check|Why|Is it enough'),
            'rows': [('三種能力都有：佇列關聯、分組、可預測延遲 | 少一種就用不了 | 不夠，只代表做得到', 'All three abilities: association, groups, predictable latency | One missing makes it unusable | No, it only means possible'),
                     ('那一組已經打開可預測延遲模式 | 模式要一組一組打開 | 不夠，還有不穩定的時段', 'The mode is on for that group | It is switched on per group | No, there are unsteady periods'),
                     ('現在在速度穩定的時段 | 整理的時段裡不保證 | 還要遵守讀寫量的限制', 'The steady period is active | Nothing is promised while the device tidies up | The host must also keep to its limits')],
            'caption': ('從支援到真的穩定', 'From support to steady speed'),
            'example': ('裝置說三種能力都有，主機也建好了關聯，但這一組正在整理的時段。這時送出的讀取，可能比平常慢。這不是故障。',
                        'The device has all three abilities and the host has created the association, but the group is in its tidying period. A read sent now may be slower than usual. Nothing is broken.'),
            'reading': ('先看能力，再看模式有沒有打開，最後看現在是哪一種時段。三件事在不同的地方。', 'Look at the ability first, then whether the mode is on, and then at the current period. They are found in different places.'),
            'picture': windows,
            'course': ('從「做得到」到「現在真的穩定」', [
                ('三種能力一起看', '支援佇列關聯的控制器，規格要求它同時支援分組和可預測延遲模式。控制器的自我介紹（Identify Controller）裡，CTRATT 這一欄各有一個記號：SQA、NSETS、PLM，三個都要亮。'),
                ('穩定的速度是輪流出現的', '看圖 2。快閃記憶體需要定期整理，整理時速度就不穩。可預測延遲模式分成兩種時段：整理可以留到其中一種（NDWIN）做，另一種（DTWIN）的速度就能說得準。'),
                ('主機也要守規則', '穩定時段裡，讀多少、寫多少、待多久都有上限。超過了，裝置可能自己切換到整理的時段。偶爾發生緊急狀況時，也會切換。'),
                ('保證的範圍只到 SSD 裡面', '穩定指的是裝置內部，不包括 PCIe 或網路這一段路。所以在主機量到的時間，仍然可能有起伏。')],
                '支援不等於打開，打開不等於現在就是穩定的時段。'),
            'names': [('三種能力 | CTRATT 的 SQA、NSETS、PLM | 在 Identify Controller 裡', 'The three abilities | SQA, NSETS, PLM in CTRATT | In Identify Controller'),
                      ('可預測延遲模式 | Predictable Latency Mode | 用 Set Features 一組一組打開', 'The steady mode | Predictable Latency Mode | Switched on per group with Set Features'),
                      ('速度穩定的時段 | Deterministic Window（DTWIN） | 有讀寫量和時間的上限', 'The steady period | Deterministic Window (DTWIN) | Limited in reads, writes, and time'),
                      ('整理的時段 | Non-Deterministic Window（NDWIN） | 做背景工作', 'The tidying period | Non-Deterministic Window (NDWIN) | Background work')],
        },
        'sqa-inventory': {
            'title': ('先查誰在哪一組', 'Finding out who is in which group'),
            'lead': ('主機要問兩件事：裝置有哪些組，每個 namespace 屬於哪一組。問完記成一張對照表，後面都靠它。',
                     'The host asks two things: which groups the device has, and which group each namespace belongs to. The answers form a table that everything else depends on.'),
            'headers': ('問什麼|得到什麼|容易弄錯的地方', 'Question|Answer|Easy to get wrong'),
            'rows': [('有哪些組 | 一份清單，每項寫著組號 | 清單的第 1 項不等於第 1 組', 'Which groups exist | A list with a number in every item | Item 1 of the list is not group 1'),
                     ('這個 namespace 在哪一組 | 它的說明裡寫的組號 | namespace 編號和組號無關', 'Which group is this namespace in | The group number in its description | The namespace number is unrelated'),
                     ('沒有啟用的 namespace | 內容全是 0 | 0 不代表第 0 組', 'A namespace that is not active | All zeros | Zero does not mean group 0')],
            'caption': ('兩個問題，和一個陷阱', 'Two questions and one trap'),
            'example': ('清單有兩項，寫的組號是 7 和 9。查 namespace 11 和 12，都在第 7 組；查 21，在第 9 組。對照表就記這三筆，不要記「第 0 項、第 1 項」。',
                        'The list has two items, with the group numbers 7 and 9. Namespaces 11 and 12 turn out to be in group 7, and 21 in group 9. Keep these three facts in the table, not “item 0, item 1”.'),
            'reading': ('清單裡的每一項先找組號，再看那一組的其他資料。', 'In every item of the list, find the group number first, then the other facts about the group.'),
            'picture': lookup,
            'course': ('做出對照表', [
                ('先拿到組的清單', '控制器回傳一份清單（NVM Set List），每一項是一組的資料，開頭是組號（NSETID）。組號不一定從 1 開始，也不一定連續，所以要用寫在裡面的數字。'),
                ('再逐一問 namespace', '每個使用中的 namespace，說明裡都有它所屬的組號（NVMSETID）。沒有啟用的 namespace 會回傳全部是 0 的內容，不能當成有效的答案。'),
                ('留著對照表', '看圖 3。之後每送一個命令，都是從 namespace 找到組號，再從組號找到佇列。中間少了組號這一步，就會送錯。')],
                '用裝置回答的組號，不要用清單的順序或 namespace 編號代替。'),
            'names': [('組的清單 | NVM Set List | 用 Identify 讀，CNS＝04h', 'List of groups | NVM Set List | Read with Identify, CNS 04h'),
                      ('組號 | NVM Set Identifier | 清單裡叫 NSETID，namespace 說明裡叫 NVMSETID', 'Group number | NVM Set Identifier | NSETID in the list, NVMSETID in the namespace data'),
                      ('清單有幾項 | NUMENT | 0 表示沒有', 'Items in the list | NUMENT | Zero means none')],
        },
        'sqa-create': {
            'title': ('建立佇列時，順便說給哪一組用', 'Naming the group when a queue is created'),
            'lead': ('建立一條提交佇列時，要填的東西裡有兩個編號最容易混：一個是給哪一組用，一個是完成的結果送到哪條完成佇列。',
                     'Among the values given when a submission queue is created, two numbers are easily confused: the group it serves, and the completion queue that receives its results.'),
            'headers': ('組號填什麼|結果|意思', 'Group number|Result|Meaning'),
            'rows': [('清單上有的組號 | 建立成功 | 這條佇列給那一組用', 'A number in the list | The queue is created | It serves that group'),
                     ('0 | 建立成功 | 沒有說給哪一組，不是「全部都可以」', 'Zero | The queue is created | No group was named; it does not mean all groups'),
                     ('清單上沒有的數字 | 裝置支援這功能時，命令被拒絕 | 填錯了，查對照表', 'A number not in the list | Rejected when the feature is supported | A mistake; look at the table')],
            'caption': ('組號填不同的值會怎樣', 'What different group numbers do'),
            'example': ('要建立 3 號佇列給第 7 組，完成結果送到 2 號完成佇列。組號那一格填 7，完成佇列那一格填 2。兩條提交佇列可以共用同一條完成佇列，但各有各的組號。',
                        'Queue 3 is to serve group 7, with its results in completion queue 2. The group field holds 7 and the completion queue field holds 2. Two submission queues may share a completion queue, and each still has its own group.'),
            'reading': ('欄位表裡先找組號，再找完成佇列的編號，確認自己沒有把兩個看成同一個。', 'In the field tables, find the group number and then the completion queue number, and make sure not to mix them up.'),
            'course': ('把組號放進建立佇列的命令', [
                ('先有完成佇列', '提交佇列建立時就要說結果送到哪裡，所以完成佇列（CQ）要先建好，再把它的編號填進 CQID。好幾條提交佇列可以共用一條完成佇列。'),
                ('填上組號', '從對照表找到組號，填進命令的 NVMSETID。之後不能單獨修改；想換組，就得刪掉佇列重建。'),
                ('0 是「沒說」', '填 0，或裝置根本不支援這個功能，這條佇列就沒有和任何一組關聯，控制器也得不到提示。'),
                ('填錯會被擋', '裝置支援時，填了清單上沒有的組號，命令會被拒絕，佇列不會建立。這和之後把命令送錯佇列不同，那種錯不一定會被發現。')],
                '關聯只在建立佇列的那一刻說一次，填之前先對照清單。'),
            'names': [('建立提交佇列 | Create I/O Submission Queue | 也可以在網路連線時用 Connect 命令指定', 'Create a submission queue | Create I/O Submission Queue | Over a network, the Connect command can name the group'),
                      ('給哪一組用 | CDW12 的 NVMSETID | 0 是沒有特定一組', 'The group it serves | NVMSETID in CDW12 | Zero names no specific group'),
                      ('結果送到哪條完成佇列 | CDW11 的 CQID | 和組號無關', 'The completion queue | CQID in CDW11 | Unrelated to the group'),
                      ('佇列編號、長度 | CDW10 的 QID、QSIZE | 長度從 0 算起，64 格要填 63', 'Queue number and size | QID and QSIZE in CDW10 | The size counts from zero; 64 entries is 63'),
                      ('自己算的例子 | CDW10=003F0003h、CDW11=00020001h、CDW12=00000007h | 64 格的 3 號佇列，結果送 2 號，給第 7 組', 'A worked example | CDW10=003F0003h, CDW11=00020001h, CDW12=00000007h | Queue 3 with 64 entries, results to queue 2, group 7')],
        },
        'sqa-routing': {
            'title': ('之後每個命令都要送對佇列', 'Every command goes to the right queue'),
            'lead': ('建好關聯只是開始。主機每送一個命令，都要看它的 namespace 在哪一組，再選掛著那一組牌子的佇列。',
                     'Creating the association is only the start. For every command the host looks at the group of its namespace and picks a queue marked for that group.'),
            'headers': ('命令要找哪個 namespace|它在哪一組|可以走哪條佇列', 'Namespace of the command|Its group|Queues it may use'),
            'rows': [('11 | 第 7 組 | 3 號或 4 號', '11 | Group 7 | 3 or 4'), ('12 | 第 7 組 | 3 號或 4 號', '12 | Group 7 | 3 or 4'), ('21 | 第 9 組 | 只有 5 號', '21 | Group 9 | Only 5')],
            'caption': ('照著圖 1 分流', 'Choosing the queue as in Figure 1'),
            'example': ('namespace 21 的讀取命令送進了 3 號佇列，也成功讀到資料。這仍然是送錯：3 號說好給第 7 組。資料沒錯，但兩組的速度可能都受影響。',
                        'A read for namespace 21 went into queue 3 and returned its data. It was still sent to the wrong queue, because queue 3 serves group 7. The data is right, but the speed of both groups may suffer.'),
            'reading': ('先把本節和建立佇列的錯誤分開：建立時填錯組號會被拒絕，之後送錯佇列不一定會有錯誤。', 'Keep this apart from errors at creation: a wrong group number is rejected there, while a command in the wrong queue does not necessarily fail.'),
            'course': ('照對照表分流', [
                ('兩個條件都要做到', '規格說，要得到好處，主機必須讓每條讀寫用的佇列都和某一組關聯，而且只送那一組的命令。做一半沒有用。'),
                ('同一組可以選任一條', '第 7 組有兩條佇列，走哪一條都可以，例如讓不同的處理器核心各用一條。'),
                ('共用完成佇列不影響', '三條佇列的結果都送到同一條完成佇列，也不會改變各自的組號。選佇列時只看組號。'),
                ('送錯不會有人提醒', '規格沒有要求控制器拒絕送錯的命令，只說可能影響可預測的速度。所以主機的驅動程式要自己檢查，不能靠錯誤碼。')],
                '命令成功不代表送對了佇列，要拿對照表檢查。'),
            'names': [('命令要找哪個 namespace | NSID | 每個讀寫命令都有', 'Namespace of the command | NSID | In every read and write'),
                      ('走不同的佇列 | 每條 SQ 各自的 NVMSETID | 建立時決定', 'The queue to use | The NVMSETID of each SQ | Fixed at creation')],
        },
    },
    'claims': {
        'MODEL': ('主機在建立讀寫用的提交佇列時，可以說明它和哪個 NVM Set 關聯，讓控制器在可預測延遲模式（Predictable Latency Mode）下表現更好。這是選用的能力，那個模式不依賴它。',
                  'When creating an I/O Submission Queue, the host can associate it with an NVM Set as a hint that helps the controller in Predictable Latency Mode. The capability is optional, and that mode does not depend on it.'),
        'SUPPORT': ('支援 SQ Associations 的控制器，必須在 CTRATT 同時表示支援 SQ Associations、NVM Sets 和 Predictable Latency Mode。這些記號只表示有能力，不表示每一組都已經打開模式，也不表示現在就是速度穩定的時段。',
                    'A controller that supports SQ Associations must indicate support for SQ Associations, NVM Sets, and Predictable Latency Mode in CTRATT. These marks show an ability; they do not say that the mode is enabled for every set or that a steady window is active now.'),
        'SUPPORT-2': ('可預測延遲模式有兩種時段：DTWIN 裡讀寫時間可以預測，NDWIN 裡不行。要留在 DTWIN，主機必須遵守讀寫量和時間的限制；佇列的提示不會取消這些條件。',
                      'Predictable Latency Mode has two windows: latency is deterministic in DTWIN and not in NDWIN. To stay in DTWIN the host must keep to limits on reads, writes, and time; the queue hint does not remove these conditions.'),
        'INVENTORY': ('主機需要兩份資料：NVM Set List 說明控制器可以用哪些組，Identify Namespace 說明一個 namespace 屬於哪一組。清單中的順序、組號（NVM Set Identifier）、namespace 編號（NSID）是三種不同的數字，不能互相代替。',
                      'The host needs two pieces of data: the NVM Set List shows the sets the controller can access, and Identify Namespace shows the set of a namespace. The position in the list, the NVM Set Identifier, and the NSID are three different numbers.'),
        'INVENTORY-2': ('用 CNS＝08h 查一個使用中的 namespace，回傳資料的 bytes 11:10 是它的組號（NVMSETID）。沒有啟用的 namespace 會回傳全部是 0 的資料，不能當成有效的歸屬。',
                        'Identify with CNS 08h for an active namespace returns its set in bytes 11:10 (NVMSETID). An inactive namespace returns all zeros, which is not a valid membership.'),
        'CREATE': ('Create I/O Submission Queue 的 CDW12（NVMSETID）說明佇列和哪一組關聯，CDW11（CQID）說明結果送到哪條完成佇列，兩個用途不同。NVMSETID 是 0，或裝置不支援 SQ Associations，就沒有特定的關聯。裝置支援時，填了清單上沒有的非零組號，命令必須以 Invalid Field in Command 中止。',
                   'In Create I/O Submission Queue, CDW12 (NVMSETID) names the associated set and CDW11 (CQID) the completion queue; they serve different purposes. With NVMSETID zero, or without support for SQ Associations, there is no specific association. When supported, a nonzero number that is not in the list must end with Invalid Field in Command.'),
        'CREATE-2': ('在 PCIe 上，好幾條提交佇列可以使用同一條完成佇列。共用完成佇列，不會改變各條提交佇列和哪一組關聯。',
                     'Over PCIe, several submission queues may use one completion queue. Sharing it does not change the set each submission queue is associated with.'),
        'ROUTING': ('要得到好處，主機必須讓每條讀寫用的提交佇列和某個 NVM Set 關聯，而且只把命令送進和它的 namespace 同一組的佇列。沒有照做，可能影響可預測的延遲。這一節沒有要求控制器拒絕送錯的命令，所以它不是存取保護。',
                    'To benefit, the host must associate every I/O Submission Queue with an NVM Set and send each command only to a queue of the set that holds its namespace. Not doing so may affect predictable latency. This section does not require the controller to reject such commands, so it is not an access protection.'),
    },
    'questions': {
        'sqa-support': ('裝置說三種能力都有，能不能保證下一次讀取多快完成？', 'The device has all three abilities. Does that guarantee how fast the next read is?',
                        '不能。那只表示做得到。還要那一組打開了模式、現在在速度穩定的時段、主機也沒有超過讀寫量。而且保證的範圍不包括 PCIe 這段路。', 'No. It only means that it is possible. The mode must be on for that group, the steady window must be active, and the host must be within its limits. The promise also does not cover the PCIe link.'),
        'sqa-list': ('清單的第 1 項寫著組號 9。建立佇列時要填 1 還是 9？', 'Item 1 of the list says group 9. Do you enter 1 or 9 when creating the queue?',
                     '填 9。1 只是它在清單裡的順序。', 'Enter 9. One is only its position in the list.'),
        'sqa-route': ('3 號和 5 號佇列的結果都送到同一條完成佇列。第 9 組的命令可以隨便選一條嗎？', 'Queues 3 and 5 share a completion queue. May a command for group 9 use either?',
                      '不行，要選建立時說給第 9 組的 5 號。共用完成佇列，只代表結果送到同一個地方。', 'No. Use queue 5, which was created for group 9. Sharing a completion queue only means that results arrive at the same place.'),
        'sqa-zero': ('建立佇列時組號填 0，是不是表示所有組都可以用？', 'Does group number 0 mean that the queue serves all groups?',
                     '不是。0 表示沒有說給哪一組用，控制器得不到任何提示。', 'No. Zero means that no group was named, and the controller gets no hint.'),
        'sqa-errors': ('命令送錯佇列，但是成功完成了。這樣算對嗎？', 'A command went to the wrong queue but completed successfully. Is that all right?',
                       '不算。資料是對的，但速度可能不再穩定，而且規格沒有要求控制器回報錯誤。建立佇列時填錯組號才一定會被拒絕。', 'No. The data is right, but the speed may no longer be steady, and the specification does not require an error. Only a wrong group number at queue creation is certain to be rejected.'),
    },
}
