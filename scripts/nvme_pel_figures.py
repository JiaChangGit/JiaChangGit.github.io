"""Distinct source-figure lessons and shared field explanations, scoped to PEL."""
EXAMPLES={}; GUIDES={}; MEMBERS={}

def example(key,takeaway,worked,en):
    EXAMPLES[key]=dict(takeaway=takeaway,example=worked,en=en)

def group(key,title,relation,figures,*rows):
    ident='pel-'+key
    GUIDES[ident]=dict(id=ident,title=title,relation=relation,rows=list(rows),
        headers=['表裡寫的', '意思', '容易看錯的地方'])
    for f in figures: MEMBERS[f]=ident

def key(figure):return ('B' if figure['source_id']=='NVME-BASE-2.4' else 'N')+figure['number']
def lesson(figure):return EXAMPLES[key(figure)]
def guide(figure):return GUIDES[MEMBERS[key(figure)]]

example('B232','讀這本紀錄之前，先說你要做什麼：接著讀、固定一份、放掉、或是有就用沒有就固定。',
 '已經固定了一份，又送一次「固定一份」，會失敗。不確定有沒有的時候，用第 3 種：有就沿用，沒有才固定。',
 'ACT selects a context operation, not an event type.')
example('B235','裝置會先說，支不支援第 3 種做法。',
 '這個 bit 在能力清單裡，不在紀錄裡面。它是 1，只表示可以用第 3 種做法，不表示現在已經固定了一份。',
 'ECRH belongs to the Supported Log Pages capability descriptor, not an event header.')
group('actions','四種做法','紀錄要分好幾次讀，所以先請控制器固定一份，規格叫 reporting context。讀完再放掉。',['B232','B235'],
 ('ACT 填 0：Read','從已經固定的那一份接著讀。沒有固定過，會得到 Command Sequence Error。','第二次、第三次都用這個，看到的內容才會前後一致。'),
 ('ACT 填 1：Establish and Read','固定一份，同時開始讀。已經有一份了，就會失敗。','可以先只讀開頭的 512 bytes，看整份有多長。'),
 ('ACT 填 2：Release','放掉固定的那一份。本來就沒有，也不算錯。不會回傳資料，也不看你填的長度和起點。','不會刪掉任何紀錄。'),
 ('ACT 填 3：Establish or reuse','有就沿用，沒有就固定一份，都回傳開頭的 512 bytes。不看你填的長度和起點。','準備的記憶體至少要 512 bytes。之後用 0 接著讀。'),
 ('ECRH：能力清單 LIDSP 的 bit 0','1 是支援第 3 種做法，也支援 GNUM。支援這本紀錄、而且符合 2.0 版以上的裝置，一定是 1。','bits 15:1 保留。命令裡 ACT 放在 LSP 的最低 2 個 bit，其餘保留。'))

example('B233','開頭先說整份多長、有幾筆，之後才說是哪一顆裝置、支援記哪些事。',
 '一件事都沒有發生過，還是有這 512 bytes 的開頭。讀到「0 筆」是正常的，不是讀錯。',
 'TLL measures the report, TNEV counts events, and LHL excludes the first twenty header bytes.')
group('log-header','整份紀錄的開頭，512 bytes','位置都從整份紀錄的第一個 byte 算。',['B233'],
 ('LID byte 0；TNEV bytes 7:4；TLL bytes 15:8','LID 是 0Dh。TNEV 是有幾筆。TLL 是整份多長，連開頭也算。bytes 3:1 保留。','TNEV 直接寫數量，不用加 1。'),
 ('LREV byte 16；LHL bytes 19:18','LREV 是這本紀錄的格式版本，這一版是 03h。LHL 加 20，就是開頭有多長。byte 17 保留。','每一筆事件另外有自己的版本。'),
 ('TSTMP bytes 27:20；POH bytes 43:28；PWRCC bytes 51:44','TSTMP 是什麼時候固定這一份。POH 是通電幾小時，可能不算省電狀態的時間。PWRCC 是電源開關過幾次。','TSTMP 不是事件發生的時間。'),
 ('VID 53:52；SSVID 55:54；SN 75:56；MN 115:76','哪一家做的、序號和型號。','用來確認是哪一顆裝置。'),
 ('bytes 371:116','另外的識別資料，這一篇不講。','不是空的，後面的位置不能往前移。'),
 ('GNUM bytes 373:372','第幾代。重新固定一份，而且內容和上一份不同，才會加 1。FFFFh 加 1 回到 0。','同一份分好幾次讀，數字不會變。'),
 ('RCI bytes 377:374：RCE bit 18','你送命令之前，是不是已經有固定的一份。是 0 的話，後面兩格一定是 0。bits 31:19 保留。','用第 3 種做法剛固定好，這裡也可能是 0。'),
 ('RCI：RCPIT bits 17:16、RCPID bits 15:0','那一份是從哪裡固定的。RCPIT 1 是裝置的 port，2 是管理用的連線（Management Endpoint），0 是沒有資訊，3 保留。RCPID 是編號。','編號要和前一格一起看，不是控制器編號。'),
 ('SEB bytes 511:480；bytes 479:378 保留','256 個 bit，每個 bit 代表支不支援記某一種事。bit 1 到 15 對應種類 01h 到 0Fh，bit 222 是廠商的 DEh，bit 223 是 DFh。','1 是「會記」，不是「發生過」。bit 0 和 bits 255:224 保留。'),
 ('種類 10h 在 SEB 裡的 bit','規格這一版自己前後不一致：這張表把 bits 221:16 都寫成保留，可是 Figure 236 又定義了種類 10h。','不能自己說 SEB 的 bit 16 就是 10h 的能力。真的讀到 10h 的事件，還是照它的格式看。'))

example('B234','每一筆都有同樣的開頭，寫著是什麼事、什麼時候、後面有多長。',
 '要找下一筆，用這一筆寫的長度往後跳。就算是看不懂的種類，也能跳過去繼續讀。',
 'EL includes VSI; advance by EHL+3+EL to reach the next record.')
group('event-header','每一筆的開頭，目前是 24 bytes','位置從這一筆的第一個 byte 算。長度不要寫死 24，照它自己寫的算。',['B234'],
 ('ET byte 0；ETR byte 1；EHL byte 2','ET 是哪一種事。ETR 是那一種的格式版本。EHL 加 3，就是開頭有多長。','EHL 寫 21，開頭是 24 bytes。'),
 ('EHAI byte 3：PIT bits 1:0','和哪一種連線有關：1 是裝置的 port，2 是管理用的連線，3 是和連線無關，0 是沒有回報。bits 7:2 保留。','2.0 版以上一定不是 0。3 是明白說「無關」，和 0 不同。'),
 ('CNTLID bytes 5:4；ETSTP bytes 13:6','CNTLID 是哪個控制器記的。ETSTP 是什麼時候發生的。','整個 subsystem 的事，由其中一個控制器來記，不代表是它造成的。'),
 ('PELPID bytes 15:14；bytes 19:16 保留','連線的編號，要先看 PIT 才知道是哪一種。PIT 是 0 或 3 時，這裡是 0。','不是 namespace 編號。'),
 ('VSIL bytes 21:20；EL bytes 23:22','EL 是開頭後面總共有多長。VSIL 是其中廠商自己的資料有多長。','廠商的部分已經算在 EL 裡，不要再加一次。'),
 ('廠商資料和事件內容從哪裡開始','開頭之後先放廠商資料（VSI），再放事件內容（ED）。下一筆在這一筆起點加 EHL+3+EL。','兩種都可以沒有。沒有廠商資料，事件內容就直接接在開頭後面。'),
 ('怎麼知道讀完了','照長度一筆一筆往後走，同時核對筆數和整份長度。','一筆可能剛好被切成兩次讀，要接起來再看。每一筆不會自動補成 4 的倍數。'))

example('B236','一張總表：每一種事件一定要支援、還是選用，現在用的是第幾版格式。',
 '「一定要支援」的意思是發生了就要記。沒有發生過，紀錄裡當然不會有。',
 'Support requirements and ETR answer whether a type is required and how to decode it.')
group('event-types','有哪些種類，哪些一定會記','「必備」指的是已經支援這本紀錄的裝置。有些還要看造成它的命令有沒有支援。',['B236'],
 ('01h、02h、03h、04h','健康快照、韌體、時間改變、開機或重設。都是必備，版本是 1。','必備不代表紀錄裡一定看得到。'),
 ('05h；06h；07h、08h','05h 硬體錯誤是必備，版本 2。06h namespace 改變、07h 和 08h 格式化的開始和完成，支援那個命令就必備。06h、08h 是版本 2，07h 是版本 1。','版本不同，內容的位置就不同。'),
 ('09h、0Ah','安全清除的開始和完成。支援那個命令就必備，版本 2。','舊版的格式沒有 namespace 編號。'),
 ('0Bh 到 10h、DEh','改設定、Telemetry、溫度、清除後等人檢查、裝置特性、對外提供的 subsystem 改變、廠商自己的。都是選用，版本 1。','選用就是裝置可以不記。'),
 ('DFh 和其他','DFh 選用，格式由另一個組織 TCG 規定。00h、11h 到 DDh、E0h 到 FFh 保留。','看不懂的種類就跳過，不要猜成最接近的那一種。'))

example('B237','健康快照這種事件，內容就是當時整份 512 bytes 的健康資料。',
 '快照寫通電 1200 小時，今天去讀是 1400 小時。兩個都對，只是時間不同。',
 'These 512 bytes are the historical SMART snapshot, not current health at PEL retrieval.')
example('B213','同一份健康資料裡，有的數字是現在的狀態，有的是累積的量，單位也不一樣。',
 '「讀了 3」和「忙了 3」都是 3。前面是三千個 512 bytes 上下，後面是 3 分鐘。不能放在一起比。',
 'SMART mixes status, counters and durations, each with its own units and zero semantics.')
example('B214','每個溫度感測器一個數字，用 Kelvin 表示。0 是沒有這個感測器。',
 '第 1 個寫 300，大約是 27 °C。第 2 個寫 0，不是零下 273 °C，是沒有。',
 'A sensor is a 16-bit Kelvin value; zero means unimplemented, not a physical absolute-zero reading.')
group('smart','健康快照裡的每一格','整份就是 SMART / Health 的格式。這裡照用途排，不是照位置排。',['B237','B213','B214'],
 ('CW byte 0；EGCWS byte 6；INFW byte 7','CW 是警告，可以同時好幾個：bit 0 備用容量、1 溫度、2 可靠度、3 只能讀、4 揮發性記憶體的備援、5 持久記憶區、6 裝置特性不確定，bit 7 保留。EGCWS 是有沒有任何一個 Endurance Group 出現容量（bit 0）、可靠度（bit 2）、只能讀（bit 3）的警告。INFW bit 0 是輸入電壓太高或太低。','不是錯誤代碼，也不是 namespace 的寫入保護。'),
 ('CTEMP bytes 2:1；AVSP 3；AVSPT 4；PUSED 5','CTEMP 是整體溫度，用 Kelvin。AVSP 是剩下的備用容量，AVSPT 是警告的門檻，都是百分比。PUSED 是估計用掉多少壽命，可以超過 100，超過 254 寫 255。','PUSED 到 100 不一定就壞了。'),
 ('DUR bytes 47:32；DUW bytes 63:48','讀了多少、寫了多少，單位是 1000 個 512 bytes，無條件進位。0 是沒有回報。','不算 metadata，也不是精確值。'),
 ('HRC bytes 79:64；HWC bytes 95:80','完成了幾個讀取類、幾個寫入類的命令。','是次數，不能換算成資料量。'),
 ('CBT bytes 111:96；PWRC bytes 127:112；POH bytes 143:128','CBT 是忙著處理讀寫的時間，單位是分鐘。PWRC 是開關電源幾次。POH 是通電幾小時。','同時處理很多命令，CBT 不會重複加。'),
 ('UPL bytes 159:144；MDIE bytes 175:160；NEILE bytes 191:176','意外斷電幾次、救不回來的資料錯誤幾次、記過幾筆錯誤紀錄。','都是從以前累積到當時。'),
 ('WCTT bytes 195:192；CCTT bytes 199:196','在警告溫度、嚴重溫度以上各待了幾分鐘。沒有設定門檻時是 0。','WCTT 只算警告到嚴重之間；裝置有設緩衝區間時，那段時間也算。'),
 ('TSEN1 到 8：bytes 215:200','八個感測器，每個 2 bytes。0 是沒有。','感測器的位置和準不準，由廠商決定。'),
 ('TMT1TC bytes 219:216；TMT2TC bytes 223:220','為了降溫而放慢，輕的和重的各發生過幾次。','0 可能是沒發生，也可能是沒打開。'),
 ('TTTMT1 bytes 227:224；TTTMT2 bytes 231:228','兩種放慢各花了幾秒。','單位是秒，前面的溫度時間是分鐘。'),
 ('OLEC bytes 239:232；IPM bytes 243:240','OLEC 是一輩子用了多少電，單位 Wh，無條件進位，0 是沒有回報。IPM 是當時的功率：bits 23:20 量的是什麼，bits 17:16 是單位（0 沒有回報、1 是 0.0001 W、2 是 0.01 W、3 保留），bits 15:0 是數字。','先看單位，再看數字。單位是 2、數字 350，就是 3.50 W。'),
 ('Reserved；多久記一次','bytes 31:8 和 bytes 511:244 保留。兩次快照最多隔 24 個通電小時。有虛擬化時，記在 primary controller 上。','沒有通電的時間不算，所以斷電兩天不會少兩筆。'))

example('B254','Telemetry 事件只留下開頭的 512 bytes，沒有真正的除錯資料。',
 '開頭寫著「資料到第 9 塊」，但是這筆事件裡沒有那 9 塊。它只告訴你，當時有過這麼一份資料。',
 'The telemetry event copies only the header; advertised data blocks are not included.')
example('B221','主機要求收集的那一種：範圍在 byte 380，第幾次在 byte 381。',
 '這一份的 byte 381 寫 7，是第 7 次收集。如果是控制器自己收集的那一種，同一個位置是另一個意思。',
 'Host-Initiated scope is at byte380 and its generation at381; areas share the same starting block.')
example('B223','控制器自己收集的那一種：範圍在 byte 381。',
 '「有沒有新資料」寫 0，可能是主機已經讀過了，不是沒有資料。',
 'Controller-Initiated scope is at381; TCDA tracks update acknowledgement, not payload size.')
group('telemetry','兩種開頭，只有兩格不同','Telemetry 是給廠商除錯用的資料。這筆事件保存的是當時的開頭，內容要去讀 Telemetry 自己的紀錄。',['B254','B221','B223'],
 ('LID byte 0；IEEE bytes 7:5','LID 是 07h，主機要求的；08h，控制器自己收集的。IEEE 是哪一家能看懂這份資料，0 是沒有提供。bytes 4:1 保留。','先看 LID，才知道後面用哪一張表。'),
 ('DA1LB 9:8；DA2LB 11:10；DA3LB 13:12；DA4LB 19:16','資料分成四個範圍，各寫到第幾塊，一塊 512 bytes。後面的範圍包含前面的。哪一個範圍是 0，就是那個範圍沒有資料；第一個是 0，後面的還是可能有。bytes 15:14 保留。','四個數字不能相加。'),
 ('主機要求的：THS byte 380、THDGN byte 381','THS 是範圍：1 控制器、2 整個 subsystem，2.0 版以後不能是 0。THDGN 是第幾次，FFh 之後回到 0。bytes 379:20 保留。','THDGN 只有 8 bits，和 GNUM 是兩個不同的計數。'),
 ('控制器自己的：TCS byte 381','範圍，數字的意思和上面一樣。bytes 380:20 保留。','只差一個 byte 的位置，很容易看錯。'),
 ('兩種都有：TCDA byte 382、TCDGN byte 383','TCDA 是控制器收集的那一份有沒有還沒確認過的更新。TCDGN 是第幾次。','這是當時的複本。讀這本紀錄，不會把 Telemetry 標成讀過。'),
 ('RID bytes 511:384','廠商自己的代碼，說明當時為什麼要收集。','不是大家看得懂的錯誤訊息。'))

example('B255','溫度事件只有兩格：跨過哪一條線，和差幾度。',
 '寫著差 5，是比門檻高 5 度，不是溫度 5 度。要知道當時幾度，得先查門檻是多少。',
 'THRESH selects the thermal event; OTMP is a difference relative to the relevant threshold.')
group('thermal','跨過哪一條線','OTMP 在 byte 0，THRESH 在 byte 1。',['B255'],
 ('THRESH 01h、02h','升高到警告溫度、嚴重溫度。除了限制太頻繁的情況，一定要記。','兩條線各有自己的門檻。'),
 ('03h、04h、05h','開始放慢來降溫：主機設的輕度、主機設的重度、廠商自己的。可以記。','廠商自己的門檻是多少，不一定查得到。'),
 ('88h、89h','88h 是從太熱或太冷回到正常。89h 是還沒到警告溫度，就停止放慢。','停止放慢，不一定是剛從過熱恢復。'),
 ('B0h；F0h 到 FFh','B0h 是降到低溫門檻以下。F0h 到 FFh 是廠商自己的。其他保留。','這一種是往下跨，不能用加的。'),
 ('OTMP','和門檻差幾度，用 Kelvin，不分正負。','差 5 K 就是差 5 °C。'))

example('B238','韌體事件記的是：原本哪一版、想換成哪一版、換的命令結果如何。',
 '寫著 A 換成 B，命令也成功。但是 B 可能要等下次重設才開始用，所以當時執行的還是 A。',
 'The firmware event records a commit request and completion, not proof that NFR is already active.')
example('B187','韌體事件裡的「動作」和「第幾格」，是從命令的同一格拆出來的。',
 '命令的那一格是 0Ah，拆開是動作 1、第 2 格。事件把兩個分開放，所以看到的是 1 和 2。',
 'CA and FS are extracted from command bits before being stored as separate event bytes.')
example('B189','有些完成碼看起來像錯誤，其實是「成功了，但要重設才會生效」。',
 '回報說要重設整個 subsystem。只重設一個控制器，新韌體不一定會開始用。',
 'A reset-required completion may mean successful commitment but deferred activation.')
group('firmware','換韌體的時候留下什麼','事件內容 22 bytes。版本是文字，不能當數字比大小。',['B238','B187','B189'],
 ('OFR bytes 7:0；NFR bytes 15:8','原本用的版本，和這次要換的版本。','NFR 寫 B，不代表 B 已經在用。'),
 ('FCA byte 16；FSLT byte 17','FCA 是動作：0 放進去但不啟用、1 放進去下次重設啟用、2 選已經放好的下次啟用、3 立刻啟用、6 和 7 和開機分割區有關，4 和 5 保留。FSLT 是第幾格。','命令裡填第 0 格，是讓控制器自己選。'),
 ('STCTFCC byte 18；SRFCC byte 19；VAFCRC bytes 21:20','命令的結果：是哪一類、哪一個代碼，還有廠商補充的代碼，0 是沒有補充。','要三個一起看，才知道是不是要重設。'),
 ('命令的 CDW10：CA bits 5:3、FS bits 2:0、BPID bit 31','CA 就是事件的 FCA，FS 就是 FSLT。BPID 選哪個開機分割區，bits 30:6 保留。','事件裡沒有記 BPID。'),
 ('和生效有關的完成碼（SCT 是 1）','0Bh 要做一般重設（Conventional Reset），10h 要重設整個 subsystem，11h 要重設控制器。12h 是立刻啟用會超過允許的時間，所以沒有啟用。','三種重設不一樣，不能互相代替。'))
example('B239','時間被改過，會記下改之前的時間，還有距離上次重設多久。',
 '改之前是 90 秒，改之後是 5 秒。時間變小，是因為主機改了時鐘，不是事情發生的順序反了。',
 'PTSTP is the previous time, the enclosing ETSTP is the new time, and MSR measures time since reset.')
example('B480','時間不只一個數字，還要看從哪裡開始算、中間有沒有停過。',
 '同樣寫 5000，一種是重設之後過了 5 秒，一種是主機設定的時間加上去的。就算是主機設的，也不保證是真正的日期。',
 'Interpret the 48-bit millisecond value with Origin and SYNC rather than assuming UTC.')
group('timestamps','時間要看三件事','改之後的時間，在每一筆的開頭（ETSTP）。這裡說的格式，紀錄裡每個時間都用。',['B239','B480'],
 ('時間 bytes 5:0','經過幾毫秒。','要換成日期，先看是從哪裡開始算。'),
 ('byte 6 bits 3:1：Origin','0 是從控制器重設開始算，1 是主機設定過，其他保留。','1 只說明來源，不保證準。'),
 ('byte 6 bit 0：SYNC','0 是一直在走，1 是中間可能停過。bits 7:4 和 byte 7 保留。','SYNC 是 1 時，兩個時間相減不一定是真正經過的時間。'),
 ('Figure 239：PTSTP bytes 7:0、MSR bytes 15:8','PTSTP 是改之前的時間，用上面的格式。MSR 是距離控制器重設幾毫秒，只是一個數字。','MSR 沒有 Origin 和 SYNC。'))

example('B240','開機或重設，會記下要用的韌體版本，和每個控制器當時的狀況。',
 '一次重設，兩個控制器，就有兩份狀況。不要只看第一份就以為只有一個控制器。',
 'FREV is followed by a list of reset descriptors, potentially covering several controllers.')
example('B241','每個控制器一份：韌體有沒有換成功、電源開關過幾次、通電多久。',
 '寫著 0 是「這次沒有換韌體」，寫著 2 才是「換了但失敗」。',
 'FA describes firmware activation for this controller; POM is lifetime power-on time, not reset latency.')
group('reset','一個版本，加上每個控制器一份','有幾份沒有另外寫，要用長度算：事件內容扣掉前 8 bytes，每 36 bytes 一份。廠商資料要先扣掉。',['B240','B241'],
 ('FREV：事件內容 bytes 7:0','控制器啟用時要用的韌體版本。後面全部是每個控制器的狀況。','之前要求換成 B，但還沒生效，這裡還是寫原本的。'),
 ('CNTLID bytes 1:0、FA byte 2','哪個控制器。FA 0 是沒有換韌體，1 是成功，2 是失敗，其他保留。','0 不是失敗。'),
 ('OIP byte 3：RDNF bit 0','重設的時候，是不是正在格式化。bits 7:1 和 bytes 15:4 保留。','不會說格式化最後有沒有成功。'),
 ('CPWRC bytes 19:16；POM bytes 27:20','電源開關幾次；總共通電幾毫秒，多精細由廠商決定。','POM 不是這次重設花的時間。'),
 ('CTSTP bytes 35:28','這個控制器的時間，格式見前一組。','不同控制器的時鐘可能不同，不能直接比先後。'))

example('B247','建立或刪除 namespace，會記下當時的大小、格式和編號。',
 '一次刪掉全部時，大小寫 0。這不是刪掉一個 0 大小的 namespace，是因為全部一起刪，單一的大小沒有意義。',
 'The management action and NSID determine whether capacity and format fields are meaningful.')
example('N112','NVM 命令集補充兩格：資料格式，和資料保護的設定。',
 '格式在事件的 byte 32，資料保護在 byte 33。它們在 Identify 裡是 byte 26 和 byte 29，位置不一樣，不能照抄。',
 'NVM specializes event bytes32/33 without adding another namespace header.')
example('N123','一個 byte 裡放了兩件事：第幾種格式，和 metadata 怎麼傳。',
 '最後一位是 2，看起來是第 2 種格式。但是裝置如果支援超過 16 種，前面還有兩個 bit 要接上去，可能是第 18 種。',
 'FLBAS packs the format index and metadata mode; DPS separately selects protection information.')
example('N134','建立時主機給的資料很長，事件只留下其中幾格，而且換了位置。',
 '主機在建立時附了一張很長的清單。後來看事件，找不到那張清單，因為事件本來就沒有留下它。',
 'Create inputs move to different offsets in the event; the entire input buffer is not preserved.')
example('B446','這一格說是建立、刪除，還是恢復成預設。',
 '寫 1 是刪除，不是第 1 個 namespace。刪哪一個，要看另外的 NSID。',
 'The low four-bit SEL is a management action, distinct from NSID and Get Features selection.')
group('namespace-fields','namespace 改變時留下的 48 bytes','先看做了什麼，再看哪些格有意義。「全部刪掉」的時候，很多格都是保留。',['B247','N112','N123','N134','B446'],
 ('NMCDW10 bytes 3:0：SEL bits 3:0','0 建立，1 刪除，2 恢復成預設，其他保留。bits 31:4 保留。','恢復成預設時，不能照建立或刪除的規則去猜每一格。'),
 ('NSZE bytes 15:8；NCAP bytes 31:24','NSZE 是有多大，NCAP 是最多可以真的用多少，單位都是 logical block。bytes 7:4 和 bytes 23:16 保留。','不是 bytes。全部刪掉時保留。'),
 ('FLBAS byte 32','bits 3:0 和 bits 6:5 合起來是第幾種格式。bit 4 是 metadata 接在資料後面，還是分開放。bit 7 保留。','裝置最多 16 種格式時，應該不管 bits 6:5。沒有 metadata 時，bit 4 沒有意義。'),
 ('DPS byte 33','bits 2:0 是資料保護的類型：0 沒有打開，1、2、3 是三種類型，其他保留。bit 3 是保護資料放前面還是後面，NVM 1.3 規定一定放後面，也就是 0。bits 7:4 保留。','這裡的 PIT 是保護類型，和事件開頭的 PIT 是兩回事。'),
 ('兩格的來源','建立時是主機給的值，刪除一個時是它當時的值，全部刪掉時保留。','同一個編號後來又建立過，今天查到的格式可能不同。'),
 ('NMIC byte 34；byte 35 保留','最低的 bit 是能不能給好幾個控制器共用。','可以共用，不代表已經有好幾個在用。全部刪掉時保留。'),
 ('ANAGRPID bytes 39:36','存取狀態的群組編號。建立時主機有指定就用指定的，沒有就是控制器選的。不支援是 0。','不是容量，也不是有幾個。'),
 ('NVMSETID bytes 41:40；ENDGID bytes 43:42','放在哪個 Set、哪一群空間。建立時是主機給的值。','0 可能是讓控制器決定，不是真的有第 0 個。'),
 ('NSID bytes 47:44','建立時是新的編號，刪除一個時是被刪的編號，全部刪掉時是 FFFFFFFFh。','建立成功，不代表已經接到控制器上可以用。'),
 ('在 Identify 裡的位置','NSZE 7:0、NCAP 15:8、NMIC 30、ANAGRPID 95:92、NVMSETID 101:100、ENDGID 103:102。','來源和事件的位置不同。其他建立時的欄位，事件沒有留。'))

example('B248','格式化開始時，記下要求是什麼、裝置當時有什麼能力。結果還不知道。',
 '命令寫的是第 7 個 namespace，但裝置的能力說「格式化會影響全部」。那被清掉的就不只第 7 個。',
 'The Format-start event preserves a validated request and capabilities, before modification results exist.')
example('B249','格式化結束時，記下成功或失敗，還有失敗前有沒有動到資料。',
 '失敗了，而且寫著「已經改過資料」。那就不能當作原來的資料還完整。',
 'INCPLTF and FNVME distinguish a failed operation that already modified data.')
example('B195','格式化命令裡，分開寫要用第幾種格式，和要不要順便清除。',
 '第幾種格式拆成兩段，中間隔著別的設定。要把兩段接起來才是正確的編號。',
 'Format index spans upper/lower fields; SES separately selects secure erase.')
example('N91','NVM 命令集在同一格裡，再補上 metadata 和資料保護的選擇。',
 '這一格寫 32h，事件的 FLBAS 也可能寫 32h。數字相同，拆法不同，意思就不同。',
 'NVM defines Format command bits8:4 without changing Base SES or index positions.')
group('format','格式化：開始一筆，結束一筆','兩筆的內容都是 12 bytes，但同一個位置放的東西不同，要先看是哪一種事件。',['B248','B249','B195','N91'],
 ('開始：NSID bytes 3:0、FNA byte 4、FMCDW10 bytes 11:8','NSID 是對誰，FNA 是裝置當時的能力，FMCDW10 是命令的原始內容。bytes 7:5 保留。','FNA 是控制器的能力，不是 namespace 的設定。'),
 ('FNA','bit 0：一般格式化會不會影響全部。bit 1：清除會不會影響全部。bit 2：支不支援丟掉金鑰的清除。bit 3：1 是不能對 FFFFFFFFh 下命令。bits 7:4 保留。','bit 3 是 1 反而是「不支援」。'),
 ('FMCDW10：LBAFU bits 13:12、LBAFL bits 3:0','合起來是第幾種格式。主機沒有打開對應的功能（LBAFEE 是 0）時，不看 LBAFU。bits 31:14 保留。','要知道當時有沒有打開，才拆得對。'),
 ('FMCDW10：SES bits 11:9','0 不用清除，1 清掉使用者資料，2 丟掉金鑰（Crypto Erase），其他保留。','選 1 之後讀到什麼不一定，不能保證都是 0。'),
 ('FMCDW10：PIL bit 8、PI bits 7:5、MSET bit 4','PIL 是保護資料放前或放後，要填 0。PI 是保護類型，0 是不用。MSET 是 metadata 接在後面還是分開。','和 FLBAS 的位置不同，不能互相照抄。'),
 ('結束：NSID bytes 3:0、SFPI byte 4','SFPI 是過程中看過最小的剩餘百分比。對全部格式化時，一定是 0。','是還剩多少，不是做完多少。也不能用 0 判斷成功。'),
 ('FNVMS byte 5：INCPLTF bit 1、FNVME bit 0','FNVME 0 是成功，1 是有錯。INCPLTF 1 是已經改過資料才失敗，這時 FNVME 也一定是 1。bits 7:2 保留。','兩個都是 1，資料可能一部分已經改掉。'),
 ('CINFO bytes 7:6；INFO bytes 9:8','CINFO 是廠商的補充。INFO 放命令的完成狀態，沒有的話是 0。bytes 11:10 保留。','INFO 是 0，不代表成功。先看上一格。'))

example('B250','安全清除開始時，記下對誰、要用什麼方法。還不知道結果。',
 '寫著 FFFFFFFFh，是整個 subsystem 都清。裡面也記了裝置支援哪些方法，那是能力，不是進度。',
 'Sanitize Start preserves initiation parameters and target, not completion progress.')
example('B251','安全清除結束時，要看結果那一格。進度寫滿，不等於成功。',
 'namespace 7 的紀錄寫 SOS 是 3，進度是 FFFFh。這是失敗，不是 100% 完成。',
 'Sanitize Completion requires SOS; maximum SPROG does not establish success.')
example('B451','清除命令的這一格，先選方法。有些設定只有用覆寫的方法才有意義。',
 '覆寫的次數寫 0，不是不用寫，是 16 次。如果選的不是覆寫，這個數字就不用看。',
 'SANACT selects the method; overwrite pass count and inversion apply only to overwrite.')
example('B452','覆寫時要寫進去的 32-bit 內容。',
 '寫著 AAAAAAAAh，就是用這個樣子一直重複寫。它不是長度，也不是結果代碼。',
 'SCDW11 is the overwrite pattern, not a transfer length or completion code.')
example('B312','結果、覆寫了幾次、之後有沒有再寫過資料，都在同一格裡。',
 '結果是成功，「之後沒有再寫過」卻是 0。不矛盾，清完之後又有人寫資料。',
 'SSTAT separates outcome, overwrite passes, verification and erased-scope state.')
group('sanitize-fields','安全清除：對誰、怎麼清、結果如何','這裡先看清除整個 subsystem 的格式。只清一個 namespace，命令的那一格要改看 Figure 454。',['B250','B251','B451','B452','B312'],
 ('開始：SANICAP bytes 3:0；SCDW10 bytes 7:4；SCDW11 bytes 11:8；NSID bytes 15:12','裝置當時的能力、命令的兩格原始內容，還有對誰。NSID 是 FFFFFFFFh 就是整個 subsystem。','舊版格式沒有 NSID，要先看版本。'),
 ('SCDW10：SANACT bits 2:0、AUSE bit 3','SANACT 是動作：1 離開失敗狀態，2 清掉每一塊，3 覆寫，4 丟掉金鑰，5 離開檢查狀態，其他保留。AUSE 是失敗之後，能不能不重新清除就離開。','1 和 5 不是開始清除。'),
 ('SCDW10：OWPASS bits 7:4、OIPBP bit 8；SCDW11：OVRPAT','覆寫幾次（0 是 16 次）、每一次要不要把內容反過來、要寫的內容。','不是覆寫的話，全部不用看。'),
 ('SCDW10：NDAS bit 9、EMVS bit 10、PREQ bit 11','NDAS 是清完不要把空間還給裝置，EMVS 是成功後先停在檢查狀態，PREQ 是要求回報有沒有達到 Purge 等級，要裝置支援才行。bits 31:12 保留。','NDAS 不一定做得到，要看 Figure 338 的說明。'),
 ('結束：SPROG bytes 1:0；SSTAT bytes 3:2；CINFO bytes 5:4；NSID bytes 11:8','SPROG 是進度，除以 65536。不是正在清除、或是在檢查狀態時，寫 FFFFh。CINFO 是廠商的補充。bytes 7:6 保留。','先看 SSTAT，再看進度。'),
 ('SSTAT：SOS bits 2:0、OPC bits 7:3','SOS：0 從來沒清過，1 成功，2 進行中，3 失敗，4 成功但是空間還給裝置了、和要求不同，其他保留。OPC 是完成了幾次覆寫。','OPC 是做完幾次，不是要求幾次。'),
 ('SSTAT：GDE bit 8、MVCNCLD bit 9、NDE bit 10','GDE 是整個 subsystem 清完之後，沒有再寫過資料。NDE 是同樣的意思，只說一個 namespace。MVCNCLD 是檢查狀態被取消了。','GDE 還要沒有打開持久記憶區才算。不能用一個 namespace 的 NDE 推論全部。'),
 ('SSTAT：PRGD bit 11；bits 15:12 保留','有沒有達到 Purge 等級。裝置支援、命令有要求、而且成功了，才看這個 bit。','其他時候都是 0，不代表清除失敗。'))

example('B454','只清一個 namespace 時，命令那一格的格式不同，同一個設定換了位置。',
 'SCDW10=0000041Ch，用這張表看，是丟掉金鑰、可以直接離開失敗狀態、要求回報 Purge、成功後先檢查。用錯表，會把「要求回報 Purge」看成覆寫次數，漏掉這個要求。',
 'Namespace Sanitize places PREQ at bit4 rather than ordinary Sanitize bit11.')
group('namespace-sanitize','先看對誰，再選用哪一張表','同一種事件記兩種清除。NSID 是一個 namespace 的編號，就用這張表。',['B454'],
 ('SANACT bits 2:0','1 離開失敗狀態，4 丟掉金鑰，5 離開檢查狀態，其他保留。','單一 namespace 沒有覆寫，也沒有「清掉每一塊」。'),
 ('AUSE bit 3；PREQ bit 4；EMVS bit 10','意思和前一組一樣，只是 PREQ 在 bit 4。不是開始清除的動作時，AUSE 和 EMVS 不用看。','整個 subsystem 的命令，PREQ 在 bit 11。'),
 ('Reserved','bits 9:5 和 bits 31:11 保留。這種命令沒有用到 SCDW11。','SCDW11 有數字，也不代表做過覆寫。'))

example('B242','硬體錯誤有很多種。前面兩個 byte 說是哪一種，後面的格式跟著變。',
 '後面有 17 bytes。前面寫 08h，那是意外斷電的資料。前面寫別的，同樣 17 bytes 就要用別的表看。',
 'ET05 ED starts with a subtype code that determines its AHEI layout.')
example('B243','這張表說每一種硬體錯誤，要用哪一張表看後面的內容。',
 '代碼 0Bh 比 06h 大，不表示比較嚴重。代碼只是用來選表。',
 'The subtype table selects layouts, not a numeric ranking of severity.')
group('hardware-codes','先看是哪一種，再選表','NSHEEC 在 bytes 1:0，bytes 3:2 保留，後面的內容（AHEI）從 byte 4 開始。支援哪幾種由廠商決定，沒辦法提供的格子填 0。',['B242','B243'],
 ('01h、02h、03h','PCIe 的錯誤：可以自己修正的、不能修正但連線還能用的、不能修正而且連線不能再信任的。','三種都用 Figure 245 看。'),
 ('04h','裝置為了改善不穩的連線，改變了連線狀態。後面是 PCIe 的 Link Status。','用的不是 Figure 245。'),
 ('05h、09h','05h 是連線意外中斷。09h 是控制器進入嚴重錯誤狀態。','兩種後面都沒有其他內容，這樣就是完整的一筆。'),
 ('06h','有一種健康警告出現了。後面是當時的警告，格式和 SMART 的 byte 0 一樣。','後面的數字是警告，不是錯誤代碼。'),
 ('07h','某一個 Endurance Group 的警告。byte 0 是警告，bytes 3:2 是哪一群，byte 1 保留。','是記下來那一刻的狀態。'),
 ('08h','意外斷電，用 Figure 244 看。','不要用 PCIe 的表。'),
 ('0Ah','資料錯誤，後面是那個命令完整的完成通知。','「拒絕存取」（86h）和「讀到沒寫過的地方」（87h）不會記成這一種。'),
 ('0Bh；00h 和 0Ch 以上','0Bh 是控制器太久沒準備好，用 Figure 246 看。00h 和 0Ch 以上沒有定義。','不認得的，就保留原始內容。'))

example('B244','意外斷電會記下是第幾次，還有一種很特別的情況。',
 '寫著第 12 次，特別情況是 0。這還是一次意外斷電，只是不屬於那種特別情況。',
 'UPLOA marks a specific out-of-band condition, not whether all unexpected power loss occurred.')
group('power-loss','第幾次，和一種例外','位置從 AHEI 的開頭算。',['B244'],
 ('UPL bytes 15:0','到這次為止，意外斷電幾次。','不是發生的時間。'),
 ('UPLI byte 16：UPLOA bit 0','1 是主機已經要求關機，但另外有人從管理用的連線下了「不管關機、繼續做」的命令，媒體還沒停就斷電。bits 7:1 保留。','只有這種情況是 1。'))

example('B245','PCIe 錯誤的時候，把 PCIe 自己的幾個暫存器抄一份下來。',
 '「有沒有附上詳細錯誤」是 0，後面就算都是 0，也不能說 PCIe 沒有錯。它只是沒有附上。',
 'PCIEAERS gates AER data, while the subtype selects correctable or uncorrectable registers.')
group('pcie-errors','抄下來的 PCIe 狀態','這裡的 AER 是 PCIe 的錯誤回報（Advanced Error Reporting），和 NVMe 等通知的那個 AER 只是縮寫相同。',['B245'],
 ('PCIEDSR bytes 1:0；PCIEAS byte 2，PCIEAERS bit 0','PCIEDSR 是 PCIe 的 Device Status。PCIEAERS 1 是有附上詳細錯誤，0 是省略或全部填 0。bits 7:1 和 bytes 15:3 保留。','沒有附上時，還是有 Device Status 可以看。'),
 ('PCIEAES bytes 31:16；PCIEAEM bytes 47:32','發生了哪些錯誤，和哪些錯誤被設定成不要回報。','可以修正的和不能修正的，抄的是不同的暫存器，要看 Figure 243 的代碼。'),
 ('PCIEAHLR bytes 63:48；PCIEATPLR bytes 79:64','出錯那個封包的開頭，和封包前面的附加資料。','有沒有內容，看裝置支不支援。'),
 ('每一個 bit 的意思','寫在 PCIe 的規格裡，不在這張表。','這張表只說抄了哪些、放在哪裡。'))

example('B246','控制器啟用太久還沒準備好，會記下是哪一部分沒準備好。',
 '控制器本身和 namespace 都太久沒準備好。等的時間上限要先看 CC.CRIME：是 1，控制器看 CRIMT，namespace 看 CRWMT；是 0，兩個都看 CRWMT。',
 'CRIME captures ready mode; other bits describe which readiness deadlines were exceeded.')
group('ready-timeout','等了多久，在等誰','從主機啟用控制器（CC.EN 變成 1）開始算。上限寫在控制器的 CRTO 裡，有兩個：CRIMT 和 CRWMT。bytes 3:1 保留。',['B246'],
 ('CST bit 3：CNR','控制器在時間內，連一個命令都沒辦法順利處理。模式 0 用 CRWMT，模式 1 用 CRIMT。','不是說每個 namespace 都壞了。'),
 ('bit 2：ACMNR；bit 1：NNR','ACMNR 是 Admin 命令需要的媒體還沒好，NNR 是至少有一個 namespace 還沒好。兩個都用 CRWMT。','兩個各自獨立。'),
 ('bit 0：CRIME','當時用哪一種模式：0 是等媒體也好了才算，1 是控制器先好就算。bits 7:4 保留。','這是模式，不是錯誤。'))

example('B252','改了設定要不要記下來，每一種設定的規定不同，這張表就是那份規定。',
 '時間設定寫著「不准記」，是因為改時間有自己專門的事件，不是不能改時間。',
 'Each cell specifies feature-event logging policy, not whether the feature itself is supported.')
group('feature-policy','哪些設定改了會記','只看 I/O 和 Admin 兩種控制器。O 是可以選擇記，P 是一定不能記，NR 是不建議記。裝置選擇支援的話，改成不同的值而且成功，就一定要記；改成一樣的值，可以記。',['B252'],
 ('I/O 控制器 O，Admin 控制器 P','01h、06h、07h、13h、19h、1Ah、1Dh、1Eh、82h、83h。','同一個設定，要看是哪一種控制器。'),
 ('I/O 控制器 P，Admin 控制器 O','14h Predictable Latency Mode Window。','和上一列剛好相反。'),
 ('兩種都是 P；兩種都是 NR','0Eh 時間設定是 P。02h 省電狀態、0Bh 事件通知、80h 開機軟體進度是 NR。','NR 是不建議，不是禁止。'),
 ('兩種都是 O：溫度、中斷、記憶體','04h、08h、09h、0Ch、0Dh、0Fh、10h、11h、12h。','可以選擇記，不代表每顆裝置都會記。'),
 ('兩種都是 O：清除、電源、裝置特性','16h、17h、18h、1Bh、1Fh、21h、22h、23h、24h、25h、26h、27h。','每一種設定的內容格式不同。'),
 ('兩種都是 O：管理資料和保護','78h、79h、7Dh、7Eh、7Fh、81h、84h、85h。','這裡的 metadata 是管理用的說明文字，不是跟著每個 block 的那一種。'),
 ('由命令集決定','03h、05h、0Ah、15h、1Ch、20h、28h。','這張表沒有說，就不要猜。'))

example('B253','改設定的事件，把當時的命令、附上的資料和結果接在一起，長度寫在最前面。',
 '寫著命令 3 格、資料 8 bytes、有結果。加上開頭 4 bytes，一共 28 bytes。三段用的單位不一樣。',
 'DWC counts Dwords, MBC counts bytes, and LCCDW0 adds an optional four-byte result.')
group('feature-layout','照長度一段一段往後找','位置從事件內容的開頭算。最前面 4 bytes（SFEL）寫後面三段各有多長。',['B253'],
 ('SFEL bytes 3:0：DWC bits 2:0','保存了命令的幾格，從 CDW10 開始，1 到 6。0 和 7 保留。','直接寫數量，不用加 1。中間沒用到的格也算進去。'),
 ('SFEL：LCCDW0 bit 3；MBC bits 31:16','LCCDW0 1 是有附上結果。MBC 是附上的資料有幾 bytes，0 是沒有。bits 15:4 保留。','命令算格數，資料算 bytes。'),
 ('CDWS 從 byte 4 開始；MBUF 接在後面','CDWS 是命令的內容，每格 4 bytes。MBUF 是當時附上的資料。','沒有資料，後面就直接往前補上。'),
 ('CCDW0','命令完成時回傳的那 4 bytes。有附上才會有。','不是整份完成通知，裡面沒有成功或失敗的狀態。'))

example('B256','裝置特性改變的事件，記的是「要求什麼」和「有沒有出錯」。',
 '要求鎖定，同時有出錯。所以不能說已經鎖定成功了。',
 'Read requested freeze alongside change error, then interpret PED by PERID.')
group('personality','要求和結果要一起看','Configurable Device Personality 是一組會影響整顆裝置行為的設定。freeze 是鎖起來不能再改。要求恢復出廠設定時，只記一筆。',['B256'],
 ('PS byte 0：CDPRFS bit 1、CDPCE bit 0','CDPRFS 是要求鎖或不鎖。CDPCE 1 是改變時出錯了。bits 7:2 保留。','是要求，不是結果。'),
 ('PERID byte 1；bytes 11:2 保留','是哪一種特性。設定、改變鎖定狀態，或是裝置因為安全自動鎖定，都會記。','不是有幾種。'),
 ('PED 從 byte 12 開始','當時附上的設定內容。格式看是哪一種特性。','不能用別種特性的格式去看。'))

example('B257','裝置對外提供的東西改變了：對外的編號，和裡面真正的編號，各記一個。',
 '對外是第 5 個 namespace，裡面是第 42 個。兩個不一樣是正常的，這就是在記對應關係。',
 'EEID and UEID identify exported and underlying objects, with widths selected by OTYP.')
group('export-mapping','對外的編號，對到裡面的編號','有些裝置可以把裡面的 namespace、控制器重新組合，再當成另一個 subsystem 對外提供（Exported NVM Subsystem）。事件內容 16 bytes。',['B257'],
 ('ESUBID bytes 1:0；OTYP byte 2','哪個對外的 subsystem，做了什麼：0 建立、1 刪除，2 和 3 加減 namespace，4 和 5 加減控制器，6 和 7 加減 port，8 改允許的主機清單，9 改存取限制，其他保留。','後面的編號是什麼，要看這裡。'),
 ('EEID bytes 11:8','對外的編號。2 和 3 是 namespace 編號，用滿 32 bits。其他動作只用低 16 bits，高 16 bits 保留。','同一個數字，可能是 namespace，也可能是控制器或 port。bytes 7:3 保留。'),
 ('UEID bytes 15:12','裡面真正的編號，規則一樣。動作是 0、1、8、9 時，這裡是 0。','0 是「這種動作用不到」，不是第 0 個。'))

example('B258','廠商自己的事件，裡面可以有好幾項，一項接一項。',
 '沒有寫總共有幾項。要讀第一項的長度，跳過去才知道有沒有第二項。',
 'ETDE ED is a descriptor list whose end follows from lengths, not a separate count field.')
example('B259','每一項的開頭 6 bytes，寫著是什麼、什麼型別、後面有多長。',
 '後面有 5 bytes，這一項就是 11 bytes。只往後跳 5，會停在這一項的中間。',
 'Each descriptor has a six-byte prefix excluded from VSEDL.')
example('B260','型別決定後面的內容怎麼看。',
 '同樣 8 個 FFh，型別寫「整數」，就是 −1。型別寫「廠商資料」，就不能當成數字。',
 'Identical bytes can mean different things under different VSEDT types.')
group('vendor','廠商自己的事件（DEh）','廠商可以有很多套自己的定義，用 UUID 分辨是哪一套。',['B258','B259','B260'],
 ('VSEC bytes 1:0；VSEDT byte 2；UIDX byte 3','VSEC 是廠商自己的事件代碼。VSEDT 是型別。UIDX 是用哪一套定義。','沒有廠商的說明，不能猜代碼的意思。'),
 ('VSEDL bytes 5:4；VSED 從 byte 6 開始','後面的內容有幾 bytes，不含開頭的 6 bytes。','下一項在 6 加上這個長度的地方。'),
 ('型別 1：Event Name；型別 2：ASCII String','都是文字，最後有一個 0 結尾。有名稱的話，一定放在第一項。','長度把結尾的 0 也算進去。'),
 ('型別 3：Binary；型別 4：Signed Integer','3 是廠商自己的格式。4 是 64-bit、可以是負的整數。0 和 5 到 FFh 保留。','型別 4 應該剛好 8 bytes。'),
 ('不要和這兩種混在一起','每一筆事件開頭後面的廠商資料（VSI），和種類 DFh 的事件。','格式都不一樣。'))

example('B338','能力表寫的是現在裝置能做什麼。事件裡抄下來的，是當時的。',
 '能力表寫這本紀錄最大 256 KiB。現在實際有多長，要看紀錄自己的開頭。',
 'Identify supplies capabilities and limits; copies embedded in events describe the captured state.')
group('capabilities','要對照的幾格能力','這張表有好幾頁，這裡只看解釋事件時會用到的。',['B338'],
 ('LPA byte 261：PES bit 4、LPEDS bit 2；PELS bytes 355:352','PES 1 是有這本紀錄。LPEDS 1 是可以一次讀比較長，還能指定起點。PELS 是最大多大，單位 64 KiB。','PELS 不是有幾筆。'),
 ('WCTEMP bytes 267:266；CCTEMP bytes 269:268','警告溫度和嚴重溫度的門檻，用 Kelvin。0 是沒有提供。','1.2 版以後應該要提供。'),
 ('FNA byte 524','格式化的能力，前面格式化那一組有說明。','是控制器的，不是 namespace 的。'),
 ('SANICAP bytes 331:328：bits 2:0','支援哪幾種清除：bit 0 丟掉金鑰，bit 1 清掉每一塊，bit 2 覆寫。','可以同時支援好幾種。'),
 ('SANICAP：VERS bit 3、NVERS bit 4、SPRRS bit 5','清完能不能停在檢查狀態：整個 subsystem 的、單一 namespace 的。SPRRS 是能不能要求和回報 Purge。bits 28:6 保留。','兩種檢查狀態分開看。'),
 ('SANICAP：NDI bit 29','1 是「清完不要還給裝置」這個要求不一定做得到：看主機設定的回應模式，可能照樣還給裝置，也可能拒絕命令。0 是做得到。','所以看到命令寫 NDAS，不能就說空間一定還留著。'),
 ('SANICAP：NODMMAS bits 31:30','有要求不還給裝置時，清完會不會再改一次媒體：1 不會，2 會，0 是沒有說明，3 保留。','和清除成不成功無關。'))

example('B203','這一格寫紀錄要放到主機記憶體的哪裡。',
 '主機的位址和紀錄裡的位置是兩回事。位址再大，讀到的還是從紀錄的開頭開始。',
 'DPTR addresses host output memory rather than selecting an offset inside PEL.')
example('B204','這一格選哪一種紀錄、用哪一種做法、讀多長。',
 '讀 512 bytes 要填 127。直接填 512，會變成要讀 2052 bytes。',
 'NUMDL is a zero-based Dword count, while LSP carries the log-specific action.')
example('B205','長度很大的時候，前半部分放在這裡。',
 '這一格也有一段是給別種紀錄選東西用的。這本紀錄用不到，不能拿來只看某個 namespace。',
 'NUMDU extends length; LSI is a separate log-specific selector.')
example('B206','從第幾個 byte 開始讀。',
 '長度算的是 4 bytes 一格，起點算的是 byte。要從第 512 個 byte 接著讀，就填 512。',
 'With OT0, LPOL is a byte position, not a Dword count or entry index.')
example('B207','起點的另一半，紀錄超過 4 GiB 才會用到。',
 '這裡填 1，是從第 4,294,967,296 個 byte 開始，不是第 1 筆事件。',
 'LPOU supplies the upper half of one 64-bit position.')
example('B208','選起點用 byte 算，還是用第幾筆算。這一篇一律用 byte。',
 '想只看 namespace 改變的事件，沒辦法在這裡選。要整份讀回來再自己挑。',
 'OT and UIDX select offset interpretation and UUID context, not event type.')
example('B209','這本紀錄是整個 subsystem 共用一本。',
 '填第 7 個 namespace，不會只拿到第 7 個的事件，命令反而會失敗。',
 'LID0Dh has subsystem scope and does not use CSI as an event-format selector.')
example('B210','一張清單列出支援哪些紀錄，照編號排，每筆 4 bytes。',
 '這本紀錄的編號是 0Dh，也就是 13，所以在第 52 個 byte。',
 'The supported-log list has four bytes per LID, making descriptor location computable.')
example('B211','清單的每一筆，先看有沒有支援，再看其他能力。',
 '「有沒有支援」是 0，後面寫什麼都不用看。',
 'Check LSUPP before interpreting IOS and log-specific capability bits.')
group('get-log','用 Get Log Page 讀這本紀錄','讀紀錄都用這個命令。三個數字最容易弄混：長度用 4 bytes 一格算，起點用 byte 算，事件用筆數算。',['B203','B204','B205','B206','B207','B208','B209','B210','B211'],
 ('DPTR；NSID','DPTR 是放到哪裡。NSID 只能填 0 或 FFFFFFFFh，填別的會得到 Invalid Field in Command。','不能只選一個 namespace。'),
 ('CDW10：NUMDL bits 31:16、RAE bit 15、LSP bits 14:8、LID bits 7:0','LID 填 0Dh，LSP 的最低 2 bits 是四種做法。RAE 是讀完要不要保留通知，這本紀錄沒有要確認的通知時，應該填 0。','做法放在 bits 9:8。'),
 ('CDW11：NUMDU bits 15:0、LSI bits 31:16','NUMDU 是長度的前半部分。長度是幾個 4 bytes，再減 1。LSI 這本紀錄用不到。','裝置不支援長的讀法時，長度只能用 12 bits。'),
 ('CDW12：LPOL；CDW13：LPOU','兩格合起來是起點，要對齊 4 bytes。','第 2、第 3 種做法不看起點。一筆事件可能被切成兩次讀。'),
 ('CDW14：OT bit 23、CSI bits 31:24、UIDX bits 6:0','OT 填 0 是用 byte 算。CSI 用不到。UIDX 選廠商的哪一套定義，0 是不選。bits 22:7 保留。','不要自己假設可以用第幾筆算。'),
 ('支援清單的 bytes 55:52','LSUPP bit 0 是有沒有支援，IOS bit 1 是能不能用第幾筆算，LIDSP bits 31:16 是這種紀錄自己的能力。bits 15:2 保留。','LIDSP 的 bit 0，在整格裡是 bit 16。'),
 ('Figure 209 的 Restore to Default Content 欄','這本紀錄寫 N：恢復出廠設定時，不會回到出廠內容。','這一欄沒有說重設或斷電會怎樣，那要看正文。'))

example('B97','每個命令完成時，會回一份完成通知，至少 16 bytes。',
 '硬體錯誤 0Ah 會把整份抄下來。最前面那格是什麼，要看原來是哪一種命令，不一定是出錯的位置。',
 'A full CQE separates command-specific results from common completion metadata.')
example('B98','這一格說命令從哪個 queue 來，裝置當時處理到哪裡。',
 '寫著 3 和 8。3 是第 3 個 queue，不是第 3 個 namespace。8 是處理到的位置，不是第 8 筆事件。',
 'SQID identifies the source queue; SQHD captures its consumption position.')
example('B99','命令有自己的編號，要和 queue 一起看，才知道是哪一個。',
 '兩個 queue 都可以有編號 7 的命令。只看 7，會把兩個不同的命令當成同一個。',
 'Combine CID with SQID; Phase describes queue-entry freshness rather than operation success.')
example('B101','成功或失敗，要看兩個數字：哪一類，和那一類的第幾個。',
 '兩筆都寫 80h，但是類別不同，就是兩種不同的錯誤。',
 'Decode SCT/SC together, then retry and additional-information flags.')
group('completion','完成通知怎麼看','完成通知（CQE）有四格，每格 4 bytes。',['B97','B98','B99','B101'],
 ('DW0 和 DW1：bytes 7:0','原來的命令回傳的內容。沒有用到就保留。','改設定的事件只抄 DW0，硬體錯誤 0Ah 抄整份。'),
 ('DW2：SQID bits 31:16、SQHD bits 15:0','從哪個 queue 來，和寫這份通知時處理到哪裡。','不是 namespace，也不是紀錄的位置。'),
 ('DW3：CID bits 15:0、P bit 16、STATUS bits 31:17','CID 是命令的編號。P 用來分辨是不是新的通知。STATUS 是結果。','P 是 1，不是成功。'),
 ('STATUS：SC bits 24:17、SCT bits 27:25','SCT 是哪一類，SC 是那一類的第幾個。兩個都是 0 才是成功。','格式化事件的 INFO 只抄高 16 bits，所以位置要減 16。'),
 ('STATUS：DNR bit 31、M bit 30、CRD bits 29:28','DNR 1 是同樣的命令再送一次，預期還是失敗。M 1 是還有更詳細的錯誤紀錄。CRD 是建議等多久再試，1 到 3 是選三個時間中的哪一個。','DNR 0 只是可能成功。CRD 不是秒數；DNR 是 0、而且主機打開了這個功能，才看它。'))

example('B745','功率要看量的是什麼：整個 subsystem，還是廠商自己定義的部分。',
 '類型寫 0，是整個 subsystem，不是「沒有量」。有沒有回報，要看單位那一段。',
 'Power Measurement Type selects the measured object, independently of the Watt scale.')
group('power-type','量的是什麼','用來看健康快照裡 IPM 的類型。',['B745'],
 ('0；1h 到 Bh；Ch 到 Fh','0 是整個 subsystem 的功率，1h 到 Bh 保留，Ch 到 Fh 由廠商定義。','0 也是有效的類型。'))

# key: (section, actual PDF viewer pages, teaching unit). Primary tables use
# the exact requested sections; all other rows are bounded dependencies.
SOURCES={
 'B232':('5.2.13.1.14','272','context'),
 'B233':('5.2.13.1.14','273-275','layout'),
 'B234':('5.2.13.1.14','275-276','layout'),
 'B235':('5.2.13.1.14.1','277','context'),
 'B236':('5.2.13.1.14.2','277','purpose'),
 'B237':('5.2.13.1.14.2.1','278','health'),
 'B238':('5.2.13.1.14.2.2','278','time'),
 'B239':('5.2.13.1.14.2.3','279','time'),
 'B240':('5.2.13.1.14.2.4','279','time'),
 'B241':('5.2.13.1.14.2.4','279-280','time'),
 'B242':('5.2.13.1.14.2.5','280','hardware'),
 'B243':('5.2.13.1.14.2.5','280-281','hardware'),
 'B244':('5.2.13.1.14.2.5','282','hardware'),
 'B245':('5.2.13.1.14.2.5','282-283','hardware'),
 'B246':('5.2.13.1.14.2.5','284','hardware'),
 'B247':('5.2.13.1.14.2.6','284-285','namespace'),
 'B248':('5.2.13.1.14.2.7','286','namespace'),
 'B249':('5.2.13.1.14.2.8','286-287','namespace'),
 'B250':('5.2.13.1.14.2.9','287','sanitize'),
 'B251':('5.2.13.1.14.2.10','287-288','sanitize'),
 'B252':('5.2.13.1.14.2.11','288-289','features'),
 'B253':('5.2.13.1.14.2.11','290','features'),
 'B254':('5.2.13.1.14.2.12','290','health'),
 'B255':('5.2.13.1.14.2.13','291-292','health'),
 'B256':('5.2.13.1.14.2.15','293','features'),
 'B257':('5.2.13.1.14.2.16','293-294','extensions'),
 'B258':('5.2.13.1.14.2.17','295','extensions'),
 'B259':('5.2.13.1.14.2.17','295','extensions'),
 'B260':('5.2.13.1.14.2.17','295-296','extensions'),
 'N112':('4.1.4.4','77','namespace'),
 'B338':('5.2.14.2.1','381,383,387-388,390,399','purpose'),
 'B203':('5.2.13','239','context'), 'B204':('5.2.13','239','context'),
 'B205':('5.2.13','240','context'), 'B206':('5.2.13','240','context'),
 'B207':('5.2.13','240','context'), 'B208':('5.2.13','240-241','context'),
 'B209':('5.2.13','241-243','context'),
 'B210':('5.2.13.1.1','243','context'), 'B211':('5.2.13.1.1','243-244','context'),
 'B213':('5.2.13.1.3','247-251','health'), 'B214':('5.2.13.1.3','251','health'),
 'B221':('5.2.13.1.8','260','health'), 'B223':('5.2.13.1.9','262-263','health'),
 'B480':('5.2.30.1.8','496-497','time'),
 'B187':('5.2.9','229','time'), 'B189':('5.2.9','230','time'),
 'B446':('5.2.25','472-473','namespace'),
 'N123':('4.1.5.1','85-87','namespace'), 'N134':('4.1.6','112-113','namespace'),
 'B195':('5.2.11','234-235','namespace'), 'N91':('4.1.1','63','namespace'),
 'B451':('5.2.26','476','sanitize'), 'B452':('5.2.26','477','sanitize'),
 'B454':('5.2.27','479','sanitize'), 'B312':('5.2.13.1.38','340-342','sanitize'),
 'B97':('4.2.1','170','hardware'), 'B98':('4.2.1','170','hardware'),
 'B99':('4.2.1','171','hardware'), 'B101':('4.2.3','171-172','hardware'),
 'B745':('8.1.20','704','health'),
}
