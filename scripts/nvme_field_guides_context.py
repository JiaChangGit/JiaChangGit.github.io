"""Only the required branch of a large referenced structure is taught here."""
OVERRIDES = {}


def context(reports, source, numbers, key, title, relation, *rows):
    for report in reports:
        value = dict(id=source+'-'+key, title=title, relation=relation, rows=list(rows))
        for number in numbers:
            OVERRIDES[(report, source, number)] = value


context(['base-device-self-test'], 'base', [176,177,178,179,180], 'selftest-request', '送出自我測試，裝置會接受嗎',
     '先看是不是已經有測試在做。有的裝置只看這一個控制器，有的看整顆，由 DSTO.SDSO 決定。再看你要做哪一種、測誰。',
     ('STC bits 3:0／DSTP', '1 是短測試、2 是長測試、3 是 Host-Initiated Refresh、E 是廠商自己的、F 是停掉。DSTP 只有廠商的測試會用到，其他時候保留。', '做短測試時，DSTP 不是「要測幾次」。'),
     ('已有作業 + STC=1h／2h／3h', '新的會被拒絕，回答「已經有測試在做」，也不會排隊等。', '長測試做到一半，再送短測試。被拒絕的是短的，長的還在做，也不表示它找到問題。'),
     ('已有作業 + STC=Fh', '先停掉、寫一筆結果、更新目前的狀態，然後才回答成功。', '「成功」是停掉成功，不是測試通過。'),
     ('沒有作業 + STC=1h／2h／3h 或 Fh', '檢查你填的內容，沒問題就開始。送停掉的話，會成功，但是什麼都不記。廠商自己的測試由廠商決定。', '沒有測試時送停掉，不會多出一筆失敗的紀錄。'),
     ('NSID=0h／單一 NSID／FFFFFFFFh', '0 是只測控制器，填一個編號是加上那個 namespace，全部是 F 是加上開始時這個控制器用得到的每一個。做 Refresh 時不看這一格。', '編號根本不可能有，回 Invalid Namespace or Format。編號可以有、但沒有接上，回 Invalid Field in Command。'))
context(['base-device-self-test'], 'base', [700,701], 'selftest-interactions', '測試做到一半，有人來格式化',
     '前一張圖是「測試可以怎麼分段」的例子，每家可以不同。後一張表說，格式化會不會讓測試停下來。',
     ('segment／test performed／failure criteria／SEGN', '第幾段、測什麼、怎樣算失敗；SEGN 是失敗在第幾段。', '在第 2 段失敗，要知道廠商第 2 段測什麼，才知道是哪裡有問題。'),
     ('SES=000b → FNS；SES=001b／010b → SENS', '格式化沒有要求清除，看 FNS；有要求清除，看 SENS。那個 bit 是 1，測試就一定會停。', '兩個只看其中一個，不用兩個都是 1。'),
     ('單一 Format NSID／單一測試 NSID', '上面那個 bit 是 0 的時候，兩邊是同一個 namespace，測試就會停。', '格式化 7 號、測試也是 7 號，會停。格式化 8 號，就不在「一定要停」裡面。'),
     ('FFFFFFFFh／Optional', '格式化全部，測試一定會停。只格式化一個，但是測試是測全部，有些情況停不停都可以。', 'Optional 是「可以停，也可以不停」。'))


context(['base-device-self-test'], 'base', [338], 'selftest-capability', '做測試之前先看這三個',
     '控制器的自我介紹很長，做自我測試只要看這幾格。',
     ('OACS.DSTS', '支不支援自我測試。', '規格裡有這個命令，不代表你的裝置有。'),
     ('DSTO.SDSO', '是不是整顆同時只能做一個測試。', '有兩個控制器，也可能只能有一個在測。'),
     ('EDSTT', '長測試大概要多久，單位是分鐘。', '寫 10 是大概 10 分鐘，不是做了 10%，也不保證 10 分鐘後會通過。'))
context(['base-device-self-test'], 'nvm', [111], 'selftest-flba', '哪一個 block 出錯了',
     '這一格是 NVM 命令集補充的，要和 Base Figure 219 的同一筆結果一起看。',
     ('VDINFO 的 FLBA Valid → FLBA bytes 23:16', '先看這一格能不能看，再看是第幾個 block。', '寫著 123，但是前面說不能看，就不要用它。能看的話，也只是其中一個壞掉的。'),
     ('NSID／LBA format／FLBA', '哪個 namespace、一個 block 多大、第幾個。', '一個 4096 bytes，第 123 個就從第 503,808 個 byte 開始（我算的例子）。這不是晶片上的位置。'))
context(['base-namespace-management'], 'base', [36], 'command-set-selection', '用哪一套命令集',
     '控制器說支援哪些，主機在啟用前選好，建立 namespace 時再說這一個用哪一套。',
     ('CAP.CSS／CC.CSS／Create CSI', '支援哪些、選了哪一種、這個 namespace 用哪一套。', '建立時填 0 是 NVM 命令集，CC.CSS 填 000b 選的也是它。其他的數字兩邊編法不同，不能照抄。'))
context(['base-namespace-management'], 'base', [139], 'controller-list', '要接到哪些控制器，寫成一張清單',
     '命令裡寫 namespace 的編號，清單裡寫控制器的編號，不要填反。',
     ('NUMCIDS／Controller Identifier entries', '有幾個，後面一個一個列。', '命令寫 7，清單寫 2 個：3 和 5。意思是把 7 號 namespace 接到 3 號和 5 號控制器。'),
     ('4096-byte 結構／DPTR／page boundary', '清單固定是 4096 bytes，要準備一整份，也要照規定對齊。', 'DPTR 填的是清單放在哪裡，不是控制器的編號。'))
context(['base-namespace-management'], 'base', [338], 'namespace-capability', '建立之前先看能力',
     '能不能建立、能不能恢復成出廠、最多可以接幾個，都要先問。',
     ('OACS.NMS／RDNCS', '能不能建立和接上，還有能不能恢復成出廠的安排。', '可以建立，不代表可以恢復。'),
     ('MAXDNA／MAXCNA', '整個 domain 一共可以接幾次，還有一個控制器最多接幾個。兩個都要看，寫 0 是沒有說上限。', '空間還有很多，但是個數到了上限，一樣接不上。'))
context(['base-namespace-management'], 'base', [155,474], 'namespace-notices', 'namespace 變了，怎麼知道',
     '先打開通知。收到之後要自己再問一次，通知不會說新的內容是什麼。',
     ('NAN bit 8／Attached Namespace Attribute Changed', '已經接上的 namespace 有變，要不要通知。', '收到通知，再去讀清單，看是哪一個變了。'),
     ('ANSAN bit 19／Allocated Namespace Attribute Changed', '已經建立的 namespace 有變，要不要通知，不管有沒有接上。', '剛建立、還沒接上的，要用 CNS 10h 才看得到。用 CNS 02h 只看得到接上的。'))
context(['base-boot-partitions'], 'base', [36,338], 'boot-capability', '有開機分割區，不代表每一種功能都有',
     '有沒有開機分割區、能不能用紀錄讀、可以用哪一種鎖，是三件事，要分開查。',
     ('CAP.BPS／LID 15h 的 LSUPP', '有沒有開機分割區，還有能不能用 LID 15h 這份紀錄來讀。', '前一個是 1，後一個還是可能沒有。'),
     ('BPCAP', '支援哪一種鎖的管法：一般設定，或是 RPMB。', '兩種都支援時，要先看現在是誰在管，不是兩邊都送一次解鎖。'),
     ('CTRATT.MDS／分割區共享關係', '裝置分成好幾個 domain，而且分割區由好幾個控制器共用，就不能用「鎖到斷電」。', '不能用的只有那一種鎖，要讀還是可以讀。'))
context(['base-telemetry'], 'base', [338,491], 'telemetry-capability', '第四個範圍要兩邊都說可以',
     '除錯資料的第四個範圍是後來才加的。裝置要支援，主機也要說看得懂，才會用到。',
     ('LPA：Telemetry 支援／DA4S', '有沒有除錯資料，還有有沒有第四個範圍。', '讀得到紀錄，不代表有第四個範圍。'),
     ('Host Behavior Support.ETDAS', '主機說：我看得懂第四個範圍。', '主機沒有先說，就不能照第四個範圍的大小去讀。'))
context(['base-telemetry'], 'base', [151,152,155,474], 'telemetry-notice', '裝置怎麼告訴你有新的除錯資料',
     '主機先放一個「有事再回答」的命令。裝置有新資料時，它才會回來，告訴你去讀哪份紀錄。',
     ('FID 0Bh.TLN bit 10／TCDA 0→1', '要不要在資料從沒有變成有的時候通知。', '沒有打開通知，不代表沒有資料，還是可以自己去看。'),
     ('AET／AEI／LID／EVNTSP', '哪一類、哪一件事、去讀哪份紀錄、補充資料。', '看到 LID 是 08h，就去讀那份紀錄，資料不在通知裡面。'))
context(['base-sanitize'], 'base', [338], 'sanitize-capability', '裝置會哪幾種清除方法',
     '每個 bit 說一件事：會不會這種方法、能不能不要還給裝置、能不能回報達到 Purge。',
     ('CES／BES／OWS', '會不會丟掉金鑰、會不會抹掉、會不會覆寫。', '只有其中一個是 1，就只能用那一種。'),
     ('NDI／NODMMAS → NDAS／NODRM／估計時間', '前面說裝置能不能「清完不還」、這樣做要不要多動一次媒體；後面是主機的要求，和做不到時怎麼辦。', '要求清完不還，但裝置做不到，就看 NODRM 決定要拒絕，還是照做但給警告。需要多動一次媒體的話，要看另外的估計時間。'),
     ('SPRRS／PREQ', '支不支援「回報有沒有達到 Purge」，還有主機要不要這樣要求。', '要求了卻沒有達到，就要算失敗。命令被接受，不代表已經達到。'))
context(['base-sanitize'], 'base', [311], 'reservation-notification', '「保留」有變化的通知，是另一份紀錄',
     '清除可能會影響別台主機的保留。那份紀錄說的是保留，清到哪裡要看 LID 81h。',
     ('Log Page Count／Notification Type／NSID', '第幾則、哪一種變化、哪一個 namespace。', '編號寫 7，是 7 號的保留有變，不是清了 7%。'))
context(['base-sanitize'], 'base', [312], 'sanitize-status', '清除的紀錄，怎麼一格一格看',
     '先看說的是誰，再看結果，然後看哪些格子可以用，最後才看數字。',
     ('SSTAT.SOS／SPROG', '結果有幾種：沒做過、成功、做到一半、失敗、成功但是空間被還給裝置了。後面是進度。', '「做到一半」也可能是停在檢查，或是檢查完在整理空間，不一定還在清。'),
     ('SSTAT.OPC／GDE／NDE／MVCNCLD／PRGD', '覆寫了幾次、整顆有沒有再寫過資料、這個 namespace 有沒有再寫過、檢查有沒有被取消、有沒有達到 Purge。', '覆寫次數做完了，也要看結果，後面可能還有事。'),
     ('SCDW10', '當初下的命令原樣留著，可以對照用了哪一種方法和選項。', '不是用覆寫的話，「覆寫了幾次」就不用看。'),
     ('ETO／ETBE／ETCE／ETODMM／ETBENMM／ETCENMM／ETPVDS', '各種方法大概要幾秒。清完不還給裝置的，有另外的時間；檢查完整理空間，也有一個。覆寫的是以 16 次來算。', '全部是 F，是沒有說，不是要等一百多年。'),
     ('SSI.SANS／FAILS／VERS', '現在在哪一個狀態、失敗的時候是在哪一個狀態、有沒有支援檢查。', '現在是「失敗」，失敗發生在「清除中」，兩格不同是正常的。'),
     ('MNSOIP／STNSID', '最多可以同時清幾個 namespace，還有這份紀錄說的是誰。', '寫 4，不是現在有 4 個在清。問整顆的時候，後一格是 0。'))
context(['base-sanitize'], 'base', [451,452,453,454,492], 'sanitize-options', '下清除命令時的選項',
     '先選方法，再看其他選項有沒有用。只清一個 namespace 的命令，選項比較少，不能照抄。',
     ('SANACT／AUSE', '用什麼方法，還有失敗之後可不可以直接離開。', '方法一樣，後面這個選得不同，失敗之後能做的事就不同。'),
     ('OWPASS bits 7:4／OIPBP／OVRPAT', '寫幾次（0 是 16 次）、每次要不要反過來、寫什麼。', '寫 2 次、每次反過來、內容是 0。第一次全部寫 1，第二次才是 0，最後一次一定是你指定的。'),
     ('PREQ／SPRRS', '要求回報有沒有達到 Purge，還有裝置支不支援。不支援的話，這個 bit 保留。', '沒有達到就要算失敗，不能只看讀起來是 0。'),
     ('NDAS／SANICAP.NDI／FID 17h.NODRM', '要求清完不還、裝置做不到、做不到時怎麼辦。三個要一起看。', 'NODRM 是 0，直接拒絕（Invalid Field in Command）。是 1，照做，成功時 SOS 是 100b，告訴你空間還是被還了。裝置做得到的話，NODRM 就沒有影響。'),
     ('EMVS／GDE／後續狀態', '要求清完停下來檢查；後面兩個是結果。', '要求了，不代表現在已經停在檢查，要看 SANS。'),
     ('PMR enabled／pending firmware activation／controller suspended', '有這些情況，清整顆就不能開始，每一種有自己的錯誤。', '持久記憶區要先關掉。韌體在等重設的話，要先看它要的是哪一種重設。'))

context(['base-sanitize'], 'base', [772,773,775,777], 'sanitize-entry-failure', '開始清除，和失敗之後',
     '圖上的線都有代號，要對照表看。回到「閒著」，不一定是清除成功。',
     ('A1／B1：Idle → Processing', '走嚴格的路，或走寬鬆的路，看 AUSE。開始的時候，進度和「檢查被取消」都歸零。', '上次做到 80%，這次還是從 0 開始。'),
     ('A2：Restricted Failure → Restricted Processing', '嚴格的路失敗了，只能用嚴格的方式再清一次。', '想直接離開，會回 Sanitize Failed，或 Sanitize Namespace Failed。改成寬鬆的也不行。'),
     ('A3／B2：Unrestricted Failure → Processing', '寬鬆的路失敗了，可以選嚴格的或寬鬆的，再清一次。', '選哪一條，都是重新開始，不是上次成功了。'),
     ('E：Unrestricted Failure → Idle', '也可以直接離開，回到「閒著」。', '命令成功，是離開成功。清除成不成功，要看 SOS。'))
context(['base-sanitize'], 'base', [774,776], 'sanitize-processing-exit', '清完之後，往哪裡走',
     '成功的走法，嚴格和寬鬆一樣。失敗了，才分成兩邊。',
     ('C1／C2 → Idle', '沒有要求檢查，清完就結束。有要求檢查、但是被取消了，要等空間也還給裝置，才算結束。', '檢查被取消，不是馬上就結束。'),
     ('F1／F2 → Media Verification', '有要求檢查，而且沒有被取消，才會停下來。', '兩個條件都要成立，只看當初有沒有要求是不夠的。'),
     ('D1／D2 → Failure；SSI.FAILS', '清除失敗，看當初走哪條路，就到哪一種失敗。FAILS 會寫 1 或 3，表示是在清除中失敗的。', '現在是「失敗」，FAILS 寫的是「在哪裡失敗」，兩個意思不同。'),
     ('GDE／NDE／SANS／事件通知', '成功之後，更新紀錄，也發通知。清整顆和清一個 namespace，更新的地方不同。', '清了 1 號，不會連 2 號的紀錄也一起更新。'))
context(['base-sanitize'], 'base', [778,779], 'sanitize-verification-exit', '檢查完，還有最後一步',
     '停下來檢查時，主機可以照規定去讀。離開之後，裝置還要整理空間，這一步做完才真的結束。',
     ('G：Media Verification → Post-Verification Deallocation', '主機叫它離開、某些重設、或是裝置的組成變了沒辦法再檢查，都會離開。', '只清一個 namespace 時，要看被重設的控制器有沒有接著它，不是任何重設都算。'),
     ('SPROG／MVCNCLD', '進入最後一步時，進度會歸零。如果是因為重設或組成改變而離開，還會記下「檢查被取消」。', '進度變回 0，是換到下一步，不是倒退。'),
     ('H → Idle', '這個目標的空間全部還給裝置，才回到「閒著」。', '叫它離開檢查，回答成功，還要再等這一步做完。'),
     ('I1／I2 → Failure', '最後一步失敗，也看當初走哪條路，到哪一種失敗。', '當初走嚴格的，這時候也只能照嚴格的規定做。'))

context(['base-namespace-management'], 'nvm', [123,127,134], 'namespace-payload', '建立 namespace 的要求單，一格一格看',
     '要填的在 Figure 134，每一格是什麼意思在 Figure 123，保護資訊的選擇在 Figure 127。三張要對照看，但只送一份要求單。',
     ('NSZE／NCAP／FLBAS／NSFEAT.THINP', '多大、最多用多少、哪一種格式，還有能不能大小和容量不同。現在用了多少（NUSE）不用填。', '填 250，4 KiB 的格式是 1000 KiB。換成 512 bytes 的格式，就只剩 125 KiB。'),
     ('DPS／LBAFEE／LBSTM／Storage Tag Masking Level', '哪一種保護、主機有沒有說看得懂新格式、標籤要看哪幾個 bit、裝置准許到什麼程度。', '用比較長的檢查碼，或最短的檢查碼但有 Storage Tag，主機卻沒有先說看得懂，會回 Invalid Namespace or Format。標籤的 bit 填得不合規定，是 Invalid Field in Command。'),
     ('NMIC／ANAGRPID／NVMSETID／ENDGID', '能不能給好幾個控制器用，還有放在哪一組。後面三個填 0，是讓裝置決定；但只填 NVMSETID、ENDGID 卻留 0，命令會被中止。', 'ENDGID 也決定要看哪一群有沒有打開 FDP。打開的話，就不能用 NVM Set。'),
     ('NPHNDLS／Placement Handle List', '要用幾個放置編號，每一個對到裝置的哪一個。不能超過裝置有的，也不能超過 128，而且不能重複。', '裝置有 4 個，編號是 0 到 3。填 1 和 3 可以；填 1 和 1 重複了；填 1 和 4 超出範圍。還要看有沒有被別人占用。'),
     ('NPHNDLS=0／控制器選定的 RUH', '填 0 是讓裝置選。它會選一個別人沒有指定的，之後填 0 的 namespace 都一起用那一個。', '填 0 不是不用。後來的人自己指定時，也不能搶那一個。'),
     ('共享 RUH／Format Index／Reserved', '共用同一個的 namespace，格式要一樣。沒有打開 FDP 時，這幾格是保留的，要填 0。', '第一個用格式 2，第二個想用格式 3 又要共用，會回 Invalid Format。'))
context(['base-namespace-management'], 'nvm', [132,133], 'namespace-granularity', '做成多大比較不浪費',
     '裝置會說它喜歡的倍數。先找到你的格式要看哪一筆，再把大小換成 bytes 來比。',
     ('NGA.GDM／ND／Format Index', '全部格式共用一筆，還是每種格式各一筆；一共有幾筆（少寫 1）；你用第幾種格式。', '各有一筆、一共 4 筆，編號 0 到 3。用格式 2，就看編號 2 那一筆，不是挑最大的。'),
     ('LBAFEE／16 或 64 個描述子', '主機說看得懂新格式，最多 64 筆；沒有說，最多 16 筆。', '後面沒有用到的不要看，照前面寫的筆數就好。'),
     ('NSG／NCG／0h', '建議的大小和建議的容量，都是 bytes。寫 0 是沒有說。', '1000 個 4 KiB 的 block 是 4000 KiB，不是 1 MiB 的倍數。這只是建議，不會只因為這樣就失敗。'))

context(['base-hmb-emulation'], 'base', [338], 'hmb-capability', '要借多少記憶體給裝置',
     '裝置會說希望借多少、最少要多少、一段至少多大、最多幾段。',
     ('HMPRE／HMMIN', '希望借多少、最少要多少，固定用 4 KiB 來算。真正借的時候，是用你選的頁大小算。', '寫 64 是 256 KiB。頁大小是 8 KiB 的話，要填 32。'),
     ('HMMINDS／HMMAXD', '一段至少多大、最多幾段。', '加起來夠了，但是切得太碎，還是可能不行。'),
     ('CTRATT.HMBR／HMNARE／HMNAR', '能不能要求「省電的時候不要碰」、有沒有這樣要求、現在是不是正在不能碰。', '可以要求，不代表現在就不能碰。主機自己送的管理命令是例外，還是可以碰。'),
     ('AVSCC.VSCF／ICSVSCC.SNVSCF', '廠商自己的管理命令、自己的讀寫命令，是不是照規格的格式。這和借記憶體無關，是這一篇的另一個主題。', '管理命令照格式，不代表讀寫命令也是。'))
context(['base-power-features'], 'base', [338], 'power-capability', '省電和溫度，先看裝置會什麼',
     '有幾種省電狀態、會不會自己省電、可不可以設定放慢的溫度。',
     ('NPSS／APSTA', '有幾種（少寫 1），會不會自動省電。', '寫 3 是有 4 種，第 0 到第 3。哪幾種不能讀寫，要再看每一種的說明。'),
     ('HCTMA／MNTMT／MXTMT', '能不能設定放慢的溫度，最低和最高可以設多少，單位是 K。', '設定之前，先看有沒有在這個範圍內。'),
     ('WCTEMP／溫度事件門檻', '裝置自己覺得太熱的溫度，和主機設定的溫度，是兩回事。', '不能直接把前一個拿去當放慢的溫度。'),
     ('RTD3E／RTD3R', '完全斷電前要多久、再打開要多久。', '這是整顆斷電，不是 NVMe 的第 3 種省電狀態。'))
context(['base-admin-fw-logs'], 'base', [338], 'firmware-capability', '換韌體之前先看能力',
     '有幾格可以放、第一格能不能蓋掉、一段要多大、要不要重設。',
     ('FR／FRMW.NOFS／FFSRO／FAWR', '現在的版本、有幾格、第一格是不是只能讀、可不可以不用重設就換。', '有好幾格，第一格也可能不能動。'),
     ('FWUG／MDTS／MTFA', '一段要是多大的倍數、一次最多傳多少、換的時候最久要停多久。', '最後一個是時間，和一段多大沒有關係。'),
     ('MDS／DID／SMUD／MPTFAWR', '裝置有沒有分成好幾個 domain、這是哪一個、會不會發現有人同時更新、還有一個和換韌體時間有關的能力。', '分成好幾個 domain 時，一邊換好了，另一邊不一定也換了。'))
context(['base-admin-fw-logs'], 'base', [155,474], 'firmware-notice', '裝置開始換韌體時的通知',
     '打開之後，裝置開始換就會通知。換好了沒，要再去看韌體那份紀錄。',
     ('FAN bit 9／Firmware Activation Starting', '要不要收到「開始換韌體」的通知。', '收到是「開始」，不是「換好了」。'))
context(['base-admin-fw-logs'], 'base', [347,348], 'firmware-uuid', '用清單的第幾個，選廠商的哪一套定義',
     '識別碼很長，所以先列成清單，命令裡只要寫第幾個。',
     ('UIDX／UUID List Entry／IDASSOC／UUID', '第幾個、那一項、它和誰有關、識別碼本身。', '填 2 是用第 2 個，不是識別碼等於 2。'))
context(['base-boot-partitions'], 'base', [187,188,189,190,191,192,193], 'boot-update-fields', '更新開機分割區，借用換韌體的命令',
     '和換韌體一樣，先一段一段傳，再下另一個命令說要做什麼。',
     ('DPTR／NUMD／OFST', '這一段在主機的哪裡、有多長、是整份的第幾個位置。', '傳 4096 bytes 填 1023，下一段的位置加 1024。'),
     ('CA=110b／BPID', '把傳過來的內容寫進 0 號或 1 號。鎖著的話寫不進去，內容和順序也要對。', '傳過去成功，不代表已經寫進分割區。'),
     ('CA=111b／BPID／ABPID', '選開機要用哪一塊，是另一個動作。', '先寫 1 號，讀回來比對沒有錯，再選 1 號。選好了沒，看 ABPID。'),
     ('MUD／命令專屬狀態', '有沒有和別人撞在一起，還有失敗的原因。', '鎖著不能寫、檔案不對、兩段重疊，三種錯誤要改的地方都不同。'))
context(['base-sanitize'], 'base', [151,152,156], 'sanitize-events', '清除有進展時的通知',
     '通知只說發生了哪一種事，細節要去讀清除的紀錄。',
     ('AET／AEI／LID／EVNTSP', '哪一類、哪一件事、讀哪份紀錄、說的是誰。', '通知本身寫「成功」，是通知送到了，不是清除成功。'),
     ('Operation Completed／Unexpected Deallocation／Entered Media Verification', '做完了、空間不小心被還了、停下來等檢查。', '最後一種還沒結束，檢查完要叫它繼續。'))
context(['nvm-command-set-1.3'], 'base', [338], 'nvm-capability', '用命令之前先看這幾格',
     '有些能力寫在共同的自我介紹，有些寫在命令集自己的那一份，兩份都要看。',
     ('ONCS', '每個 bit 說一種選用的命令支不支援。', '支援 Compare，不代表支援 Copy。'),
     ('MDTS／CAP.MPSMIN', '一次最多可以傳多少，用最小的記憶體頁來算，寫的是 2 的幾次方。', '寫 5，最小頁是 4096 bytes，就是 4096 乘 32，等於 128 KiB（我算的例子）。'),
     ('CTRATT／SANICAP', '控制器有哪些特性，還有會哪幾種清除方法。', '會抹掉，不代表會丟掉金鑰，要看各自的 bit。'))

context(['base-sanitize'], 'base', [770], 'sanitize-targets', '清整顆，和清一個 namespace，差在哪裡',
     '把每個 namespace 都清一次，還是不等於清整顆，因為有些地方只有清整顆才會清到。',
     ('已配置與已解除配置的媒體', '現在在用的，和以前用過、已經還回去的，都要清。', '刪掉的檔案，資料可能還在晶片上，也算在裡面。'),
     ('volatile／non-volatile caches／其他內部 buffers', '快取和裝置裡的暫存也要清。清一個 namespace 時，只清和它有關的。', '還沒寫到晶片的資料，也不能留下。'),
     ('不可寫媒體／不可改寫的 subsystem 資訊', '不能寫、但是有放過資料的地方，也要做到拿不回來。序號這種本來就不能改的，不受影響。', '「不能寫」不是可以不清的理由。'),
     ('Features／Log pages', '設定和紀錄裡，可能留下看得出資料的東西，也要處理。清一個 namespace 時，它的附加資料和管理用的名字另有規定。', '只清資料區是不夠的。'),
     ('Boot／HMB／Firmware／security credentials／RPMB', '開機分割區、借來的記憶體、韌體、密碼和金鑰、RPMB，都不會清。', '清完整顆，開機的內容還在。'),
     ('CMB／PMR／NVMe-MI PDA', '清一個 namespace，這三個都不動。清整顆的話，第一個除了 queue 以外都會改（queue 由廠商決定），後面兩個放過的資料會清掉。', '持久記憶區要先關掉，才能開始清整顆。'))
context(['base-sanitize'], 'base', [771], 'sanitize-overwrite-passes', '每一次覆寫，寫的是什麼',
     '看三件事：要不要每次反過來、一共寫幾次、這是第幾次。最後一次一定是你指定的內容。',
     ('OIPBP=0', '每次都寫你指定的，保護資訊每個 byte 都寫 FFh。', '寫幾次，內容都一樣。'),
     ('OIPBP=1／總遍數為偶數', '第一次寫反過來的，保護資訊從 00h 開始，之後每次都反過來。', '指定 0、寫 2 次：先全部是 1，再全部是 0。保護資訊先 00h，再 FFh。'),
     ('OIPBP=1／總遍數為奇數', '第一次就寫你指定的，保護資訊從 FFh 開始，之後每次反過來。', '指定 0、寫 3 次：0、1、0。保護資訊是 FFh、00h、FFh。'),
     ('最後一遍／metadata 中的 PI', '最後一次，資料是你指定的，保護資訊是 FFh。metadata 裡不是保護資訊的部分，照資料的規則。', '資料和保護資訊的規則不同，不能套同一個。'))
