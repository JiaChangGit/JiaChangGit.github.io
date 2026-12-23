"""Directives and Streams in plain words. Pairs are (Chinese, English); table cells are separated by ' | '."""
from scripts.nvme_plain_visuals import figure, line, rect, text


def groups(language):
    en = language == 'en'
    def t(zh, english):
        return english if en else zh
    title = t('同樣的資料，混著放和分組放', 'The same data, mixed and grouped')
    caption = t('圖 1　暫存檔很快就刪掉。混著放，要清空一塊之前，得先把照片搬走。分組放，整塊都是沒用的資料，直接清掉就好。',
                'Figure 1. Temporary files are deleted soon. When they are mixed with photos, the photos must be moved before a block can be erased. When they are grouped, the whole block is waste and can simply be erased.')
    e = []
    for x, head, blocks, note in [(6, t('沒有分組', 'Without groups'), [['T', 'P', 'T', 'P'], ['P', 'T', 'P', 'T']], t('清空之前要先搬照片', 'photos must be moved first')),
                                  (216, t('用 stream 分組', 'With streams'), [['T', 'T', 'T', 'T'], ['P', 'P', 'P', 'P']], t('第一塊可以直接清掉', 'the first can be erased at once'))]:
        e += [text(x + 99, 26, head, size=15, weight=700)]
        for i, cells in enumerate(blocks):
            y = 44 + i * 62
            e.append(rect(x, y, 198, 50, 'object'))
            for j, c in enumerate(cells):
                e += [rect(x + 7 + j * 47, y + 8, 43, 34, 'decision' if c == 'T' else 'success'), text(x + 28 + j * 47, y + 30, t('暫存', 'temp') if c == 'T' else t('照片', 'photo'), size=12)]
        e.append(text(x + 99, 186, note, size=13))
    return figure(title, caption, e, 200)


def same_number():
    e = [text(66, 26, '主機', size=14, weight=700), text(178, 26, '控制器', size=14, weight=700), text(330, 26, '寫到 stream 7', size=14, weight=700),
         rect(10, 40, 112, 92), text(66, 91, '主機 A', size=15), rect(10, 146, 112, 40), text(66, 171, '主機 B', size=15)]
    for y, c in [(40, '1 號'), (92, '2 號'), (146, '3 號')]:
        e += [rect(142, y, 72, 40, 'command'), text(178, y + 25, c, size=14)]
    for y in (60, 112, 166):
        e.append(line([(214, y), (252, y)]))
    e += [rect(252, 40, 158, 92, 'success'), text(331, 91, '主機 A 的 7', size=15), rect(252, 146, 158, 40, 'success'), text(331, 171, '主機 B 的 7', size=15)]
    return figure('同一個 7，什麼時候是同一條', '圖 2　編號不跨主機共用時的樣子。1 號和 2 號控制器登記同一個主機，所以寫的是同一條；3 號屬於別的主機，是另一條。', e, 198)


def one_life():
    e = []
    for y, head, note, role in [(8, '保留 3 個名額', '開著：沒有', 'command'), (84, '寫入用了 7 和 40', '開著：7、40', 'success'), (160, '告訴控制器：7 用完了', '開著：40，名額還是 3 個', 'decision'), (236, '再用 7 寫入', '開著：7、40，這個 7 是新的一條', 'success')]:
        e += [rect(60, y, 300, 56, role), text(210, y + 24, head, size=15, weight=700), text(210, y + 45, note, size=13)]
    for y in (64, 140, 216):
        e.append(line([(210, y), (210, y + 20)]))
    return figure('名額，和開著的 stream', '圖 3　名額是先保留的數量，開著的是真的寫過、還沒結束的。結束一條，不會少一個名額。', e, 302)


REPORT = {
    'id': 'base-directives-streams',
    'summary': '主機告訴 SSD 哪些資料是同一批的，讓會一起刪掉的資料放在一起。從登記主機、啟用、寫入，到用完。',
    'intro': ('你的電腦同時在寫兩種資料：馬上會刪掉的暫存檔，和會放好幾年的照片。SSD 只看到一筆一筆的寫入，分不出來。Directives 讓主機多給 SSD 一點提示，其中的 Streams 就是告訴它「這些資料是同一批的」。這篇講怎麼打開這個功能、怎麼給編號、用完怎麼收。',
              'Your computer writes two kinds of data at once: temporary files that are soon deleted and photos that stay for years. The SSD sees only writes and cannot tell them apart. Directives let the host give the SSD extra hints; the one called Streams says “these data belong together”. This report shows how to switch it on, how to number streams, and how to finish with them.'),
    'things': ('這篇講三件事', 'Three things to know'),
    'axes': [('編號只是「同一批」的意思', '主機給寫入加一個編號。編號一樣的，控制器可以放在一起；它不是位址，也不指定放在哪裡。',
              'A number only means “same group”', 'The host adds a number to a write. The controller may keep equal numbers together; the number is not an address and names no place.'),
             ('編號是誰的，要先講清楚', '兩台主機都用 7 號，可能是同一條，也可能不是。先登記主機，再看裝置怎麼規定。',
              'Say whose number it is', 'Two hosts may both use number 7, for the same stream or for different ones. Register the host, then look at the device’s rule.'),
             ('名額和開著的不一樣', '可以先保留名額；真的寫入之後，那一條才算開著。',
              'Reserved is not open', 'Places can be reserved in advance; a stream is open only once something has been written to it.')],
    'why_heading': ('同一批的放在一起', 'Keeping a batch together'),
    'why': [('快閃記憶體只能整塊清除。看圖 1 的左邊：一塊裡面混著暫存檔和照片，暫存檔刪掉以後，SSD 要先把照片搬到別的地方，才能清空這一塊。右邊把同一批的放在一起，暫存檔刪掉後，整塊都沒用了，不必搬。搬得少，SSD 就比較快，也比較耐用。',
             'Flash can only be erased in whole blocks. On the left of Figure 1 a block holds temporary files and photos; after the temporary files are deleted, the photos must be moved before the block can be erased. On the right each batch has its own block, so nothing has to be moved. Fewer moves make an SSD faster and let it last longer.'),
            ('Streams 是提示。圖是說明用的理想情況，控制器真的怎麼放，由它自己決定。所以有沒有用，要量了才知道。',
             'Streams are hints. The figure shows the ideal case; the controller decides where data really goes. Whether it helps has to be measured.')],
    'picture': groups,
    'terms': {'SID': ('Stream Identifier', 'stream 的編號', 'the number of a stream')},
    'modules': {
        'streams-model': {
            'title': ('Directives 和 Streams', 'Directives and Streams'),
            'lead': ('Directives 是一個通道，讓主機和控制器交換額外的提示。Streams 是其中一種提示：這筆資料屬於第幾批。',
                     'Directives are a channel through which host and controller exchange extra hints. Streams are one kind of hint: which batch some data belongs to.'),
            'headers': ('名稱|是什麼|例子', 'Name|What it is|Example'),
            'rows': [('Directives | 交換提示的通道 | 查支援、打開某一種提示', 'Directives | The channel for hints | See what is supported, switch one on'), ('Streams | 一種提示 | 這筆寫入屬於 7 號', 'Streams | One kind of hint | This write belongs to number 7'), ('Data Placement | 另一種提示 | 這筆寫入放到哪一塊', 'Data Placement | Another kind of hint | Which unit this write goes to')],
            'caption': ('通道，和兩種提示', 'The channel and two kinds of hint'),
            'example': ('暫存檔寫入時標 7，照片標 40。編號可以跳著用，7 和 40 沒有大小或先後的意思。',
                        'Temporary files are written with number 7, photos with 40. Numbers may be chosen freely; 7 and 40 imply no order.'),
            'reading': ('先問是哪一種提示，再看附帶的數字，因為同一個數字在不同提示裡意思不同。', 'Ask which kind of hint it is before reading the number, which means different things in each.'),
            'course': ('先抓住分組的概念', [
                ('位置還是主機說的那個', '要寫到哪個 LBA，跟以前一樣。編號只是多出來的說明。'),
                ('什麼資料該放同一批', '會差不多時間刪掉的。應用程式最清楚，SSD 猜不到。'),
                ('不能和 FDP 一起用', 'FDP（Flexible Data Placement）是比較新、控制得更細的作法。同一群儲存空間打開 FDP 之後，就不能再啟用 Streams。')],
                '編號說的是「同一批」，不是「放在哪裡」。'),
            'names': [('查詢和傳送 | Directive Receive、Directive Send | 兩個 Admin 命令', 'Asking and telling | Directive Receive, Directive Send | Two admin commands'),
                      ('種類 | DTYPE | 00h 是 Identify，01h 是 Streams，02h 是 Data Placement', 'Kind | DTYPE | 00h Identify, 01h Streams, 02h Data Placement')],
        },
        'streams-host': {
            'title': ('先說我是哪一台主機', 'First say which host you are'),
            'lead': ('一台主機可能經過好幾個控制器用同一份資料。主機在每個控制器上登記一樣的編號，控制器才知道是同一台。',
                     'One host may reach the same data through several controllers. It registers the same number on each, so that they know it is one host.'),
            'headers': ('登記的編號|控制器怎麼看', 'Registered number|How controllers see it'),
            'rows': [('兩個一樣，而且不是 0 | 同一台主機', 'Equal and not zero | The same host'), ('兩個不一樣 | 不同的主機', 'Different | Different hosts'), ('都是 0 | 不算同一台', 'Both zero | Not the same host')],
            'caption': ('主機編號怎麼比', 'Comparing host numbers'),
            'example': ('筆電裡只有一條路，不登記可能也能用；雲端主機走兩條路到同一顆 SSD，就要在兩邊都登記同一個編號。',
                        'A laptop has a single path and may work without registering; a server with two paths to one SSD registers the same number on both.'),
            'reading': ('0 是「沒有說」，兩個「沒有說」不能當成一樣。', 'Zero means “not stated”, and two of those are not the same.'),
            'course': ('登記主機', [
                ('要在用 Streams 之前登記', '先開始用、後來才改編號，之前的 stream 還是跟著舊的身分。'),
                ('有的裝置強制要登記', '裝置會說明，沒有登記就不能啟用。'),
                ('斷電或重設之後要再登記', 'PCIe 的 SSD 不會記住這個編號。')],
                '同一台主機，每條路都登記同一個不是 0 的編號。'),
            'names': [('主機編號 | Host Identifier，FID 81h | 不能保存', 'Host number | Host Identifier, FID 81h | Cannot be saved'),
                      ('強制要登記 | SRNZID | 沒有登記就啟用，會得到 Host Identifier Not Initialized', 'Registration required | SRNZID | Enabling without it gives Host Identifier Not Initialized')],
        },
        'streams-enable': {
            'title': ('查支援，再打開', 'Check support, then switch it on'),
            'lead': ('支援和已經打開是兩件事。先查有沒有，再對要用的 namespace 打開。',
                     'Supported and enabled are different things. First see whether it exists, then switch it on for the namespace you will use.'),
            'headers': ('順序|做什麼|結果', 'Step|What to do|Result'),
            'rows': [('1 | 看控制器有沒有 Directives | 有，才能往下', '1 | See whether the controller has Directives | Needed for the rest'), ('2 | 查支援哪些提示 | 有沒有 Streams', '2 | Ask which hints are supported | Streams or not'), ('3 | 對 namespace 打開 Streams | 可以開始用編號', '3 | Enable Streams for the namespace | Numbers can be used')],
            'caption': ('打開 Streams 的三步', 'Three steps to enable Streams'),
            'example': ('打開命令裡，種類會出現兩次：外面說「我在用管理功能」，裡面說「我要打開的是 Streams」。兩個數字不一樣是對的。',
                        'The enable command names a type twice: outside, that you are using the management function; inside, that Streams is what to enable. It is correct that they differ.'),
            'reading': ('打開的範圍是「這個 namespace，這台主機」。', 'It is enabled for this namespace and this host.'),
            'course': ('打開功能', [
                ('同一台主機的其他控制器一起生效', '只要登記了同一個編號，不必每個控制器各打開一次。'),
                ('重設之後要重新確認', '控制器重設後，Streams 會關掉；如果同一台主機還有別的控制器開著，才會維持。'),
                ('打開不會多花名額', '還沒寫入之前，沒有任何一條是開著的。')],
                '先查，再打開，重設後再確認一次。'),
            'names': [('有沒有 Directives | OACS 裡的 DIRS | bit 5', 'Directives exist | DIRS in OACS | Bit 5'),
                      ('查支援 | Directive Receive：DTYPE=00h、DOPER=01h | 看 SDIRS、SDIRE', 'Ask | Directive Receive: DTYPE=00h, DOPER=01h | See SDIRS, SDIRE'),
                      ('打開 Streams（自己算的例子） | CDW11=00000001h、CDW12=00000101h | 外面 DTYPE=00h、DOPER=01h；裡面 DTYPE=01h、ENDIR=1', 'Enable Streams (worked example) | CDW11=00000001h, CDW12=00000101h | Outer DTYPE=00h, DOPER=01h; inner DTYPE=01h, ENDIR=1')],
        },
        'streams-commands': {
            'title': ('兩個命令，方向相反', 'Two commands in opposite directions'),
            'lead': ('要從控制器拿資訊，用 Directive Receive；要告訴控制器，用 Directive Send。做什麼事，由「種類」和「動作」兩個欄位一起決定。',
                     'Directive Receive gets information from the controller, Directive Send tells it something. Type and operation together say what is done.'),
            'headers': ('要做的事|命令|有沒有資料', 'What to do|Command|Data transferred?'),
            'rows': [('看名額、建議大小 | Receive | 有', 'See places and recommended sizes | Receive | Yes'), ('看哪些開著 | Receive | 有', 'See which are open | Receive | Yes'), ('保留名額 | Receive | 沒有，答案在完成結果裡', 'Reserve places | Receive | No, the answer is in the completion'), ('結束一條、還名額 | Send | 沒有', 'End one, return places | Send | No')],
            'caption': ('Streams 的五個動作', 'What can be done with Streams'),
            'example': ('保留名額用的是 Receive，看起來像「讀」，其實會改變狀態。不要當成可以隨便重送的查詢。',
                        'Reserving places uses Receive, which looks like reading but changes the state. Do not repeat it as if it were a query.'),
            'reading': ('先看是 Send 還是 Receive，再看種類和動作；同一個動作編號，在兩個命令裡意思不同。', 'See whether it is Send or Receive before the type and operation; one operation number means different things in the two.'),
            'course': ('讀懂命令', [
                ('種類和動作要一起看', '動作 01h 在 Receive 是「回報能力」，在 Send 是「結束一條」。'),
                ('附帶的數字', '用 Streams 時，它就是 stream 編號。有些動作用不到。'),
                ('要多少資料', '以 4 bytes 為單位填，而且填的是數量減 1。')],
                '命令、種類、動作，三個合起來才是一件事。'),
            'names': [('種類、動作、附帶的數字 | DTYPE、DOPER、DSPEC | 都在 CDW11', 'Type, operation, extra number | DTYPE, DOPER, DSPEC | All in CDW11'),
                      ('Receive 的動作 | Return Parameters 01h、Get Status 02h、Allocate Resources 03h | DTYPE=01h', 'Operations of Receive | Return Parameters 01h, Get Status 02h, Allocate Resources 03h | DTYPE=01h'),
                      ('Send 的動作 | Release Identifier 01h、Release Resources 02h | DTYPE=01h', 'Operations of Send | Release Identifier 01h, Release Resources 02h | DTYPE=01h')],
        },
        'streams-resources': {
            'title': ('公用名額，和保留的名額', 'Shared places and reserved places'),
            'lead': ('裝置能同時記住的 stream 數量有限。可以直接用公用的名額，也可以先替某個 namespace 保留幾個。',
                     'A device can keep track of a limited number of streams. You can use shared places or reserve some for a namespace.'),
            'headers': ('想知道|看哪個數字', 'Question|Number'),
            'rows': [('整顆最多幾條 | MSL', 'How many in all | MSL'), ('公用的還剩幾個 | NSSA', 'Shared places left | NSSA'), ('這個 namespace 保留幾個 | NSA', 'Reserved for this namespace | NSA'), ('現在開著幾條 | NSO', 'Open now | NSO')],
            'caption': ('四個不同的數字', 'Four different numbers'),
            'example': ('最多 8 條，要求保留 4 個，實際只給 3 個。這樣算成功。公用的剩 5 個；還沒寫入，開著的是 0。',
                        'Of 8 places you ask for 4 and get 3. That is a success. Five shared places remain, and none is open because nothing has been written.'),
            'reading': ('要了幾個不重要，看實際給了幾個。', 'What counts is not how many were asked for but how many were given.'),
            'course': ('管理名額', [
                ('名額不夠的時候', '用保留名額的 namespace，控制器會挑同一個 namespace 裡的一條結束掉，空出位置。挑哪一條不一定。'),
                ('全部都被別人保留了', '沒有保留、公用的又是 0，寫入照樣成功，只是當成沒有編號。'),
                ('不能追加', '已經保留 3 個，不能再要 2 個。要先全部還回去，再重新要。')],
                '保留的數量、開著的數量、裝置上限，是三個數字。'),
            'names': [('保留 | Allocate Resources，填 NSR | 完成結果的 DW0 回覆 NSA', 'Reserve | Allocate Resources with NSR | NSA is returned in completion DW0'),
                      ('保留不到 | Stream Resource Allocation Failed | SC=7Fh', 'None could be reserved | Stream Resource Allocation Failed | SC=7Fh')],
        },
        'streams-sharing': {
            'title': ('兩台主機都用 7 號', 'Two hosts both use number 7'),
            'lead': ('編號 7 是不是同一條，要看 namespace、主機，還有裝置的規定。',
                     'Whether 7 is the same stream depends on the namespace, the host, and the device’s rule.'),
            'headers': ('情況|裝置規定不共用|裝置規定共用', 'Case|Not shared|Shared'),
            'rows': [('同一台主機，兩個控制器 | 同一條 | 同一條', 'One host, two controllers | Same stream | Same stream'), ('不同主機，都登記了 | 各自一條 | 同一條', 'Different registered hosts | One each | Same stream'), ('沒有登記的主機 | 自己一條 | 自己一條', 'A host that did not register | Its own | Its own')],
            'caption': ('同一個 namespace 裡的同一個編號', 'One number within one namespace'),
            'example': ('兩台主機共用一個 namespace，而裝置規定共用編號。A 用 7 放暫存檔，B 用 7 放照片，兩種資料又混在一起了。要先講好誰用哪些編號。',
                        'Two hosts share a namespace on a device that shares numbers. If A uses 7 for temporary files and B for photos, the data is mixed again. They have to agree on numbers.'),
            'reading': ('先看是不是同一個 namespace，再看主機，最後看裝置的規定。', 'Compare the namespace first, then the host, then the device’s rule.'),
            'picture': same_number,
            'course': ('判斷是不是同一條', [
                ('換了 namespace 就不是同一條', '一個 namespace 裡的 7，和另一個 namespace 裡的 7 沒有關係。'),
                ('規定不能由主機選', '這是裝置的能力，查了就知道，不能改。'),
                ('名額也跟著共用', '規定共用時，保留的名額是所有登記過的主機一起用。')],
                'namespace、主機、裝置的規定，三個都要看。'),
            'names': [('編號共用的規定 | NSSC 裡的 SSID | 0 是每台主機分開，1 是共用', 'The sharing rule | SSID in NSSC | 0 separate per host, 1 shared')],
        },
        'streams-write': {
            'title': ('寫入時加上編號', 'Adding the number to a write'),
            'lead': ('寫入命令跟平常一樣，只多兩個欄位：說這是 Streams，和編號是多少。第一次用到的編號，寫入時就會開一條。',
                     'The write command is the usual one with two more fields: that this is Streams, and which number. The first write with a number opens the stream.'),
            'headers': ('種類|編號|結果', 'Type|Number|Result'),
            'rows': [('Streams | 7 | 歸到第 7 批', 'Streams | 7 | Belongs to batch 7'), ('Streams | 0 | 當成一般寫入', 'Streams | 0 | An ordinary write'), ('沒有填 | 不看 | 一般寫入', 'None | Ignored | An ordinary write')],
            'caption': ('三種寫法', 'Three cases'),
            'example': ('你以為標了 7，其實忘了打開 Streams。如果這個 namespace 沒有打開任何提示，寫入照樣成功，只是編號被忽略。看不到錯誤，也沒有效果。',
                        'You mark writes with 7 but forgot to enable Streams. If no directive is enabled for the namespace, the write succeeds and the number is ignored: no error and no effect.'),
            'reading': ('寫入成功，不代表編號有生效。用查詢確認開著的清單。', 'A successful write does not prove that the number was used. Look at the list of open streams.'),
            'course': ('寫一筆', [
                ('位置還是要填', 'LBA 和長度跟平常一樣，編號不會取代它們。'),
                ('讀取不用帶編號', '讀的時候只要 LBA。'),
                ('打開了別的提示、卻填 Streams', '這時候會得到錯誤，不是被忽略。')],
                '先確認打開了，再帶編號寫。'),
            'names': [('種類、編號 | DTYPE=1、DSPEC=編號 | 編號可以是 0001h 到 FFFFh', 'Type, number | DTYPE=1, DSPEC=number | Numbers run from 0001h to FFFFh'),
                      ('寫 8 個 blocks 到第 7 批（自己算的例子） | CDW12=00100007h、CDW13=00070000h | 長度填 8−1=7，編號 7 在 CDW13 的上半', 'Write 8 blocks to number 7 (worked example) | CDW12=00100007h, CDW13=00070000h | Length is 8−1=7; the number is in the upper half of CDW13')],
        },
        'streams-sizes': {
            'title': ('一次寫多大、清多大比較好', 'Good sizes for writing and for freeing'),
            'lead': ('裝置會建議兩個大小：一次寫多大最順，以及一次釋放多大最省事。不照做也可以，只是效果差一點。',
                     'The device recommends two sizes: how much to write at a time, and how much to free at a time. Other sizes work but give less benefit.'),
            'headers': ('做什麼|用哪個大小|注意', 'Action|Size to use|Note'),
            'rows': [('寫入 | 小的那個（SWS） | 開頭和長度都要對齊', 'Write | The small one (SWS) | Align both start and length'), ('刪掉一整段 | 大的那個（SGS×SWS） | 開頭和長度都要對齊', 'Free a range | The large one (SGS×SWS) | Align both start and length')],
            'caption': ('兩種大小', 'Two sizes'),
            'example': ('裝置建議一次寫 32 KiB、一次清 128 KiB。你刪掉 64 KiB，可以做，但那一整塊還有另一半在用，省不到搬資料的工夫。',
                        'The device recommends writing 32 KiB and freeing 128 KiB at a time. You may free 64 KiB, but the other half of the unit is still in use, so moving data is not saved.'),
            'reading': ('兩個數字的單位不同：小的以 block 計，大的以「小的」計。', 'The units differ: the small one counts blocks, the large one counts small ones.'),
            'course': ('算大小', [
                ('從 logical block 開始換', '同樣是 8 個 blocks，一個 block 512 bytes 或 4 KiB，大小差八倍。'),
                ('格式化之後要重新看', '換了 block 大小，建議的數字可能會變。'),
                ('對齊是建議', '沒有對齊，命令不會因此失敗。')],
                '先換成 KiB，再決定一次寫多少。'),
            'names': [('兩個大小 | SWS、SGS | SWS 以 logical blocks 計，SGS 以 SWS 計', 'Two sizes | SWS, SGS | SWS counts logical blocks, SGS counts SWS'),
                      ('自己算的例子 | 4 KiB block、SWS=8、SGS=4 | 寫 32 KiB，清 128 KiB', 'Worked example | 4 KiB blocks, SWS=8, SGS=4 | Write 32 KiB, free 128 KiB')],
        },
        'streams-lifetime': {
            'title': ('用完了，結束一條', 'Finishing with a stream'),
            'lead': ('一批寫完了，可以告訴控制器「7 號用完了」。這不會刪掉資料，只是下次再用 7，算是新的一批。',
                     'When a batch is complete, tell the controller that number 7 is finished. No data is deleted; the next use of 7 is a new batch.'),
            'headers': ('做了什麼|開著的編號|保留的名額|資料', 'What was done|Open numbers|Reserved places|Data'),
            'rows': [('結束 7 號 | 少了 7 | 不變 | 還在', 'End number 7 | 7 is gone | Unchanged | Kept'), ('還掉名額 | 看裝置，要再查 | 變成 0 | 還在', 'Return the places | Ask again | Zero | Kept'), ('停用 Streams | 全部結束 | 全部還掉 | 還在', 'Disable Streams | All ended | All returned | Kept'), ('格式化 | 全部結束 | 要再查 | 沒了', 'Format | All ended | Ask again | Gone')],
            'caption': ('四個動作各改變什麼', 'What four actions change'),
            'example': ('保留 3 個名額，開著 7 和 40。結束 7 之後，40 還開著，名額還是 3 個。再用 7 寫入，是新的一批，和之前的 7 沒有關係。',
                        'Three places are reserved, and 7 and 40 are open. After 7 is ended, 40 remains and there are still three places. A new write with 7 starts a new batch.'),
            'reading': ('「開著」、「保留」、「資料」分三欄看，動作通常只改其中一部分。', 'Keep open numbers, reserved places, and data apart; an action usually changes only some of them.'),
            'picture': one_life,
            'course': ('收尾', [
                ('查現在開著哪些', '控制器會回一張清單，編號由小到大。'),
                ('對沒有開著的編號說結束', '不會因此失敗，所以可以放心重做。'),
                ('寫入保護和刪掉 namespace', '兩種都會結束所有 stream，也還掉名額。'),
                ('重設之後', '通常會關掉。先查有沒有打開，再查名額和清單，不要靠主機自己記的。')],
                '結束的是「這一批」，不是資料，也不是名額。'),
            'names': [('結束一條 | Release Identifier | 編號放在 DSPEC', 'End one | Release Identifier | Number in DSPEC'),
                      ('結束第 7 批（自己算的例子） | CDW11=00070101h | DSPEC=7、DTYPE=01h、DOPER=01h', 'End number 7 (worked example) | CDW11=00070101h | DSPEC=7, DTYPE=01h, DOPER=01h'),
                      ('還名額 | Release Resources | NSA 變成 0', 'Return places | Release Resources | NSA becomes 0'),
                      ('開著的清單 | Get Status：先是 OSC，接著是一個一個的 SID | 每個編號 2 bytes', 'List of open streams | Get Status: OSC, then one SID after another | 2 bytes each')],
        },
    },
    'claims': {
        'MODEL': ('Directives 是主機和控制器交換額外資訊的機制。Streams 讓主機用 stream identifier 指出寫入資料屬於同一組相關資料；控制器可以用這個資訊把相關資料放在一起，或做其他效能改善。所在的 Endurance Group 啟用了 Flexible Data Placement 時，控制器不得啟用 Streams。',
                  'Directives are a mechanism for exchanging extra information between host and controller. Streams let the host say, with a stream identifier, that written data belongs to one group; the controller may use this to store related data together or for other improvements. The controller must not enable Streams in an Endurance Group that has Flexible Data Placement enabled.'),
        'HOST': ('Host Identifier（FID 81h）讓控制器判斷其他控制器是不是連到同一台主機。0h 表示這台主機和其他控制器都沒有關聯；使用 Streams 之前，應該把 0h 改成不是 0 的值。這個 Feature 不可保存。',
                 'The Host Identifier (FID 81h) lets a controller tell whether other controllers belong to the same host. A value of 0h means that the host is not associated with any other controller; it should be changed to a nonzero value before Streams are used. The Feature cannot be saved.'),
        'ENABLE': ('支不支援 Directives 看 OACS 的 DIRS，支不支援 Streams 用 Identify Directive 的 Return Parameters 查。Enable Directive 對一個 namespace 生效，範圍是登記同一個 Host Identifier 的所有控制器。控制器重設後 Streams 會停用，除非同一個 Host Identifier 還有其他啟用中的控制器。',
                   'DIRS in OACS says whether Directives are supported, and Return Parameters of the Identify directive says whether Streams are. Enable Directive applies to a namespace on all controllers registered with the same Host Identifier. A controller reset disables Streams unless another enabled controller has the same Host Identifier.'),
        'COMMANDS': ('Directive Receive 把資料從控制器送到主機，Directive Send 相反。CDW11 的 DTYPE 是種類，DOPER 是動作，DSPEC 的意思由種類決定。NUMD 是要傳送的 dword 數減 1。',
                     'Directive Receive transfers data from controller to host, Directive Send the other way. In CDW11, DTYPE is the type, DOPER the operation, and the meaning of DSPEC depends on the type. NUMD is the number of dwords to transfer, less one.'),
        'RESOURCES': ('Allocate Resources 替 namespace 保留專用的 stream 資源，實際給的數量可以少於要求的；已經有專用資源時再要求，會以 Invalid Field in Command 中止。寫入用了還沒開著的編號，控制器就開啟這條 stream。專用資源用完時，控制器會任選這個 namespace 的一個編號結束，讓出資源。',
                      'Allocate Resources reserves stream resources for exclusive use of a namespace; fewer may be given than requested, and a request while some are already reserved is aborted with Invalid Field in Command. A write with a number that is not open opens that stream. When the exclusive resources are used up, the controller releases an arbitrary stream identifier of that namespace.'),
        'SHARING': ('多個控制器登記同一個不是 0 的 Host Identifier，就代表同一台主機，同一個 namespace 的同一個編號指同一條 stream。Host Identifier 不同時，SSID＝0 表示編號各自獨立，SSID＝1 表示共用同一條。',
                    'Controllers registered with the same nonzero Host Identifier represent one host, and the same number in one namespace refers to the same stream. With different Host Identifiers, SSID zero makes the numbers independent and SSID one makes them the same stream.'),
        'WRITE': ('寫入命令用 DTYPE=01h 表示 Streams，DSPEC 放 stream identifier（0001h 到 FFFFh）。DSPEC 是 0h 時當成一般寫入。沒有啟用任何 I/O Command Directive 時，兩個欄位都被忽略；啟用了某一種、卻指定沒有啟用的種類，會以 Invalid Field in Command 中止。',
                  'A write uses DTYPE=01h for Streams and holds the stream identifier (0001h to FFFFh) in DSPEC. With DSPEC 0h it is an ordinary write. If no I/O Command Directive is enabled, both fields are ignored; if one is enabled and a type that is not enabled is specified, the command is aborted with Invalid Field in Command.'),
        'SIZES': ('寫入對齊 SWS，而且長度是它的倍數，寫入效能最好。NVM Command Set 的 SWS 以 logical block 為單位；SGS 以 SWS 為單位。釋放 stream 的資料時，起點和長度應該對齊 SGS。',
                  'Writes aligned to SWS and in multiples of it perform best. In the NVM Command Set SWS counts logical blocks; SGS counts units of SWS. When data of a stream is deallocated, start and length should be aligned to SGS.'),
        'LIFETIME': ('Release Identifier 表示主機不再使用這個編號，之後再用就是另一條 stream；namespace 的專用資源仍然保留。Release Resources 把專用資源還回去，NSA 變成 0h。停用 Streams、刪除 namespace 或變成寫入保護時，stream 資源和編號都會釋放；格式化會釋放受影響 namespace 所有開著的編號。',
                     'Release Identifier says that the host no longer uses a number; a later use refers to a different stream, and exclusive resources of the namespace remain reserved. Release Resources returns them, and NSA becomes 0h. Disabling Streams, deleting the namespace, or write protecting it releases both resources and identifiers; a format releases all open identifiers of the affected namespaces.'),
    },
    'questions': {
        'streams-stages': ('支援 Streams、保留了 3 個名額、開著的是 0，這樣矛盾嗎？', 'Streams are supported, 3 places are reserved, and 0 are open. Is that a contradiction?',
                           '不矛盾。名額是先保留的，還沒有寫入，所以一條都沒開。', 'No. Places are reserved in advance, and nothing has been written yet.'),
        'streams-host-zero': ('兩個控制器的主機編號都是 0，能當成同一台主機嗎？', 'Two controllers both have host number 0. Are they the same host?',
                              '不能。0 是沒有登記。要登記同一個不是 0 的編號，才算同一台。', 'No. Zero means not registered. They need the same nonzero number.'),
        'streams-allocation': ('已經保留 3 個名額，再要 2 個，會變成 5 個嗎？', 'With 3 places reserved, does asking for 2 more give 5?',
                               '不會，第二次會被拒絕。先還掉 3 個，再一次要 5 個。', 'No, the second request is refused. Return the 3, then ask for 5.'),
        'streams-sizing': ('建議一次清 32 個 blocks，你從第 136 個開始清 16 個，會失敗嗎？', 'Freeing 32 blocks at a time is recommended. Does freeing 16 from block 136 fail?',
                           '不會失敗，只是沒有對齊，省不到搬資料。', 'No. It is just not aligned, so no data movement is saved.'),
        'streams-scope': ('查整顆裝置，清單裡 7 只出現一次，表示只有一個 namespace 在用嗎？', 'For the whole device, 7 is listed once. Does only one namespace use it?',
                          '不一定。查整顆時，同一個編號只列一次，而且只列用公用名額的。要一個一個 namespace 查。', 'Not necessarily. Each number is listed once, and only for shared places. Ask about each namespace.'),
    },
}
