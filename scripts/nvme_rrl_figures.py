"""Source-specific lessons, with one shared home for related field rules."""
EXAMPLES = {}
GUIDES = {}
MEMBERS = {}


def example(number, takeaway, worked, en):
    EXAMPLES[number] = dict(takeaway=takeaway, example=worked, en=en)


def group(key, title, relation, numbers, *rows):
    ident = 'rrl-' + key
    GUIDES[ident] = dict(id=ident, title=title, relation=relation, rows=list(rows), headers=['表裡寫的', '意思', '容易看錯的地方'])
    for number in numbers:
        MEMBERS[number] = ident


def lesson(figure):
    return EXAMPLES[int(figure['number'])]


def guide(figure):
    return GUIDES[MEMBERS[int(figure['number'])]]


example(755, '等級數字越大，花在救資料的力氣越少。M 是一定要支援，O 是可以不支援。',
 '裝置說自己只支援 4 和 15。表裡雖然畫了 0 到 15，還是不能選 0：「0 最努力」這句話，只有裝置支援 0 的時候才用得上。',
 'Increasing levels mean decreasing recovery; M/O denotes support requirements, not performance scores.')
group('level-fields', '從上往下看，就是從盡力救到快點放棄',
 '先確認裝置有這個功能，再看每一列標的是 M 還是 O，最後看旁邊的箭頭。表裡沒有寫要花多久，也沒有寫會重試幾次。', [755],
 ('Level 0～15', '十六個等級。數字越大，花的力氣越少。', '8 不是重試 8 次，也不是 8 毫秒。'),
 ('O 和 M', 'M（mandatory）表示：有這個功能，就一定要支援這一級，只有 4 和 15。其他都是 O（optional），可以不支援。', '0 最努力，但裝置可能沒有這一級。'),
 ('Default、Fast Fail', '4 是預設，花一般的力氣。15 是快點放棄（Fast Fail），花的力氣最少。', '讀到現在是 15，不表示預設也改了，預設還是 4。'),
 ('Decreasing Amount of Recovery 的箭頭', '越往下，花的力氣越少。表裡沒有說每一級差多少。', '從 4 改成 15，不能保證每次讀取快幾倍。'))

example(67, 'namespace 在哪一組（NVM Set）裡，就用哪一組的等級。',
 '圖裡的 A1、A2、A3 都在 A 組。A 組設成 15，三個一起用 15；B 組的 B1、B2 不會跟著變。',
 'The containing NVM Set determines which RRL a namespace inherits.')
group('scope-fields', '看外框，就知道設定會影響誰',
 '這張圖沒有欄位，看三樣東西就好：外框、框裡的方塊、框裡空著的地方。', [67],
 ('NVM Set A、B、C 的外框', '一個外框是一組。組和組在邏輯上是分開的。', 'A、B、C 是圖上的名字，命令裡要填的是組的編號（NVM Set Identifier，NVMSETID）。'),
 ('NS A1～A3、B1～B2、C1', '已經格式化、有儲存空間的 namespace，整個都在同一組裡，並且沿用那一組的設定。', '只想改 A1 做不到，A2、A3 會一起變。'),
 ('Unallocated', '這一組裡還沒有分給任何 namespace 的空間。', '之後用這塊空間建立新的 namespace，用的還是這一組的等級。'))

example(338, '先問有沒有這個功能，再問支援哪幾級，最後問能不能查預設值、能不能存起來。',
 '一顆 SSD 回答：有這個功能，有分組，支援 0、4、15，但不支援進階的讀法。所以可以改成 15，也可以讀回現在的等級，只是不能問它預設值是多少，也不能要求它把設定存起來。',
 'Check the feature bit, the candidate level in RRLS, and support for extended Feature selection separately.')
group('identify-fields', '一份回覆，回答三個問題',
 '這幾格都在 Identify Controller 的回覆裡。這裡只列這一篇用得到的，沒有列出來的位元各有自己的意思，不是空的。', [338],
 ('CTRATT 的 RRLVLS：bytes 99:96，bit 3', '有沒有這個功能。1 是有，0 是沒有。', 'CTRATT 裡還寫著別的能力。只看這一個 bit，不要拿整個數字來比。'),
 ('CTRATT 的 NSETS：bit 2', '有沒有分組（NVM Set）。1 是有，等級一組一組設；0 是沒有，一個設定管整個 NVM subsystem。', '有等級可以選，不表示一定有分組。'),
 ('RRLS：bytes 101:100', '支援哪幾級。一共十六個 bit，bit 幾是 1，就支援第幾級。有這個功能的話，bit 4 和 bit 15 一定是 1。', '這是一排開關，不是一個等級的數字。'),
 ('ONCS 的 SSFS：bytes 521:520，bit 4', '能不能用進階的讀法和存法：查預設值、查存起來的值、查能力，或是要求把設定存起來。0 就都不能用。', '這裡是 1，還不能確定「等級」這個設定可以存，要再用 SEL 填 3 問一次。'))

example(484, '這一格填「要改哪一組」，不是填 namespace，也不是填等級。',
 '要改第 7 組，這裡就填 7。裝置沒有分組的話填 0，裝置會忽略這一格，改的是整個 NVM subsystem。有分組的時候，0 是保留的編號，不能拿來代表「全部的組」。',
 'CDW11 identifies the target set, not a namespace or a recovery level.')
example(485, '這一格直接填等級。讀回來的時候格式一樣，只是放在完成通知裡。',
 '想要 15 就填 15。成功讀取現在的等級後，看完成通知（Completion Queue Entry，CQE）的第一格，最低的 4 個 bit 是 15，就是第 15 級。不要和「支援哪幾級」的那一排開關搞混。',
 'RRL is a direct four-bit level code; Get reuses its layout in completion DW0.')
group('target-value-fields', '改哪一組、改成幾級，各填一格',
 '兩張圖排在一起，回答的是不同的問題：一張是對象，一張是新的等級。', [484, 485],
 ('Figure 484：CDW11 的 NVMSETID，bits 15:0', '要改哪一組。裝置沒有分組的時候填 0，裝置會忽略它。', '這是組的編號，不是 namespace 的編號。'),
 ('Figure 485：CDW12 的 RRL，bits 3:0', '要改成第幾級。只能填裝置支援的等級。', '15 就填 15，不用加一或減一。'),
 ('Figure 485：讀取成功時，CQE 的 DW0', '讀回來的等級，格式和上面一樣。SEL 填 3 的時候例外，那時的回答是另一種格式。', '答案在完成通知裡，不在送出去的命令裡。'),
 ('Reserved', '保留的位元，填 0。', '等級只有 4 個 bit，最大就是 15，不能借旁邊的位元湊出更大的數字。'))

example(93, '每個命令的格子都排在同樣的位置。CDW11 和 CDW12 放什麼，要看是哪一種命令、哪一個設定。',
 '改等級的時候，CDW11 填要改哪一組，CDW12 填第幾級。寫 namespace 編號的那一格（NSID）填 0，因為這個設定不屬於單一的 namespace。',
 'The common format supplies locations; FID 12h supplies the meanings of CDW11 and CDW12.')
example(463, 'DPTR 寫的是「資料放在記憶體哪裡」。要另外附一份資料的設定，才用得到它。',
 '改等級只要兩個數字：哪一組、第幾級，都直接寫在命令裡。所以不用準備記憶體，也不用填位址。Figure 466 也標明，這個設定不用資料緩衝區（data buffer）。',
 'Set Features uses DPTR only when the selected feature requires an attribute data structure.')
example(464, 'FID 選哪一種設定，SV 選要不要存起來。兩個都不決定影響到誰。',
 '等級這個設定的編號（FID）是 12h。SV 填 1，是請裝置把新的等級另外存一份，前提是裝置支援。影響到的仍然是 CDW11 指定的那一組，不會因為 SV 就變成只管一個 namespace。',
 'FID selects the feature and SV requests saving; SV does not select the affected scope.')
group('envelope-fields', '命令共同的外框，和這個設定自己的格子',
 '這一篇只用到外框裡的幾格。CDW（Command Dword）是命令裡 4 個 byte 的一格，後面的數字是第幾格，不是格子裡的值。', [93, 463, 464],
 ('NSID：bytes 7:4', '寫 namespace 的編號。等級管的是一組或整個 NVM subsystem，所以填 0；填別的值，命令會被中止。', 'A、B 兩個 namespace 都在第 7 組，NSID 還是填 0，7 要填在 CDW11。'),
 ('DPTR：bytes 39:24', '寫資料放在記憶體的哪裡（Data Pointer）。這個設定沒有另外的資料，所以不用這一格。', '等級不是填在這裡。'),
 ('CDW10：bytes 43:40', 'FID（bits 7:0）選哪一種設定，SV（bit 31）選要不要存起來，中間的位元保留。', '裝置說可以存，SV 才能填 1。'),
 ('CDW11、CDW12：bytes 47:44、51:48', '一格填哪一組，一格填第幾級，細節在 Figure 484 和 485。', '同樣是 7，填在 CDW11 是第 7 組，填在 CDW12 就變成第 7 級。'),
 ('SV 可以填 1 的條件', '兩個都要成立：裝置支援進階的存法（SSFS），而且這個設定可以存。不能存卻要求存，命令會失敗，原因寫著 Feature Identifier Not Saveable。', '命令失敗了，就不能當作等級已經改成 15。'))

example(197, '讀等級的時候，裝置不看 DPTR，因為沒有另外的資料要放。',
 '等級直接寫在完成通知裡。不要去自己準備的記憶體裡找，那裡沒有答案。但那裡沒有資料，不表示裝置沒有回答。',
 'Get ignores DPTR when no feature data structure is used; the result can still be in the completion.')
example(198, 'SEL 選要問哪一個：現在的、預設的、存起來的，或是「能不能改、能不能存」。',
 '同樣問等級，SEL 填 0 是現在的等級，1 是預設，2 是存起來的，3 是問能力。要填 1 到 3，得先確認裝置支援進階的讀法。',
 'SEL chooses current, default, saved or capability information for the same FID.')
example(201, 'SEL 填 3 的時候，回來的是三個「是或不是」，不是等級。',
 '裝置回答：可以改、可以存、不是每個 namespace 各自設定。這三個答案合起來的數字剛好是 5，但不是第 5 級。要知道現在是第幾級，得再問一次，SEL 填 0。',
 'SEL=3 returns three capability bits, not a level bitmap or the current RRL.')
group('readback-fields', '先看問的是什麼，再看回答',
 'Figure 198 是送出去的問題，Figure 201 是 SEL 填 3 時的回答。SEL 填其他值的回答，要看 Figure 485。', [197, 198, 201],
 ('CDW10 的 SEL（bits 10:8）和 FID（bits 7:0）', 'SEL 選要問什麼：0 現在的，1 預設的，2 存起來的，3 能力，4 到 7 保留。FID 選哪一種設定。', '想問別的只改 SEL，FID 不變。'),
 ('CDW11 和 DPTR', 'CDW11 一樣填哪一組。DPTR 會被忽略。', '改的是第 7 組，讀的時候也要填 7，不然讀到的是別組。'),
 ('回答裡的 CHANG：bit 2', '1 是這個設定可以改，0 是不能改。', '它的位置是 bit 2，和第 2 級沒有關係。'),
 ('回答裡的 NSSPEC：bit 1', '1 是每個 namespace 各自設定。0 只表示不是這樣，沒有說是哪一種範圍。', '看到 0，不能就當成是整個 controller。等級管的是一組或整個 NVM subsystem。'),
 ('回答裡的 SVBL：bit 0', '1 是可以存，0 是不能存。沒有存過，卻去問存起來的值，回來的是預設值。', '問能力得到 4，意思是可以改、不能存；問現在的等級得到 4，才是第 4 級。'))

example(466, 'FID 12h 這一列寫的 Yes，要連註腳 2 一起讀。',
 '等級不能存的裝置，Yes 的意思是：斷電或重設之後，現在的等級還在。能存的裝置，這一欄不算數，要看存起來的那一份，再查後面兩張重設的表。',
 'The Yes in the FID 12h row is conditional on footnote 2: it applies only to a non-saveable feature.')
example(126, '等級可以存的裝置，整個 NVM subsystem 一起重設之後，回到存起來的等級；沒有存過，就回到預設。',
 '第 7 組現在是 15，存起來的是 4。整個 NVM subsystem 一起重設之後，現在的等級變回 4，不會留在 15。',
 'A whole-subsystem reset restores a saveable value from saved, or from default when no saved value exists.')
example(127, '等級可以存的裝置，只重設一部分的時候，現在的等級不變。',
 '一個 subsystem 裡有兩個 controller，只重設其中一個。第 7 組的等級是共用的，現在是 15，重設後還是 15。不要看成左邊的 controller 欄，那一欄講的是只屬於 controller 的設定。',
 'For a subset reset, the NVM Set/subsystem columns retain RRL rather than applying the controller-scope column.')
group('reset-fields', '重設之後還在不在：先看能不能存，再看重設多大',
 '等級不能存的裝置，看 Figure 466。能存的裝置，整個一起重設看 Figure 126，只重設一部分看 Figure 127。', [466, 126, 127],
 ('Figure 466：Uses Data Buffer 和 Scope', '只看 FID 12h 那一列：不用另外的資料，管的是一組或整個 NVM subsystem。', '命令是送給某個 controller 的，不表示只影響那一個 controller。'),
 ('Figure 466：Current Setting Persists 和註腳 2', 'Yes 只用在不能存的設定，意思是斷電、重設之後都還在。能存的設定不看這一欄。', '不能存，而且現在是 15：斷電再開，還是 15。'),
 ('Figure 126：Saveable 那一列', '整個一起重設時用。回到存起來的值，沒有存過就回到預設，除非規格另外有說。', '現在 15，存的是 4：重設後是 4。'),
 ('Figure 127：Saveable 那一列，NVM Set 和 NVM subsystem 兩欄', '只重設一部分時用。現在的值不變，除非規格另外有說。', '現在 15，存的是 4：重設後還是 15。'),
 ('兩張表的另一列：Non-saveable and non-persistent', '給「不能存，而且重設後不保留」的設定。等級就算不能存，重設後也會保留，所以不屬於這一列。', '只看到 Non-saveable 就套用這一列，會誤以為等級變回預設。'),
 ('哪一種重設，看哪一張表', 'Figure 126：只支援一個 controller 時重設它，或是整個 NVM subsystem 一起重設。Figure 127：能支援兩個以上 controller 時的 controller 重設（Controller Level Reset），或是 subsystem 分成好幾個 domain，而重設沒有涵蓋全部。', '先弄清楚能支援幾個 controller、這次重設到哪裡，再翻表。'))


# Source slices are deliberately narrower than the surrounding sections.
SOURCES = {
 755: ('8.1.23', '716', 'levels', 'Read Recovery Level Overview'),
 484: ('5.2.30.1.12', '499', 'set', 'Read Recovery Level Config – Command Dword 11'),
 485: ('5.2.30.1.12', '499', 'set', 'Read Recovery Level Config – Command Dword 12'),
 67: ('3.2.2', '107', 'scope', 'NVM Sets and Associated Namespaces'),
 338: ('5.2.14.2.1', '370-373,397-398', 'discover', 'Identify – Identify Controller Data Structure, I/O Command Set Independent'),
 93: ('4.1.1', '166-168', 'set', 'Common Command Format'),
 463: ('5.2.30', '482', 'set', 'Set Features – Data Pointer'),
 464: ('5.2.30', '483', 'set', 'Set Features – Command Dword 10'),
 197: ('5.2.12', '235', 'get', 'Get Features – Data Pointer'),
 198: ('5.2.12', '235-236', 'get', 'Get Features – Command Dword 10'),
 201: ('5.2.12.2', '238', 'get', 'Completion Queue Entry Dword 0 when Select is set to 11b'),
 466: ('5.2.30', '484-485', 'lifetime', 'Set Features – Feature Identifiers'),
 126: ('4.4', '193', 'lifetime', 'Current Value after Reset with Scope of Entire NVM Subsystem'),
 127: ('4.4', '193-194', 'lifetime', 'Current Value after Reset with Scope of Subset of the NVM Subsystem'),
}
