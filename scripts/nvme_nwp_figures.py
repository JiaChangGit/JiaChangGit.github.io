"""Unique source-figure lessons and shared, narrowly scoped field guides."""
EXAMPLES={}
GUIDES={}
MEMBERS={}

def example(number,takeaway,worked,en):
    EXAMPLES[number]=dict(takeaway=takeaway,example=worked,en=en)

def group(key,title,relation,numbers,*rows):
    ident='nwp-'+key
    GUIDES[ident]=dict(id=ident,title=title,relation=relation,rows=list(rows),
        headers=['表裡寫的','意思','容易看錯的地方'])
    for n in numbers:MEMBERS[n]=ident

def lesson(figure):return EXAMPLES[int(figure['number'])]
def guide(figure):return GUIDES[MEMBERS[int(figure['number'])]]

example(735,'四種狀態各占一列。後面兩欄問的是：斷電之後還在不在、只重設控制器之後還在不在。',
 '一個 namespace 設成「保護到斷電為止」。只重設控制器，保護還在；真的斷電再開，保護就解除了。表裡這一列的 No 和 Yes，說的就是這兩件事。',
 'M/O describes support requirements; the two persistence columns describe retention across different events.')
group('state-definitions','一列是一種保護，後兩欄說它能撐多久',
 '先看左邊的 M 和 O：這種狀態一定要支援嗎？再看後兩欄：斷電、重設之後還在嗎？表裡沒有寫每種狀態的代碼，代碼在 Figure 541，下面一起列出來。',[735],
 ('M 和 O','M（mandatory）：有寫入保護這個功能，就一定要支援這種狀態。O（optional）：有這個功能，也可以不支援這種狀態。','裝置可能只支援「沒有保護」和「一般保護」兩種。'),
 ('No Write Protect、Write Protect','沒有保護（代碼 0）和一般保護（代碼 1）。斷電、重設之後都不變。','斷電不會自動解除一般保護。'),
 ('Write Protect Until Power Cycle','保護到斷電為止（代碼 2）。只重設控制器時還在，斷電再開就回到沒有保護。','想提早解除它，重設控制器沒有用，下命令也沒有用。'),
 ('Permanent Write Protect','永久保護（代碼 3）。斷電、重設之後都還在。','斷電再開也解不掉。'),
 ('Persistent Across 兩欄','Power Cycles 是斷電再開，Controller Level Resets 是控制器重設。Yes 是狀態留著，No 是不留。','No 沒有說會變成什麼。答案在正文：回到沒有保護。'))

example(736,'大部分的箭頭是主機下命令（Set Features）走的，只有一條是斷電走的：從「保護到斷電為止」回到「沒有保護」。',
 '現在是「保護到斷電為止」，想直接改成「永久保護」，走不通：圖上沒有這條箭頭。就算裝置支援永久保護、也打開了許可，還是會被拒絕。要先斷電，回到沒有保護，再重新設定。',
 'Ordinary arrows are Set Features transitions; the explicitly labeled power-cycle arrow returns state 2 to 0.')
group('state-arrows','從現在的狀態出發，找得到箭頭才走得到',
 '這張圖沒有欄位，只有圓圈和箭頭。先找到現在的狀態，再看有哪些箭頭從它出去。圖上只畫了哪裡可以到哪裡，走過去還要滿足的條件寫在別的表。',[736],
 ('Initial state → No Write Protect','剛建立的 namespace 沒有保護。','這是剛建立時的起點，不是每次重設控制器都回到這裡。'),
 ('No Write Protect ↔ Write Protect','一般保護可以設，也可以解除，都是下命令。','四種狀態裡，只有一般保護能用命令解除。'),
 ('到 Write Protect Until Power Cycle','沒有保護或一般保護，都可以走到這裡。條件是裝置支援它、許可（WPUPCC）打開，而且 NVM subsystem 不是分成好幾個 domain 的那一種。','一般保護可以直接走過來，不用先解除。'),
 ('到 Permanent Write Protect','沒有保護或一般保護，都可以走到這裡。條件是裝置支援它，許可（PWPC）也打開。','「保護到斷電為止」沒有箭頭走到這裡。'),
 ('Power Cycle 那條箭頭','從「保護到斷電為止」回到沒有保護，靠的是斷電，不是命令。','只重設控制器，不會走這條。'),
 ('沒有箭頭出去的地方','永久保護一條都沒有；「保護到斷電為止」沒有命令可以走的。想用命令改成別的狀態，會被中止，原因是 Feature Not Changeable。','規格說的是「想改變狀態」的命令，沒有說重送同樣的狀態也一定失敗。'))

example(338,'同一張大表裡的三格：支援哪幾種保護、是不是分成好幾個 domain、能不能用進階的讀法和存法。',
 '一個 controller 說四種保護都支援，但 NVM subsystem 分成好幾個 domain。這時候「保護到斷電為止」還是不能用，因為它要求 namespace 和所有連著的 controller 同時斷電。',
 'NWPC advertises state support, MDS restricts state 2, and SSFS controls nonzero Feature selectors.')
group('identify','三格回答三個問題，要一起看',
 '這幾格都在 Identify Controller 的回覆裡。這裡只列這一篇用得到的，其他位元各有自己的意思，不是空的。',[338],
 ('NWPC：byte 531，bit 0（NWPWPS）','有沒有寫入保護這個功能。1 是有，而且一定支援「沒有保護」和「一般保護」兩種。0 是沒有，後面兩個 bit 也一定是 0。','這是裝置會什麼，不是 namespace 現在的狀態。'),
 ('NWPC：bit 1（WPUPCS）','1 是支援「保護到斷電為止」，而且一定有 WPC 那一格可以控制許可。','這裡是 0，就不要設成這種狀態。'),
 ('NWPC：bit 2（PWPS）','1 是支援「永久保護」，一樣一定有 WPC。bits 7:3 保留。','支援不等於現在准許設定。許可要另外看 WPC 的 PWPC。'),
 ('CTRATT：bytes 99:96，bit 10（MDS）','1 是 NVM subsystem 可以分成好幾個 domain，這時不能用「保護到斷電為止」。0 是只有一個 domain。','CTRATT 裡還有別的能力，只看這一個 bit。'),
 ('ONCS：bytes 521:520，bit 4（SSFS）','1 是支援進階的讀法和存法，讀的時候 SEL、改的時候 SV 才能填 0 以外的值。','這裡是 1，寫入保護也還是不能存，因為這個設定本來就不能存。'))

example(756,'這兩個 bit 是許可：准不准把 namespace 設成「保護到斷電為止」或「永久保護」。它們不記錄現在的狀態。',
 '工廠要把一個 namespace 設成永久保護，先打開永久保護的許可，再下命令。之後控制器重設，許可自動關上，但已經設好的永久保護還在。',
 'The WPC bits control entry requests; they do not store the current namespace state.')
group('rpmb-control','兩個開關，准許之後才能設',
 '這一格叫 WPC（Write Protection Control），放在 RPMB 的設定區裡。RPMB（Replay Protected Memory Block）是一小塊要通過驗證才能寫的儲存空間。前面兩個 byte 管的是另一種保護（Boot Partition），不要看錯格。',[756],
 ('byte 2：WPC，Type 是 RW','可以讀、可以寫，但要用 RPMB 的方式去寫，不是用設定寫入保護的那個命令。','這裡填 1，不表示有 namespace 正在一般保護。'),
 ('bit 0：WPUPCC','1 是控制器會處理「改成保護到斷電為止」的命令，0 是一律中止。','打開許可之後，還是要裝置支援、只有一個 domain，才設得成。'),
 ('bit 1：PWPC','1 是控制器會處理「改成永久保護」的命令，0 是一律中止。','打開它，不會讓任何 namespace 變成永久保護。還要再下命令。'),
 ('斷電或控制器重設之後','支援寫入保護的控制器，會把這兩個 bit 都清成 0。','許可關上了，已經設好的永久保護不受影響。'),
 ('Reserved，和不支援的時候','bits 7:2 保留。控制器不支援寫入保護的話，整格都是 0。','保留的位元不是更多種保護。'))

example(541,'最低的 3 個 bit 直接寫狀態的代碼。設定時填在命令裡，讀的時候用同樣的格式放在完成通知裡。',
 '想設成永久保護，就填 3。讀現在的狀態，成功之後看完成通知（Completion Queue Entry，CQE）的第一格，是 2 就表示正在「保護到斷電為止」。',
 'WPS is a three-bit state code; a successful non-capability Get returns that layout in completion DW0.')
group('wps','設定和讀取用同一種寫法，放的地方不同',
 '這一格叫 WPS（Write Protection State）。設定的時候在命令的 CDW11，讀的時候在完成通知的 DW0。命令成功了，才能照這個格式讀答案。',[541],
 ('WPS（bits 2:0）填 0 或 1','0 是沒有保護，1 是一般保護。','要解除一般保護，就設成 0。'),
 ('WPS 填 2 或 3','2 是保護到斷電為止，3 是永久保護。','這是狀態的代碼，不是兩個開關。3 不是「1 和 2 一起開」。'),
 ('WPS 是 4 到 7，和 bits 31:3','都保留。','問能力的時候會讀到更大的數字，那是另一種格式，不能用這張表看。'),
 ('讀取成功時，CQE 的 DW0','SEL 不是 3 的時候，回答就是這個格式。要知道現在的狀態，SEL 填 0。這個設定沒有預設值可以問。','答案在完成通知裡，不在送出去的命令裡。'))

example(93,'每個命令的格子都排在同樣的位置：哪個 namespace、哪一種設定、設成什麼，各有一格。',
 '要保護第 7 個 namespace：NSID 填 7，CDW10 選「寫入保護」這個設定，CDW11 填要哪一種保護。三個數字各有各的格子，不能互換。',
 'NSID selects the namespace, CDW10 selects the feature, and CDW11 carries WPS; locations are not values.')
example(463,'DPTR 寫的是「資料放在記憶體哪裡」。要另外附一份資料的設定，才用得到它。',
 '設定保護只要一個代碼，直接寫在命令裡。不用準備一塊記憶體放那個代碼，也不用填位址。',
 'Set needs DPTR only for a feature attribute structure; FID84h uses no such structure.')
example(464,'FID 選哪一種設定，SV 選要不要存起來。寫入保護不能存，所以 SV 一定填 0。',
 '不能存，聽起來像是斷電就沒了，其實不是。一般保護斷電之後還在，因為每種保護能撐多久，是由保護狀態自己的規則決定的，和 SV 無關。',
 'SV requests saving and FID selects the feature; clearing SV does not imply loss of protection on power cycling.')
example(466,'寫入保護那一列寫著 No，但旁邊有註腳 8，意思是：能不能保留，去看這個設定自己的規則。',
 '只看到 No，會以為斷電就解除保護。照註腳回去看 Figure 735，一般保護和永久保護斷電後都還在，只有「保護到斷電為止」會解除。',
 'The FID84h persistence cell carries footnote 8, which delegates retention to the feature-specific state rules.')
group('command-envelope','命令共同的外框，加上這個設定自己的一格',
 '這裡只取四張表裡用得到的幾格。CDW（Command Dword）是命令裡 4 個 byte 的一格，後面的數字是第幾格，不是格子裡的值。',[93,463,464,466],
 ('NSID：bytes 7:4','要保護哪一個 namespace。填的編號根本無效，命令會被中止，原因是 Invalid Namespace or Format；編號有效、但沒有連到這個 controller，原因是 Invalid Field in Command。個別命令另外有規定的，照它的規定。','「不存在」和「存在但沒有連上」是兩種錯誤。'),
 ('NSID 填 FFFFFFFFh','意思是「全部的 namespace」。設定時，只有一個 domain 的話，會設到所有連著這個 controller 的 namespace；分成好幾個 domain 的話，會被拒絕。讀取時不能這樣填。','一次設全部，不保證每一個都設得成，也不保證同一瞬間完成。'),
 ('CDW10：bytes 43:40','FID（bits 7:0）選哪一種設定，寫入保護是 84h。SV（bit 31）填 0，中間的位元保留。','寫入保護不能存，SV 填 1 會失敗。'),
 ('CDW11：bytes 47:44；DPTR：bytes 39:24','CDW11 填要哪一種保護，格式看 Figure 541。DPTR 用不到。','保護的代碼不是填在 DPTR。'),
 ('Figure 466：84h 那一列','Scope 是 Namespace，表示管的是整個 namespace。Uses Data Buffer 是 No，不用另外的資料。','不是只對收到命令的那個 controller 有效。'),
 ('Figure 466：註腳 2 和 8','註腳 2：這一欄只給不能存的設定用。註腳 8：這個設定能不能保留，看它自己的規則。','四種狀態的答案不一樣，不能一起當成 No。'))

example(197,'讀保護狀態的時候，裝置不看 DPTR，因為沒有另外的資料要放。',
 '回答直接寫在完成通知裡。自己準備的記憶體沒有被寫入，不表示裝置沒有回答。',
 'Get may return WPS in completion DW0 without transferring an attribute buffer.')
example(198,'SEL 選要問哪一個：現在的、預設的、存起來的，或是「能不能改、能不能存」。寫入保護只有第一個和最後一個問得到答案。',
 '想知道現在有沒有保護，SEL 填 0。問預設值會被中止，因為這個設定沒有預設值。問存起來的值也沒有用：這個設定不能存，裝置會改用預設值來回答，結果一樣沒有答案。',
 'SEL selects the question; this feature does not provide a value for every selector.')
example(201,'SEL 填 3 的時候，回來的是三個「是或不是」，不是保護狀態。',
 '裝置回答：可以改、每個 namespace 各自設定、不能存。就算這個 namespace 已經永久保護，還是會回答「可以改」，因為它說的是這個設定，不是這個 namespace 現在的情形。',
 'CHANG can remain set even when the current namespace state is permanent and unchangeable.')
group('query','先記得自己問了什麼，再看回答',
 'Figure 198 是送出去的問題，Figure 201 是 SEL 填 3 時的回答。SEL 要填 0 以外的值，得先確認裝置支援進階的讀法（SSFS）。',[197,198,201],
 ('CDW10 的 SEL（bits 10:8）和 FID（bits 7:0）','SEL 選要問什麼：0 現在的，1 預設的，2 存起來的，3 能力，4 到 7 保留。FID 填寫入保護（84h）。','想問別的只改 SEL，FID 不變。'),
 ('SEL 填 0、1、2','0 會回答現在的保護狀態。1 會被中止，原因是 Invalid Field in Command。2 會變成問預設值，所以也問不到。三種都不看 DPTR。','要知道現在的狀態，不要從預設值去猜。'),
 ('回答裡的 CHANG：bit 2','1 是這個設定有東西可以改。','不表示現在就改得動。永久保護還是解不掉。'),
 ('回答裡的 NSSPEC：bit 1','1 是每個 namespace 各自設定。','其他連著同一個 namespace 的 controller，也要遵守同樣的保護。'),
 ('回答裡的 SVBL：bit 0','1 是可以存，0 是不能存。寫入保護是 0。bits 31:3 保留。','這三個 bit 和保護的代碼剛好都是 3 個 bit，意思完全不同。'))

example(737,'先找到命令的名字，再看旁邊有沒有小小的註腳數字，最後想一想：這次的動作會不會改到被保護的資料？',
 'Flush 和 Dataset Management 都在表裡。對被保護的 namespace 下 Flush，會成功，但什麼都不做。下 Dataset Management，只要這次的動作想改資料，就會失敗。兩個都「在表裡」，結果不一樣。',
 'Find the command, read its footnote, and then consider whether this particular action modifies protected media.')
group('allowed-commands','表裡的命令可以下，但有三種註腳要注意',
 '左邊一欄是管理用的命令（Admin），右邊是讀寫資料用的（NVM）。左右兩格排在一起，沒有關係。下面照「有沒有限制」重新分組，表裡的命令都列到了。',[737],
 ('左欄，沒有註腳','Device Self-test、Get Features、Get Log Page、Identify、Namespace Attachment。照平常的規則處理。','照平常處理，也可能因為別的原因失敗。'),
 ('左欄，註腳 1','Directive Send、Security Receive、Security Send、Set Features、Vendor Specific。這次的動作想改這個 namespace 的資料，就一定失敗。','Set Features 在表裡，不表示保護狀態想改就改得了。'),
 ('左欄，Directive Receive（註腳 3）','想配置 Streams 的資源，會被中止，原因是 Namespace is Write Protected。','同一個命令的其他用途，照它自己的規則。'),
 ('右欄，沒有註腳','Compare、Read、Verify，還有四個 Reservation 命令：Reservation Register、Reservation Report、Reservation Acquire、Reservation Release。照平常的規則處理。','保護擋的是改資料，讀取和協調誰能存取都還可以。'),
 ('右欄，註腳 1','Dataset Management、Vendor Specific。這次的動作想改這個 namespace 的資料，就一定失敗。','在表裡，不等於每一種動作都可以。'),
 ('右欄，Flush（註腳 2）','一定成功，而且什麼都不做。快取裡的資料，在進入保護的時候就已經寫進去了。','不是趁 Flush 再寫進舊資料。'),
 ('不在表裡的命令','三種情形會被中止，原因是 Namespace is Write Protected：指定了被保護的 namespace；指定的是別的 namespace，但會改到被保護的那一個；沒有指定，但會改到被保護的那一個。','例子依序是 Write、有些情形的 Format NVM、Sanitize。'))

example(213,'AMRO 是健康警告：全部的媒體都變成只能讀。自己設定的寫入保護，不會讓它亮起來。',
 '你把每一個 namespace 都設成寫入保護，SMART 的這個警告還是 0。這不是漏報，規格就是規定：因為寫入保護而不能寫，不可以把它設成 1。',
 'AMRO is a health warning, not a notification that Namespace Write Protection was configured.')
group('health','健康警告和保護設定是兩回事',
 '這裡只看 SMART 裡 Critical Warning 的一個 bit，其他健康資料不在這一篇的範圍。',[213],
 ('byte 0，bit 3：AMRO（All Media Read-Only）','1 是全部的媒體都變成只能讀。如果不能寫是寫入保護造成的，控制器不可以把它設成 1。','它是 0，不表示 namespace 沒有保護。'),
 ('想知道有沒有保護','用讀取設定的命令（Get Features）去問，不要看這個警告。','沒有保護，也不保證每次寫入都會成功。'))

example(103,'Namespace is Write Protected 的意思是：這個命令被保護擋住了。',
 '對被保護的 namespace 寫資料，會得到這個原因。想把「保護到斷電為止」改成沒有保護，得到的是另一個：Feature Not Changeable。先看自己下了什麼命令，再看原因。',
 'Namespace is Write Protected identifies an operation blocked by protection, not a rejected request to enter protection.')
example(554,'兩種失敗原因很像：一個是「這個設定不能存」，一個是「現在不能改」。',
 '沒有保護的時候，要求把設定存起來，會得到「不能存」。正在保護到斷電為止，要求改成沒有保護，會得到「不能改」。同樣的命令重送一次，結果還是一樣。',
 'Not Saveable rejects a save request; Not Changeable rejects a currently disallowed value change.')
group('status','三種失敗原因，說的是三件事',
 '失敗原因分成兩個數字：SCT（Status Code Type）是哪一類，SC（Status Code）是那一類裡的哪一個。兩個一起看才知道是哪一種。',[103,554],
 ('SCT 0、SC 20h：Namespace is Write Protected','命令想改被保護的資料，所以被擋下來。','換另一個 controller 再送一次也一樣，保護是跟著 namespace 的。'),
 ('SCT 1、SC 0Dh：Feature Identifier Not Saveable','這個設定不能存，卻要求存起來。','不是說裝置不支援永久保護。'),
 ('SCT 1、SC 0Eh：Feature Not Changeable','這個設定現在不能改。可能是已經在「保護到斷電為止」或「永久保護」，可能是許可沒有打開，也可能是分成好幾個 domain，卻想設成「保護到斷電為止」。','原因不只一種，要回頭看現在的狀態、許可和裝置的能力。'))

SOURCES={
 735:('8.1.18','690','model','Namespace Write Protection State Definitions'),
 736:('8.1.18','690','transitions','Namespace Write Protection State Machine Model'),
 737:('8.1.18.2','691-692','commands','Commands Allowed when Specifying a Write Protected NSID'),
 541:('5.2.30.1.38','538','configure','Write Protection – Command Dword 11'),
 338:('5.2.14.2.1','372,397-398,401','controls','Identify – Identify Controller Data Structure, I/O Command Set Independent'),
 756:('8.1.24','717-718','controls','RPMB Device Configuration Block Data Structure'),
 93:('4.1.1','166-168','configure','Common Command Format'),
 463:('5.2.30','482','configure','Set Features – Data Pointer'),
 464:('5.2.30','483','configure','Set Features – Command Dword 10'),
 466:('5.2.30','485','transitions','Set Features – Feature Identifiers'),
 197:('5.2.12','235','configure','Get Features – Data Pointer'),
 198:('5.2.12','235-236','configure','Get Features – Command Dword 10'),
 201:('5.2.12.2','238','configure','Completion Queue Entry Dword 0 when Select is set to 11b'),
 213:('5.2.13.1.3','247','observe','SMART / Health Information Log'),
 103:('4.2.1','175','observe','Status Code – Generic Command Status Values'),
 554:('5.2.30.4','545','observe','Set Features – Command Specific Status Values'),
}
