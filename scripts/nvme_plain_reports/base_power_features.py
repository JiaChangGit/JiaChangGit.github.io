"""Power and temperature features in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def stairs(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('越省電，醒來越久', 'The less power, the longer the wake-up')
    caption = t('圖 1　電源狀態像樓梯，往下越省電，醒來也越久。實線是主機換過去；最下面那格，也可以讓裝置閒置久了自己換。虛線是有讀寫命令來，回到上次工作的狀態。數字取自規格 Figure 739 的例子，把最下面當成休息狀態是這裡的假設。',
                'Figure 1. Power states are like stairs: lower means less power and a longer wake-up. Solid arrows: the host moves down; the lowest step can also be entered by the device itself after idling. Dashed arrow: an I/O command returns it to the last working state. The numbers come from the example in Figure 739 of the specification; treating the lowest state as resting is an assumption made here.')
    steps = [(t('全速工作', 'Full speed'), t('25 W，離開要 5 微秒', '25 W, leaves in 5 µs'), 'success', 6), (t('慢一點', 'Slower'), t('10 W，離開要 30 微秒', '10 W, leaves in 30 µs'), 'object', 50),
             (t('休息，不處理讀寫', 'Resting, no I/O'), t('5 W，離開要 5 毫秒', '5 W, leaves in 5 ms'), 'decision', 94)]
    out = []
    for i, (name, note, role, x) in enumerate(steps):
        y = 10 + i * 92
        out += [rect(x, y, 210, 62, role), text(x + 105, y + 27, name, size=16, weight=700), text(x + 105, y + 49, note, size=13)]
        if i < 2:
            out.append(line([(x + 150, y + 62), (x + 150, y + 92)]))
    out += [line([(304, 225), (376, 225), (376, 133), (260, 133)], True), text(270, 106, t('有讀寫命令', 'an I/O command'), size=13, anchor='start'), text(270, 124, t('就回到這裡', 'returns it here'), size=13, anchor='start')]
    return figure(title, caption, out, 268)


def two_temperatures():
    out = [line([(60, 20), (60, 210)], tip=False), text(52, 32, '熱', size=13, anchor='end'), text(52, 208, '涼', size=13, anchor='end')]
    for y, name, note, role in [(16, '強力降溫', '慢多少都沒關係', 'decision'), (84, '輕微降速', '盡量不影響速度', 'object'), (152, '正常工作', '不管溫度', 'success')]:
        out += [rect(74, y, 210, 56, role), text(179, y + 24, name, size=15, weight=700), text(179, y + 45, note, size=13)]
    out += [line([(60, 78), (300, 78)], True, tip=False), text(306, 83, '第二個溫度', size=13, anchor='start'), line([(60, 146), (300, 146)], True, tip=False), text(306, 151, '第一個溫度', size=13, anchor='start')]
    return figure('主機給兩個溫度', '圖 4　主機給兩個溫度。過了第一個，控制器開始輕微降速；過了第二個，先降溫再說，不管慢多少。', out, 222)


def hysteresis():
    return figure('門檻和緩衝', '圖 3　「太熱」從升到門檻那一刻開始，要降到比「門檻減去緩衝」還低才結束。中間那段是緩衝：溫度在這裡上下，不會一直重複通知。', [
        line([(14, 40), (406, 40)], True, tip=False), text(14, 30, '門檻 70 °C', size=13, anchor='start'),
        line([(14, 110), (406, 110)], True, tip=False), text(110, 128, '門檻減緩衝 65 °C', size=13, anchor='start'),
        line([(30, 168), (130, 40), (190, 18), (240, 60), (285, 36), (330, 90), (360, 110), (396, 160)], tip=False),
        text(138, 62, '開始', size=14, anchor='start', weight=700), text(362, 132, '結束', size=14, anchor='end', weight=700)], 180)


def rules():
    return figure('閒置多久，換到哪裡', '圖 2　每一種狀態各有一條規則：在這裡閒置多久，就換到哪個休息狀態。沒有寫時間，就留在原地。', [
        rect(6, 10, 170, 56, 'success'), text(91, 34, '全速工作', size=15, weight=700), text(91, 54, '規則：2 秒後', size=13),
        line([(176, 38), (244, 38)]), rect(244, 10, 170, 56, 'decision'), text(329, 34, '淺眠', size=15, weight=700), text(329, 54, '規則：60 秒後', size=13),
        line([(329, 66), (329, 104)]), rect(244, 104, 170, 56, 'decision'), text(329, 128, '深眠', size=15, weight=700), text(329, 148, '沒有規則，留在這裡', size=13)], 172)


REPORT = {
    'id': 'base-power-features',
    'summary': 'SSD 怎麼省電、閒置多久自己休息、太熱時怎麼通知和降速，以及這些設定怎麼讀、怎麼改。',
    'intro': ('筆電蓋上之後，SSD 還醒著，電就一直流掉。可是睡得太深，下次要讀檔案又得等它醒來。NVMe 把這些取捨做成幾種電源狀態（Power State），讓主機選，也可以讓裝置閒置一段時間後自己換。溫度也是類似的做法：主機給界線，裝置照著通知或降速。',
              'When a laptop is closed but its SSD stays awake, the battery drains. If the SSD sleeps too deeply, the next file has to wait until it wakes up. NVMe turns this trade-off into power states: the host chooses one, or the device changes by itself after some idle time. Temperature works in a similar way: the host sets limits, and the device sends notices or slows down.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('省電要付時間', '越省電的狀態，醒來越久。閒置時間太短，睡下去反而不划算。',
              'Saving power costs time', 'The lower the power, the longer the wake-up. For a short pause it is not worth it.'),
             ('可以讓裝置自己換', '主機先寫好規則：閒置多久、換到哪一種。之後就不用主機動手。',
              'The device can change by itself', 'The host writes the rules once: how long to be idle, and which state to enter. After that it need not act.'),
             ('太熱有兩種處理', '一種只是通知主機，一種是裝置自己降速。兩種分開設定。',
              'Heat is handled in two ways', 'One only notifies the host; in the other the device slows itself down. They are set separately.')],
    'why_heading': ('越省電，醒來越久', 'The less power, the longer the wake-up'),
    'why': [('看圖 1。最上面全速工作，最耗電；往下走，耗電變少，但離開那個狀態要的時間變長。最下面那種在休息，不處理讀寫命令，有命令來就得先醒過來。規格的例子裡，離開最省電的那種要 5 毫秒，是全速狀態的一千倍。',
             'See Figure 1. The top step works at full speed and uses the most power. Further down the power drops, but the way back takes longer. The lowest step is resting: it does not process I/O, so it must wake up when a command arrives. In the specification’s example, leaving the lowest state takes 5 milliseconds, a thousand times as long as leaving the top one.'),
            ('所以問題不是「哪一種最省電」，而是「會閒多久」。閒得夠久，省下的電才抵得過醒來的等待。',
             'So the question is not which state saves the most, but how long the pause will be. Only a long pause makes up for the wait.')],
    'picture': stairs,
    'terms': {'RRL': ('Relative Read Latency', '這個電源狀態讀取延遲的排名，數字越小，延遲越低', 'how the read latency of this power state ranks; a smaller number means lower latency'),
              'SEL': ('Select', '用 Get Features 時，選擇要讀目前的值、預設值、存起來的值，還是能力', 'chooses whether Get Features returns the current, default, or saved value or the capabilities'),
              'NOPPME': ('Non-Operational Power State Permissive Mode Enable', '休息的時候，准不准為了背景整理暫時多耗一點電', 'whether background work may briefly use more power while resting'),
              'UIDX': ('UUID Index', '用編號指出是哪一家廠商的定義，只有廠商自訂的項目會用到', 'points to the vendor definition in use; needed only for vendor-specific items')},
    'modules': {
        'feature-read-set-loop': {
            'title': ('設定怎麼讀、怎麼改', 'Reading and changing a setting'),
            'lead': ('控制器的每一項設定叫一個 feature，各有編號（FID）。讀用 Get Features，改用 Set Features。控制器支援的話，同一項可以讀出四種東西，要先選；不支援的只讀得到目前值和預設值。',
                     'Every setting of the controller is called a feature and has a number (FID). Get Features reads it, Set Features changes it. If the controller supports it, four different things can be read, so choose first; otherwise only the current and the default value.'),
            'headers': ('要讀什麼|回答什麼|容易誤會', 'What to read|What it answers|Easily misread as'),
            'rows': [('目前的值（current） | 現在用的設定 | 一定是主機設的', 'Current | The setting in use | Something the host has set'),
                     ('預設值（default） | 沒人改過時是什麼 | 出廠到現在都沒變', 'Default | What it is when nobody changes it | The value since the factory'),
                     ('存起來的值（saved） | 重新開機後會用什麼 | 一定有人存過', 'Saved | What is used after a restart | Proof that someone saved it'),
                     ('支援的能力（supported capabilities） | 能不能改、能不能存 | 設定的值', 'Supported capabilities | Whether it can be changed and saved | A setting')],
            'caption': ('同一項設定，四種讀法', 'One setting, four ways to read it'),
            'example': ('想改溫度的界線，而且希望重新開機後還在。先讀能力，看能不能改、能不能存；都可以，再改；改完讀一次目前的值，確認真的變了。',
                        'You want to change a temperature limit and keep it after a restart. Read the capabilities to see whether it can be changed and saved, change it, then read the current value to confirm.'),
            'reading': ('先看選的是哪一種讀法，再解釋回傳的數字；同一個數字在不同讀法下意思不同。', 'See which kind of reading was chosen before interpreting the number; the same number means different things.'),
            'course': ('改一項設定的完整步驟', [
                ('先讀能力', '讀能力（SEL 選 supported capabilities）會得到三個答案：可不可以改、是不是每個 namespace 各有一份、能不能存。先看清楚，才不會送出一定失敗的命令。'),
                ('再讀目前的值', '改之前先記下原來的值，要還原時才知道改回什麼。'),
                ('改的時候決定要不要存', '一般只影響到重設或斷電為止。要求保存（SV）的話，下次開機會沿用；不能存的項目要求保存，命令會失敗。'),
                ('等它成功', '成功之後才送的命令，一定用新的設定。成功之前就送出的，可能用新的，也可能用舊的。想分清楚，就先等手上的命令做完。'),
                ('讀回來確認', '成功只表示命令被接受。讀一次目前的值，才知道控制器現在用的是什麼。')],
                '讀能力、記舊值、修改、讀回來，四步走完才算改好。'),
            'names': [('讀設定、改設定 | Get Features、Set Features | FID 選哪一項，SEL 選哪一種讀法', 'Reading and changing | Get Features, Set Features | FID selects the item, SEL what to read'),
                      ('三個能力 | CHANG、NSSPEC、SVBL | 可改、以 namespace 為單位、可存', 'The three capabilities | CHANG, NSSPEC, SVBL | Changeable, per namespace, saveable'),
                      ('讀目前的電源狀態、讀它的能力（自己算的例子） | CDW10=00000002h、CDW10=00000302h | 差在 SEL', 'Reading the power state, or its capabilities (worked example) | CDW10=00000002h, CDW10=00000302h | They differ in SEL'),
                      ('這篇的五個項目 | FID 02h、04h、0Ch、10h、11h | 電源狀態、溫度門檻、自動換狀態、主動降溫、休息時的背景工作', 'The five features here | FID 02h, 04h, 0Ch, 10h, 11h | Power state, temperature threshold, automatic changes, thermal management, background work while resting')],
        },
        'power-state-mental-model': {
            'title': ('電源狀態：耗多少電，換來什麼', 'Power states: what the power buys'),
            'lead': ('裝置最多可以有 32 種電源狀態，從 0 開始編號。編號越大，耗電上限越低或一樣。每一種都有一份說明（PSD），要整份看。',
                     'A device may have up to 32 power states, numbered from 0. A higher number never has a higher power limit. Every state has a description (PSD) that should be read as a whole.'),
            'headers': ('說明裡的項目|回答什麼|小心', 'In the description|What it answers|Careful'),
            'rows': [('耗電上限（MP） | 持續耗電最多多少 | 不是某一瞬間量到的', 'Maximum power (MP) | The sustained limit | Not a momentary reading'),
                     ('閒置、工作時的耗電（IDLP、ACTP） | 平常大概耗多少 | 兩個量法不同，不能直接比', 'Idle and active power (IDLP, ACTP) | Typical use | Measured differently; do not compare them'),
                     ('進入、離開的時間（ENLAT、EXLAT） | 換狀態最多等多久 | 要把兩段加起來', 'Entry and exit time (ENLAT, EXLAT) | The longest wait for a change | Add both parts'),
                     ('相對的快慢 | 和其他狀態比，誰快 | 只有排名，沒有單位', 'Relative speed | Which state is faster | A ranking without a unit')],
            'caption': ('一種電源狀態的說明', 'The description of a state'),
            'example': ('自己算的例子：從甲狀態離開最多 0.1 毫秒，進入乙狀態最多 2.5 毫秒，換過去最多就是 2.6 毫秒。中間還經過別的狀態，每一段都要加。',
                        'A worked example: leaving state A takes at most 0.1 ms and entering state B at most 2.5 ms, so the change takes at most 2.6 ms. If other states lie in between, add every step.'),
            'reading': ('拿規格的例子表練習：選兩種狀態，比較耗電、進出時間和快慢。', 'Practise with the example table of the specification: compare two states by power, times, and speed.'),
            'course': ('怎麼讀一種電源狀態', [
                ('有的狀態會處理讀寫，有的不會', '會處理讀寫的叫 operational。休息用的叫 non-operational，不處理讀寫命令。它不是關機：控制器還是會回應管理命令。'),
                ('讀寫命令會把它叫醒', '休息中有讀寫命令來，控制器會自己回到上一次工作的狀態，再處理命令。所以不會出錯，只是要等。'),
                ('主機自己切換時，先停讀寫', '要主動換到休息狀態，先等手上的讀寫命令都做完，換好之前也不要送新的，不然裝置可能停在你沒預期的狀態。'),
                ('快慢只是排名', '說明裡有四個排名：讀的吞吐量、讀的延遲、寫的吞吐量、寫的延遲，數字越小越好。讀的第 1 名和寫的第 1 名不能放在一起比。'),
                ('可以給一點提示', '換狀態時可以順便說接下來的工作型態（WH），例如很久才來一陣寫入，或是一直連續寫。裝置可以拿來調整，但不保證。'),
                ('還有更徹底的：關掉主電源', '主機可以把整個裝置的主電源拿掉，叫 Runtime D3。裝置會說準備要多久（RTD3E）、回來要多久（RTD3R）；預計閒置的時間，要比兩個加起來長才划算。')],
                '選狀態時，先估計會閒多久，再看醒來要多久。'),
            'names': [('有幾種、每一種的說明 | NPSS、PSD | 在 Identify Controller 裡', 'How many, and each description | NPSS, PSD | In Identify Controller'),
                      ('換電源狀態 | Power Management，FID 02h | PS 選狀態，WH 給提示', 'Changing the state | Power Management, FID 02h | PS selects the state, WH gives a hint'),
                      ('不處理讀寫的狀態 | non-operational power state，NOPS | NOPS＝1', 'A state without I/O | non-operational power state, NOPS | NOPS is one'),
                      ('關掉主電源 | Runtime D3（RTD3），RTD3E、RTD3R | 只有 PCIe；指 D3cold，不是 D3hot', 'Removing main power | Runtime D3 (RTD3), RTD3E, RTD3R | PCIe only; D3cold, not D3hot')],
        },
        'apst-state-machine': {
            'title': ('閒置久了，自己休息', 'Resting after some idle time'),
            'lead': ('主機寫好一張規則表：在每一種狀態閒置多久，就換到哪一種休息狀態。打開之後，控制器自己照表做，叫 Autonomous Power State Transition（APST）。',
                     'The host writes a table: how long to be idle in each state, and which resting state to enter. Once enabled, the controller follows it by itself. This is Autonomous Power State Transition (APST).'),
            'headers': ('情況|控制器怎麼做|補充', 'Situation|What the controller does|Note'),
            'rows': [('沒有打開 | 只有主機叫它換才換 | 預設就是沒有打開', 'Not enabled | Changes only when the host says so | This is the default'),
                     ('打開，而且閒得夠久 | 換到規則寫的休息狀態 | 閒置要連續，中間有命令就重算', 'Enabled and idle long enough | Enters the state in the rule | Idle time must be continuous'),
                     ('正在做的背景工作太耗電 | 不應該自己換過去 | 例如自我檢測', 'Background work needs more power | Should not change by itself | For example a self-test'),
                     ('讀寫命令來了 | 回到上次工作的狀態 | 有沒有打開都一樣', 'An I/O command arrives | Returns to the last working state | Whether enabled or not')],
            'caption': ('自己換狀態的規則', 'When the state changes by itself'),
            'example': ('規則寫「閒置 2 秒，換到 3 號狀態」。1.9 秒時來了一個讀取命令，計時重來。之後連續 2 秒多沒有命令，才會換過去。',
                        'The rule says: after 2 seconds idle, enter state 3. At 1.9 seconds a read arrives and the clock starts again. Only after more than 2 seconds without commands does the state change.'),
            'reading': ('先看現在在哪一種狀態，再找那一種狀態的規則，不要看成目標狀態的規則。', 'Find the rule of the present state, not of the target state.'),
            'picture': rules,
            'course': ('寫一張休息的規則表', [
                ('一種狀態一條規則', '看圖 2。規則放在「現在的狀態」底下：時間（ITPT）是在這裡要閒多久，目標（ITPS）是換到哪裡。時間填 0，表示在這裡不自己換。'),
                ('目標一定要是休息狀態', '只能換到不處理讀寫的狀態。也可以從一種休息狀態換到更深的，像圖 2 的第二步。'),
                ('時間怎麼訂', '太短，一直睡下去又被叫醒，反而更慢也不省電；太長，等於沒開。可以從醒來的時間往回估。'),
                ('休息時的背景工作', '裝置有時想趁閒置整理資料，但整理要多耗電。准不准它暫時超過休息狀態的上限，是另一個開關（NOPPME）。不准的話，整理會往後延，醒來後可能慢一陣子。')],
                '打開只是允許，真的換過去要閒得夠久、而且手上沒有太耗電的工作。'),
            'names': [('自己換狀態 | Autonomous Power State Transition，FID 0Ch | APSTE 是開關', 'Changing by itself | Autonomous Power State Transition, FID 0Ch | APSTE is the switch'),
                      ('一條規則 | ITPT、ITPS | 一條 8 bytes，32 條一共 256 bytes', 'One rule | ITPT, ITPS | 8 bytes each; 32 rules make 256 bytes'),
                      ('閒置 2 秒換到 3 號（自己算的例子） | 規則的低 4 bytes 是 0007D018h | 2000 毫秒和狀態 3', 'After 2 seconds enter state 3 (worked example) | low 4 bytes 0007D018h | 2000 milliseconds and state 3'),
                      ('休息時的背景工作 | Non-Operational Power State Config，FID 11h | NOPPME＝1 准許', 'Background work while resting | Non-Operational Power State Config, FID 11h | NOPPME one allows it')],
        },
        'temperature-event-loop': {
            'title': ('太熱或太冷，通知主機', 'Telling the host about the temperature'),
            'lead': ('主機可以設門檻，溫度碰到就在健康紀錄亮起警告，也可以通知主機。這裡只有通知，不會降速。',
                     'The host sets limits. When a temperature reaches one, a warning appears in the health log and may cause a notice. This only informs; nothing slows down.'),
            'headers': ('要決定的事|有什麼選擇|小心', 'Decision|Choices|Careful'),
            'rows': [('看哪個溫度（TMPSEL） | 綜合溫度，或 8 個感測器中的一個 | 每個感測器的位置由廠商決定', 'Which temperature (TMPSEL) | The composite one, or one of eight sensors | The vendor decides where sensors are'),
                     ('太熱還是太冷（THSEL） | 高的門檻、低的門檻 | 兩個分開設', 'Too hot or too cold (THSEL) | An upper and a lower limit | Set separately'),
                     ('門檻多少（TMPTH） | 用絕對溫度 K 填 | 攝氏要加 273', 'The limit (TMPTH) | In kelvins | Add 273 to degrees Celsius'),
                     ('緩衝多少（TMPTHH） | 退回多少才算結束 | 裝置支援才能設', 'The margin (TMPTHH) | How far back until it ends | Only if supported')],
            'caption': ('設一個溫度門檻', 'Setting a temperature limit'),
            'example': ('門檻 70 °C，緩衝 5 °C。升到 70 °C 時開始警告；降到 66 °C 還在警告，要低於 65 °C 才結束。',
                        'The limit is 70 °C with a margin of 5 °C. The warning begins at 70 °C, is still there at 66 °C, and ends only below 65 °C.'),
            'reading': ('分清楚開始和結束的條件：開始是「到達」，結束是「低於」，差一個等號。', 'Separate the conditions: it begins on reaching the limit and ends only below the lower value.'),
            'picture': hysteresis,
            'course': ('從設門檻到收到通知', [
                ('為什麼要緩衝', '看圖 3。溫度常在門檻附近上上下下。沒有緩衝，就會一下通知、一下結束。有了緩衝（hysteresis），要退回一段才算結束。'),
                ('警告先出現在健康紀錄', '溫度過了門檻，健康紀錄（SMART／Health Information）的溫度警告（TTC）會亮。這是現在的狀態，隨時可以去讀。'),
                ('要不要通知，另外設', '想收到通知，還要在另一項設定（Asynchronous Event Configuration）裡打開，而且主機要先放好等通知的命令。'),
                ('沒收到通知時怎麼查', '先讀健康紀錄，看警告有沒有亮。亮了卻沒通知，查通知的開關；沒亮，查門檻和實際溫度，單位有沒有弄錯。')],
                '先看警告有沒有亮，再查通知有沒有開。'),
            'names': [('溫度門檻 | Temperature Threshold，FID 04h | TMPSEL、THSEL、TMPTH、TMPTHH', 'Temperature limit | Temperature Threshold, FID 04h | TMPSEL, THSEL, TMPTH, TMPTHH'),
                      ('溫度警告 | TTC | 在 Critical Warning 裡', 'Temperature warning | TTC | In Critical Warning'),
                      ('綜合溫度 70 °C、緩衝 5 °C（自己算的例子） | CDW11=01400157h | 157h 是 343 K，大約 70 °C', 'Composite limit 70 °C, margin 5 °C (worked example) | CDW11=01400157h | 157h is 343 K, about 70 °C')],
        },
        'hctm-control-loop': {
            'title': ('太熱時，讓裝置自己降速', 'Letting the device slow itself down'),
            'lead': ('主機給兩個溫度。到第一個（TMT1），控制器開始降溫，盡量不影響速度；到第二個（TMT2），不管慢多少都要降溫。這叫 Host Controlled Thermal Management（HCTM）。',
                     'The host gives two temperatures. At the first (TMT1) the controller starts cooling with as little effect on speed as possible; at the second (TMT2) it cools no matter how slow it gets. This is Host Controlled Thermal Management (HCTM).'),
            'headers': ('溫度|控制器怎麼做|速度', 'Temperature|What the controller does|Speed'),
            'rows': [('低於第一個 | 照常 | 不受影響', 'Below the first | Nothing special | Not affected'),
                     ('在兩個之間 | 輕微降速 | 盡量少受影響', 'Between the two | Slows down a little | As little effect as possible'),
                     ('到了第二個 | 強力降溫 | 可能慢很多', 'At the second | Cools with all means | May become much slower')],
            'caption': ('兩個溫度，三種做法', 'Two temperatures, three behaviours'),
            'example': ('第一個設 70 °C，第二個設 80 °C。拷貝大檔時升到 72 °C，速度稍微慢一點；停在 72 °C 附近就好。如果散熱孔被擋住，衝到 80 °C，速度會掉很多。',
                        'The limits are 70 °C and 80 °C. A large copy heats the device to 72 °C and it becomes slightly slower. If the vents are blocked and it reaches 80 °C, the speed drops sharply.'),
            'reading': ('看圖時沿著溫度線走，找出它在哪裡越過兩條界線。', 'Follow the temperature curve and find where it crosses the two limits.'),
            'picture': two_temperatures,
            'course': ('兩個溫度怎麼用', [
                ('和上一節的門檻不同', '上一節只是通知，這裡是真的會降速。兩者分開設定，可以只用其中一個。'),
                ('數字有範圍', '裝置會說最低（MNTMT）和最高（MXTMT）可以設多少，超出範圍會失敗。兩個都設的話，第一個一定要比第二個低。填 0 表示那一段不用。'),
                ('什麼時候恢復', '溫度降到比第一個還低，控制器應該恢復原來的速度。真正恢復的溫度由廠商決定，所以同樣的數字，不同廠牌表現會不同。'),
                ('怎麼知道真的動過', '健康紀錄裡有次數和時間：進入輕微降速幾次、多久，強力降溫幾次、多久。要查「為什麼變慢」，先看這幾個數字有沒有增加。')],
                '主機給界線，怎麼降由裝置決定，效果看健康紀錄。'),
            'names': [('主動降溫 | Host Controlled Thermal Management，FID 10h | 可以存起來', 'Thermal management | Host Controlled Thermal Management, FID 10h | Saveable'),
                      ('兩個溫度和範圍 | TMT1、TMT2；MNTMT、MXTMT | 單位是 Kelvin', 'The two temperatures and their range | TMT1, TMT2; MNTMT, MXTMT | In kelvins'),
                      ('70 °C 和 80 °C，並且存起來（自己算的例子） | CDW10=80000010h、CDW11=01570161h | 343 K 和 353 K', '70 °C and 80 °C, saved (worked example) | CDW10=80000010h, CDW11=01570161h | 343 K and 353 K'),
                      ('動過幾次、多久 | Thermal Management Temperature 1／2 Transition Count、Total Time | 在 SMART 紀錄裡', 'How often and how long | Thermal Management Temperature 1/2 Transition Count, Total Time | In the SMART log')],
        },
    },
    'claims': {
        'READ-FIRST': ('Get Features 是用來讀設定的管理命令。順序是：找到 FID、讀能力，再讀目前、預設或保存的值。',
                       'Get Features is the admin command that reads a setting. Find the FID, read the capabilities, then read the current, default, or saved value.'),
        'GET-SELECT': ('CDW10 的 SEL 選要讀什麼：000b 目前的值、001b 預設值、010b 保存的值、011b 支援的能力，其他保留。FID 選哪一項設定。',
                       'SEL in CDW10 selects what to read: 000b current, 001b default, 010b saved, 011b supported capabilities; other values are reserved. FID selects the feature.'),
        'GET-SAVED': ('要求讀保存的值，但那一項不能存，或還沒有存過，控制器會當成讀預設值。所以讀得到，不代表有人存過。',
                      'If the saved value is requested but the feature cannot be saved or has no saved value yet, the controller acts as if the default had been requested. A successful read does not prove that something was saved.'),
        'GET-UIDX': ('CDW14 的 UIDX 只有在控制器支援 UUID List、而且那一項設定需要指出廠商定義時才有意義；沒有用到時保留為 0。',
                     'UIDX in CDW14 matters only if the controller supports the UUID List and the feature needs it to select a vendor definition; otherwise it stays zero.'),
        'GET-CAP': ('SEL＝011b 時，完成項目的 DW0 用三個 bit 回答：可不可以改（CHANG）、是不是以 namespace 為單位（NSSPEC）、能不能存（SVBL）。這不是設定的值。',
                    'With SEL 011b, DW0 of the completion entry answers with three bits: changeable (CHANG), specific to a namespace (NSSPEC), saveable (SVBL). These are not the value of the setting.'),
        'GET-STATUS': ('Get Features 指定了不適用的 Controller Identifier 時，會得到錯誤碼 1Fh（Invalid Controller Identifier）；要和錯誤類型 SCT 一起看，不能只比數字。',
                       'If Get Features names a Controller Identifier that does not apply, it ends with status 1Fh (Invalid Controller Identifier). Read it together with the status type SCT, not by the number alone.'),
        'SET-DPTR': ('Set Features 的 DPTR 只有在那一項設定需要資料結構時才用。用 PRP 指向資料時，不可以指向 PRP List，因為資料最多只能跨過一次記憶體頁的邊界。',
                     'DPTR of Set Features is used only if the feature has a data structure. With PRPs it must not point to a PRP List, because the data may cross at most one page boundary.'),
        'SET-SAVE': ('CDW10 的 SV＝1 要求把值存起來，重設和斷電之後還能用。那一項不能存的話，會得到 Feature Identifier Not Saveable，所以先讀 SVBL。',
                     'SV one in CDW10 asks for the value to be saved across resets and power cycles. If the feature cannot be saved, the command ends with Feature Identifier Not Saveable, so read SVBL first.'),
        'SET-AFTER': ('Set Features 成功之後才送出的命令，必須用新的設定。想清楚分開新舊，主機應該先等進行中的命令完成，再改設定。',
                      'Commands submitted after Set Features has succeeded must use the new setting. For a clear boundary the host should let outstanding commands finish before the change.'),
        'FID-SCOPE': ('這五項設定都以控制器為單位。裝置不能存這些設定的話，FID 02h、04h、0Ch、11h 在斷電和重設後不會保留，FID 10h 會；能存的話，看有沒有存過。只有 FID 0Ch 需要另外的資料結構，256 bytes。',
                      'All five features apply to the controller. If the device cannot save them, FID 02h, 04h, 0Ch, and 11h do not persist across power cycles and resets, while FID 10h does; if it can, what counts is whether a value was saved. Only FID 0Ch uses a data structure, of 256 bytes.'),
        'POWER-STATES': ('控制器必須至少有一種電源狀態，最多可以有 32 種，編號從 0 開始連續。0 號的耗電上限最高；後面每一種的上限，不會比前一種高。',
                         'A controller must have at least one power state and may have up to 32, numbered consecutively from 0. State 0 has the highest power limit; no later state exceeds the one before it.'),
        'POWER-METRICS': ('每一種狀態有一份說明（PSD）：耗電上限（MP）、處不處理讀寫（NOPS）、進出時間（ENLAT、EXLAT）、閒置和工作時的耗電（IDLP、ACTP），以及相對的快慢。MP 是持續耗電的上限；IDLP 和 ACTP 的量測條件不同，不能拿單次瞬間功耗互相比。',
                          'Each state has a description (PSD): maximum power (MP), whether it processes I/O (NOPS), entry and exit times (ENLAT, EXLAT), idle and active power (IDLP, ACTP), and relative speed. MP is a sustained limit; IDLP and ACTP are measured under different conditions and cannot be compared by single momentary readings.'),
        'TRANSITION': ('從一種狀態換到另一種，最多需要：舊狀態的離開時間（EXLAT）加上新狀態的進入時間（ENLAT）。連續換好幾種，就把每一段加起來。',
                       'The longest time for a change is the exit time (EXLAT) of the old state plus the entry time (ENLAT) of the new one. For a sequence of changes, add every step.'),
        'RELATIVE': ('相對的讀寫吞吐量和延遲，數字越小越好，但只能同一種和同一種比。讀的數字和寫的數字相等，不代表實際快慢一樣。',
                     'For relative throughput and latency a smaller number is better, but only within the same characteristic. Equal numbers for reading and writing do not mean equal speed.'),
        'NONOP': ('休息狀態（non-operational）不處理讀寫命令，但可以存取 property、PMR、CMB，也可以處理管理命令和它啟動的背景工作。做這些事時，耗電可以超過這個狀態宣稱的上限，但不可以超過最近一次工作狀態的上限。',
                  'A non-operational state processes no I/O commands, but property, PMR, and CMB accesses, admin commands, and the background work they start are allowed. For these the controller may exceed the power of the state, but not the limit of the most recent operational state.'),
        'NONOP-IO': ('主機要換到休息狀態之前，應該先等讀寫命令都完成，換好之前也不要送新的。休息中有讀寫命令來，控制器必須自己回到最近的工作狀態來處理。',
                     'Before selecting a non-operational state the host should wait for outstanding I/O and send no new I/O until the change completes. If an I/O command arrives, the controller must return by itself to the most recent operational state.'),
        'FID02': ('FID 02h 的 CDW11：bits 4:0（PS）選電源狀態，bits 7:5（WH）給工作型態的提示。PS 必須是裝置有的狀態（看 NPSS）；沒有的話，控制器必須中止命令，建議用的錯誤是 Invalid Field in Command。',
                  'In CDW11 of FID 02h, bits 4:0 (PS) select the state and bits 7:5 (WH) give a workload hint. PS must be a state the device has (see NPSS); otherwise the controller must abort the command and should use Invalid Field in Command.'),
        'WORKLOAD': ('WH＝000b 是沒有提示。001b 是很久才來一陣寫入：閒置五分鐘、32 筆 1 MiB 的隨機寫入、再閒置 30 秒。010b 是一直連續寫：80,000 筆 128 KiB。其他值保留。',
                     'WH 000b gives no hint. 001b stands for long pauses with a burst: five minutes idle, 32 random writes of 1 MiB, 30 seconds idle. 010b stands for steady sequential writing: 80,000 writes of 128 KiB. Other values are reserved.'),
        'RTD3': ('RTD3E 是進入前要準備多久，RTD3R 是恢復供電後多久能處理讀寫，主機可以用兩者的和判斷閒置夠不夠久。這裡的 RTD3 指 PCIe 的 D3cold（主電源拿掉），不包含 D3hot。',
                 'RTD3E is the time to prepare, RTD3R the time from power on until I/O works; the host may use their sum to judge whether a pause is long enough. RTD3 here means PCIe D3cold, with main power removed, and does not include D3hot.'),
        'FID04': ('FID 04h 可以替綜合溫度和最多八個感測器設「太熱」和「太冷」的門檻，單位是 Kelvin。溫度大於或等於高門檻，或小於或等於低門檻，健康紀錄的 TTC 就設為 1，並且可能觸發通知。',
                  'FID 04h sets upper and lower limits for the composite temperature and up to eight sensors, in kelvins. When a temperature is at or above its upper limit, or at or below its lower limit, TTC in the health log is set to one, which may trigger a notice.'),
        'HYST': ('TMPSEL 選哪個溫度，THSEL 選高門檻或低門檻，TMPTH 是門檻，TMPTHH 是緩衝。「太熱」要到溫度低於「門檻減緩衝」才結束；「太冷」要到溫度高於「門檻加緩衝」才結束。',
                 'TMPSEL selects the temperature, THSEL the upper or lower limit, TMPTH is the limit and TMPTHH the margin. An over-temperature event ends when the temperature falls below the limit minus the margin; an under-temperature event ends when it rises above the limit plus the margin.'),
        'FID0C': ('FID 0Ch 的 APSTE＝1 打開自己換狀態的功能（APST），預設是 0。打開只表示控制器可以照表自己換，不保證一定會進到某個狀態。',
                  'APSTE one in FID 0Ch enables autonomous transitions (APST); the default is zero. It permits the controller to follow the table and does not guarantee that a particular state is reached.'),
        'APST-ENTRY': ('規則表固定 256 bytes，32 條，每條 8 bytes。bits 31:8（ITPT）是要閒置幾毫秒，bits 7:3（ITPS）是要換到哪個休息狀態。ITPT＝0，表示在那個狀態不自己換。',
                       'The table has a fixed size of 256 bytes: 32 entries of 8 bytes. Bits 31:8 (ITPT) give the idle time in milliseconds, bits 7:3 (ITPS) the non-operational state to enter. ITPT zero disables the change for that state.'),
        'APST-NOPPME': ('APSTE 管「閒久了要不要自己換」，NOPPME 管「休息時控制器自己的背景工作可不可以多耗電」。這是兩個獨立的開關，四種組合都可能。',
                        'APSTE decides whether the controller changes by itself after idling; NOPPME decides whether its own background work may use more power while resting. The switches are independent, and all four combinations exist.'),
        'FID10': ('FID 10h 的 CDW11：bits 31:16（TMT1）是第一個溫度，bits 15:0（TMT2）是第二個，單位都是 Kelvin；填 0 表示不用那一段。',
                  'In CDW11 of FID 10h, bits 31:16 (TMT1) hold the first temperature and bits 15:0 (TMT2) the second, both in kelvins; zero disables that part.'),
        'HCTM': ('兩個溫度各自不是 0 時，那一個就必須在 MNTMT 到 MXTMT 之間；兩個都設了，TMT1 必須小於 TMT2，否則以 Invalid Field in Command 中止。到了 TMT1，控制器應該開始降溫，盡量不影響速度；到了 TMT2，必須開始降溫，不管慢多少。恢復的溫度由廠商決定。',
                 'Each temperature that is not zero must lie between MNTMT and MXTMT, and if both are set, TMT1 must be below TMT2; otherwise the command ends with Invalid Field in Command. At TMT1 the controller should start cooling with minimal effect on speed; at TMT2 it must start cooling regardless of speed. The temperature at which this ends is vendor specific.'),
        'FID11': ('FID 11h 的 NOPPME＝1，控制器自己的背景工作可以暫時超過休息狀態的耗電上限，但不超過上一個工作狀態的上限。NOPPME＝0 時，這類工作不可以超過休息狀態的上限。',
                  'With NOPPME one in FID 11h, the controller’s own background work may briefly exceed the limit of the resting state, up to that of the last operational state. With NOPPME zero it must stay within the limit of the resting state.'),
        'OBSERVE': ('設定完要看實際效果：健康紀錄（SMART／Health Information）有綜合溫度、溫度警告（TTC）、超過警告溫度的時間、兩段降溫的次數和時間，以及各感測器的讀數。再和主機量到的延遲對照。',
                    'After a setting, look at the effect: the health log (SMART / Health Information) has the composite temperature, the temperature warning (TTC), the time above the warning temperature, the number and duration of both cooling stages, and the sensor readings. Compare them with the latency seen by the host.'),
    },
    'questions': {
        'feature-values': ('同一項設定，為什麼可以讀出四種東西？', 'Why can four different things be read for one setting?',
                           '它們回答不同的問題：現在用什麼、預設是什麼、重新開機後會用什麼，還有能不能改、能不能存。讀之前要先選。', 'They answer different questions: what is in use, what the default is, what will be used after a restart, and whether it can be changed or saved. Choose before reading.'),
        'power-latency': ('最省電的狀態，為什麼不一定最適合？', 'Why is the state with the lowest power not always the best?',
                          '因為醒來要時間。如果讀寫斷斷續續，一直睡又一直醒，省下的電不多，每次卻都要等。', 'Because waking up takes time. If I/O keeps coming in small pieces, the device falls asleep and wakes again and again: little power is saved and every wake-up is a wait.'),
        'apst': ('自己換狀態的規則裡，時間和目標各是什麼意思？', 'What do the time and the target in an automatic rule mean?',
                 '時間是「在現在這個狀態連續閒置多久」，目標是「換到哪個休息狀態」。中間有讀寫命令來，時間就重算。', 'The time is how long the device must be idle in its present state, the target is the resting state to enter. An I/O command in between starts the clock again.'),
        'thermal-controls': ('設了溫度門檻，裝置太熱時會自己降速嗎？', 'A temperature limit is set. Does the device slow down when it gets too hot?',
                             '不會因為這個門檻降速，它只負責警告和通知。要裝置照你給的溫度降速，要另外設 Host Controlled Thermal Management。', 'Not because of this limit, which only warns and notifies. To slow down at temperatures you choose, set Host Controlled Thermal Management as well.'),
    },
}
