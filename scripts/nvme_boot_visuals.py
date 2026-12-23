"""Pictures for the Boot Partitions report: narrow drawings that stay readable on a phone."""
from html import escape


def text(x, y, value, size=14, anchor='middle', weight=400):
    return (f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}">'
            f'{escape(value)}</text>')


def rect(x, y, width, height, role='object', heavy=False):
    changed = ' v-changed' if heavy else ''
    return f'<rect x="{x}" y="{y}" width="{width}" height="{height}" rx="6" class="v-{role}{changed}"/>'


def line(points, dashed=False):
    (px, py), (x, y) = points[-2:]
    if x != px:
        side = 7 if x < px else -7
        head = f'M{x+side},{y-5} L{x},{y} L{x+side},{y+5}'
    else:
        side = 7 if y < py else -7
        head = f'M{x-5},{y+side} L{x},{y} L{x+5},{y+side}'
    dash = ' stroke-dasharray="5 4"' if dashed else ''
    return (f'<path d="M' + ' L'.join(f'{a},{b}' for a, b in points) + f'" class="v-line"{dash}/>'
            f'<path d="{head}" class="v-line"/>')


def figure(title, caption, elements, height):
    return ('<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 ' + str(height)
            + '" role="img"><title>' + escape(title) + '</title><desc>'
            + escape(caption) + '</desc>' + ''.join(elements) + '</svg></div><figcaption>' + escape(caption)
            + '</figcaption></figure>')


def update_story(language):
    """The main picture: what each partition holds after every step of an update."""
    en = language == 'en'
    old_locked, old_open = ('Old, locked', 'Old, unlocked') if en else ('舊版，鎖著', '舊版，已解鎖')
    new_open, new_locked = ('New, unlocked', 'New, locked') if en else ('新版，已解鎖', '新版，鎖著')
    steps = (['Start', '① Send', '② Unlock', '③ Write', '④ Check', '⑤ Switch', '⑥ Lock'] if en
             else ['開始', '① 傳過去', '② 解鎖', '③ 寫進去', '④ 讀回核對', '⑤ 改用它', '⑥ 上鎖'])
    states = [(old_locked, 0, False), (old_locked, 0, False), (old_open, 0, True), (new_open, 0, True),
              (new_open, 0, False), (new_open, 1, True), (new_locked, 1, True)]
    out = [text(176, 20, 'Partition 0' if en else '0 號', size=16, weight=700), text(336, 20, 'Partition 1' if en else '1 號', size=16, weight=700)]
    for i, (step, (second, used, changed)) in enumerate(zip(steps, states)):
        y = 34 + i * 54
        out.append(text(2, y + 29, step, size=16, anchor='start', weight=700))
        for n, x in enumerate((100, 260)):
            green = changed and (n == 1 or i == 5)  # switching changes both
            out.append(rect(x, y, 152, 46, 'success' if green else 'command', green))
            value = old_locked if n == 0 else second
            if used == n:
                out.append(text(x + 76, y + 21, value, size=16))
                out.append(text(x + 76, y + 38, 'in use' if en else '使用中', size=13, weight=700))
            else:
                out.append(text(x + 76, y + 29, value, size=16))
    title = 'What each partition holds after every step of an update' if en else '更新的六個步驟，做完每一步，兩塊各是什麼樣子'
    caption = ('Figure 1. The six steps of an update and what each partition holds after them. Thick green boxes changed in that step. '
               'Sending (①) and checking (④) change neither partition.' if en else
               '圖 1　更新的六個步驟，做完每一步，兩塊各是什麼樣子。粗綠框是那一步改變的地方；傳過去（①）和讀回核對（④）都不會改變任何一塊。')
    return figure(title, caption, out, 414)


def read_path():
    title = '主機說要哪一段，控制器搬過去'
    caption = '圖 2　直接讀寫暫存器的那條路。使用中的是 0 號，主機照樣可以指定要讀 1 號的某一段。狀態變成成功之前，記憶體裡的內容還不能用。'
    return figure(title, caption, [
        rect(6, 10, 408, 118, 'command'), text(20, 32, 'SSD', anchor='start', weight=700),
        rect(24, 44, 178, 68), text(113, 74, '0 號'), text(113, 95, '使用中', size=12, weight=700),
        rect(218, 44, 178, 68), text(254, 83, '1 號'),
        rect(290, 52, 90, 52, 'success', True), text(335, 83, '要讀這段', size=13),
        rect(6, 226, 408, 118, 'command'), text(20, 248, '主機', anchor='start', weight=700),
        rect(218, 260, 178, 68, 'success', True), text(307, 299, '記憶體裡準備好的空間', size=13),
        line([(60, 226), (60, 128)]), text(70, 156, '① 指定哪一塊、', size=13, anchor='start'), text(70, 174, '哪一段、放哪裡', size=13, anchor='start'),
        line([(335, 104), (335, 260)]), text(326, 174, '② 搬過去', size=13, anchor='end'),
        text(20, 290, '③ 看狀態：進行中', size=13, anchor='start'), text(20, 310, '→ 成功或錯誤', size=13, anchor='start'),
    ], 354)


def lock_states():
    title = '用 Set Features 管鎖時，一塊開機分割區的三種狀態'
    caption = '圖 3　用 Set Features 管鎖時，一塊開機分割區的三種狀態。實線是主機下命令，虛線是斷電再上電。只重設控制器，三種狀態都不會變。'
    return figure(title, caption, [
        rect(6, 20, 160, 104), text(86, 68, '已上鎖', size=16, weight=700), text(86, 90, '只能讀'),
        rect(254, 20, 160, 104, 'success'), text(334, 68, '已解鎖', size=16, weight=700), text(334, 90, '可以改'),
        line([(166, 44), (254, 44)]), text(210, 37, '解鎖', size=13),
        line([(254, 78), (166, 78)]), text(210, 71, '上鎖', size=13),
        line([(254, 112), (166, 112)], True), text(210, 105, '斷電', size=13),
        rect(76, 226, 338, 70, 'decision'), text(245, 256, '鎖到斷電', size=16, weight=700), text(245, 279, '只能讀，命令也解不開'),
        line([(130, 124), (130, 226)]), text(138, 180, '鎖到斷電', size=13, anchor='start'),
        line([(334, 124), (334, 226)]), text(326, 180, '鎖到斷電', size=13, anchor='end'),
        line([(76, 261), (36, 261), (36, 124)], True), text(44, 180, '斷電', size=13, anchor='start'),
    ], 306)


def illustration(key):
    return read_path() if key == 'boot-read' else lock_states()


def names_table(key, language):
    """Plain wording on the left, the specification's own names on the right."""
    return NAMES[key][language]


NAMES = {
 'boot-read': {
  'zh': [['有沒有開機分割區', 'CAP.BPS', 'Boot Partition Support'],
         ['使用中的是哪一塊', 'BPINFO.ABPID', 'Active Boot Partition ID'],
         ['每一塊多大', 'BPINFO.BPSZ', 'Boot Partition Size，以 128 KiB 為單位'],
         ['讀取狀態', 'BPINFO.BRS', 'Boot Read Status：00b 沒有要求、01b 進行中、10b 成功、11b 錯誤'],
         ['要讀哪一塊、從哪裡開始、讀多長', 'BPRSEL 的 BPID、BPROF、BPRSZ', 'Boot Partition Read Select；起點和長度以 4 KiB 為單位'],
         ['放到主機記憶體的哪裡', 'BPMBL.BMBBA', 'Boot Partition Memory Buffer Base Address'],
         ['開機分割區的那一份紀錄', 'LID 15h', 'LID 是 Log Page Identifier，紀錄的編號']],
  'en': [['Whether there are Boot Partitions', 'CAP.BPS', 'Boot Partition Support'],
         ['Which partition is in use', 'BPINFO.ABPID', 'Active Boot Partition ID'],
         ['How large each one is', 'BPINFO.BPSZ', 'Boot Partition Size, in units of 128 KiB'],
         ['Read status', 'BPINFO.BRS', 'Boot Read Status: 00b not requested, 01b in progress, 10b success, 11b error'],
         ['Which partition, from where, how much', 'BPID, BPROF, and BPRSZ in BPRSEL', 'Boot Partition Read Select; start and length in units of 4 KiB'],
         ['Where in host memory to put it', 'BPMBL.BMBBA', 'Boot Partition Memory Buffer Base Address'],
         ['The log page for Boot Partitions', 'LID 15h', 'LID is the Log Page Identifier, the number of the log page']]},
 'boot-protection': {
  'zh': [['傳過去', 'Firmware Image Download', '命令'],
         ['寫進去', 'Firmware Commit，CA=110b', 'CA 是 Commit Action，選擇這個命令要做哪一種動作'],
         ['改用它', 'Firmware Commit，CA=111b', '更新 BPINFO.ABPID'],
         ['設定鎖、查詢鎖', 'Set Features、Get Features，FID 85h', 'FID 是 Feature Identifier，功能的編號'],
         ['兩塊各自的鎖', 'BP0WPS、BP1WPS', '000b 不改變、001b 已解鎖、010b 已上鎖、011b 鎖到斷電、100b 由 RPMB 控制'],
         ['已解鎖、已上鎖、鎖到斷電', 'Write Unlocked、Write Locked、Write Locked Until Power Cycle', '狀態名稱'],
         ['只重設控制器、斷電再上電', 'Controller Level Reset、power cycle', '兩種事件'],
         ['支援哪一種鎖的管法', 'BPCAP', 'Boot Partition Capabilities，在 Identify Controller 資料裡']],
  'en': [['Send', 'Firmware Image Download', 'Command'],
         ['Write', 'Firmware Commit, CA=110b', 'CA is Commit Action, which selects what the command does'],
         ['Switch', 'Firmware Commit, CA=111b', 'Updates BPINFO.ABPID'],
         ['Set or query the lock', 'Set Features and Get Features, FID 85h', 'FID is the Feature Identifier, the number of the feature'],
         ['The lock of each partition', 'BP0WPS and BP1WPS', '000b no change, 001b unlocked, 010b locked, 011b locked until power cycle, 100b controlled by RPMB'],
         ['Unlocked, locked, locked until power cycle', 'Write Unlocked, Write Locked, Write Locked Until Power Cycle', 'State names'],
         ['Controller reset only, power cycle', 'Controller Level Reset, power cycle', 'Two kinds of event'],
         ['Which ways of managing the lock are supported', 'BPCAP', 'Boot Partition Capabilities, in the Identify Controller data']]},
}
