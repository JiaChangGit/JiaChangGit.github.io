"""Scope-specific field teaching for restored topics and formerly terse passages."""
def apply(guides, nvm_guides):
    from copy import deepcopy
    from scripts.nvme_field_guides_context import OVERRIDES
    from scripts.nvme_field_guides import GUIDES, MEMBERS
    def reuse(source,number,report=None):
        value=OVERRIDES.get((report,source,number)) or GUIDES[MEMBERS[(source,number)]]
        result=deepcopy(value);result['id']='adminio-'+result['id']
        return result
    def field(numbers,key,title,relation,*rows):
        g=dict(id='adminio-'+key,title=title,relation=relation,rows=list(rows))
        for n in numbers:guides[n]=g

    # Split the overloaded Identify guide: the list and its entry share one lesson,
    # while controller-state formats have a different count/layout rule.
    field([356,357],'underlying','清單太長，怎麼分幾次讀',
      '先說從第幾筆開始，再看版本數字有沒有變，最後看這次給了幾筆。',
      ('CNSSID／GENCTR bytes 7:0', '從第幾筆開始（從 0 數），還有清單的版本。清單變了，版本就加 1；重設之後會回到 0。', '第一次從 0，第二次從 12。兩次版本不同，就重讀。'),
      ('NUMENT bytes 15:8／最多 12 entries', '這次給了幾筆，每筆 320 bytes，最多 12 筆。', '寫 3，就只看 3 筆。'),
      ('entry 的 NSID bytes 259:256／IDX bytes 319:318', '是哪個 namespace，排在第幾個（從 0 數）。', '排第 7、編號是 3：第 8 筆說的是 3 號 namespace。'),
      ('entry 的 CNTLID bytes 261:260／PCIe 條件', '用 PCIe 連接時，控制器編號這一格一定是 0，主機不看它。前面 256 bytes 也用不到。', '看到 0，不能說它接在 0 號控制器上。'),
      ('Reserved bytes 317:262', '中間這一段是保留的，還是算在 320 bytes 裡。', '下一筆從這一筆的開頭加 320。'))
    field([358],'state-formats','先算每一種有幾筆，再找後面那一段',
      '這份清單說裝置看得懂哪幾種格式。筆數、版本、第幾筆，是三種不同的數字。',
      ('NV byte 0／NUUID byte 1', '標準的格式有幾種，廠商自己的有幾種。寫多少就是多少。', '2 和 1，是 2 種標準的、1 種廠商的。'),
      ('Version entries／UUID entries', '標準的每筆 2 bytes，廠商的每筆 16 bytes，接在後面。', '有 2 種標準的，占第 2 到第 5 個 byte，廠商的從第 6 個 byte 開始。'),
      ('格式值／選擇索引', '要用的時候，填的是「第幾筆」，從 1 開始數，不是版本。', '第 2 筆寫的是版本 3，要用版本 3 就填 2。'))

    for n in [312,451,452,453,492]:guides[n]=reuse('base',n,'base-sanitize')
    guides[451]['relation']='先選方法，再看其他選項有沒有用。命令回答成功只是開始做，做完沒有，要看清除的紀錄。'
    # Explicitly state the conflict rather than defer to a capability table.
    guides[312]['rows'][0]=('SSTAT.SOS／SPROG','000b 沒做過，001b 成功，010b 做到一半，011b 失敗，100b 成功但是空間被還給裝置了。做到一半的時候，後面的數字除以 65536 就是進度。','寫 32768 是一半。「做到一半」也可能是停在檢查，或是檢查完在整理空間，要再看 SSI。')
    guides[542]=reuse('base',542,'base-boot-partitions')
    # RPMB packet formats belong to a separate prerequisite; FID85 only needs the
    # control mechanism and reset policy, not an unexplained packet-field inventory.
    guides[542]['rows']=[r for r in guides[542]['rows'] if not r[0].startswith('Request/Response')]
    for n in [176,177,178,179,180,218,219,279,280,442,443,444,445,446,447,448,449,450]:
        guides[n]=reuse('base',n)
    # Namespace command structures retain a shared home, but the referenced NVM
    # payload has its own detailed table below.
    guides[442]['rows'][1]=('Create buffer／CSI／4096 bytes','要求單固定 4096 bytes。Base Figure 448 是共同的部分；用 NVM 命令集時，要看 NVM 那本的 Figure 134，第 512 到第 767 個 byte 是 Placement Handle List，不是保留的。','要求單說的是多大、哪一種格式，不是要寫進去的資料。')
    for n in [442,443,444,445,446,447,448,449,450]:guides[n]=guides[442]
    nvm_guides[134]=reuse('nvm',134,'base-namespace-management')

    field([220,221,222,223],'telemetry','把一份除錯資料完整拿回來',
      '資料很大，要分好幾次讀。重點是確定每次讀的都是同一份。',
      ('LID 07h／08h／LPI', '07h 是主機叫裝置收集的，08h 是裝置自己收集的。', '種類一樣，還是可能是不同次收集的，要看第幾次。'),
      ('CTHID／MCDA／MCDAS', '要不要重新收集；支援的話，還可以說收集到哪個範圍。', '第一次填 1，後面接著讀填 0。每次都填 1，會一直重新收集。'),
      ('THDA1LB–THDA4LB／TCDA1LB–TCDA4LB', '每個範圍的最後一塊是第幾塊，一塊 512 bytes。大的範圍包含小的。', '第一個範圍到 65，就是 65 塊，不含開頭那一塊（我算的：33,280 bytes）。'),
      ('THDGN／TCDGN／TCDA', '這是第幾次收集的，還有裝置自己收集的有沒有準備好。', '讀到一半，次數從 7 變成 8，前面讀的就不能用了，要重來。'),
      ('THS／TCS／RID／IEEE OUI', '資料說的是控制器還是整顆、為什麼收集、是哪一家的。', '內容是廠商自己的格式，看不懂是正常的。'),
      ('LPA／ETDAS／Area 4', '第四個範圍，要裝置支援，主機也要說看得懂。', '開頭有它的格子，不代表真的有。'),
      ('LPO／NUMD／512-byte blocks', '從哪裡開始、讀多少。用 bytes 算位置，第幾塊就乘 512。', '從第 66 塊讀 2 塊：位置填 33792，長度填 255（256 個 4 bytes，少寫 1）。'))

    def nf(numbers,key,title,relation,*rows):
        g=dict(id='adminio-nvm-'+key,title=title,relation=relation,rows=list(rows))
        for n in numbers:nvm_guides[n]=g
    nf([44,45,46,47,48],'dsm','主機告訴裝置：這些資料會怎麼用',
      '可以一次說好幾段。有些是提示，有些是「這一段不要了」。',
      ('DPTR／NR bits 7:0', '清單放在哪裡、有幾段（少寫 1），每段的說明 16 bytes。', '2 段就填 1，清單是 32 bytes。'),
      ('AD bit 2／IDW bit 1／IDR bit 0', '這些不要了，可以還給裝置；會整段一起寫；會整段一起讀。', '整格填 4 是「不要了」，不是 4 個 block。'),
      ('CATTR bytes 3:0／LLB bytes 7:4／SLBA bytes 15:8', '會怎麼用、有幾個 block（寫多少就是多少）、從哪裡開始。', '從 200 開始、8 個，就是 200 到 207。'),
      ('CASZE bits 31:24／WPREP bit 10', '一次大概讀寫幾個 block（0 是沒有說）、最近會不會寫。', '說一次 8 個，這一段還是可以有 100 個。'),
      ('SWR bit 9／SRR bit 8', '會照順序寫、會照順序讀。', '這只是提示，不會馬上開始讀。'),
      ('AL bits 5:4', '可以慢多少：0 沒有說、1 慢一點沒關係、2 一般、3 越快越好。', '3 不是 3 微秒。'),
      ('AF bits 3:0', '多常用：0 沒有說、1 一般、2 很少讀寫、3 常讀少寫、4 少讀常寫、5 常讀常寫。', '填 3，不會讓這一段變成只能讀。'),
      ('DMRL／DMRSL／DMSL／NVMDSMSV', '最多幾段、一段最多多長、總共最多多長；最後一個說超過時怎麼辦。', '最後一個是 0，超過就回錯誤。是 1，沒超過的部分照做，超過的不處理，也不會因為這樣回錯誤。'))
    nf([81,82,83,84,85,86,87,88],'zeroes','把一段清成 0，不用真的傳一堆 0',
      '只說從哪裡開始、清幾個。也可以要求整個 namespace 一起清，不過要裝置支援。',
      ('SLBA／NLB／NSZ／NSZS', '從哪裡開始、幾個（少寫 1）、是不是整個都清、裝置會不會。', '裝置不會的話，可能只清你寫的那一段。'),
      ('DEAC bit 25／NSZ bit 23／DLFEAT', '順便把空間還給裝置、整個都清、還回去的讀起來是不是 0。要整個清，就要一起要求還給裝置，而且還回去的讀起來要是 0。', '只要求整個清，沒有要求還給裝置，會回 Invalid Field in Command。'),
      ('LR／FUA／PRINFO／STC', '不用重試太久、確定寫進去才回答、保護資訊的設定。這個命令不檢查標籤，所以檢查的 bit 都要填 0。', '讀取命令填的檢查，不能照抄過來。'),
      ('CETYPE／CEV／DTYPE／DSPEC', '有沒有用擴充功能、放在哪一類資料旁邊。沒有用就是保留的。', '不能拿來放自己的編號。'),
      ('LBTU／LBTL／LBAT／LBATM', '有保護資訊時，要寫進去的標籤。沒有打開保護，就不看。', '這是標籤，不是位置。'),
      ('LBACZ／Successful Completion', '成功之後，1 是整個都清了，0 是只有你寫的那一段。失敗的話，可能清了一部分。', '1 不是只清 1 個。'),
      ('WZSL／WZDSL／NVMWZSV', '一次最多清多少；順便還給裝置時，可以有另一個上限。最後一個說這是規定還是建議。要求整個清，就不看這兩個上限。', '是 0，超過就回錯誤。是 1，超過只是會比較慢。'))
    nf([90],'nvm-notices','NVM 命令集自己的三種通知',
      '通知只說發生了哪一種事，要再去讀紀錄才知道細節。',
      ('AEI=00h／09h', '接上的 namespace 有變、已建立的 namespace 有變。用掉的空間變了，不會通知。', '一直寫資料，用掉的空間變多，這是正常的，沒有通知。'),
      ('AEI=05h', '有些 block 可能讀不回來了，去讀那份紀錄看是哪些。', '5 是事件的編號，不是第 5 個 block。'),
      ('AEI=0Ah', '讀寫速度的上限有變，去讀那份紀錄看新的上限。', '0Ah 是事件的編號，不是新的速度。'))

    nf(list(range(32,43)),'copy','裝置自己把資料從一個地方複製到另一個地方',
      '命令寫要放到哪裡，清單寫從哪些地方來。資料不用先傳回主機。',
      ('DESFMT／NR／DPTR', '清單用哪一種格式、有幾段（少寫 1）、放在哪裡。格式 0 和 2 每段 32 bytes，1 和 3 每段 40 bytes。', '2 段、格式 0：填 1，清單 64 bytes。'),
      ('DESFMT／SNSID／PI 格式', '格式 0、1 只能在同一個 namespace 裡複製；2、3 可以從別的 namespace 來，但主機要先打開。0、2 配短的檢查碼，1、3 配長的。', '裝置會格式 2，主機沒有先打開，會回 Invalid Field in Command。'),
      ('SLBA／NLB／SDLBA', '每一段從哪裡來、幾個（少寫 1）、放到哪裡。放的時候會一段接一段。', '4 個和 6 個，放到 1000：第一段在 1000 到 1003，第二段在 1004 到 1009。'),
      ('MSSRL／MCL／MSRC', '一段最多多長、全部最多多長、最多幾段（少寫 1）。', '每段都沒超過，加起來也要看。'),
      ('FCO／NVMAFC／DNR', '只准用快的方法、整顆的複製都是快的、要不要再試。快的方法不行，就回 Fast Copy Not Possible。', '「快的」是預期不會比主機自己讀再寫還慢，不保證每次都比較快。最後一個是 0，可以再試。'),
      ('PRINFOR／PRINFOW／PRACT', '讀的時候、寫的時候，保護資訊怎麼處理。格式 0、1 而且有保護時，兩邊的 PRACT 要一樣。', '一邊 0、一邊 1，會回 Invalid Field in Command。'),
      ('跨 namespace 的 data／metadata／PI 相容性', '兩邊一個 block 的資料要一樣大。metadata 通常也要一樣大，只有全部都是保護資訊、而且是加上或拿掉它，才可以不同。保護資訊的種類和格式也要一樣，加上或拿掉的時候除外。', '從 4096 bytes 的，不能複製到 512 bytes 的。'),
      ('STCR／STCW／LBST／ILBRT／EILBRT／LBAT／LBATM', '讀的時候檢查標籤、寫的時候放新的標籤，是兩組。', '換了位置，跟位置有關的標籤也要換，不能照抄原來的。'),
      ('LR／FUA／CETYPE／CEV／DTYPE／DSPEC', '都是說寫入那一半：不用重試太久、確定寫進去才回答、擴充功能、放在哪一類旁邊。', '確定寫進去，不代表會排在別的命令前面。'),
      ('NVMCSA／原子單位和邊界', '裝置支援的話，複製的寫入算成一整筆寫入，照「不被切開」的規則。太長一樣會被切開。', '一共 12 個、最多 8 個不被切開，可能分成 8 個和 4 個。'),
      ('失敗 CQE DW0／部分完成', '失敗時會寫第一個沒有成功的是哪一段。後面的可能也複製了。', '寫 3，表示第 0、1、2 段成功。第 5 段也可能已經複製過去了。'))
