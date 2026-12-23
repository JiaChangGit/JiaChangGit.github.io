"""Firmware update in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def update(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('換上新韌體的四步', 'Four steps to new firmware')
    caption = t('圖 1　①②做完，新版只是放進 2 號位置，執行的還是舊版。③換上之後才是新版，④再查一次確認。',
                'Figure 1. After ① and ② the new version merely lies in slot 2; the old one is still running. Only ③ starts the new version, and ④ checks it.')
    steps = [(t('① 分段傳送', '① Send in parts'), t('控制器先收著', 'the controller keeps them'), 'command'), (t('② 放進 2 號位置', '② Put it into slot 2'), t('檢查過才放', 'after checking it'), 'command'),
             (t('③ 重設，換上新版', '③ Reset, start the new version'), t('有的裝置不用重設', 'some devices need no reset'), 'decision'), (t('④ 查現在是哪一版', '④ Check the running version'), t('版本和位置都對', 'version and slot agree'), 'success')]
    out = []
    for i, (name, note, role) in enumerate(steps):
        y = 8 + i * 86
        out += [rect(6, y, 230, 60, role), text(121, y + 26, name, size=15, weight=700), text(121, y + 47, note, size=13)]
        if i < 3:
            out.append(line([(121, y + 60), (121, y + 86)]))
    out += [rect(268, 8, 146, 218), text(341, 34, t('執行的是舊版', 'Old version runs'), size=14, weight=700), text(341, 62, t('1 號：舊版', 'slot 1: old'), size=13), text(341, 86, t('2 號：放入新版', 'slot 2: new'), size=13),
            rect(268, 240, 146, 86, 'success'), text(341, 268, t('執行的是新版', 'New version runs'), size=14, weight=700), text(341, 294, t('1 號的舊版還在', 'old one still in slot 1'), size=13)]
    return figure(title, caption, out, 338)


def parts():
    out = []
    for i, name in enumerate(['第 1 段', '第 2 段', '第 3 段']):
        x = 6 + i * 136
        out += [rect(x, 10, 136, 48, 'command'), text(x + 68, 40, name, size=15, weight=700), text(x + 4, 78, ['0', '4 KiB', '8 KiB'][i], size=13, anchor='start')]
    return figure('整份映像檔分成三段', '圖 2　12 KiB 的映像檔分三段送。每一段說清楚「從哪裡開始」和「多長」，中間不能有空隙，也不能重疊。', out + [text(414, 78, '12 KiB', size=13, anchor='end')], 92)


def slots():
    return figure('現在的，和下次的', '圖 3　紀錄同時說兩件事：現在執行的來自 1 號位置，下次重設後要用 2 號。', [
        rect(6, 10, 200, 60), text(106, 36, '1 號：3.0 版', size=15, weight=700), text(106, 57, '現在執行的', size=13),
        rect(214, 10, 200, 60, 'decision'), text(314, 36, '2 號：3.1 版', size=15, weight=700), text(314, 57, '下次重設後用', size=13)], 82)


REPORT = {
    'id': 'base-admin-fw-logs',
    'summary': '更新 SSD 韌體：分段傳送、放進位置、換上新版、確認版本。每一步做完代表什麼，不代表什麼。',
    'intro': ('廠商出了新韌體，修掉一個會讓 SSD 卡住的問題。你把檔案送進去，工具說成功，重開機後卻發現還是舊版。原因通常是把幾件事當成一件：傳進去、放好、換上，是三個動作，每個都可能單獨成功。這篇照順序講更新韌體的每一步，還有怎麼確認現在執行的是哪一版。',
              'The vendor has released firmware that fixes a hang. You send the file, the tool reports success, and after a restart the old version is still running. Usually several things were taken for one: sending, storing, and starting are three actions, and each can succeed alone. This report goes through an update step by step and shows how to see which version is running.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('傳進去、放好、換上，是三步', '每一步有自己的命令和結果。做完一步，不代表下一步也做了。',
              'Sending, storing, starting', 'Each step has its own command and result. One finished step says nothing about the next.'),
             ('裝置有好幾個放韌體的位置', '新版放進另一個位置，舊版還留著。出問題時有退路。',
              'There are several slots', 'The new version goes into another slot and the old one stays, which leaves a way back.'),
             ('要看現在執行的是哪一版', '位置裡有新版，不等於正在執行新版。要查的是「現在用的是哪個位置」。',
              'Check what is running', 'A new version in a slot is not necessarily the one in use. Ask which slot is active.')],
    'why_heading': ('換上新韌體的四步', 'Four steps to new firmware'),
    'why': [('看圖 1。①把映像檔分幾段送給控制器。②請控制器檢查整份，放進一個位置，規格叫 firmware slot。這時執行的還是舊版。③通常要重設控制器，才會換上新版；有的裝置可以不重設就換。④最後查一次版本。',
             'See Figure 1. The image is sent in parts ①. The controller checks it as a whole and puts it into a firmware slot ②; the old version is still running. Usually a reset starts the new version, though some devices can do without ③. Finally check the version ④.'),
            ('新版載入失敗時，控制器必須退回上一個能用的版本，並通知主機。這就是為什麼不要覆蓋正在用的位置：蓋掉了，就少一條退路。',
             'If the new version cannot be loaded, the controller must return to an earlier one and tell the host. That is why you should not overwrite the slot in use: it removes a way back.')],
    'picture': update,
    'terms': {'NUMD': ('Number of Dwords', '這一段有多長，以 4 bytes 為單位，從 0 算起', 'the length in units of 4 bytes, counted from zero'), 'NUMDL': ('Number of Dwords Lower', '讀取長度的低 16 bits', 'the low 16 bits of the length to read'), 'NUMDU': ('Number of Dwords Upper', '讀取長度的高 16 bits', 'the high 16 bits of the length to read')},
    'modules': {
        'fw-capability-plan': {
            'title': ('更新前先問四件事', 'Four questions before an update'),
            'lead': ('控制器的自我介紹（Identify Controller）說明有幾個位置、每段要多大、要暫停多久，以及影響到哪些控制器。先讀，才知道流程要怎麼走。',
                     'Identify Controller says how many slots exist, how large each part should be, how long the pause may be, and which controllers are affected. Read it before planning the update.'),
            'headers': ('先問什麼|看哪裡|影響什麼', 'Question|Where to look|What it decides'),
            'rows': [('有幾個位置、1 號能不能寫 | FRMW 的 NOFS、FFSRO | 新版放哪裡', 'How many slots, is slot 1 writable | NOFS and FFSRO in FRMW | Where the new version goes'),
                     ('能不能不重設就換上 | FRMW 的 FAWR | 要不要停機', 'Can it start without a reset | FAWR in FRMW | Whether there is downtime'),
                     ('每段多大、怎麼對齊 | FWUG | 映像檔怎麼切', 'Size and alignment of the parts | FWUG | How to cut the image'),
                     ('最多要等多久 | MTFA、MPTFAWR | 逾時設多長', 'How long can it take | MTFA, MPTFAWR | The timeout')],
            'caption': ('更新前要讀的能力', 'What to read before an update'),
            'example': ('裝置有 3 個位置，1 號只能讀，現在執行的是 2 號。新版就該放 3 號：1 號寫不進去，2 號正在用。',
                        'The device has three slots, slot 1 is read-only and slot 2 is running. The new version belongs in slot 3.'),
            'reading': ('先看有哪些能力，再看單位；時間是以 100 毫秒為單位，大小是以 4 KiB 為單位。', 'See which abilities exist, then the units: times count 100 milliseconds, sizes count 4 KiB.'),
            'course': ('計畫一次更新', [
                ('有幾個位置', '最多 7 個，最少 1 個。1 號有時只能讀，不會被蓋掉；有的裝置放一份基本版本，當成最後的退路。'),
                ('誰會一起換', '同一個部分（domain）裡的控制器共用這些位置。更新一次，它們全部會換。多數 SSD 只有一個 domain，也就是整顆一起換。'),
                ('要停多久', '換上新韌體時，控制器會暫停處理命令，最長時間寫在 MTFA。0 表示沒有說，不是「不用停」。逾時要照它設，不要寫死。'),
                ('只用一條路送', '整個流程從同一個控制器送，也不要有兩個更新同時進行，不然結果沒有保證。支援的話（SMUD），裝置會告訴你撞到了。')],
                '先決定放哪個位置、要不要重設、等多久，再開始送。'),
            'names': [('更新的能力 | FRMW：NOFS、FFSRO、FAWR、SMUD | Identify Controller', 'Abilities for updates | FRMW: NOFS, FFSRO, FAWR, SMUD | Identify Controller'),
                      ('每段的大小和對齊 | FWUG | 1 是 4 KiB，0 是沒說，FFh 是沒有限制', 'Size and alignment | FWUG | 1 is 4 KiB, 0 not stated, FFh no restriction'),
                      ('時間 | MTFA、MPTFAWR | 單位是 100 毫秒', 'Times | MTFA, MPTFAWR | In units of 100 milliseconds'),
                      ('影響的範圍 | domain，MDS、DID | 多數 SSD 只有一個', 'What is affected | domain, MDS, DID | Most SSDs have one')],
        },
        'fw-download-geometry': {
            'title': ('把映像檔分段送進去', 'Sending the image in parts'),
            'lead': ('用 Firmware Image Download 命令，一次送一段。每一段說明兩件事：從哪裡開始（OFST）、多長（NUMD）。兩個都以 4 bytes 為單位。',
                     'The Firmware Image Download command sends one part at a time. Each part states where it begins (OFST) and how long it is (NUMD), both in units of 4 bytes.'),
            'headers': ('每段要說的事|怎麼填|容易填錯', 'What each part states|How|Common mistake'),
            'rows': [('資料在主機哪裡 | 記憶體位址 | 命令還沒完成就把緩衝區拿去用', 'Where the data is | A memory address | Reusing the buffer before completion'),
                     ('從哪裡開始 | 離映像檔開頭多遠，除以 4 | 直接填 bytes', 'Where it begins | Distance from the start, divided by 4 | Filling in bytes'),
                     ('多長 | 長度除以 4 再減 1 | 忘記減 1', 'How long | Length divided by 4, minus 1 | Forgetting the minus 1')],
            'caption': ('一段資料的三個欄位', 'Three fields for each part'),
            'example': ('12 KiB 的映像檔，裝置說每段要是 4 KiB 的倍數，就切成三段。三段都成功，才進行下一步。',
                        'The image has 12 KiB and the device asks for multiples of 4 KiB, so it is sent in three parts. Go on only after all three have succeeded.'),
            'reading': ('先把欄位換成 bytes，再畫出每一段落在映像檔的哪裡。', 'Convert the fields to bytes and draw where every part lies in the image.'),
            'picture': parts,
            'course': ('分段送的規則', [
                ('可以不照順序', '更新韌體時，各段可以先送後面、再送前面，控制器會照起點拼起來。更新開機分割區則一定要照順序。'),
                ('不能重疊，也不能有洞', '看圖 2。從 0 開始，一段接一段。有空隙、有重疊，或沒有從 0 開始，整份都算無效。'),
                ('對齊錯了可能失敗', '起點和長度要符合裝置說的倍數（FWUG），否則命令可能失敗。'),
                ('中途重設就要重送', '送完、但還沒放好之前如果重設了控制器，已經送的全部丟掉。放好之後又開始送新的，前面剩下的也會丟掉。')],
                '全部送到，只代表控制器收到了，還沒有放進任何位置。'),
            'names': [('傳送的命令 | Firmware Image Download | 可以和其他命令同時進行', 'The sending command | Firmware Image Download | May run beside other commands'),
                      ('起點、長度 | OFST、NUMD | OFST 直接是 4 bytes 的個數；NUMD 要再減 1', 'Start, length | OFST, NUMD | OFST counts units of 4 bytes; NUMD one less'),
                      ('每段 4 KiB（自己算的例子） | NUMD=03FFh，OFST 依序是 0、400h、800h | 4096 除以 4 是 1024，減 1 是 03FFh', 'Parts of 4 KiB (worked example) | NUMD=03FFh, OFST 0, 400h, 800h | 4096 / 4 is 1024, minus 1 is 03FFh')],
        },
        'fw-commit-state': {
            'title': ('放好，和換上', 'Storing and starting'),
            'lead': ('Firmware Commit 命令請控制器檢查剛送來的映像檔，放進一個位置。要不要換上、什麼時候換，由命令裡的 Commit Action（CA）決定。',
                     'Firmware Commit asks the controller to check the image and put it into a slot. Commit Action (CA) in the command decides whether and when it starts.'),
            'headers': ('要控制器做什麼|結果|什麼時候執行新版', 'What you ask for|Result|When the new version runs'),
            'rows': [('只放好 | 新版在位置裡 | 之後再另外下命令', 'Store only | The new version is in the slot | Another command is needed'),
                     ('放好，下次重設時換上 | 同上，而且排好了 | 重設之後', 'Store, start at the next reset | Stored and scheduled | After the reset'),
                     ('換成某個位置裡已有的版本 | 沒有放新的 | 重設之後', 'Use what a slot already holds | Nothing new is stored | After the reset'),
                     ('放好，馬上換上 | 命令會等到換完才結束 | 成功時就是新版', 'Store and start now | The command lasts until this is done | When it succeeds')],
            'caption': ('Commit Action 的四種選擇', 'Four choices of Commit Action'),
            'example': ('要求馬上換上，得到的結果是「需要重設」。映像檔其實已經放好了，不要再送一次；照結果說的方式重設就好。',
                        'You asked to start at once and the result says that a reset is required. The image has been stored; do not send it again. Perform the reset the result names.'),
            'reading': ('看錯誤碼時，先分「沒有放好」和「放好了，但還沒換上」。', 'For every status, ask whether nothing was stored or it was stored but not started.'),
            'course': ('看懂 Firmware Commit 的結果', [
                ('成功也分兩種', '選「下次重設時換上」，成功只表示放好了、也排好了。選「馬上換上」，成功才表示已經在執行新版。'),
                ('「需要重設」不是失敗', '有三種結果說需要重設：一般的 PCIe 重設（Conventional Reset）、整顆的重設（NVM Subsystem Reset）、控制器重設（Controller Level Reset）。種類不對，還是會繼續用舊版。'),
                ('真的失敗的情形', '位置不存在或只能讀、映像檔無效、裝置不准換成那一版（例如不准降版），這些都要先解決原因。'),
                ('換上失敗會退回', '新版載不起來，控制器必須退回上一次用的位置裡的版本，或是只能讀的基本版本（有的話），並發出 Firmware Image Load Error 通知。'),
                ('不要覆蓋正在用的', '只有一個位置時沒得選。有兩個以上，就放到另一個，舊版還在，要退回只要一個命令。')],
                '先看有沒有放好，再看有沒有換上。'),
            'names': [('放好和換上的命令 | Firmware Commit | CA 選動作，FS 選位置（0 讓控制器選）', 'The storing command | Firmware Commit | CA selects the action, FS the slot (zero: the controller chooses)'),
                      ('四種動作 | CA：000b、001b、010b、011b | 照上表的順序', 'The four actions | CA: 000b, 001b, 010b, 011b | In the order of the table'),
                      ('需要重設 | Firmware Activation Requires … Reset | 0Bh 一般重設、10h 整顆、11h 控制器', 'A reset is required | Firmware Activation Requires … Reset | 0Bh conventional, 10h subsystem, 11h controller'),
                      ('撞到別的更新 | MUD | 成功或失敗都可能有', 'Another update overlapped | MUD | Valid on success and on failure')],
        },
        'fw-lid03-proof': {
            'title': ('確認現在執行的是哪一版', 'Which version is running?'),
            'lead': ('讀 Firmware Slot Information 這份紀錄（LID 03h）。它列出每個位置裡的版本，也說明現在用哪個位置、下次重設後要用哪個。',
                     'Read the Firmware Slot Information log (LID 03h). It lists the version in every slot, the slot in use, and the slot to be used after the next reset.'),
            'headers': ('想知道|看哪裡|只看它的話', 'Question|Where to look|What it does not tell'),
            'rows': [('現在用哪個位置（CAFS） | 紀錄的開頭 | 還不知道是哪一版', 'Which slot is in use (CAFS) | The start of the log | Not which version'),
                     ('下次用哪個（NAFS） | 紀錄的開頭 | 0 表示控制器沒有說', 'Which is next (NAFS) | The start of the log | Zero means not stated'),
                     ('每個位置裡是哪一版 | 後面的版本清單 | 還不知道哪個在用', 'Which version is in each slot | The list that follows | Not which one is in use'),
                     ('現在執行的版本（FR） | Identify Controller | 可以拿來核對', 'The running version (FR) | Identify Controller | Use it as a cross-check')],
            'caption': ('四個線索一起看', 'Four clues together'),
            'example': ('2 號位置已經是 3.1 版，但現在用的是 1 號，下次才是 2 號。結論：新版放好了，還沒重設，所以執行的是舊版。',
                        'Slot 2 holds version 3.1, but slot 1 is in use and slot 2 comes next. So the new version is stored, no reset has happened, and the old one is running.'),
            'reading': ('先從開頭找出位置編號，再到清單裡找那個位置的版本。', 'Take the slot number from the first byte, then find that slot in the list of versions.'),
            'picture': slots,
            'course': ('三步確認版本', [
                ('先看現在用的位置', '看圖 3。紀錄的第一個 byte 有兩個數字：現在用的位置和下次要用的位置。別把兩個看反。'),
                ('再看那個位置的版本', '每個位置有 8 個字元的版本文字。全部是 0，表示那個位置沒有有效的韌體，不是空白的版本名稱。'),
                ('最後核對一次', 'Identify Controller 裡也有現在執行的版本，兩邊應該一樣。不一樣，先懷疑讀到的是舊資料，或看錯位置。'),
                ('更新完，還有一個通知要清', '馬上換上的裝置，可能發出「開始換韌體」的通知（Firmware Activation Starting）。用 RAE＝0 讀這份紀錄，通知才算處理完。')],
                '位置、版本、Identify 三個都對上，才算更新完成。'),
            'names': [('這份紀錄 | Firmware Slot Information，LID 03h | 固定 512 bytes', 'This log | Firmware Slot Information, LID 03h | Always 512 bytes'),
                      ('現在、下次 | AFI 裡的 CAFS、NAFS | bits 2:0、bits 6:4', 'Now, next | CAFS and NAFS in AFI | Bits 2:0 and bits 6:4'),
                      ('各位置的版本 | FRS1 到 FRS7 | 每個 8 bytes 的文字', 'The version in each slot | FRS1 to FRS7 | 8 characters each'),
                      ('讀 512 bytes 的命令（自己算的例子） | CDW10=007F0003h | 512 除以 4 是 128，減 1 是 007Fh', 'Reading 512 bytes (worked example) | CDW10=007F0003h | 512 / 4 is 128, minus 1 is 007Fh')],
        },
    },
    'claims': {
        'MODEL-DOMAIN': ('同一個 domain 裡的控制器共用放韌體的位置，同一份韌體也會套用到那個 domain 的所有控制器。不支援多個 domain 時，範圍就是整個 NVM subsystem。',
                         'All controllers in a domain share the firmware slots, and the same image is applied to all of them. Without multiple domains the range is the whole NVM subsystem.'),
        'FW-RESET': ('需要重設的流程：一次或多次 Firmware Image Download、用 Firmware Commit 檢查並放進位置、做一次能換上韌體的 Controller Level Reset，再重新初始化控制器和讀寫佇列。',
                     'With a reset the sequence is: one or more Firmware Image Download commands, Firmware Commit to check and store the image, a Controller Level Reset that can start it, then initializing the controller and its I/O queues again.'),
        'FW-IMMEDIATE': ('CA＝011b 要求馬上換上，命令會一直進行到換好或失敗才結束，不是背景工作。打開了韌體通知的話，受影響的控制器可能送出 Firmware Activation Starting 事件。',
                         'CA 011b asks for an immediate start. The command stays in progress until that succeeds or fails; it is not a background operation. If firmware notices are enabled, affected controllers may send a Firmware Activation Starting event.'),
        'FW-FAILURE': ('新韌體載入失敗時，控制器必須退回最近一次換上的位置裡的版本，或是只能讀的基本版本（如果有），並用 Firmware Image Load Error 通知主機。',
                       'If the new image cannot be loaded, the controller must return to the image in the most recently activated slot or to the baseline read-only image, if there is one, and report a Firmware Image Load Error.'),
        'FW-SEQUENCE': ('主機不應該讓兩個韌體或開機分割區的更新流程重疊；同一次更新的命令，應該都送到同一個控制器或同一個 Management Endpoint。',
                        'The host should not overlap update sequences for firmware or Boot Partitions, and should send all commands of one update to the same controller or Management Endpoint.'),
        'FW-DISCARD': ('Firmware Commit 完成之後，第一個新的 Firmware Image Download 必須使控制器丟掉先前剩下的部分。送完之後、Firmware Commit 完成之前如果重設了控制器，已經送的部分也必須丟掉。',
                       'The first new Firmware Image Download after a completed Firmware Commit must make the controller discard what was left of earlier images. A Controller Level Reset between the download and the completion of Firmware Commit must also discard the parts received.'),
        'UUID-LIST': ('韌體版本之間，UUID List 的位置應該保持不變：新的加在最後面；要拿掉的，在原位改成 NVMe Invalid UUID；已經作廢的位置不要重用，也不要縮短或移除整份清單。',
                      'Between firmware versions the positions in the UUID List should stay the same: add new ones at the end, replace removed ones in place with the NVMe Invalid UUID, do not reuse such an entry, and do not shorten or remove the list.'),
        'UUID-RESET': ('如果新韌體在原有的位置，用一個有效的 UUID 取代 NVMe Invalid UUID 或另一個有效的 UUID，控制器必須要求重設；受影響的控制器都必須重設。',
                       'If the new image replaces the NVMe Invalid UUID or another valid UUID in an existing entry with a valid one, the controller must require a reset, and all affected controllers must be reset.'),
        'CAP-FR': ('Identify Controller 的 FR 是現在執行的韌體版本，8 個字元，範圍是控制器所屬的 domain；和 LID 03h 說的目前版本相同。',
                   'FR in Identify Controller is the running firmware version in 8 characters, for the domain of the controller. It agrees with the current version in LID 03h.'),
        'CAP-MDS-ULIST': ('CTRATT 的 MDS 決定 LID 03h 說的是一個 domain 還是整個 NVM subsystem；ULIST 說支不支援回報 UUID List。MDS＝1 時，DID 不可以是 0；只有一個 domain 時，DID 必須是 0。',
                          'MDS in CTRATT decides whether LID 03h describes one domain or the whole NVM subsystem; ULIST says whether the UUID List is reported. With MDS one, DID must not be zero; with a single domain it must be zero.'),
        'CAP-FRMW': ('FRMW 裡有四件事：會不會偵測更新重疊（SMUD）、能不能不重設就換上（FAWR）、這個 domain 有幾個位置（NOFS，1 到 7）、1 號位置是不是只能讀（FFSRO）。',
                     'FRMW holds four things: detection of overlapping updates (SMUD), starting without a reset (FAWR), the number of slots in the domain (NOFS, 1 to 7), and whether slot 1 is read-only (FFSRO).'),
        'CAP-MTFA': ('MTFA 以 100 毫秒為單位，說換上韌體時控制器最多暫停處理命令多久。支援不重設就換上時，這個欄位必須有效；0h 表示沒有定義最長時間。',
                     'MTFA gives, in units of 100 milliseconds, the longest time the controller stops processing commands while activating firmware. It must be valid if activation without a reset is supported; 0h means that no maximum is defined.'),
        'CAP-FWUG': ('FWUG 以 4 KiB 為單位，說明每段的長度和起點要是多少的倍數：1h 是 4 KiB，2h 是 8 KiB，0h 是沒有說明，FFh 是任何 4 bytes 的倍數都可以。不符合時，控制器可以回報 Invalid Field in Command。',
                     'FWUG states in units of 4 KiB what the length and start of each part must be a multiple of: 1h is 4 KiB, 2h is 8 KiB, 0h gives no information, FFh allows any multiple of 4 bytes. Otherwise the controller may return Invalid Field in Command.'),
        'CAP-MPTFAWR': ('MPTFAWR 以 100 毫秒為單位，估計 CA＝011b 的 Firmware Commit 最多要處理多久，包含放進位置的時間。不支援不重設就換上時，必須是 0h。',
                        'MPTFAWR estimates, in units of 100 milliseconds, the longest processing time of a Firmware Commit with CA 011b, including storing the image. It must be 0h if activation without a reset is not supported.'),
        'COMMIT-PURPOSE': ('Firmware Commit 檢查最後送來的映像檔，放進一個位置，並照 Commit Action 決定只放好、下次重設時換上，還是馬上換上。成功不一定表示已經在執行新版。',
                           'Firmware Commit checks the image last downloaded, puts it into a slot, and, depending on Commit Action, only stores it, starts it at a later reset, or starts it now. Success does not always mean that it is running.'),
        'COMMIT-CDW10': ('CDW10 的 bits 5:3 是 CA，bits 2:0 是 FS。000b 只放好；001b 放好，下次 Controller Level Reset 換上；010b 下次換成位置裡已有的；011b 馬上換上。FS＝0h 時，控制器必須自己從 1 到 7 號選一個。',
                         'In CDW10, bits 5:3 are CA and bits 2:0 are FS. 000b stores only; 001b stores and starts at the next Controller Level Reset; 010b starts what the slot already holds at the next one; 011b starts at once. With FS 0h the controller must choose a slot from 1 to 7.'),
        'COMMIT-BOOT': ('同一個命令也用來更新開機分割區：CA＝110b 取代 BPID 指定的那一塊，111b 把它設為使用中。鎖住時想改，會得到 Boot Partition Write Prohibited。',
                        'The same command updates Boot Partitions: CA 110b replaces the one named by BPID, 111b makes it active. Changing one that is locked ends with Boot Partition Write Prohibited.'),
        'COMMIT-MUD': ('完成項目 DW0 的 bits 1:0（MUD）說有沒有偵測到更新重疊，一個 bit 是從 Management Endpoint 來的，一個是從 Admin Submission Queue 來的。SMUD＝0 時，MUD 必須是 00b。不管命令成功或中止，MUD 都有效。',
                       'Bits 1:0 of DW0 in the completion entry (MUD) report overlapping updates, one bit for a Management Endpoint and one for an Admin Submission Queue. With SMUD zero, MUD must be 00b. It is valid whether the command succeeds or is aborted.'),
        'COMMIT-STATUS': ('Firmware Commit 的錯誤碼分得很細：位置或映像檔無效；需要 Conventional Reset、NVM Subsystem Reset 或 Controller Level Reset；換上的時間超過 MTFA；不准換上；資料重疊；開機分割區鎖住；和目前的 personality 不相容。',
                          'Firmware Commit distinguishes many results: invalid slot or image; Conventional, NVM Subsystem, or Controller Level Reset required; activation longer than MTFA; activation prohibited; overlapping ranges; Boot Partition locked; incompatible with the current personality.'),
        'DOWNLOAD-RANGE': ('韌體映像檔可以分段送，而且可以不照順序。主機應該避免範圍重疊，並符合 FWUG。更新開機分割區時，各段必須照順序送。',
                           'A firmware image may be sent in parts and out of order. The host should avoid overlapping ranges and follow FWUG. The parts of a Boot Partition must be sent in order.'),
        'DOWNLOAD-FIELDS': ('在 PCIe 上，管理命令不可以用 SGL，所以 DPTR 用 PRP 指向這一段資料。NUMD 是從 0 算起的個數，長度是（NUMD＋1）× 4 bytes；OFST 是離開頭幾個 4 bytes，起點是 OFST × 4 bytes。包含開頭的那一段，OFST 必須是 0h。',
                            'Over PCIe, admin commands must not use SGLs, so DPTR points to the data with PRPs. NUMD counts from zero: the length is (NUMD + 1) × 4 bytes. OFST counts units of 4 bytes from the start: the position is OFST × 4 bytes. The part with the beginning of the image must have OFST 0h.'),
        'LOG-COMMAND': ('讀 LID 03h 不針對 namespace，所以 NSID 必須是 0h。DPTR 用 PRP 指向 512 bytes 的緩衝區。其他欄位：LSP、LSI、LPOL、LPOU、OT、UIDX 都是 0；CSI 對這份紀錄沒有用，控制器會忽略。',
                        'LID 03h does not concern a namespace, so NSID must be 0h. DPTR points to a 512-byte buffer with PRPs. LSP, LSI, LPOL, LPOU, OT, and UIDX are zero; CSI is not used for this log and is ignored.'),
        'LOG-LENGTH': ('NUMDL 和 NUMDU 合起來是從 0 算起的長度，單位是 4 bytes。LID 03h 固定 512 bytes，等於 128 個，所以填 127，也就是 NUMDL＝007Fh、NUMDU＝0000h。',
                       'NUMDL and NUMDU together give the length in units of 4 bytes, counted from zero. LID 03h always has 512 bytes, that is 128 units, so the value is 127: NUMDL 007Fh and NUMDU 0000h.'),
        'LOG-RAE': ('RAE＝0 在命令成功時清除對應的事件，RAE＝1 保留；命令沒有成功，控制器必須保留。Firmware Activation Starting 事件要用 RAE＝0 讀 LID 03h 才會清除。',
                    'RAE zero clears the related event when the command succeeds, RAE one keeps it; if the command fails the controller must keep it. The Firmware Activation Starting event is cleared by reading LID 03h with RAE zero.'),
        'LOG-OFFSET': ('這裡讀完整的 512 bytes，起點是 0。一般來說，起點要是 4 bytes 的倍數；超過紀錄大小，必須回報 Invalid Field in Command。',
                       'Here the whole 512 bytes are read from offset zero. In general the offset must be a multiple of 4 bytes, and one beyond the size of the log must end with Invalid Field in Command.'),
        'LOG-SCOPE': ('LID 03h 的範圍是 domain 或 NVM subsystem。MDS＝1 時，回傳處理命令的那個控制器所屬的 domain；否則是整個 NVM subsystem。',
                      'The scope of LID 03h is a domain or the NVM subsystem. With MDS one it describes the domain of the controller that processed the command; otherwise the whole NVM subsystem.'),
        'LID03-DESCRIPTION': ('Firmware Slot Information 固定 512 bytes，列出每個位置裡的版本，並說明現在用哪個位置，以及下次重設後要用哪個（控制器有說的話）。版本是 ASCII 文字。',
                              'Firmware Slot Information always has 512 bytes. It gives the version in every slot, the slot in use, and, if the controller states it, the slot for the next reset. Versions are ASCII text.'),
        'LID03-AFI': ('第一個 byte 是 AFI：bits 2:0 是 CAFS，現在執行的韌體從哪個位置載入；bits 6:4 是 NAFS，下一次能換上韌體的 Controller Level Reset 要用哪個位置，0 表示控制器沒有說。bits 7 和 3 保留。',
                      'The first byte is AFI: bits 2:0 are CAFS, the slot from which the running firmware was loaded; bits 6:4 are NAFS, the slot for the next Controller Level Reset that can activate it, with zero meaning not stated. Bits 7 and 3 are reserved.'),
        'LID03-FRS': ('FRS1 到 FRS7 在 bytes 8 到 63，每個 8 bytes。位置裡沒有有效的版本，或沒有那個位置，必須填 0h。bytes 1 到 7 和 64 到 511 保留。',
                      'FRS1 to FRS7 are bytes 8 to 63, 8 bytes each. A slot without a valid version, or one that does not exist, must be 0h. Bytes 1 to 7 and 64 to 511 are reserved.'),
        'RESET-XREF': ('在 PCIe 上，Conventional Reset 和 Function Level Reset 也會造成 Controller Level Reset。除了 Controller Reset 之外，Controller Level Reset 還會照 PCI Express 規格重設 PCI 的暫存器。',
                       'Over PCIe, a Conventional Reset and a Function Level Reset also cause a Controller Level Reset. Except for a Controller Reset, a Controller Level Reset also resets the PCI registers as the PCI Express specification says.'),
        'XREF-337': ('規格第 5.2.9 節說 Firmware Revision 欄位在 Figure 337，但 Figure 337 是 Command Set Identifiers，這個欄位其實在 Figure 338。這是規格自己的交叉引用問題，這裡照實註明。',
                     'Section 5.2.9 refers to Figure 337 for the Firmware Revision field, but Figure 337 lists Command Set Identifiers; the field is in Figure 338. This is a slip in the specification itself, noted here as found.'),
    },
    'questions': {
        'download-activate': ('映像檔都傳完了，裝置就在執行新韌體了嗎？', 'The whole image has been sent. Is the new firmware running?',
                              '還沒有。傳完只是控制器收到了；要用 Firmware Commit 放進位置，再換上，通常還要重設。', 'No. The controller has only received it. Firmware Commit must store it, and it must be started, usually by a reset.'),
        'download-units': ('這一段的長度填 255、起點填 256，實際是多少 bytes？', 'A part has length value 255 and start value 256. How many bytes are these?',
                           '長度從 0 算起，255 代表 256 個 4 bytes，也就是 1,024 bytes。起點直接是個數，256 個 4 bytes，也是 1,024 bytes。', 'The length counts from zero: 255 means 256 units of 4 bytes, or 1,024 bytes. The start is a plain count: 256 units are also 1,024 bytes.'),
        'slot-version': ('2 號位置裡是新版本，能說新版正在執行嗎？', 'Slot 2 holds the new version. Is it running?',
                         '不能。還要看現在用的是哪個位置。如果現在用的是 1 號，新版只是放著。', 'Not necessarily. Look at which slot is in use; if it is slot 1, the new version is only stored.'),
        'firmware-domain': ('只對一個控制器更新韌體，其他控制器會受影響嗎？', 'Firmware is updated through one controller. Are others affected?',
                            '會。同一個 domain 的控制器共用放韌體的位置，會一起換成新版。', 'Yes. All controllers of the same domain share the firmware slots and change together.'),
    },
}
