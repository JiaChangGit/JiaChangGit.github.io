"""Namespace management in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def life(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('一個 namespace 的三種狀態', 'The three states of a namespace')
    caption = t('圖 1　一個 namespace 的三種狀態。做完①還不能讀寫，要到②附加之後才可以。虛線是跳過③直接刪除：做得到，但規格建議先卸下。',
                'Figure 1. The three states of a namespace. It cannot be used after ① alone; only attaching it in ② makes that possible. The dashed arrow deletes it without ③, which works, though the specification recommends detaching first.')
    boxes = [(t('不存在', 'Does not exist'), t('空間還沒有分出來', 'no space set aside'), 'object'), (t('存在，但沒有人看得到', 'Exists, but nobody sees it'), t('有編號，空間也分好了', 'has a number and its space'), 'decision'),
             (t('控制器看得到，可以讀寫', 'Visible to a controller, usable'), t('主機看到一顆磁碟', 'the host sees a disk'), 'success')]
    out = []
    for i, (name, note, role) in enumerate(boxes):
        y = 10 + i * 144
        out += [rect(6, y, 330, 62, role), text(171, y + 27, name, size=16, weight=700), text(171, y + 49, note, size=13)]
    for i, (down, up) in enumerate([(t('① 建立', '① Create'), t('④ 刪除', '④ Delete')), (t('② 附加', '② Attach'), t('③ 卸下', '③ Detach'))]):
        y = 72 + i * 144
        out += [line([(80, y), (80, y + 82)]), text(90, y + 46, down, size=15, anchor='start', weight=700),
                line([(230, y + 82), (230, y)]), text(240, y + 46, up, size=15, anchor='start', weight=700)]
    out += [line([(336, 330), (372, 330), (372, 40), (336, 40)], True), text(366, 118, t('直接刪除', 'delete'), size=13, anchor='end')]
    return figure(title, caption, out, 372)


def three_sizes():
    out = []
    for i, (name, width, role) in enumerate([('大小：主機可以用的位址', 400, 'object'), ('容量：最多能占用', 300, 'decision'), ('已占用', 170, 'success')]):
        y = 10 + i * 54
        out += [rect(6, y, width, 42, role), text(18, y + 27, name, size=14, anchor='start', weight=700)]
    return figure('大小、容量、已占用', '圖 2　三個數字由大到小：大小、容量、已占用，都用區塊數來算。沒有精簡配置時，前兩個一定相等。', out, 172)


def per_controller():
    return figure('同一個 namespace，對每個控制器分開看', '圖 3　7 號 namespace 附加到 3 號和 5 號控制器，之後只從 3 號卸下。它還在，5 號照常使用，3 號就看不到了。', [
        rect(130, 10, 160, 50, 'command'), text(210, 41, 'namespace 7', size=16, weight=700),
        line([(150, 60), (90, 60), (90, 108)], True, tip=False), text(82, 88, '已卸下', size=13, anchor='end'),
        line([(270, 60), (330, 60), (330, 108)]), text(338, 88, '附加著', size=13, anchor='start'),
        rect(6, 108, 170, 56), text(91, 132, '控制器 3', size=15, weight=700), text(91, 152, '看不到它', size=13),
        rect(244, 108, 170, 56, 'success'), text(329, 132, '控制器 5', size=15, weight=700), text(329, 152, '可以讀寫', size=13)], 176)


REPORT = {
    'id': 'base-namespace-management',
    'summary': '把一顆 SSD 切成幾塊、指定誰看得到、刪掉重來：建立、附加、卸下、刪除各做什麼。',
    'intro': ('一顆大容量 SSD 要給兩個部門各用一塊，彼此看不到對方的資料。在 NVMe 裡，這樣的一塊叫 namespace，作業系統通常把它顯示成一顆磁碟。管理員先從空間裡建立一個 namespace，再指定哪個控制器看得到它。這篇講的就是這幾個動作，以及做錯順序時會發生什麼。',
              'A large SSD should serve two departments, each with its own part and unable to see the other’s data. In NVMe such a part is a namespace, which an operating system usually shows as a disk. The administrator first creates a namespace from the free space and then decides which controller can see it. This report explains these actions and what happens when their order is wrong.'),
    'terms': {'CSS': ('Command Sets Supported；I/O Command Set Selected', '在 CAP 裡是支援哪幾種命令集，在 CC 裡是選用哪一種', 'in CAP: the command sets supported; in CC: the one selected'),
              'SEL': ('Select', '在這兩個命令裡，用來選動作：建立、刪除、恢復，或附加、卸下', 'in these two commands it selects the action: create, delete, restore, or attach, detach')},
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('建立和附加是兩個動作', '建立（create）只是把空間分出來、給它編號。附加（attach）之後，控制器才看得到，主機才能讀寫。',
              'Creating and attaching are separate', 'Creating sets space aside and assigns a number. Only after attaching can a controller see it and the host use it.'),
             ('大小有三種', '主機可以用的位址、最多能占用的空間、現在占了多少，是三個數字，不要混用。',
              'There are three sizes', 'What can be addressed, what can be occupied at most, and what is occupied now are three different numbers.'),
             ('收到通知，要重新查清單', '通知只說「有變動」。現在有哪些 namespace，要再問一次裝置才知道。',
              'After a notice, read the list again', 'A notice only says that something changed. Ask the device again to learn which namespaces exist.')],
    'why_heading': ('一個 namespace 的一生', 'The life of a namespace'),
    'why': [('圖 1 從上往下走。管理員①建立一個 namespace，裝置分好空間、回報一個編號（NSID，Namespace Identifier），但這時沒有任何控制器看得到它。②附加到控制器之後，主機那邊才多出一顆磁碟。不用了，就反過來走：③先卸下，再④刪除。卸下只是看不到，資料還在；刪除之後，空間還給裝置。',
             'Read Figure 1 from top to bottom. The administrator creates a namespace ①; the device sets space aside and returns a number (NSID, Namespace Identifier), but no controller sees it yet. After it is attached to a controller ②, a new disk appears on the host. When it is no longer needed, go back: detach ③, then delete ④. Detaching only hides it and keeps the data; deleting returns the space to the device.'),
            ('這些動作通常只有管理員或工廠會做。執行時，裝置仍然處理其他 namespace 的讀寫。',
             'Normally only an administrator or the factory does this. Meanwhile the device goes on processing I/O for other namespaces.')],
    'picture': life,
    'modules': {
        'capacity-granularity-math': {
            'title': ('大小、容量和已占用', 'Size, capacity, and use'),
            'lead': ('建立時要填兩個數字：大小（NSZE）和容量（NCAP）。之後還會看到第三個：已占用（NUSE）。都以區塊計，不是 bytes。',
                     'Two numbers are given at creation: the size (NSZE) and the capacity (NCAP). A third one appears later: the utilization (NUSE). All count blocks, not bytes.'),
            'headers': ('數字|回答什麼問題|單位', 'Number|Question it answers|Unit'),
            'rows': [('大小（NSZE） | 主機可以用到哪個位址 | 區塊', 'Size (NSZE) | How far can the host address | Blocks'),
                     ('容量（NCAP） | 最多可以真的占用多少 | 區塊', 'Capacity (NCAP) | How much can be occupied at most | Blocks'),
                     ('已占用（NUSE） | 現在占了多少 | 區塊', 'Utilization (NUSE) | How much is occupied now | Blocks'),
                     ('建議的倍數（NSG、NCG） | 填多少比較不浪費 | bytes', 'Recommended multiples (NSG, NCG) | Which values waste less | Bytes')],
            'caption': ('三種大小，和一個建議', 'Three sizes and one recommendation'),
            'example': ('自己算的例子：裝置建議大小是 1 MiB 的倍數，區塊是 4 KiB。填 1,024 個區塊剛好 4 MiB，沒有浪費。填 1,000 個，裝置可能仍然占掉 4 MiB，多的部分用不到；但命令不會只因為這樣被拒絕。',
                        'A worked example: the device recommends multiples of 1 MiB, and a block is 4 KiB. With 1,024 blocks the size is exactly 4 MiB and nothing is wasted. With 1,000 blocks the device may still use 4 MiB, but the command is not rejected for this alone.'),
            'reading': ('先看欄位的單位是區塊還是 bytes，再把兩邊換成同樣的單位比較。', 'First see whether a field counts blocks or bytes, then compare in the same unit.'),
            'picture': three_sizes,
            'course': ('三個數字怎麼看', [
                ('大小決定位址', '大小（Namespace Size，NSZE）是 1,000，主機可以用的位址就是 0 到 999。超過就會出錯，不管裡面還有沒有空位。'),
                ('容量可以比大小還小', '有的裝置支援精簡配置（thin provisioning）：先答應給很大的位址，真的寫入時才準備空間。這時容量（NCAP）可以小於大小。不支援的話，兩者必須相等。'),
                ('已占用會跟著變', '寫入會增加，刪除之後可能減少。支援精簡配置時，裝置必須追蹤已占用（NUSE）；不支援時，可以永遠回報和容量一樣。'),
                ('裝置占掉的可能比你要的多', '裝置內部有自己的分配單位。規格舉的例子：要 128 KiB，分配單位是 1 MiB，就可能占掉 1 MiB。'),
                ('建議倍數只是建議', '裝置可以說「大小填多少的倍數比較好」，規格叫 Namespace Granularity。它的單位是 bytes，要先把區塊數乘上區塊大小再比。不照做可能浪費空間，但其他條件都對時，裝置不可以只為這個理由拒絕。')],
                '先把單位換成一樣，再比較三個數字。'),
            'names': [('大小、容量、已占用 | NSZE、NCAP、NUSE | 一定是大小 ≥ 容量 ≥ 已占用', 'Size, capacity, utilization | NSZE, NCAP, NUSE | Always size ≥ capacity ≥ utilization'),
                      ('精簡配置 | THINP | 在 NSFEAT 欄位裡', 'Thin provisioning | THINP | In the field NSFEAT'),
                      ('建議的倍數 | NSG、NCG | 分別管大小和容量', 'Recommended multiples | NSG, NCG | For the size and for the capacity')],
        },
        'namespace-create-payload': {
            'title': ('建立時要交代什麼', 'What to state at creation'),
            'lead': ('建立命令附上一份固定大小的資料，寫著多大、用什麼格式、能不能共用、放在哪一群。填之前先問裝置支援什麼。',
                     'The create command carries a data block of fixed size: how large, which format, whether it may be shared, and in which group it lies. Ask first what the device supports.'),
            'headers': ('指定 NVM Set 嗎|指定耐用度群組嗎|結果', 'NVM Set given?|Endurance group given?|Result'),
            'rows': [('沒有 | 沒有 | 兩個都由控制器選', 'No | No | The controller chooses both'),
                     ('沒有 | 有 | 控制器在那個群組裡選一個 NVM Set', 'No | Yes | The controller chooses an NVM Set in that group'),
                     ('有 | 沒有 | 命令被拒絕', 'Yes | No | The command is rejected'),
                     ('有 | 有 | 兩個真的有包含關係才成功', 'Yes | Yes | Succeeds only if the set lies in that group')],
            'caption': ('空間放在哪裡，由誰決定', 'Who decides where the space comes from'),
            'example': ('要建一個 4 MiB 的 namespace，區塊 4 KiB，大小和容量都填 1,024。耐用度群組填 5、NVM Set 不填，控制器就在第 5 群裡自己找。反過來只填 NVM Set 不填群組，命令會被拒絕。',
                        'For a namespace of 4 MiB with blocks of 4 KiB, size and capacity are both 1,024. With endurance group 5 and no NVM Set, the controller looks for a place in group 5. The other way round, a set without a group, is rejected.'),
            'reading': ('這份資料分成好幾段：前面給命令集用，中間保留，後面給廠商。先確定看的是哪一段。', 'The data has several parts: one for the command set, a reserved one, and one for the vendor. Make sure which part you are looking at.'),
            'course': ('填建立資料的順序', [
                ('先問能力和空間', '第一步讀共同的能力：主機用 Identify 命令，namespace 編號填「全部」的那個特別值。支援的話，再讀建議的倍數；最後確認剩下多少空間。'),
                ('選命令集和格式', '命令裡要說明用哪一套命令（CSI），一般讀寫區塊的 SSD 用 NVM Command Set。資料裡再選區塊格式（FLBAS），也就是一塊多大、要不要附加資料。'),
                ('選放在哪裡', '一顆 SSD 可以分成好幾個耐用度群組（Endurance Group），群組裡再分 NVM Set。都不填就讓控制器選。上面的表列出四種組合，只填 NVM Set 是不行的。'),
                ('決定要不要保護、要不要共用', '保護資訊（DPS）是跟著每塊資料一起存的檢查碼。能不能讓好幾個控制器共用，寫在 NMIC。比較新的保護格式，要主機先說自己認得（LBAFEE），否則會被拒絕。'),
                ('保留的地方填 0', '這份資料有 4,096 bytes，用不到的保留區要填 0。主機的緩衝區常留著舊內容，沒清乾淨，可能得到看不懂的錯誤。')],
                '問清楚能力、填格式和位置、清空保留區，最後才送出。'),
            'names': [('管理 namespace 的命令 | Namespace Management | SEL 選建立、刪除或恢復', 'The managing command | Namespace Management | SEL selects create, delete, or restore'),
                      ('區塊格式、保護、共用 | FLBAS、DPS、NMIC | 在建立資料裡', 'Format, protection, sharing | FLBAS, DPS, NMIC | In the creation data'),
                      ('放在哪裡 | NVMSETID、ENDGID | 填 0 表示讓控制器選', 'Where the space comes from | NVMSETID, ENDGID | Zero lets the controller choose'),
                      ('放置代號 | NPHNDLS | 只有 FDP 打開時才用得到', 'Placement handles | NPHNDLS | Used only when FDP is enabled')],
        },
        'namespace-lifecycle': {
            'title': ('建立之後，還要附加', 'After creating comes attaching'),
            'lead': ('建立成功時，裝置回報新的編號，但沒有控制器看得到它。要用另一個命令附加，指定哪些控制器可以用。',
                     'When creation succeeds, the device returns the new number, but no controller sees the namespace. Another command attaches it and names the controllers that may use it.'),
            'headers': ('動作|改變什麼|沒有改變什麼', 'Action|What changes|What stays'),
            'rows': [('建立 | 分出空間，有了編號 | 沒有控制器看得到', 'Create | Space is set aside, a number exists | No controller sees it'),
                     ('附加 | 指定的控制器看得到了 | 其他控制器還是看不到', 'Attach | The named controllers see it | Others still do not'),
                     ('卸下 | 指定的控制器看不到了 | 資料和空間都還在', 'Detach | The named controllers no longer see it | Data and space remain'),
                     ('刪除 | 編號和空間都收回 | 其他 namespace 不受影響', 'Delete | Number and space are given up | Other namespaces are not affected')],
            'caption': ('四個動作各改變什麼', 'What the four actions change'),
            'example': ('建立後拿到編號 7，附加到 3 號和 5 號控制器。之後只從 3 號卸下，3 號就看不到它，5 號照常讀寫。',
                        'Creation returns number 7, which is attached to controllers 3 and 5. When it is detached from controller 3 only, controller 3 no longer sees it while controller 5 goes on using it.'),
            'reading': ('看每張表時先問：它說的是「存不存在」，還是「這個控制器看不看得到」。', 'For every table ask: is it about whether the namespace exists, or whether this controller sees it?'),
            'picture': per_controller,
            'course': ('從編號到可以讀寫', [
                ('建立完先記下編號', '編號（NSID）由裝置決定，放在命令的完成回報裡。後面每個動作都要用它，沒記下來就得重新查清單。'),
                ('附加時給一張控制器名單', '附加用 Namespace Attachment 命令，附上一份控制器名單（Controller List），可以一次寫好幾個。附加成功，那些控制器上的主機才能讀寫。'),
                ('每個控制器分開看', '看圖 3。同一個編號，在這個控制器上可以是使用中（active），在另一個上是沒有啟用（inactive）。查問題時一定要說清楚是哪個控制器。'),
                ('附加有上限', '一個控制器最多附加幾個（MAXCNA），整個區域加起來最多幾次（MAXDNA），都可能有限制。超過了，命令會失敗。'),
                ('重設之後還在', '附加和卸下的結果，任何重設之後都會保留，不用每次開機重做。')],
                '拿到編號只完成一半，附加之後才能用。'),
            'names': [('附加和卸下的命令 | Namespace Attachment | SEL：0 附加，1 卸下', 'The attaching command | Namespace Attachment | SEL: zero attaches, one detaches'),
                      ('存在、看得到 | allocated、active | 前者看整顆裝置，後者看一個控制器', 'Exists, visible | allocated, active | For the whole device; for one controller'),
                      ('附加的上限 | MAXCNA、MAXDNA | 0 表示沒有回報限制', 'Limits on attaching | MAXCNA, MAXDNA | Zero means that no limit is reported'),
                      ('只能給一個控制器用 | Namespace Is Private | 附加第二個時的錯誤', 'For one controller only | Namespace Is Private | The error when a second one is attached')],
        },
        'delete-restore-state': {
            'title': ('刪除，和恢復出廠配置', 'Deleting, and restoring the default'),
            'lead': ('刪除可以一次刪一個，也可以全部刪。恢復出廠配置是另一個動作，而且要先把所有 namespace 刪光才能做。',
                     'Delete one namespace or all of them. Restoring the factory configuration is another action, and it requires that all namespaces have been deleted.'),
            'headers': ('動作|要先做什麼|做完要確認什麼', 'Action|Do this first|Check afterwards'),
            'rows': [('刪除一個 | 最好先從所有控制器卸下 | 清單裡沒有它了', 'Delete one | Detach it from every controller | It is gone from the list'),
                     ('全部刪除 | 同上 | 清單是空的；本來就沒有也算成功', 'Delete all | The same | The list is empty; it also succeeds when there was none'),
                     ('恢復出廠配置 | 所有 namespace 都已刪除 | 狀態記號，和重新查到的清單', 'Restore the default | All namespaces are deleted | The status mark and the list read again')],
            'caption': ('刪除和恢復', 'Deleting and restoring'),
            'example': ('裝置裡還剩一個 namespace，就要求恢復出廠配置，命令會失敗，回報順序不對。先全部刪掉，再要求一次。恢復的是切分的方式，不是以前的資料。',
                        'One namespace is left when the host asks for the default configuration; the command fails with a sequence error. Delete everything and ask again. What comes back is the division of the device, not the old data.'),
            'reading': ('先分清楚看的是「刪除」還是「恢復」，兩者用同一個命令，靠裡面的選項區分。', 'See first whether it is about deleting or restoring; both use the same command with a different choice.'),
            'course': ('怎麼安全地收回空間', [
                ('先卸下再刪除', '附加著也可以直接刪，但還沒完成的讀寫會失敗。先從每個控制器卸下，確定沒有人在用，再刪。'),
                ('刪除之後', '編號變回沒有使用，之後可能分給新的 namespace。主機不能再拿舊編號當成原來那一個。'),
                ('恢復出廠配置', '出廠時的 namespace 有幾個、多大，由目前的韌體決定。裝置支援（RDNCS）才有這個動作；成功之後，狀態記號（DNCS）會亮起。'),
                ('恢復的不是資料', '它只把切分方式變回出廠的樣子，不會救回刪掉的內容。做完要重新查一次清單，看現在有哪些 namespace。')],
                '刪除之前先確認沒有人在用；恢復之前先全部刪掉。'),
            'names': [('刪除 | SEL＝1h | NSID 填 FFFFFFFFh 表示全部', 'Delete | SEL 1h | NSID FFFFFFFFh means all'),
                      ('恢復出廠配置 | Restore Default Namespace Configuration，SEL＝2h | RDNCS 說支不支援', 'Restore the default | Restore Default Namespace Configuration, SEL 2h | RDNCS says whether it is supported'),
                      ('還有 namespace 沒刪 | Command Sequence Error | 恢復時的錯誤', 'Namespaces are left | Command Sequence Error | The error when restoring'),
                      ('現在是出廠配置 | DNCS | 只是記號，不是配置的內容', 'In the default configuration | DNCS | A mark, not the configuration itself')],
        },
        'namespace-events': {
            'title': ('有變動時，誰會收到通知', 'Who is told about a change'),
            'lead': ('namespace 有變動，裝置會通知主機。有兩種清單：整顆裝置有哪些，以及這個控制器看得到哪些；通知也分兩種。',
                     'The device tells the host when namespaces change. There are two lists, all namespaces of the device and those this controller sees, and two kinds of notice.'),
            'headers': ('做了什麼|哪一份清單會變|收到通知後', 'What was done|Which list changes|After the notice'),
            'rows': [('建立 | 整顆裝置的清單 | 查出新的編號；還不能讀寫', 'Create | The list of the whole device | Find the new number; it cannot be used yet'),
                     ('附加、卸下 | 那個控制器的清單 | 查出現在看得到哪些', 'Attach, detach | The list of that controller | Find out what is visible now'),
                     ('刪除 | 整顆的一定變，看得到它的控制器也會變 | 兩份都查一次', 'Delete | The whole list, and the list of every controller that saw it | Read both lists again')],
            'caption': ('動作、清單和通知', 'Actions, lists, and notices'),
            'example': ('管理員透過 3 號控制器刪掉 7 號 namespace。5 號控制器會發通知，3 號不會，因為命令就是它處理的，主機看命令的結果就知道。',
                        'The administrator deletes namespace 7 through controller 3. Controller 5 sends a notice, but controller 3 does not: it processed the command, and the host knows from its result.'),
            'reading': ('先找通知對應哪一份清單，再看刪除時有哪些控制器會發、哪些不會。', 'Find which list a notice belongs to, then see which controllers send one on a deletion.'),
            'course': ('收到通知之後', [
                ('通知不會說改成什麼', '通知（asynchronous event）只說「清單變了」。現在有哪些，要用 Identify 命令重新讀，不能用猜的。'),
                ('兩份清單', '一份是整顆裝置裡存在的（allocated），一份是這個控制器看得到的（active）。剛建立、還沒附加的，只出現在第一份。'),
                ('刪除時，處理命令的那個不發', '命令從哪個控制器送進去，那個控制器就不發刪除通知；其他控制器要發。如果是從管理介面刪的，就全部都發。'),
                ('要先打開通知', '兩種通知都要主機先打開才會收到。沒打開或漏掉時，定期重新讀清單，一樣能發現差別。')],
                '把通知當成「該重新查了」，不要當成新的清單。'),
            'names': [('看得到的清單 | Active Namespace ID list，CNS 02h | 每個控制器一份', 'What is visible | Active Namespace ID list, CNS 02h | One per controller'),
                      ('存在的清單 | Allocated Namespace ID list，CNS 10h | 整顆裝置', 'What exists | Allocated Namespace ID list, CNS 10h | The whole device'),
                      ('兩種通知 | Attached／Allocated Namespace Attribute Changed | 要先用 Set Features 打開', 'The two notices | Attached / Allocated Namespace Attribute Changed | Enabled first with Set Features')],
        },
    },
    'claims': {
        'CAPACITY-MODEL': ('大小（NSZE）是可以編號的區塊總數，從 0 到 n−1；容量（NCAP）是任何時候最多可以配置的區塊數；已占用（NUSE）是目前配置的區塊數。一定是 NSZE ≥ NCAP ≥ NUSE。',
                           'The size (NSZE) is the total number of blocks, numbered 0 to n−1; the capacity (NCAP) is the most that may be allocated at any time; the utilization (NUSE) is what is allocated now. NSZE ≥ NCAP ≥ NUSE always holds.'),
        'THIN-PROVISIONING': ('支援精簡配置（NSFEAT 的 THINP＝1）時，控制器可以回報容量小於大小，而且必須追蹤已占用。不支援時，容量必須等於大小，已占用可以永遠回報成和容量一樣。',
                              'With thin provisioning (THINP one in NSFEAT), the controller may report a capacity below the size and must track the utilization. Without it, capacity must equal size, and the utilization may always be reported as equal to the capacity.'),
        'NSMGMT-CAPABILITY': ('支援 Namespace Management 的控制器，必須同時支援管理和附加兩個命令，把 OACS 的 NMS 設為 1，並支援「看得到的清單變了」的通知。「存在的清單變了」的通知是建議支援；建議倍數和恢復出廠配置可以不支援。',
                              'A controller with the Namespace Management capability must support both the management and the attachment command, set NMS in OACS to one, and support the Attached Namespace Attribute Changed event. The Allocated event is recommended; granularity and restoring the default are optional.'),
        'NSID-LIFECYCLE': ('建立成功後，namespace 已經配置（allocated），但還沒有附加，所以對任何控制器都不是使用中（active）。卸下之後，編號在那個控制器上變成沒有啟用；刪除之後，編號在整顆裝置上變成沒有配置。受影響的命令，不管是還沒完成的還是之後才送的，都當成送給沒有啟用的編號。',
                           'After creation a namespace is allocated but not attached, so it is not active for any controller. Detaching makes its number inactive on that controller; deleting makes it unallocated in the whole subsystem. Commands to it, whether outstanding or sent later, are treated as sent to an inactive number.'),
        'CREATE-PREFLIGHT': ('規格的建立範例：先用 NSID＝FFFFFFFFh、CNS＝00h 讀共同的能力；裝置有提供的話，再讀建議倍數（CNS＝16h）；然後確認剩下多少空間，最後才準備 4,096 bytes 的建立資料。',
                             'The creation example of the specification: read the common capabilities with NSID FFFFFFFFh and CNS 00h; optionally read the granularity (CNS 16h); determine the space that is left; then prepare the 4,096 bytes of creation data.'),
        'CREATE-BASE-COMMAND': ('建立時，SEL＝0h，NSID 填 0，CSI 填 00h（NVM Command Set）。DPTR 指向 4,096 bytes 的資料：0 到 511 由命令集定義，512 到 1023 保留，1024 到 4095 由廠商定義。保留的地方主機要清為 0。',
                                'To create, SEL is 0h, NSID zero, and CSI 00h for the NVM Command Set. DPTR points to 4,096 bytes: 0 to 511 are defined by the command set, 512 to 1023 are reserved, and 1024 to 4095 are vendor specific. The host clears reserved bytes to zero.'),
        'CREATE-NVM-PAYLOAD': ('主機要填的主要欄位：大小（NSZE）、容量（NCAP）、區塊格式（FLBAS）、保護（DPS）、共用（NMIC）、所屬的群組（ANAGRPID、NVMSETID、ENDGID）、標籤遮罩（LBSTM），以及 FDP 用的放置代號數量（NPHNDLS）和清單。成功後，namespace 就照這些屬性格式化；沒用到的保留欄位應該清為 0。',
                               'The main fields set by the host: size (NSZE), capacity (NCAP), block format (FLBAS), protection (DPS), sharing (NMIC), groups (ANAGRPID, NVMSETID, ENDGID), tag mask (LBSTM), and, for FDP, the number of placement handles (NPHNDLS) and their list. The namespace is formatted accordingly; unused reserved fields should be zero.'),
        'PROTECTION-VALIDATION': ('保護資訊的設定在建立時生效。主機沒有打開 LBAFEE，卻選了需要它的格式（16-bit 檢查碼而標籤大小 STS 不是 0，或 32-bit、64-bit 檢查碼），必須以 Invalid Namespace or Format 中止。標籤遮罩 LBSTM 不符合裝置的能力，則回報 Invalid Field in Command。',
                                  'Protection settings take effect at creation. If LBAFEE is not enabled but the chosen format needs it (a 16-bit guard with a nonzero tag size STS, or a 32-bit or 64-bit guard), the command must end with Invalid Namespace or Format. A tag mask LBSTM outside the device’s capability ends with Invalid Field in Command.'),
        'FDP-VALIDATION': ('放置代號（NPHNDLS 和清單）只有在那個耐用度群組打開 FDP、而且是建立動作時才會檢查。數量不可以超過裝置支援的上限，也不可以超過 128。代號重複、超出範圍、格式不相容或沒有可用的代號，會回報 Invalid Placement Handle List 或 Invalid Format。',
                           'Placement handles (NPHNDLS and the list) are checked only when FDP is enabled for the endurance group and the action is a creation. Their number must not exceed what the device supports, nor 128. Duplicate, out-of-range, incompatible, or missing handles end with Invalid Placement Handle List or Invalid Format.'),
        'GROUP-SELECTION': ('NVMSETID 和 ENDGID 都是 0，兩個都由控制器選。只有 ENDGID 不是 0，控制器在那個群組裡選 NVM Set。只有 NVMSETID 不是 0，必須以 Invalid Field in Command 中止。兩個都不是 0，那個 NVM Set 真的在那個群組裡才會配置，否則同樣中止。',
                            'With NVMSETID and ENDGID both zero, the controller chooses both. With only ENDGID nonzero, it chooses an NVM Set in that group. With only NVMSETID nonzero, the command must end with Invalid Field in Command. With both nonzero, space is allocated only if the set lies in that group; otherwise the command fails in the same way.'),
        'ALLOCATION-ROUNDING': ('控制器可以照內部的分配單位，把占用的空間往上取整。規格的例子：32 個 4 KiB 的區塊共 128 KiB，分配單位是 1 MiB 時，可能占用 1 MiB。所以占用的空間不一定等於區塊大小乘以區塊數。',
                                'The controller may round the space up to its allocation unit. In the specification’s example, 32 blocks of 4 KiB are 128 KiB, but may consume 1 MiB when that is the allocation unit. The space consumed is therefore not always block size times block count.'),
        'GRANULARITY-HINTS': ('NSG 和 NCG 是以 bytes 為單位的建議。大小、容量換成 bytes 後，分別能被 NSG、NCG 整除，而且大小等於容量，全部的空間就都能用到。不照建議可能浪費空間，但其他條件都對時，控制器不可以只因為這樣中止命令。',
                              'NSG and NCG are recommendations in bytes. If size and capacity in bytes are multiples of NSG and NCG and are equal, all the space can be addressed. Ignoring them may waste space, but the controller must not abort an otherwise valid command for this reason alone.'),
        'ATTACH-COMMAND': ('Namespace Attachment 的 DPTR 指向 4,096 bytes 的控制器名單；SEL＝0h 是附加，1h 是卸下。用 PRP 指向名單時，不可以用 PRP List。附加和卸下的結果，所有重設之後都會保留。',
                           'DPTR of Namespace Attachment points to a controller list of 4,096 bytes; SEL 0h attaches and 1h detaches. When PRPs are used, DPTR must not point to a PRP List. The result survives every reset.'),
        'ATTACH-LIMITS': ('附加前分別確認兩個上限：整個區域加總的 MAXDNA，和每個控制器的 MAXCNA。不是 0 的上限被超過，就回報 Namespace Attachment Limit Exceeded。控制器不支援或沒有啟用那套命令，會回報另外的錯誤，不要全部當成同一種。',
                          'Check two limits before attaching: MAXDNA for the whole domain and MAXCNA for each controller. Exceeding a nonzero limit ends with Namespace Attachment Limit Exceeded. A command set that the controller does not support or has not enabled gives other errors.'),
        'CREATE-COMPLETION': ('建立成功時，控制器選一個可用的編號，放在完成項目的 DW0。這時 namespace 還沒有附加，主機要先記下編號，再用 Namespace Attachment 附加，不能直接送讀寫命令。',
                              'When creation succeeds, the controller chooses a free number and returns it in DW0 of the completion entry. The namespace is not attached yet: note the number and attach it before sending any I/O.'),
        'DELETE': ('刪除時，NSID 指定要刪哪一個；FFFFFFFFh 是全部刪除，就算本來一個都沒有也會成功。刪除會讓 namespace 從整顆裝置消失，也等於從所有控制器卸下；規格建議主機先自己卸下。',
                   'For a deletion NSID names the namespace; FFFFFFFFh deletes all and succeeds even if there is none. The namespace disappears from the subsystem, which also detaches it everywhere; the host should detach it first.'),
        'RESTORE-DEFAULT': ('恢復出廠配置用 SEL＝2h，NSID 應該填 0，控制器會忽略它。先確認支援（RDNCS），刪除所有 namespace，再送命令；還有剩就回報 Command Sequence Error。回報成功之前，控制器必須套用目前韌體的預設配置，並把 DNCS 設為 1。',
                            'Restoring the default uses SEL 2h; NSID should be zero and is ignored. Check support (RDNCS), delete all namespaces, then send the command; if any is left it ends with Command Sequence Error. Before reporting success, the controller must apply the default of the active firmware image and set DNCS to one.'),
        'COMMAND-STATUS': ('兩個命令各有自己的錯誤碼。附加的有：已經附加（18h）、只能給一個控制器（19h）、本來就沒附加（1Ah）、名單不合法（1Ch）、ANA 的原因（25h）、超過上限（27h）、不支援或沒啟用那套命令（29h、2Ah）。管理的有：格式不支援（0Ah）、空間不夠（15h）、沒有編號可用（16h）、不支援精簡配置（1Bh）、ANA 群組不合法（24h）。',
                           'Each command has its own status values. Attachment: already attached (18h), private (19h), not attached (1Ah), invalid list (1Ch), ANA condition (25h), limit exceeded (27h), command set not supported or not enabled (29h, 2Ah). Management: format not supported (0Ah), not enough capacity (15h), no number available (16h), thin provisioning not supported (1Bh), invalid ANA group (24h).'),
        'NAMESPACE-EVENTS': ('建立會改變「存在的清單」；附加和卸下會改變「看得到的清單」；刪除可能兩份都變。收到通知後，主機應該用 Identify 重新讀，不要只看事件代碼猜。刪除時，處理命令的那個控制器和其他控制器，發通知的規定不同（8.1.17.2 節）。',
                             'Creation changes the allocated list; attaching and detaching change the active list; deletion may change both. After an event the host should read the lists again with Identify instead of guessing from the event code. For a deletion, the controller processing the command and the others follow different rules (section 8.1.17.2).'),
        'GRANULARITY-EXAMPLE': ('自己算的例子：區塊 4 KiB，NSG 是 1 MiB（256 個區塊），NCG 是 2 MiB（512 個區塊）。大小和容量都填 1,024，兩種倍數都符合。都填 1,000 就都不符合，但其他欄位合法時，控制器不可以只因為這樣中止。',
                                'A worked example: blocks of 4 KiB, NSG 1 MiB (256 blocks), NCG 2 MiB (512 blocks). A size and capacity of 1,024 meet both; 1,000 meets neither, but with all other fields valid the controller must not abort the command for this alone.'),
    },
    'questions': {
        '1': ('建立成功，也拿到編號了，為什麼主機還看不到新磁碟？', 'Creation succeeded and returned a number. Why does the host not see a new disk?',
              '因為還沒有附加。建立只是分出空間；要用 Namespace Attachment 把它附加到主機使用的那個控制器，才看得到。', 'Because it is not attached. Creation only sets space aside; Namespace Attachment has to attach it to the controller the host uses.'),
        '2': ('裝置建議大小是 1 MiB 的倍數，你填的不是。命令會失敗嗎？', 'The device recommends multiples of 1 MiB and your size is not one. Does the command fail?',
              '不會只因為這樣失敗。它是建議，不照做可能浪費一點空間。', 'Not for that reason alone. It is a recommendation; ignoring it may waste some space.'),
        '3': ('不小心刪掉 namespace，用「恢復出廠配置」能救回資料嗎？', 'A namespace was deleted by mistake. Does restoring the default configuration bring back its data?',
              '不能。它只把切分方式變回出廠的樣子，和資料無關，而且要先刪光所有 namespace 才能做。', 'No. It only restores the way the device was divided at the factory, and it requires deleting every namespace first.'),
    },
}
