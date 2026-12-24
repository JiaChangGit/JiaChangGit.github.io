"""Distinct Lockdown figure lessons with shared, nonduplicated field explanations."""
EXAMPLES = {}
GUIDES = {}
MEMBERS = {}


def example(n, takeaway, worked, en):
    EXAMPLES[n] = dict(takeaway=takeaway, example=worked, en=en)


def group(key, title, relation, numbers, *rows):
    ident = 'lockdown-'+key
    GUIDES[ident] = dict(id=ident,title=title,relation=relation,headers=['表裡寫的', '意思', '容易看錯的地方'], rows=list(rows))
    for n in numbers:
        MEMBERS[n] = ident


def lesson(f):
    return EXAMPLES[int(f['number'])]


def guide(f):
    return GUIDES[MEMBERS[int(f['number'])]]


example(274,'查鎖定清單時，要一次選好三件事：用哪種格式、問哪種清單、看哪一類編號。','想知道「現在有哪些設定，從主機的管理佇列送來會被擋」，清單選「管理佇列已禁止」，編號種類選「設定的編號」。少選一件，拿到的就是別的清單。','LSP selects both the list meaning and its format.')
example(275,'用增強格式時，可以指定只看哪一個控制器，也可以看全部。','同一個 NVM subsystem 有兩個控制器，只想看第 7 個，就填 7。想看全部，填的是最大值 FFFFh，不是 0。','The log interprets LSI as CNTLID only in enhanced format.')
group('query-fields','先選要問什麼，再選要看哪個控制器','Figure 274 寫的是整格 CDW10 裡的位置。Figure 275 是一個 16-bit 的小欄位，放進命令時，位置在 CDW11 的前半段。',[274,275],
 ('ELPF：CDW10 bit 14','選格式。0 是一般格式（Figure 276），1 是增強格式（Figure 277）。','控制器沒有「只鎖某個控制器」的能力（CCFLS 是 0），填 1 一定會被中止，原因是 Invalid Field in Command。'),
 ('CNTTS：CDW10 bits 13:12','選清單。0 是可以鎖的；1 是現在從管理佇列（Admin Submission Queue）送來會被擋的；2 是現在從 Management Endpoint 送來會被擋的。3 保留。','Management Endpoint 是不經過主機作業系統的管理入口。沒有這個入口卻選 2，一定會被中止，原因是 Invalid Field in Command。'),
 ('SCP：CDW10 bits 11:8','選編號的種類。0 是管理命令，2 是設定的編號（FID），3 是管理介面的命令，4 是 PCIe 的命令。1 和 5 到 15 保留。','同一個數字 6，在管理命令和設定裡是兩件不同的事，要連同種類一起看。'),
 ('CNTLID：CDW11 bits 31:16','只有增強格式會用到。填控制器的編號，或填 FFFFh 看全部。','用一般格式時，這一格保留。'))

example(276,'一般格式：先看長度，再讀那麼多個代碼。後面的內容不要讀。','長度寫 2，就只有後面兩個 byte 是代碼。長度寫 0，表示清單是空的，後面的 0 不是「編號 0 的命令」。','The basic log uses a byte count to delimit its code list.')
group('basic-fields','開頭說這是什麼清單，後面才是一個一個的代碼','整份固定 512 bytes。先看開頭，確認回來的就是自己問的那種清單。',[276],
 ('CFILA：byte 0','把你選的清單（CS，bits 5:4）和編號種類（SS，bits 3:0）寫回來。bits 7:6 保留。','「可以鎖的」和「管理佇列已禁止的」這兩種清單，說的是每一個控制器都一樣的項目。只有一部分控制器有的，要用增強格式看。'),
 ('LNGTH：byte 3','後面的代碼有幾個 byte。0 是清單沒有內容。bytes 2:1 保留。','寫多少就是多少，不用再加 1。'),
 ('CFIL：從 byte 4 開始','每個代碼 1 byte，從小排到大。清單後面到 byte 511 都保留。','排第幾個沒有意義，代碼的數字才有。'))

example(277,'增強格式的開頭寫三個數字：整份多大、有幾筆、每一筆多長。','寫著有 2 筆、每筆 2 bytes。第一筆緊接在開頭後面，第二筆再往後 2 bytes。把「2 筆」看成「2 bytes」，就會漏掉第二筆。','The enhanced header separates total size, item count and descriptor stride.')
example(278,'每一筆說兩件事：是哪個代碼，還有是不是每個控制器都這樣。','看全部控制器時，某一筆寫「不是全部都有」。意思是至少一個控制器有，但從這裡看不出是哪一個，要一個一個再問。','ACNTL=0 means at least one but not all controllers report the entry.')
group('enhanced-fields','開頭說清單的種類，每一筆說一個代碼','開頭和每一筆裡，都有一格叫 CFIA，意思卻不一樣。先看清楚自己讀的是開頭還是某一筆。',[277,278],
 ('開頭的 VER byte 0、CFIA byte 1','VER 是格式版本，一定是 0。CFIA 把你選的清單和編號種類寫回來，bits 7:6 保留。','這裡的 CFIA 說的是整份清單。'),
 ('開頭的 CNTLID：bytes 3:2','把你問的控制器寫回來。FFFFh 表示看全部：只要有一個控制器符合，就會列進來。','看全部和只看一個，問同樣的問題，清單可能不同。'),
 ('SZE bytes 7:4、NCFID bytes 9:8、CFIDS bytes 11:10','整份有幾 bytes、有幾筆、每筆幾 bytes。bytes 15:12 保留。','有幾筆就是幾筆，0 才是空的，不用加 1。'),
 ('第 i 筆的位置','i 從 0 開始數，起點是 16+i×CFIDS。照代碼從小排到大。','不是照控制器的編號排。'),
 ('每一筆的 CFI：byte 0','代碼。是哪一種編號，看開頭寫的種類。','不能只看數字就認定是哪個命令。'),
 ('每一筆的 ACNTL：CFIA bit 0','1 是全部控制器都有，0 是至少一個有，但不是全部。bits 7:1 保留。','0 不是「沒有鎖」。想知道是哪一個控制器，就改填它的編號，一個一個查。'))

example(365,'下鎖的命令要同時說清楚：鎖誰、鎖什麼、從哪裡來的才擋、是要鎖還是要解開。','只想讓第 7 個控制器不能改某一個設定。要選「指定一個控制器」、填那個設定的編號、選「管理佇列」，再把禁止填 1。第 7 個這個編號，填在另一格（Figure 366）。','Five CDW10 selectors jointly define the restriction; PRHBT alone is insufficient.')
example(366,'前半段補充要鎖的是哪一個控制器，後半段選廠商自己的定義。','前半段都填 7。Figure 365 選「指定一個控制器」，鎖的就是第 7 個；選「某個主要控制器底下的」，鎖的是第 7 個底下那些次要控制器，第 7 個自己不受影響。','CSEL determines the meaning of CSS; UIDX separately selects a vendor definition.')
group('command-fields','一個 Lockdown 命令，回答五個問題','Lockdown 是把某個命令或設定鎖住、不准執行的命令。它不用另外附資料，需要的都寫在 CDW10 和 CDW14 兩格，其他命令專用的欄位保留。',[365,366],
 ('CSEL：CDW10 bits 19:16','鎖誰。0 是全部控制器，1 是指定的一個，2 是某個主要控制器底下的全部次要控制器，15 由廠商定義。3 到 14 保留。','控制器沒有 CCFLS 能力，只要不是填 0，就一定會被中止，原因是 Invalid Field in Command。'),
 ('CSS：CDW14 bits 31:16','補充 CSEL：選 1 就填那個控制器，選 2 就填主要控制器。選 0 時保留。','選 2，填的卻不是主要控制器，一定會被中止，原因是 Invalid Controller Identifier。'),
 ('OFI：CDW10 bits 15:8；SCP：bits 3:0','OFI 是要鎖的編號，SCP 說它是哪一種：0 管理命令，2 設定，3 管理介面的命令，4 PCIe 的命令。1 和 5 到 15 保留。','選 2 只鎖「改這個設定」，不是把所有設定都鎖起來。'),
 ('IFC：CDW10 bits 6:5','從哪裡來的才擋。0 是管理佇列，1 是管理佇列和 Management Endpoint 都擋，2 是只擋 Management Endpoint。3 保留。','沒有 Management Endpoint，填 1 或 2 一定會被中止；要鎖 PCIe 的命令，填 0 或 1 也一定會被中止。原因都是 Invalid Field in Command。'),
 ('PRHBT：CDW10 bit 4','1 是鎖住，0 是解開。','對已經鎖住的再鎖一次，或已經解開的再解一次，都不算錯。'),
 ('UIDX：CDW14 bits 6:0','同一個編號，不同廠商可能有不同的意思，用這一格選。0 是不選。','控制器要在 Lockdown、改設定，還有這個廠商編號三方面都支援才有用。鎖的不是設定時，這一格會被忽略。'),
 ('保留的位元','CDW10 的 bits 31:20 和 bit 7，CDW14 的 bits 15:7。','留 0 就好。'))

example(367,'這兩種原因說的是「鎖沒有設成」，不是「被鎖擋住」。','要鎖的那個命令，本來就不在「可以鎖」的清單裡，會得到其中一種。指定的主要控制器填錯了，會得到另一種。','Lockdown-specific 1Fh/28h describe failed configuration, not the later prohibited-command status.')
example(103,'「被鎖擋住」是另一個原因，在一般錯誤的表裡。','昨天把改某個設定的命令鎖住了。今天有人送出那個命令，得到的就是這個原因。要先解開，命令才會執行。','Generic SC=23h reports a command rejected by an existing Lockdown prohibition.')
example(99,'一個完成通知裡，先找這是哪個命令的結果，再看成功還是失敗。','先送鎖定，再送被鎖的命令，會回來兩個通知。第一個成功、第二個失敗，正是預期的結果。把兩個配錯，就會以為鎖定失敗。','CQE DW3 separates command identity from status so completions can be matched correctly.')
example(101,'失敗原因有兩個數字：哪一類，以及那一類裡的第幾個。兩個都要看。','同一個代碼，在「一般」和「命令專用」兩類裡，意思完全不同。只抄代碼去查，很容易查到別的錯誤。','Interpret SC together with SCT; the phase tag is not part of the status code.')
group('status-fields','先認出是哪個命令，再看失敗的種類和原因','這幾格都在完成通知（Completion Queue Entry，CQE）的第四格 DW3。這裡只列這一篇會遇到的原因。',[367,103,99,101],
 ('DW3：CID bits 15:0，P bit 16，STATUS bits 31:17','CID 是命令的編號，配上是哪一條佇列，才找得到原來的命令。P 用來認出新的通知。STATUS 是結果。','查清單成功，不代表鎖定成功，要看對應的那一個通知。'),
 ('SCT bits 27:25，SC bits 24:17','SCT 是哪一類：0 一般，1 命令專用。SC 是那一類裡的代碼。','P 不是代碼的一部分。'),
 ('DNR bit 31，M bit 30，CRD bits 29:28','DNR 是 1，表示同樣的命令再送一次，預期還是失敗。M 是 1，表示還有更多錯誤資訊可以查。CRD 是建議等多久再試。','CRD 只有在 DNR 是 0，而且主機開了進階重試（ACRE 是 1）時才有意義。等一段時間，鎖不會自己解開。'),
 ('SCT 1、SC 1Fh','Invalid Controller Identifier：控制器的編號不對。','例如選了「主要控制器底下的」，填的卻不是主要控制器。'),
 ('SCT 1、SC 28h','Prohibition of Command Execution Not Supported：這個命令或設定不能鎖。','不在「可以鎖」的清單裡，一定是這個原因。在清單裡、但選的入口有一個不支援它，應該是這個原因，也可能回 Invalid Field in Command。'),
 ('SCT 0、SC 23h','Command Prohibited by Command and Feature Lockdown：命令被現在的鎖擋住。','這是後來送的命令得到的，不是下鎖的命令得到的。'),
 ('SCT 0、SC 02h','Invalid Field in Command：欄位填錯，或組合不合規定。','得到這個，鎖定就沒有設成。'))

example(338,'兩個 bit 分別說：能不能鎖，還有能不能只鎖某個控制器。','第一個是 1、第二個是 0，就只能一次鎖全部控制器，也不能用增強格式查清單。','OACS distinguishes basic Lockdown from controller-scoped support.')
example(28,'每種管理命令有自己的代碼。Lockdown 也是其中一種，它要鎖的目標另外填。','想鎖住某個設定，送出去的命令仍然是 Lockdown。那個設定的編號填在 OFI，不能填到命令代碼那一格。','Lockdown has its own Admin opcode; OFI identifies its target.')
example(93,'命令的共同外框裡，有命令代碼、命令編號，還有資料要放哪裡。','查清單要準備一塊記憶體接收資料，下鎖不用。命令編號只是用來配對完成通知，和控制器的編號沒有關係，就算兩個都是 7。','The command envelope, target operation and returned data buffer are separate layers.')
group('capability-fields','動手之前，先看這幾個共同欄位','這裡只列這一篇要用的，其他欄位不是沒有意義。',[338,28,93],
 ('OACS：bytes 257:256，CFLS bit 10','1 是支援鎖定。','支援鎖定，不表示每個命令都能鎖。哪些能鎖，要查清單。'),
 ('OACS：bytes 257:256，CCFLS bit 13','1 是還可以只鎖某個控制器。CFLS 是 0 的話，這個 bit 一定也是 0。','這是控制器會什麼，不是現在鎖了什麼。'),
 ('OPC：CDW0 bits 7:0','命令代碼：Lockdown 是 24h，查清單（Get Log Page）是 02h，改設定（Set Features）是 09h，讀設定（Get Features）是 0Ah。','鎖「改設定」這整個命令，和只鎖其中一個設定，是兩個不同的目標。'),
 ('CID：CDW0 bits 31:16','主機給這個命令的編號，用來找到它的完成通知。','不是控制器的編號。'),
 ('DPTR','查清單時，寫資料要放到記憶體哪裡。','Lockdown 不用這一格。清單的內容在那塊記憶體裡，不在完成通知裡。'))

example(203,'DPTR 告訴裝置：清單要寫到主機記憶體的哪裡。','準備好一塊記憶體再送出查詢。等完成通知說成功，才去讀那塊記憶體。通知本身沒有清單的內容。','DPTR identifies the host buffer receiving the log; the CQE reports completion.')
example(204,'這一格說要查哪一種紀錄、問哪種清單，還有要讀多長的前半部分數字。','要讀 512 bytes，也就是 128 個 4-byte。長度填的是 127，因為從 0 開始算。','NUMDL encodes Dword count minus one while LSP selects the log query.')
example(205,'前半段是要看哪個控制器，後半段是長度的另一半。','查第 7 個控制器，讀的資料又不長：前半段填 7，後半段填 0。兩個數字放在同一格，但沒有關係。','CDW11 combines a log-specific identifier with the high portion of the transfer count.')
example(206,'這一格說從紀錄的哪裡開始讀，不是要讀幾筆。','想跳過開頭，直接讀清單。一般格式和增強格式的開頭長度不同，起點也就不同，不能用同一個數字。','LPOL specifies where reading starts, independently of item counts.')
example(207,'起點的數字很大時，一格放不下，剩下的放在這裡。','起點不大的時候，這一格就是 0。它不是第二塊資料的起點。','LPOU extends the same 64-bit starting offset rather than selecting another buffer.')
example(208,'這一格選起點的算法，另外也選廠商的定義。兩件事互不影響。','選了廠商的第 2 個定義，起點還是用 byte 算，不會變成「第幾筆」。','OT chooses offset units; UIDX independently selects a vendor definition.')
group('log-envelope','查清單的命令：查什麼、讀多長、從哪裡讀、放到哪裡','Get Log Page 是所有紀錄共用的命令，查鎖定清單只是其中一種。前提是裝置支援要用的長度和起點。',[203,204,205,206,207,208],
 ('DPTR','接收資料的記憶體在哪裡。要大到放得下這次要讀的長度。','下鎖的命令不用它。'),
 ('CDW10：LID bits 7:0，LSP bits 14:8','LID 選哪一種紀錄，鎖定清單是 14h。LSP 就是 Figure 274 那三個選擇。','LSP 每種紀錄的意思不同，不能照抄別的紀錄。'),
 ('CDW10：RAE bit 15','讀完之後，相關的事件通知要不要留著。這裡填 0。','和鎖定的內容沒有關係。'),
 ('CDW10 NUMDL bits 31:16，CDW11 NUMDU bits 15:0','兩格合起來是要讀多長：有幾個 4-byte，再減 1。','不是清單裡有幾筆。'),
 ('CDW11 LSI bits 31:16','要看哪個控制器，見 Figure 275。','和 NUMDU 在同一格，不要填反。'),
 ('CDW12 LPOL，CDW13 LPOU','兩格合起來是從哪裡開始讀。OT 是 0 時，單位是 byte，而且要對齊 4 bytes。','起點超過紀錄的大小，一定會被中止。想讀的那一筆沒有對齊，就從前面一點開始讀。'),
 ('CDW14 OT bit 23','0 是用 byte 算起點，1 是用「第幾筆」算。','這種紀錄要支援，才能用「第幾筆」。'),
 ('CDW14 UIDX bits 6:0，CSI bits 31:24','UIDX 選廠商的定義。CSI 選命令集。bits 22:7 保留。','CSI 和 Figure 274 的 SCP 是兩回事。'),
 ('要讀的長度超過紀錄','整份紀錄會先給完，多出來的部分是什麼，規格沒有定義，除非那種紀錄另外有說。','不能假設會補 0。只讀開頭寫的那麼多。'))

example(518,'打開之後，對全部控制器下的鎖，斷電再開還在。它自己不會鎖任何東西。','只打開這個設定，什麼都不會被鎖。還要另外送 Lockdown，說要鎖哪個命令或設定。','LDPE enables persistence for all-controller prohibitions; it does not select an OFI.')
example(519,'問它現在有沒有打開，答案寫在完成通知裡。','回來是 1，表示斷電之後鎖還會在。這個 1 不是「鎖了一個設定」。','LDPS in CQE DW1 reports current persistence state, not a prohibited-item count.')
example(512,'這種設定底下還分好幾種，各有一個編號。斷電後要不要留住鎖，是第 2 種。','先選「裝置個性」這個設定，再選裡面的第 2 種。只填 2 當設定的編號，會選到完全不同的設定。','PERID02h selects a personality within FID22h, not Feature02h.')
example(513,'改設定和凍結是兩個分開的開關，要對哪一種做，另外填。','想打開「斷電後留住鎖」，但不凍結它：改設定填 1，凍結填 0。如果它本來就凍結了，這樣填會失敗，凍結填 0 不是解凍的方法。','CHPS changes settings, PERFS requests freezing and PERID chooses the personality.')
example(514,'除了開或關，還要看兩件事：有沒有還沒生效的改變，有沒有凍結。','剛改完設定，命令也成功了，但這裡寫著「還有改變沒生效」。要等到做完規定的重設，新的設定才算數。','DW0 reports pending and freeze state separately from the persistence value in DW1.')
example(292,'裝置先說好：這種設定改了之後，要做哪一種重設才會生效，還有凍結之後能不能解開。','寫著要斷電再開，那只重設控制器就不夠。寫著 0，表示命令成功的時候已經生效了。','AUS describes authenticated unfreeze support and MRSTT describes the reset required for a change.')
group('persistence-fields','現在是什麼、還有什麼沒生效、裝置會什麼，要分開看','這種設定叫 Configurable Device Personality，底下分好幾種。這裡只看「斷電後留住鎖」（Lockdown Persistence）這一種。',[518,519,512,513,514,292],
 ('FID 22h，PERID 02h','FID 選「裝置個性」這個設定，PERID 選裡面的「斷電後留住鎖」。這一種不用另外附資料。','兩個編號各有各的格子，不能互換。'),
 ('設定時：CDW11 的 LDPE，bit 0','1 是打開，0 是關掉。打開後，影響全部控制器的鎖，斷電再開還在。bits 31:1 保留。','只鎖某個控制器的鎖，不在這個保證裡。'),
 ('讀取時：CQE DW1 的 LDPS，bit 0','現在有沒有打開。bits 31:1 保留。','不是鎖了幾個。'),
 ('CDW13：CHPS bit 9，PERFS bit 8，PERID bits 7:0','CHPS 填 1 是要改設定，填 0 是不改。PERFS 填 1 是要求凍結，凍結後就不能再改成別的值。','已經凍結的，PERFS 填 0 會被中止。讀取的時候，控制器不看 CHPS 和 PERFS。'),
 ('讀取時：CQE DW0','PMDSS（bit 10）是不是出廠的設定；PPSC（bit 9）有沒有還沒生效的改變；PERFS（bit 8）已經凍結，或正在等著凍結；PERID（bits 7:0）是哪一種。bits 31:11 保留。','PPSC 是 1，表示命令成功了，但新設定還沒生效。'),
 ('Figure 292：PPS byte 0，PERID byte 1','這份資料多長（一定是 5 bytes），說的是哪一種。','每一種各有一份。'),
 ('Figure 292：MRSTT byte 2','至少要哪一種重設才會生效。0 不用重設；1 控制器重設；2 控制器重設，但不能是 Controller Reset 引起的那種；3 整個 NVM subsystem 重設；4 主電源斷電再開。其他保留。','數字更大的重設也可以。0 的話，命令成功之前就已經生效。'),
 ('Figure 292：AUS byte 3','凍結之後，能用哪些驗證方法解開。bit 0 是用拿著裝置才讀得到的憑證（PCAS），bit 1 是用自己設定的金鑰（PKAS），其他保留。','是 0，就沒有能用驗證解凍的方法。'),
 ('Figure 292：PSCUDE，byte 4 bit 0','改這一種設定，可不可能影響使用者的資料。bits 7:1 保留。','不是目前的鎖定狀態。'),
 ('打開之後不能鎖的東西','打開後，如果還沒凍結，或沒有能用驗證解凍的方法，就不能鎖「改設定」這個命令，也不能鎖「裝置個性」這個設定。硬要鎖，一定會被中止，原因是 Prohibition of Command Execution Not Supported。','這樣才不會把自己鎖在外面。'),
 ('打開之後擋不住的東西','打開後，只要有任何一種支援用驗證解凍，用來驗證的 Security Send 和 Security Receive（SPSP 是 0002h）就一定要放行，就算之前鎖過。','只放行這個用途，其他的 Security 命令還是會被鎖擋住。'))

example(782,'填的是「廠商識別碼清單的第幾項」，0 是不選。','填 2，就是用清單第 2 項的廠商定義。如果第 2 項是空的，或裝置在這件事上不支援它，命令會被中止，不會自動改用第 1 項。','UIDX selects a UUID List position, with zero meaning no UUID selected.')
example(347,'清單從第 1 項開始算，最前面空一格的位置不用。','想看第 2 項，要跳過最前面的空位和第 1 項。把最前面那一格當成第 1 項，整份就會差一格。','The UUID List starts at index one after a reserved 32-byte region.')
example(348,'一項的前半是說明，後半才是真正的識別碼。','說明那一半寫的是這個識別碼和哪家廠商有關。要比對是不是同一個，看的是後半的 16 bytes。','The UUID occupies the final sixteen bytes of each thirty-two-byte entry.')
group('uuid-fields','命令只填第幾項，識別碼在清單裡','UUID 是 16 bytes 的識別碼，這裡用來分辨是哪一家廠商的定義。它不是密碼，也不能證明權限。',[782,347,348],
 ('UIDX：bits 6:0','0 是不選。其他數字是清單的第幾項。','裝置在這件事上不支援那個 UUID，或那一項是 0、是 NVMe Invalid UUID，命令一定會被中止，原因是 Invalid Field in Command。'),
 ('Figure 347：第 i 項在 32×i','每項 32 bytes。最前面的 32 bytes 保留，第 1 到 126 項可以放內容，第 127 項一定是 0。','「第幾項」和「從哪個 byte 開始」是不同的數字。'),
 ('Figure 348：IDASSOC，byte 0 bits 1:0','這個識別碼和哪家廠商有關。0 沒有說，1 是 PCI Vendor ID 那家，2 是 PCI Subsystem Vendor ID 那家，3 保留。byte 0 的其他位元和 bytes 15:1 保留。','這裡的 1 不是「第 1 項」。'),
 ('Figure 348：UUID，bytes 31:16','真正的識別碼，16 bytes。','命令裡不會放這 16 bytes，只填它是第幾項。'))

SOURCES = {
 274:('5.2.13.1.20','306','query'),275:('5.2.13.1.20','306','query'),
 276:('5.2.13.1.20','307','basic'),277:('5.2.13.1.20','308-309','enhanced'),278:('5.2.13.1.20','309','enhanced'),
 365:('5.2.16','431-432','command'),366:('5.2.16','433','command'),367:('5.2.16','434','result'),
 28:('3.1.3','71-72','model'),93:('4.1.1','166-168','model'),338:('5.2.14.2.1','378','capability'),
 203:('5.2.13','239','query'),204:('5.2.13','239','query'),205:('5.2.13','240','query'),
 206:('5.2.13','240','query'),207:('5.2.13','240','query'),208:('5.2.13','240-241','query'),
 99:('4.2.1','171','result'),101:('4.2.3','171-172','result'),103:('4.2.3.1','173,175','result'),
 292:('5.2.13.1.28','317-319','persistence'),512:('5.2.30.1.25','511','persistence'),513:('5.2.30.1.25','511-512','persistence'),
 514:('5.2.30.1.25','512-513','persistence'),518:('5.2.30.1.25.4','519','persistence'),519:('5.2.30.1.25.4','520','persistence'),
 782:('8.1.31.2','764','uuid'),347:('5.2.14.2.14','422','uuid'),348:('5.2.14.2.14','422','uuid'),
}
PRIMARY = {274,275,276,277,278,365,366,367}
