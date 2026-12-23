"""Device Self-test in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def test_story(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('一次自我檢測的經過', 'One self-test from start to result')
    caption = t('圖 1　一次自我檢測的經過。命令在②就完成了，測試本身還在背景進行；要一直看③，直到出現④的結果。',
                'Figure 1. One self-test from start to result. The command is complete at ②, while the test goes on in the background; keep looking at ③ until the result in ④ appears.')
    out = [text(104, 22, t('主機', 'Host'), size=16, weight=700), text(316, 22, 'SSD', size=16, weight=700)]
    left = {0: t('① 請裝置開始檢測', '① Ask for a test'), 2: t('③ 隔一陣子看進度', '③ Look at the progress'), 3: t('④ 讀結果', '④ Read the result')}
    right = [t('② 回報：開始了', '② Answer: started'), t('在背景一段一段檢查', 'Tests part after part'), t('寫著做到百分之幾', 'Shows the percentage'), t('留著最近 20 次結果', 'Keeps the last 20 results')]
    for i in range(4):
        y = 36 + i * 74
        if i in left:
            out += [rect(6, y, 170, 48, 'command'), text(91, y + 29, left[i], size=14, weight=700)]
        out += [rect(236, y, 178, 48, 'success' if i == 3 else 'object'), text(325, y + 29, right[i], size=14)]
        if i < 3:
            out.append(line([(325, y + 48), (325, y + 74)]))
    out += [line([(176, 60), (236, 60)]), line([(236, 208), (176, 208)]), line([(236, 282), (176, 282)])]
    return figure(title, caption, out, 318)


def reset_effect():
    out = [text(6, 20, '簡短', size=15, anchor='start', weight=700), rect(6, 30, 150, 44, 'success'), text(81, 57, '檢測中', size=14),
           rect(196, 30, 218, 44, 'decision'), text(305, 57, '取消，記下一筆結果', size=14),
           text(6, 112, '完整', size=15, anchor='start', weight=700), rect(6, 122, 150, 44, 'success'), text(81, 149, '檢測中', size=14),
           rect(196, 122, 218, 44, 'success'), text(305, 149, '從中斷的地方附近接著做', size=14),
           line([(176, 8), (176, 176)], True, tip=False), text(176, 196, '重設', size=14, weight=700)]
    return figure('重設對兩種檢測的影響', '圖 2　檢測做到一半，控制器被重設。簡短的那種直接取消；完整的那種會接著做，斷電再上電也一樣。', out, 208)


def read_result():
    out = [rect(60, 6, 300, 44, 'decision'), text(210, 33, '有沒有完成，有沒有失敗？', size=15, weight=700),
           line([(120, 50), (120, 84)]), text(112, 72, '沒問題', size=13, anchor='end'), rect(6, 84, 170, 44, 'success'), text(91, 111, '到此為止', size=14),
           line([(300, 50), (300, 84)]), text(308, 72, '有一段失敗', size=13, anchor='start'),
           rect(196, 84, 218, 44, 'decision'), text(305, 111, '知道是哪一段嗎？', size=15, weight=700),
           line([(305, 128), (305, 166)]), text(313, 152, '知道', size=13, anchor='start'),
           rect(196, 166, 218, 44), text(305, 193, '看段落編號', size=14), line([(305, 210), (305, 240)]),
           rect(196, 240, 218, 44, 'decision'), text(305, 267, '「位置有效」亮著嗎？', size=15, weight=700),
           line([(305, 284), (305, 322)]), text(313, 308, '亮著', size=13, anchor='start'),
           rect(196, 322, 218, 44), text(305, 349, '這是其中一個壞掉的位置', size=14),
           line([(196, 262), (91, 262), (91, 322)]), text(99, 300, '沒亮', size=13, anchor='start'), rect(6, 322, 170, 44), text(91, 349, '不要看位置欄位', size=14)]
    return figure('讀一筆檢測結果的順序', '圖 3　讀一筆檢測結果的順序。每個欄位都要先確認它有效才看；不知道是哪一段時，跳過段落編號，直接看「位置有效」。', out, 376)


REPORT = {
    'id': 'base-device-self-test',
    'summary': '請 SSD 自己檢查自己：怎麼開始、怎麼看進度、怎麼讀結果。',
    'intro': ('一台伺服器的 SSD 最近偶爾會卡一下，管理員想知道是不是快壞了，但機器還在服務，不能停下來拆。Device Self-test 就是請 SSD 自己檢查自己：檢查記憶體、檢查媒體讀不讀得到，最後留下一份結果，過程中裝置還能繼續工作。',
              'An SSD in a server has started to stall now and then. The administrator wants to know whether it is failing, but the machine is in use and cannot be opened. A device self-test asks the SSD to examine itself, for example its memory and its media, and to leave a result, while it goes on working.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('先決定要測什麼', '可以只測控制器，也可以連某一個 namespace（一塊格式化好的儲存空間）一起測。檢測分簡短和完整兩種。',
              'Decide what to test', 'Test only the controller, or include a namespace (one formatted storage space). There is a short and an extended test.'),
             ('命令成功只代表開始了', '檢測在背景進行。做到哪裡、有沒有做完，要另外去讀檢測紀錄。',
              'Success of the command means started', 'The test runs in the background. Its progress and its end are in the self-test log.'),
             ('結果要照順序讀', '先看有沒有失敗，再看是哪一段，最後才看位置。沒有標示有效的欄位不能用。',
              'Read the result in order', 'First whether something failed, then which part, and only then the location. Fields not marked valid cannot be used.')],
    'why_heading': ('一次檢測的經過', 'How one test goes'),
    'why': [('圖 1 是整個過程。主機①送出命令，裝置②馬上回報「開始了」，然後在背景一段一段檢查。主機③隔一陣子去看做到百分之幾，做完之後④讀結果。常見的錯誤是把②當成檢測通過，其實那時候什麼都還沒檢查。',
             'Figure 1 shows the whole path. The host sends the command ①, and the device answers at once that it has started ②; it then works through the parts in the background. The host looks at the percentage now and then ③ and reads the result at the end ④. A common mistake is to take ② as a passed test, when nothing has been tested yet.'),
            ('檢測每一段測什麼，由廠商決定，規格只舉例，例如寫入記憶體再讀回來比對、隨機讀取媒體。所以結果可以拿來和同一顆的過去比，不適合拿來比較兩家的產品。',
             'What each part tests is up to the manufacturer. The specification only gives examples, such as writing a pattern to memory and reading it back, or reading the media at random. Compare results with earlier ones of the same device rather than between products.')],
    'picture': test_story,
    'modules': {
        'selftest-command-state-machine': {
            'title': ('開始一次檢測', 'Starting a test'),
            'lead': ('開始之前先想好兩件事：要不要把 namespace 一起測，要簡短的還是完整的。開始之後，同時間通常只能有一個檢測在進行。',
                     'Decide two things first: whether to include namespaces, and whether to run the short or the extended test. Usually only one test can run at a time.'),
            'headers': ('比較|簡短|完整', 'Compare|Short|Extended'),
            'rows': [('要多久 | 應該在兩分鐘內 | 裝置自己會說大約幾分鐘', 'How long | Should finish within two minutes | The device states the time in minutes'),
                     ('中途被重設 | 取消 | 重設後接著做，斷電也一樣', 'A reset in between | Cancelled | Continues afterwards, also after a power loss'),
                     ('格式化或整顆清除 | 受影響就取消 | 受影響就取消', 'Format or sanitize | Cancelled if affected | Cancelled if affected'),
                     ('適合什麼時候 | 想快速確認一下 | 懷疑裝置有問題，要仔細查', 'Good for | A quick check | A careful look at a suspicious device')],
            'caption': ('簡短和完整的差別', 'Short and extended compared'),
            'example': ('簡短檢測跑到一半，管理員又送出完整檢測。第二個命令會被拒絕，裝置回報「已經在檢測了」；不會排隊，也不會取代第一個。想換，要先取消目前這一次。',
                        'A short test is running when the administrator asks for an extended one. The second command is rejected with “self-test in progress”; it is neither queued nor does it replace the first. Abort the current test before starting another.'),
            'reading': ('讀命令的處理表時，先分兩半：上半是「已經有檢測在進行」，下半是「沒有」。同一個命令在兩邊的結果不同。', 'The command processing table has two halves: a test is already running, or not. The same command behaves differently in each.'),
            'picture': reset_effect,
            'course': ('從送出命令到背景檢測', [
                ('先問裝置能不能測', '不是每顆 SSD 都有這個功能。控制器的自我介紹（Identify Controller）會說支不支援（DSTS）、完整檢測大約要幾分鐘（EDSTT），以及同時間能有幾個檢測（SDSO）：有的整顆裝置只能有一個，有的每個控制器各一個。'),
                ('決定要不要包含 namespace', '命令裡的 NSID 決定範圍：可以只測控制器，可以指定一個 namespace，也可以說「全部」。要簡短、完整還是取消，則寫在 STC。全部是指開始那一刻，這個控制器看得到的所有 namespace；之後才加進來的不算。'),
                ('命令很快就回來', '裝置檢查參數、把狀態改成「檢測中」、開始檢測，接著就回報命令完成。所以收到成功時，檢測才剛開始。'),
                ('檢測中照常使用', '有些命令可以和檢測同時處理；有些不行，裝置就先暫停檢測，處理完那個命令再繼續。哪些要暫停由廠商決定，所以檢測期間回應變慢是正常的。'),
                ('哪些事會讓它取消', '看圖 2。控制器重設（Controller Level Reset）時，簡短的取消，完整的會接著做。主機自己要求取消、開始清除整顆裝置（sanitize）、格式化（Format NVM）到正在測的 namespace，兩種都會取消。取消也會留下一筆結果。')],
                '送出命令只是開始；要知道結果，得去讀檢測紀錄。'),
            'names': [('請裝置檢測的命令 | Device Self-test | 用 STC 選動作', 'The command | Device Self-test | STC selects the action'),
                      ('簡短、完整、取消 | short、extended、abort | 還有廠商自訂的一種', 'Short, extended, cancel | short, extended, abort | There is also a vendor-specific one'),
                      ('主機要求的整理 | Host-Initiated Refresh | 也算一種檢測，不看 namespace 編號', 'Refresh asked for by the host | Host-Initiated Refresh | Counts as a test; ignores the namespace number'),
                      ('要測哪個 namespace | NSID | 0 是只測控制器', 'Which namespace | NSID | Zero means only the controller'),
                      ('支不支援 | OACS 的 DSTS | 在 Identify Controller 裡', 'Whether it is supported | DSTS in OACS | In Identify Controller'),
                      ('完整檢測大約多久 | EDSTT | 以分鐘計', 'Time of the extended test | EDSTT | In minutes'),
                      ('同時間能有幾個 | DSTO 的 SDSO | 整顆一個，或每個控制器一個', 'How many at a time | SDSO in DSTO | One per device or one per controller'),
                      ('已經在檢測了 | Device Self-test in Progress | 新命令被拒絕的狀態碼', 'A test is already running | Device Self-test in Progress | Status of the rejected command')],
        },
        'selftest-observe-results': {
            'title': ('看進度，讀結果', 'Progress and results'),
            'lead': ('檢測紀錄分兩部分：開頭說「現在做到哪裡」，後面留著最近 20 次的結果，最新的在最前面。',
                     'The self-test log has two parts: the beginning says how far the current test is, and the rest keeps the last 20 results with the newest first.'),
            'headers': ('想知道什麼|看哪裡|什麼時候不能用', 'What you want to know|Where to look|When it cannot be used'),
            'rows': [('現在有沒有在檢測，做了多少 | 紀錄開頭的狀態和百分比 | 沒有在檢測時，百分比沒有意義', 'Is a test running, and how far | Status and percentage at the beginning | The percentage means nothing when no test runs'),
                     ('上次有沒有通過 | 最新一筆的結果 | 空的那幾筆不算', 'Did the last test pass | The newest result | Empty entries do not count'),
                     ('哪一段失敗 | 那一筆的段落編號 | 只有「知道是哪一段失敗」時才有效', 'Which part failed | The segment number of the entry | Valid only when the failing part is known'),
                     ('壞在哪個位置 | 那一筆的位置欄位 | 旁邊的「有效」記號沒亮就不能用', 'Where it failed | The location in the entry | Not usable unless its valid mark is set')],
            'caption': ('檢測紀錄怎麼查', 'Looking things up in the self-test log'),
            'example': ('最新一筆說「有一段失敗，是第 7 段」，而「位置有效」也亮著。這時可以記下段落和位置，但位置只是其中一個壞掉的地方，不代表別處都好。',
                        'The newest entry says that a part failed, that it was part 7, and that the location is valid. Note both, but the location is only one of the failing places; others may exist.'),
            'reading': ('先在圖裡找到「現在的狀態」和「過去的結果」兩部分，再看一筆結果裡有哪些欄位要先確認有效。', 'Find the two parts first, the current status and the past results; then see which fields of a result must be checked for validity.'),
            'picture': read_result,
            'course': ('把結果讀對', [
                ('先看現在還有沒有在測', '檢測紀錄的編號（LID）是 06h。開頭寫著目前是哪一種檢測（DSTOS）、做了百分之幾（DSTCS）。如果寫「沒有在檢測」，旁邊的百分比就不用看。裝置會先把結果寫好，才把狀態改成沒有在檢測，所以看到「沒有」時，結果已經在了。'),
                ('最新的在第一筆', '紀錄留 20 筆，新的一次會把舊的往後推。沒用到的位置會標成空的。被取消的檢測也佔一筆，不要把它當成失敗。'),
                ('先分清楚是哪一種結束', '結果（DSTR）分好幾種：沒有問題、被取消（會說明原因）、檢測沒辦法做完、有一段失敗。只有「有一段失敗」才需要往下查是哪一段。'),
                ('再看段落和位置', '看圖 3。知道是哪一段時，才看段落編號（SEGN）。位置（FLBA）、namespace 編號（NSID）、錯誤碼各有一個「有效」記號，亮著才能用；例如 FVLD 管的就是位置。不要因為數字看起來像真的，就當成真的。'),
                ('位置只是其中一個', '就算有好幾處壞掉，也只會寫出一個位置。要知道還有沒有別的，得另外去讀那一片範圍，或再測一次。')],
                '先看結果，再看段落，最後看位置，每一步都先確認有效。'),
            'names': [('檢測紀錄 | Device Self-test log page，06h | 用 Get Log Page 讀，共 564 bytes', 'The self-test log | Device Self-test log page, 06h | Read with Get Log Page; 564 bytes'),
                      ('現在的狀態、百分比 | DSTOS、DSTCS | 在紀錄最前面', 'Current status, percentage | DSTOS, DSTCS | At the beginning of the log'),
                      ('第 1 到 20 筆結果 | RDS1 到 RDS20 | 每筆 28 bytes，RDS1 最新', 'Results 1 to 20 | RDS1 to RDS20 | 28 bytes each; RDS1 is the newest'),
                      ('怎麼結束的 | DSTR | 空的那筆是 Fh', 'How it ended | DSTR | An empty entry is Fh'),
                      ('哪一段失敗 | SEGN | 只在 DSTR＝7h 時有效', 'Which part failed | SEGN | Valid only when DSTR is 7h'),
                      ('有效記號 | NSIDVLD、FVLD、SCTVLD、SCVLD | 各管一個欄位', 'Valid marks | NSIDVLD, FVLD, SCTVLD, SCVLD | One for each field'),
                      ('壞掉的位置 | Failing LBA（FLBA） | 多處壞掉也只寫一個', 'Where it failed | Failing LBA (FLBA) | Only one, even if several failed'),
                      ('當時的通電時數 | POH | 不含低耗電的時間', 'Power-on hours at the time | POH | Without time in a low power state')],
        },
    },
    'claims': {
        'SELFTEST-GATE': ('開始之前，先讀控制器的自我介紹（Identify Controller）。OACS 的 DSTS 說支不支援；EDSTT 是完整檢測在最高功率狀態（power state 0）下大約幾分鐘；DSTO 的 SDSO 說同時間是整顆裝置只能有一個檢測，還是每個控制器各一個。',
                          'Read Identify Controller before starting. DSTS in OACS says whether the command is supported; EDSTT is the nominal time of the extended test in minutes in power state 0; SDSO in DSTO says whether one test may run in the whole subsystem or one per controller.'),
        'SELFTEST-NSID': ('NSID 決定要包含哪個 namespace：0 是只測控制器；FFFFFFFFh 是開始那一刻，附加在這個控制器上、存取得到的所有 namespace。指定單一編號時，編號不合法回報 Invalid Namespace or Format；合法但沒有配置，或沒有附加到這個控制器，回報 Invalid Field in Command。Host-Initiated Refresh 不看 NSID。',
                          'NSID selects the namespaces: 0 tests only the controller, and FFFFFFFFh includes every attached namespace accessible through the controller when the test starts. For a single number, an invalid one ends with Invalid Namespace or Format; a valid one that is not allocated or not attached to this controller ends with Invalid Field in Command. Host-Initiated Refresh ignores NSID.'),
        'SELFTEST-STC': ('STC（CDW10 的位元 3:0）選擇動作：1h 簡短、2h 完整、3h Host-Initiated Refresh、Eh 廠商自訂、Fh 取消，其他保留。只有廠商自訂時，CDW15 的 DSTP 才有意義。',
                         'STC (CDW10 bits 3:0) selects the action: 1h short, 2h extended, 3h Host-Initiated Refresh, Eh vendor specific, Fh abort; others are reserved. DSTP in CDW15 has a meaning only for the vendor-specific action.'),
        'SELFTEST-INPROGRESS': ('已經有檢測在進行時，再要求簡短、完整或 Host-Initiated Refresh，都必須以 Device Self-test in Progress 拒絕；廠商自訂的由廠商決定。要求取消（Fh）時，控制器依序：中止檢測、寫下一筆結果、把目前狀態清掉、成功完成命令。',
                                'While a test is running, a new request for a short test, an extended test, or Host-Initiated Refresh must be aborted with Device Self-test in Progress; a vendor-specific one is up to the vendor. For an abort (Fh) the controller aborts the test, creates a result entry, clears the current status, and completes the command, in that order.'),
        'SELFTEST-COMPLETION': ('這個命令完成，只表示「開始」或「取消」已經處理，不表示檢測做完了。狀態碼 1Dh 表示已經有檢測在進行。命令的結果和之後讀到的檢測紀錄（06h）是兩回事，要分開記。',
                                'Completion of this command only means that the start or the abort was processed, not that the test has finished. Status 1Dh means that a test is already running. Keep the command result apart from the self-test log (06h) read later.'),
        'SELFTEST-BACKGROUND': ('檢測在背景進行，由一段一段的廠商自訂測試組成。如果收到的命令需要先暫停檢測才能處理，控制器必須依序暫停檢測、處理並完成那個命令、再繼續檢測。哪些命令能同時處理，由廠商決定。',
                                'The test runs in the background as a series of vendor-specific segments. If a command requires the test to be suspended, the controller must suspend the test, process and complete the command, and resume the test, in that order. Which commands can be processed at the same time is vendor specific.'),
        'SELFTEST-TIMING': ('簡短檢測應該在兩分鐘內完成，影響到這個控制器的重設一定會讓它中止。完整檢測應該在 EDSTT 說的時間內完成，而且必須跨過控制器重設和斷電，之後接著做。',
                            'A short test should finish within two minutes and is always aborted by a Controller Level Reset that affects its controller. An extended test should finish within EDSTT; it must persist across Controller Level Resets and power loss and resume afterwards.'),
        'SELFTEST-ABORTS': ('兩種檢測都會因為開始清除（sanitize）、收到取消（Fh），或符合條件的 Format NVM 而中止；被測的 namespace 從清單中移除時，可能中止，也可能不會。Format 要不要讓它中止，看 Figure 701：和格式化的對象、是否安全抹除有關，不能只看是不是 Format 命令。',
                            'Both tests are aborted when a sanitize starts, when an abort (Fh) is processed, or by a Format NVM command that meets certain conditions; removal of the tested namespace from the inventory may abort them. Figure 701 shows that the effect of a format depends on its target and on secure erase, not on the command alone.'),
        'SELFTEST-LOG-COMMAND': ('讀整份檢測紀錄，用 Get Log Page：LID＝06h，從頭讀 564 bytes，其他選項填 0；RAE 依通知的需要決定。長度欄位 NUMD 以 4 bytes 為單位、而且從 0 算起，所以 564 bytes 要填 140（8Ch）；RAE＝0 時，CDW10＝008C0006h。',
                                 'To read the whole log, use Get Log Page with LID 06h, 564 bytes from the start, and other options zero; choose RAE to suit your event handling. NUMD counts units of 4 bytes starting from zero, so 564 bytes is 140 (8Ch); with RAE zero, CDW10 is 008C0006h.'),
        'SELFTEST-CURRENT': ('紀錄的第一個 byte（DSTOS）是目前在做哪一種檢測，下一個（DSTCS）是完成的百分比；沒有在檢測時，主機應該忽略百分比。檢測做完或中止時，控制器必須先寫好結果，才能把狀態改成沒有在檢測。',
                             'The first byte of the log (DSTOS) is the test in progress, and the next (DSTCS) the percentage done; the host should ignore the percentage when no test runs. When a test ends or is aborted, the controller must create the result before setting the status to no test in progress.'),
        'SELFTEST-HISTORY': ('紀錄保留 20 筆結果，每筆 28 bytes，RDS1 永遠是最近完成或中止的一次。沒用到的位置必須標成空的（DSTR＝Fh、DSTC＝0h），主機應該忽略那一筆的其他欄位。',
                             'The log keeps 20 results of 28 bytes each; RDS1 is always the one completed or aborted most recently. Unused entries must be marked empty (DSTR Fh, DSTC 0h), and the host should ignore their other fields.'),
        'SELFTEST-RESULT': ('每筆結果的 DSTC 是當初要求的檢測種類，DSTR 是怎麼結束的。只有 DSTR＝7h 時，SEGN 才指出第一個失敗的段落；其他情況應該忽略 SEGN。',
                            'In every result, DSTC is the kind of test requested and DSTR how it ended. SEGN names the first failing segment only when DSTR is 7h; otherwise it should be ignored.'),
        'SELFTEST-VALIDITY': ('NSIDVLD、FVLD、SCTVLD、SCVLD 是四個各自獨立的有效記號，分別管 namespace 編號、位置（FLBA）、錯誤碼類型和錯誤碼。記號是 1，對應的欄位才能用；不能因為數字不是 0 就當成有效。',
                              'NSIDVLD, FVLD, SCTVLD, and SCVLD are four independent marks for the namespace number, the location (FLBA), the status code type, and the status code. A field may be used only when its mark is one; a nonzero number does not make it valid.'),
        'SELFTEST-NVM-FLBA': ('位置欄位（FLBA）的意思由命令集決定。NVM Command Set 1.3 規定，它是造成失敗的區塊位址；有好幾個區塊失敗時，只回報其中一個，而且只有 FVLD＝1 時有效。',
                              'The meaning of the location (FLBA) is defined by the command set. In NVM Command Set 1.3 it is the address of a block that caused the failure; if several failed, only one is reported, and it is valid only when FVLD is one.'),
    },
    'questions': {
        '1': ('要求檢測的命令回報成功了，是不是代表 SSD 沒問題？', 'The self-test command reports success. Does that mean the SSD is fine?',
              '不是，那只代表檢測開始了。要去讀檢測紀錄：開頭會說還有沒有在測、做到百分之幾；做完之後，再看第一筆結果。', 'No. It only means that the test has started. Read the self-test log: its beginning says whether a test is running and how far it is; when it has ended, look at the first result.'),
        '2': ('失敗的結果裡有一個看起來很合理的位置，可以直接拿去查嗎？', 'A failed result contains a location that looks plausible. Can you use it?',
              '先看「位置有效」的記號有沒有亮，沒亮就不能用。就算有效，它也只是其中一個壞掉的地方，別處可能還有。', 'Check first whether its valid mark is set; otherwise it cannot be used. Even then it is only one failing place, and there may be others.'),
    },
}
