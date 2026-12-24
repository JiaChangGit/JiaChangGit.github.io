"""Unique figure purposes with shared, focused field teaching."""
EXAMPLES={}
GUIDES={}
MEMBERS={}

def example(number,takeaway,worked,en):
    EXAMPLES[number]=dict(takeaway=takeaway,example=worked,en=en)

def group(key,title,relation,numbers,*rows):
    ident='ege-'+key
    GUIDES[ident]=dict(id=ident,title=title,relation=relation,rows=list(rows),headers=['表裡寫的', '意思', '容易看錯的地方'])
    for n in numbers: MEMBERS[n]=ident

def lesson(figure): return EXAMPLES[int(figure['number'])]
def guide(figure): return GUIDES[MEMBERS[int(figure['number'])]]

example(69,'最外面的虛線框是一起算壽命的一群。空白的容量要看它在哪個框裡，才知道是誰的。',
 '同樣畫成灰色的空間，在 Set 外面，是還沒分給任何 Set；在 Set 裡面，是這個 Set 已經拿到、只是還沒建 namespace。兩種不能加在一起。',
 'The outer group boundary defines shared endurance management; unallocated capacity inside a set differs from unallocated capacity outside all sets.')
group('containment','三層框：Group、Set、namespace','Endurance Group 是一起計算壽命的一群儲存空間。這張圖只畫誰包含誰，顏色和大小不代表容量，也沒有畫資料怎麼移動。',[69],
 ('Endurance Group Y／Z','虛線框，每個框是一個 Group。一個 Group 只屬於一個 domain。','圖上 Y 有兩個 Set、Z 有一個。每個 Group 的配置可以不同。'),
 ('NVM Set A／B／C，還有 NS','實線框是 Set，裡面的 NS 是 namespace。同一個 Set 整個在同一個 Group 裡。','A 和 B 的 namespace 不同，但都在 Y，所以一起算壽命。'),
 ('Unallocated','還沒用到的空間。在 Group 裡、Set 外，是還沒分給 Set；在 Set 裡、NS 外，是還沒分給 namespace。','健康資料裡的 UEGCAP 說的是前面那一種。'))

example(338,'這幾格分別說：有沒有這個功能、能不能通知、最多等幾個通知、Group 的編號最大到多少。',
 '編號最大到 9，不代表現在有 9 個 Group，更不代表有 9 件事要處理。它只告訴你，編號不會比 9 更大。',
 'Support bits, the outstanding-AER limit and the group-identifier ceiling answer different questions; none is the current pending-event count.')
group('controller','五格，說的都是能力和上限','這幾格在 Identify Controller 的回覆裡。這裡只列這一篇用得到的，其他位元各有自己的意思，不是空的。',[338],
 ('CTRATT：bytes 99:96，EGS bit 4','1 是支援 Endurance Group。','只看這一個 bit，不要拿整格的數字去比。'),
 ('OAES：bytes 95:92，EGEAN bit 14','1 是支援「有 Group 出事了」這種通知。','支援，不等於已經打開。要另外設定（Figure 474）。'),
 ('AERL：byte 259','主機最多可以同時掛著幾個等通知的命令（Asynchronous Event Request，AER）。填的是數量減 1。','不是已經發生幾件事。'),
 ('ENDGIDMAX：bytes 341:340','有效的 Group 編號，最大到多少。實際的 Group 數不會比它多。','可以用來估計清單最多有多長，不能當成真的有那麼多。'),
 ('ONCS：bytes 521:520，SSFS bit 4','1 是支援進階的讀法和存法：讀的時候 SEL、改的時候 SV 才能填 0 以外的值。','支援這種命令，不代表每個設定都可以存。'))

example(224,'要看哪個 Group，就把它的編號填進 LSI。LSI 本身放在 CDW11 的前半段。',
 '想看第 7 個 Group，7 要填在前半段。填到後半段，會變成「要讀更長的資料」，而不是換一個 Group。',
 'ENDGID occupies the 16-bit LSI, which in turn occupies the upper half of CDW11; the two coordinate systems must not be confused.')
group('selector','Group 編號 → LSI → CDW11 的前半段','這張圖只說 LSI 裡放什麼。LSI 在命令的哪個位置，要看 Figure 205。',[224],
 ('LSI bits 15:0：ENDGID','要看哪個 Group 的健康資料。','不是 namespace 的編號，也不是清單的第幾筆。'),
 ('CDW11 bits 31:16：LSI','LSI 放在這裡。後半段 bits 15:0 是長度的一部分。','第 7 個 Group、讀 512 bytes，這一格是 00070000h。'),
 ('回來的資料','固定 512 bytes，只說這一個 Group。','要看另一個 Group，就換編號再問一次。'))

example(225,'一份資料裡有警告、百分比、累積的量和容量。相鄰兩格的單位可能不一樣，要一格一格看。',
 '一顆用了很久的 SSD，「用掉的壽命」寫 103%。這不是壞了，也不是空間用了 103%，只表示已經超過廠商當初估計的壽命。能不能寫，要看另外的警告。',
 'Interpret state, estimates, cumulative activity and capacity separately; adjacent fields do not necessarily share units or zero semantics.')
group('health-fields','一個 Group 的健康資料，從頭到尾','前面幾格是現在的狀態，byte 32 開始是很大的數字，每個 16 bytes。跨 PDF 264 和 265 兩頁。',[225],
 ('EGCW：byte 0','現在有哪些警告，可以同時好幾個。bit 0（EGASB）備用容量低於門檻；bit 2（EGDR）因為嚴重的媒體錯誤或內部錯誤，可靠度變差；bit 3（EGRO）整個 Group 的 namespace 都變成只能讀。bit 1 和 bits 7:4 保留。','說的是你來讀的這一刻，不一定和通知發生時一樣。你自己把 namespace 設成寫入保護，不會讓 EGRO 變成 1。'),
 ('EGFEAT：byte 1，EGRMEDIA bit 0','1 是資料存在會轉動的媒體（例如硬碟），0 是沒有。bits 7:1 保留。','這是媒體的種類，不是健康狀態。'),
 ('AVSP：byte 3；AVSPT：byte 4','剩下的備用容量，和警告的門檻，都是 0% 到 100%。門檻的 101 到 255 保留。','低於門檻才算，剛好相等不算。'),
 ('PUSED：byte 5','估計用掉多少壽命，由廠商估算。100 是估計的壽命用完了，但不一定故障。可以超過 100，超過 254 一律寫 255。控制器沒有在睡眠時，每通電一小時更新一次。','不是空間用了多少。看到 255，也推不回真正的數字。'),
 ('DID：bytes 7:6','這個 Group 屬於哪個 domain。支援多個 domain 時，一定不是 0；是 0 就表示不支援多個。','和 Group 的編號是兩回事。'),
 ('EE：bytes 47:32','估計這個 Group 一輩子可以寫多少資料，假設裝置沒有額外的內部寫入。單位是十億 bytes，無條件進位。0 是沒有回報。','是從頭到尾的總量，不是還剩多少，也不是保證。'),
 ('DUR：bytes 63:48','累積讀了多少資料。單位是十億 bytes，無條件進位。0 是沒有回報。','裝置自己整理資料時的讀取，不算在裡面。'),
 ('DUW：bytes 79:64','累積寫了多少資料，單位和進位一樣。0 是沒有回報。','裝置自己整理資料時的寫入，不算在裡面。寫 3，是介於 2,000,000,001 到 3,000,000,000 bytes。'),
 ('MUW：bytes 95:80','真正寫進媒體的總量，主機寫的和裝置自己寫的都算。單位和進位一樣。0 是沒有回報。','和 DUW 相除，只能大概看出多寫了幾倍，因為兩個數字都進位過。'),
 ('HRC：bytes 111:96','完成了幾個讀取類的命令。哪些命令算，由命令集規定；NVM 命令集是 Compare、Copy、Read、Verify。','是次數，不是資料量。'),
 ('HWC：bytes 127:112','完成了幾個寫入類的命令。NVM 命令集是 Copy、Write。','一個命令寫很多資料，也只算一次。'),
 ('MDIE：bytes 143:128','遇到幾次救不回來的資料錯誤，例如無法修正的 ECC、CRC 檢查失敗、LBA tag 不符。','是累積的次數。警告消失了，這個數字也不會歸零。'),
 ('NEILE：bytes 159:144','控制器從以前到現在，記了幾筆和這個 Group 有關的錯誤紀錄。','不是現在還查得到幾筆，也不一定等於 MDIE。'),
 ('TEGCAP：bytes 175:160','這個 Group 的總容量，單位是 byte。0 是沒有回報。','單位和前面不同，不用再乘十億。'),
 ('UEGCAP：bytes 191:176','還沒分出去的容量，單位是 byte。0 是沒有回報。','0 不能當成「已經分完了」。'),
 ('Reserved','byte 2、bytes 31:8、bytes 511:192 保留。','EE 從 byte 32 開始，不是接在 DID 後面。'))

example(213,'SMART 說的是整顆裝置，這一篇的健康資料只說一個 Group。兩邊的警告位置互相對應。',
 '每一個 Group 都說可靠度變差，SMART 的同一個警告就一定會亮。反過來，只有一個 Group 變差，不能從這條規則推論 SMART 會不會亮。',
 'SMART Critical Warning uses corresponding bits at a broader scope; the all-groups propagation rule must not be read backward.')
group('smart','三個警告，兩份資料各有一份','這裡只看 SMART 的 byte 0 裡三個 bit，用來和 Figure 225 對照。SMART 的其他欄位有自己的單位和規則。',[213],
 ('bit 0：ASCBT 對應 EGASB','備用容量低於門檻。','先看清楚自己讀的是哪一份。'),
 ('bit 2：NDR 對應 EGDR','可靠度變差。全部的 Group 這個 bit 都是 1，SMART 的同一個 bit 就一定是 1。另外兩個 bit 也一樣。','只有部分 Group 是 1，不符合這條規則的條件。'),
 ('bit 3：AMRO 對應 EGRO','變成只能讀。','因為寫入保護而不能寫，不算在裡面。'))

example(493,'前面選哪些警告要記下來，後面選哪個 Group。這是設定，不是現在的狀態。',
 '讀回來寫著「第 7 個 Group，要記備用容量和可靠度這兩種」。這只表示你設定過，不表示第 7 個 Group 現在有問題。',
 'The mask selects warning causes and the identifier selects the group; reading back this feature reports configuration, not actual health.')
example(464,'FID 選哪一種設定，SV 選要不要存起來。SV 不是「打開」的開關。',
 '想要打開警告，是在 Figure 493 那一格選。SV 填 0，警告一樣會打開，只是沒有另外要求把設定存起來。',
 'SV requests persistence and FID selects the feature; setting SV is not how event reporting is enabled.')
example(198,'SEL 選要問哪一個：現在的、預設的、存起來的，或是「能不能改、能不能存」。',
 '問現在的設定，回來的是警告和 Group 編號。問「能不能改」，回來的是另一種格式，不能用同一張表看。',
 'SEL chooses the query kind and can change the completion format; current attributes and supported capabilities require different decoders.')
example(201,'問能力的時候，回來三個「是或不是」：能不能改、是不是每個 namespace 各自設定、能不能存。',
 '回來說「不是每個 namespace 各自設定」。這不表示它管整個控制器，因為這個設定是以 Group 為單位，要看 Figure 466 才知道。',
 'The low three capability bits describe changeability, namespace specificity and saveability; they do not contain ENDGID or EGCW.')
example(466,'兩個設定要一起用：一個以 Group 為單位，一個以控制器為單位。',
 '替第 7 個 Group 選好警告，第 9 個不會跟著改。要不要通知主機，又是另一個設定，管的是這個控制器。',
 'FID18h is group-scoped and FID0Bh controller-scoped; the persistence column applies only when a feature is not saveable.')
group('feature-fields','選警告、選 Group，再看設定能不能留住','這五張表說的是同一個設定：什麼時候填、怎麼問、能不能存。',[493,464,198,201,466],
 ('Figure 493：ENDGID，CDW11 bits 15:0','要設定哪個 Group。填 0 的話，選的警告不會用到。','0 不是「全部」。填了不存在的 Group，命令一定會被中止，原因是 Invalid Field in Command。'),
 ('Figure 493：EGCW，CDW11 bits 23:16','哪些警告出現時，要在清單裡記一筆。bit 0、2、3 和 Figure 225 的 EGCW 一樣。bits 31:24 保留。','選了保留的 bit，命令一定會被中止，原因是 Invalid Field in Command。選的時候警告已經存在，也會馬上送出事件。'),
 ('讀目前的設定','SEL 不是 3 的話，成功時同樣的格式放在完成通知的 DW0。','問的時候只要填 Group 編號，警告那一段不會用到。'),
 ('Figure 464：CDW10 的 FID bits 7:0、SV bit 31','FID 填 18h，就是選這個設定。SV 填 1 是要求存起來。bits 30:8 保留。','要控制器支援進階的存法，而且這個設定可以存，SV 才能填 1。不可以存的話，會得到 Feature Identifier Not Saveable。'),
 ('Figure 198：CDW10 的 SEL bits 10:8','0 現在的，1 預設的，2 存起來的，3 能力，其他保留。沒有存過，或不可保存的時候，問 2 會改用預設值回答。','要控制器支援進階的讀法（SSFS），才能填 0 以外的值。'),
 ('Figure 201：DW0 的 bit 2、1、0','CHANG 能不能改，NSSPEC 是不是每個 namespace 各自設定，SVBL 能不能存。bits 31:3 保留。','NSSPEC 是 0，管的範圍就由這個設定自己規定。'),
 ('Figure 466：18h 和 0Bh 兩列','18h 選警告，以 Group 為單位。0Bh 選要不要通知，以控制器為單位。兩個都不用另外附資料。','斷電後能不能留住那一欄寫 No，但註腳 2 說：只有不可保存的時候，才看這一欄。先確認能不能存。'))

example(474,'這是最後一道開關：清單有新的 Group 時，要不要通知主機。',
 '第 7 個 Group 的警告已經選好了，但這個開關沒開。出事的時候，清單還是會記下來，只是主機不會收到通知，要自己去查。',
 'FID0Bh bit14 enables aggregate-entry-addition notices; it does not replace the per-group warning selection in FID18h.')
group('notice-enable','選好警告之後，還要打開通知','這張表很長，每個 bit 是一種事件。這裡只看其中一個，改它的時候，不要把其他事件的設定清掉。',[474],
 ('EGEALCN：bit 14 是 1','清單多了一個 Group，就通知主機。主機要先送出等通知的命令。','還要配合 Figure 493 選好警告，只開這一個不夠。'),
 ('EGEALCN：bit 14 是 0','控制器一定不會送這種通知。','警告本身不會消失。主機還是可以主動去查。'),
 ('不支援的時候','CTRATT 的 EGS 或 OAES 的 EGEAN 有一個是 0，這裡卻填 1，命令一定會被中止，原因是 Invalid Field in Command。','先看有沒有支援，再打開。'))

example(261,'開頭寫有幾筆，後面每一筆是一個 Group 的編號。清單只說「是誰」，不說「怎麼了」。',
 '寫著有 3 筆：1、2、7。最後一個是 7，不表示有 7 筆。想知道第 7 個 Group 怎麼了，要再去讀它的健康資料。',
 'NUMENT gives the count, while each two-byte entry supplies a group identifier; alignment padding is not another entry.')
group('aggregate-fields','一份清單：哪些 Group 有事情要看','照編號從小排到大。裡面沒有時間、沒有是哪種警告，也沒有發生幾次。',[261],
 ('NUMENT：bytes 7:0','有幾筆，0 是沒有。最多幾筆，和 ENDGIDMAX 有關。','寫 3 就是 3 筆，不用加 1。'),
 ('Entry k','k 從 1 開始數，每一筆 2 bytes，第一筆在 bytes 9:8。內容是 Group 的編號。','編號最大的那個數字，不等於有幾筆。'),
 ('程式裡從 0 開始數的時候','第 i 筆的起點是 8+2×i。','第幾筆、從哪個 byte 開始、Group 編號，是三個不同的數字。'),
 ('讀的長度比清單長','傳輸以 4 bytes 為單位。超過清單的部分，這份清單規定要補 0。','後面補的 0 不是多一個 Group。'),
 ('什麼時候會從清單拿掉','成功讀了那個 Group 自己的健康資料（LID 09h），而且 RAE 填 0。','只讀這份清單，不會拿掉任何一筆。讀了第 7 個，也只拿掉第 7 個。'))

example(204,'這一格有三件事：讀多長、讀完算不算處理過、讀哪一種紀錄。',
 '同樣讀第 7 個 Group 的健康資料：只想看一下，RAE 填 1，那件事還留著。處理好了，RAE 填 0 再讀一次，才算處理過。兩次讀到的長度一樣。',
 'NUMDL controls length, RAE controls acknowledgement and LID selects the log; clearing RAE does not shorten the transfer.')
example(205,'前半段選 Group，後半段是長度的一部分。',
 '讀健康資料時，前半段填 Group 編號。讀清單的時候，前半段不能用來選 Group，清單一次就是全部。',
 'CDW11 separates the log-specific identifier from the upper transfer-count bits; LID0Fh does not use LSI to filter one group.')
example(206,'這一格說從第幾個 byte 開始讀，不是第幾個 Group。',
 '想看第 7 個 Group，填 7 是錯的，那會變成跳過前面 7 個 byte。從頭讀，這一格就是 0。',
 'A byte offset is a distance from the data start, not a group identifier; full LID09h reads begin at offset zero.')
example(207,'起點的數字太大、一格放不下的時候，剩下的放這裡。',
 '這一篇的資料都很小，所以這一格一律填 0。不小心填了 1，起點會跳到 40 億 bytes 以後，遠遠超過整份資料。',
 'LPOU forms the upper half of one offset, not another length; setting it changes the position by multiples of 2^32.')
example(208,'這一格選起點用什麼單位算：byte，或是第幾筆。',
 '選了用 byte 算，卻填 2 想看第 2 筆，會變成從第 2 個 byte 開始。要用「第幾筆」，得先確認這份紀錄支援。',
 'OT determines the offset unit. The examples use byte offsets and do not assume index-offset support.')
example(209,'一張表列出所有紀錄。這裡只看兩種：單一 Group 的健康資料，和有事情的 Group 清單。',
 '把裝置恢復出廠設定，清單會回到出廠內容，健康資料不會。這一欄說的是恢復出廠，不是一般 reset 或斷電之後會怎樣。',
 'LID09h and LID0Fh differ in restore-to-default behavior; both ignore CSI, and a No restore entry does not make live health fields immutable.')
group('getlog-fields','讀紀錄的命令：讀哪一種、哪個 Group、多長、算不算處理過','Get Log Page 是所有紀錄共用的命令。這裡都從頭開始讀，準備的記憶體也夠大。',[204,205,206,207,208,209],
 ('Figure 204：NUMDL，bits 31:16','和 NUMDU 合起來是要讀多長：有幾個 4-byte，再減 1。讀 512 bytes 就是 127。','不是清單有幾筆。'),
 ('Figure 204：RAE，bit 15','1 是讀完還留著這件事，0 是成功讀完就算處理過。','讀取失敗，那件事一定還留著。RAE 不影響讀多長。'),
 ('Figure 204：LSP bits 14:8，LID bits 7:0','LID 選哪一種：09h 是單一 Group 的健康資料，0Fh 是清單。LSP 這兩種都沒有用到，屬於保留。','兩種的格式完全不同。'),
 ('Figure 205：LSI bits 31:16，NUMDU bits 15:0','讀 09h 時，LSI 填 Group 編號。NUMDU 是長度的前半部分數字，這裡填 0。','讀 0Fh 時，LSI 不能拿來選 Group。'),
 ('Figure 206：LPOL，bits 31:0','從第幾個 byte 開始，要對齊 4 bytes。沒有對齊，控制器可以回報 Invalid Field in Command；不回報的話，一定要當成最低兩個 bit 是 0。','起點超過整份資料的大小，一定會被中止。'),
 ('Figure 207：LPOU，bits 31:0','起點的另一半，接在 LPOL 上面。','和長度的 NUMDU 不是同一件事。'),
 ('Figure 208：OT bit 23，CSI bits 31:24，UIDX bits 6:0','OT 填 0 是用 byte 算起點，填 1 是用第幾筆算，那份紀錄要支援才行。CSI 這兩種都用不到。UIDX 填 0 是不選廠商的定義。bits 22:7 保留。','這一篇整格都填 0。'),
 ('Figure 209：09h 和 0Fh 的範圍','支援多個 domain 時，資料說的是收到命令的那個控制器所在的 domain；只有一個 domain 時，等於整個 NVM subsystem。','範圍是 domain，不表示可以不選 Group。讀 09h 還是要填編號。'),
 ('Figure 209：Restore to Default Content 欄','恢復出廠設定時，這份紀錄會不會回到出廠內容。09h 是 N，0Fh 是 Y。','註腳 9 說得很清楚，只講恢復出廠。不能用來判斷設定能不能存。'))

example(151,'通知只告訴你「是哪一類的事、該讀哪一份紀錄」，沒有說是哪個 Group。',
 '收到通知，最低的數字是 2。這是「一般通知」這一類，不是第 2 個 Group。照它寫的去讀清單，才知道是誰。',
 'The AER completion identifies the notice and associated log, not an ENDGID; AET=2 means Notice, not group 2.')
example(155,'這一種通知的意思是「清單多了 Group」。讀過清單，通知才算處理完。',
 '讀了清單，看到第 7 個 Group，通知處理完了。但第 7 個 Group 那件事還在，要再去讀它的健康資料才算處理。',
 'Notice code 06h names aggregate-change acknowledgement through LID0Fh; that acknowledgement does not remove individual group entries.')
group('aer-fields','通知和清單，要分開處理','AER（Asynchronous Event Request）是主機先送出去等著的命令，有事情發生時才會回來。這裡只看清單多了 Group 的這一種。',[151,155],
 ('Figure 151：AET，bits 2:0','2 是「一般通知」（Notice）。bits 7:3 和 bits 31:24 保留。','不是 Group 編號。'),
 ('Figure 151：AEI bits 15:8，LID bits 23:16','AEI 是 06h，表示清單多了 Group。LID 是 0Fh，告訴你去讀哪一份。','一個通知可能代表好幾個 Group，看不出有幾個。'),
 ('Figure 155：怎樣才算處理完通知','成功讀了清單（LID 0Fh），而且 RAE 填 0。之後再有同類的事，才會再通知。','清單裡的每個 Group，還是要各自讀健康資料才會拿掉。兩件事不能互相代替。'))

SOURCES={
 69:('3.2.3','109','model','NVM Sets and Associated Namespaces'),
 338:('5.2.14.2.1','368-372,379,388,397-398','model','Identify – Identify Controller Data Structure, I/O Command Set Independent'),
 224:('5.2.13.1.10','263','model','Endurance Group Identifier - Log Specific Identifier'),
 225:('5.2.13.1.10','264-265','health','Endurance Group Information Log Page'),
 213:('5.2.13.1.3','247','health','SMART / Health Information Log Page'),
 493:('5.2.30.1.17','504','configure','Endurance Group Event Configuration – Command Dword 11'),
 198:('5.2.12','235-236','configure','Get Features – Command Dword 10'),
 201:('5.2.12.2','238','configure','Completion Queue Entry Dword 0 when Select is set to 11b'),
 464:('5.2.30','483','configure','Set Features – Command Dword 10'),
 466:('5.2.30.1','484-485','configure','Set Features – Feature Identifiers'),
 474:('5.2.30.1.6','493','configure','Asynchronous Event Configuration – Command Dword 11'),
 261:('5.2.13.1.15','296','aggregate','Endurance Group Event Aggregate Log Page'),
 204:('5.2.13','239','aggregate','Get Log Page – Command Dword 10'),
 205:('5.2.13','240','aggregate','Get Log Page – Command Dword 11'),
 206:('5.2.13','240','aggregate','Get Log Page – Command Dword 12'),
 207:('5.2.13','240','aggregate','Get Log Page – Command Dword 13'),
 208:('5.2.13','240-241','aggregate','Get Log Page – Command Dword 14'),
 209:('5.2.13','241-242','aggregate','Get Log Page – Log Page Identifiers'),
 151:('5.2.2','210-211','service','Asynchronous Event Request – Completion Queue Entry Dword 0'),
 155:('5.2.2','213','service','Asynchronous Event Information – Notice'),
}
PRIMARY={224,225,261,493}
