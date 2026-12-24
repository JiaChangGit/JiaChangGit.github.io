"""Keywords of the plain-word reports: abbreviation, full name as the specification writes it, and what it means.

One line each: ABBREVIATION | full name | Chinese explanation | English explanation. The full name is - for a name that is not shortened.
"""
TERMS = {}


def add(lines):
    for row in lines.strip().splitlines():
        short, full, zh, en = (cell.strip() for cell in row.split(' | '))
        if short in TERMS:
            raise ValueError('twice: ' + short)
        TERMS[short] = (full, zh, en)


def definitions(language, extra=None):
    merged = {**TERMS, **(extra or {})}
    if language == 'en':
        return {short: (en if full == '-' else f'{full}: {en}') + '.' for short, (full, zh, en) in merged.items()}
    return {short: (zh if full == '-' else f'{full}。{zh}') + '。' for short, (full, zh, en) in merged.items()}


# Shared by every report
add('''
NVMe | Non-Volatile Memory Express | 主機和 SSD 溝通用的標準 | the standard for communication between a host and an SSD
NVM | Non-Volatile Memory | 斷電後內容還在的儲存媒體，例如快閃記憶體 | storage that keeps its contents without power, such as flash
SQ | Submission Queue | 提交佇列，主機把命令放在這裡，等控制器來拿 | the queue in which the host puts commands for the controller
CQ | Completion Queue | 完成佇列，控制器把每個命令的結果放在這裡 | the queue in which the controller puts the result of each command
SQE | Submission Queue Entry | 提交佇列裡的一格，就是一個命令，64 bytes | one entry of a submission queue: one command of 64 bytes
CQE | Completion Queue Entry | 完成佇列裡的一格，說明一個命令的結果 | one entry of a completion queue: the result of one command
NSID | Namespace Identifier | namespace 的編號，命令用它說明要找哪一個 | the number a command uses to select a namespace
LBA | Logical Block Address | 區塊的位址，從 0 開始編號 | the address of a block, counted from zero
LID | Log Page Identifier | 紀錄的編號，讀紀錄時用它指定要哪一份 | the number that selects a log page
FID | Feature Identifier | 設定項目的編號 | the number that selects a feature
CNS | Controller or Namespace Structure | 用 Identify 命令時，說明要哪一種資料 | selects which data an Identify command returns
CDW10 | Command Dword 10 | 命令的第 10 個欄位，每個欄位 4 bytes；從這裡開始，內容依命令而不同 | field 10 of a command, 4 bytes long; from here on the contents depend on the command
CDW11 | Command Dword 11 | 命令的第 11 個欄位，內容依命令而不同 | field 11 of a command; its contents depend on the command
CDW12 | Command Dword 12 | 命令的第 12 個欄位，內容依命令而不同 | field 12 of a command; its contents depend on the command
CDW13 | Command Dword 13 | 命令的第 13 個欄位，內容依命令而不同 | field 13 of a command; its contents depend on the command
CDW14 | Command Dword 14 | 命令的第 14 個欄位，內容依命令而不同 | field 14 of a command; its contents depend on the command
CDW15 | Command Dword 15 | 命令的第 15 個欄位，內容依命令而不同 | field 15 of a command; its contents depend on the command
DW0 | Dword 0 | 完成項目的第一個欄位，有些命令用它帶回少量結果 | the first field of a completion entry, used by some commands to return a small result
SEL | Select | 用 Get Features 時，選擇要讀目前的值、預設值、存起來的值，還是支援的能力 | chooses whether Get Features returns the current, default, or saved value or the supported capabilities
RAE | Retain Asynchronous Event | 讀紀錄時要不要保留通知：1 保留，0 表示已經看過了 | whether reading a log keeps the event: one keeps it, zero says that it has been seen
NUMD | Number of Dwords | 要讀多長，以 4 bytes 為單位，從 0 算起 | the length to read in units of 4 bytes, counted from zero
CTRATT | Controller Attributes | Identify Controller 裡的一個欄位，列出控制器有哪些選用能力 | a field of Identify Controller listing optional abilities
OACS | Optional Admin Command Support | Identify Controller 裡的一個欄位，列出支援哪些選用的管理命令 | a field of Identify Controller listing the optional admin commands supported
ONCS | Optional NVM Command Support | Identify Controller 裡的一個欄位，列出支援哪些選用的功能 | a field of Identify Controller listing optional features
SV | Save | 改設定時，要求連斷電後都保留 | asks that a changed setting is kept across power cycles
CHANG | Changeable | 這個設定項目可以改 | the feature can be changed
NSSPEC | NS Specific | 這個設定項目以 namespace 為單位 | the feature is set per namespace
SVBL | Saveable | 這個設定項目可以存起來 | the feature can be saved
LPA | Log Page Attributes | Identify Controller 裡的一個欄位，說明紀錄方面的能力 | a field of Identify Controller describing abilities related to log pages
CAP | Controller Capabilities | 控制器用來說明自己能力的暫存器 | the register in which the controller states its capabilities
CC | Controller Configuration | 主機用來啟用和設定控制器的暫存器 | the register with which the host enables and configures the controller
MPS | Memory Page Size | 主機記憶體的一頁有多大，由主機在 CC 裡設定 | the size of a host memory page, set by the host in CC
CMB | Controller Memory Buffer | 控制器裡的一塊記憶體，主機也能存取 | memory inside the controller that the host can access
HMB | Host Memory Buffer | 主機借給控制器用的記憶體 | host memory lent to the controller
PMR | Persistent Memory Region | 控制器裡的一塊記憶體，斷電後內容還在 | memory inside the controller that keeps its contents without power
RPMB | Replay Protected Memory Block | 需要金鑰才能寫入的一小塊安全空間 | a small secure area that can be written only with a key
''')

# Names that are not shortened
add('''
Host | - | 主機，也就是電腦這一邊，負責送命令 | the computer side, which sends the commands
PCIe | PCI Express | 主機和 SSD 之間的連線 | the link between the host and the SSD
namespace | - | 一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟 | one formatted storage space with its own number; an operating system usually shows it as a disk
NVM Set | - | SSD 裡分開的一組空間，組和組之間互不影響速度，裡面可以放好幾個 namespace | a separate group of storage inside the SSD; groups do not affect each other’s speed, and each may hold several namespaces
Predictable Latency Mode | - | 可預測延遲模式，讓讀寫要花多久比較算得準，以 NVM Set 為單位打開 | the mode in which read and write times are predictable, enabled per NVM Set
Identify Controller | - | 控制器的自我介紹，主機用 Identify 命令讀，上面寫著支援哪些功能 | the controller’s description of itself, read with the Identify command
Identify Namespace | - | 一個 namespace 的說明，例如多大、用什麼格式 | the description of one namespace, such as its size and format
Get Log Page | - | 讀紀錄的命令，用編號說明要哪一份 | the command that reads a log page, selected by number
Set Features | - | 改控制器設定的命令 | the command that changes a setting of the controller
Get Features | - | 把設定讀回來的命令 | the command that reads a setting back
Controller Level Reset | - | 重設一個控制器；裝置不一定斷電 | a reset of one controller, not necessarily with a loss of power
asynchronous event | - | 控制器主動發給主機的通知 | a notice the controller sends on its own
''')

# Boot Partitions
add('''
BPS | Boot Partition Support | CAP 裡的一個 bit，說有沒有開機分割區 | a bit in CAP that says whether Boot Partitions exist
BPINFO | Boot Partition Information | 一個暫存器，說明每塊多大、使用中的是哪一塊、讀取進行到哪裡 | a register with the size, the active partition, and the state of a read
ABPID | Active Boot Partition ID | 使用中的是 0 號還是 1 號 | whether partition 0 or 1 is active
BPSZ | Boot Partition Size | 一塊開機分割區有多大，以 128 KiB 為單位 | the size of a Boot Partition in units of 128 KiB
BRS | Boot Read Status | 讀取的狀態：還沒讀、進行中、成功、錯誤 | the state of a read: none, in progress, success, or error
BPRSEL | Boot Partition Read Select | 一個暫存器，寫下要讀哪一塊、從哪裡開始、讀多長；一寫入就開始搬 | the register that selects partition, start, and length; writing it starts the read
BPID | Boot Partition Identifier | 要讀 0 號還是 1 號 | selects partition 0 or 1
BPROF | Boot Partition Read Offset | 從哪裡開始讀，以 4 KiB 為單位 | where the read starts, in units of 4 KiB
BPRSZ | Boot Partition Read Size | 讀多長，以 4 KiB 為單位 | how much is read, in units of 4 KiB
BPMBL | Boot Partition Memory Buffer Location | 一個暫存器，寫下資料要放到主機記憶體的哪裡 | the register that says where in host memory the data goes
BMBBA | Boot Partition Memory Buffer Base Address | BPMBL 裡的位址欄位，要對齊 4 KiB | the address field in BPMBL, aligned to 4 KiB
CA | Commit Action | Firmware Commit 命令要做的動作，例如換掉一塊、改用哪一塊 | what a Firmware Commit command does, such as replacing a partition or choosing the active one
BP0WPS | Boot Partition 0 Write Protection State | 0 號的鎖現在是什麼狀態 | the state of the lock on partition 0
BP1WPS | Boot Partition 1 Write Protection State | 1 號的鎖現在是什麼狀態 | the state of the lock on partition 1
BPCAP | Boot Partition Capabilities | 說明支援哪一種鎖的管法 | which ways of managing the lock are supported
MDS | Multi-Domain Subsystem | 說明裝置內部是不是分成幾個各有自己狀態的部分 | whether the device consists of parts that each have their own state
''')

# Telemetry
add('''
TS | Telemetry Support | 控制器有沒有快照功能 | whether the controller supports telemetry
DA4S | Data Area 4 Support | 控制器有沒有第四份資料 | whether the controller supports the fourth area
ETDAS | Extended Telemetry Data Area 4 Supported | 主機說自己認得第四份資料 | the host says that it knows the fourth area
CTHID | Create Telemetry Host-Initiated Data | 要求控制器現在就存一份新的快照 | asks the controller to take a new snapshot now
MCDA | Maximum Created Data Area | 最多存到第幾份 | the largest area to create
MCDAS | Maximum Created Data Area Support | 控制器認不認得 MCDA 這個選擇 | whether the controller supports MCDA
THDGN | Telemetry Host-Initiated Data Generation Number | 主機要的那份快照的編號，每存一次加一 | the number of the host’s snapshot, increased with every capture
TCDGN | Telemetry Controller-Initiated Data Generation Number | 控制器自己存的那份快照的編號，每存一次加一 | the number of the controller’s snapshot, increased with every capture
TCDA | Telemetry Controller-Initiated Data Available | 控制器那份快照有新資料的記號 | the mark for new data in the controller’s snapshot
RID | Reason Identifier | 存快照時的狀況代號，由廠商定義 | a vendor-defined code for the situation at capture time
TLN | Telemetry Log Notices | 控制器有新快照時要不要通知主機 | whether the controller notifies the host of a new snapshot
''')

# Sanitize
add('''
GDE | Global Data Erased | 整顆裝置清除之後，還沒有寫入過新資料 | the whole device was sanitized and nothing has been written since
NDE | Namespace Data Erased | 這個 namespace 清除之後，還沒有寫入過新資料 | this namespace was sanitized and nothing has been written since
PDA | Persistent Data Area | 管理介面（NVMe-MI）用來長期存放資料的空間 | an area in which the management interface (NVMe-MI) keeps data
SANACT | Sanitize Action | 要用哪一種方法清除，或是要放棄失敗、結束檢查 | the method to use, or giving up after a failure, or ending the check
AUSE | Allow Unrestricted Sanitize Exit | 失敗之後可不可以放棄：0 不可以（嚴格），1 可以（寬鬆） | whether giving up after a failure is allowed: zero is strict, one is lenient
EMVS | Enter Media Verification State | 清完之後先停下來，讓主機檢查 | stop after erasing so that the host can check
VERS | Verification Support | 清除整顆時，支不支援先檢查 | whether checking is supported for the whole device
NVERS | Namespace Verification Support | 清除一個 namespace 時，支不支援先檢查 | whether checking is supported for one namespace
NDAS | No-Deallocate After Sanitize | 要求清完之後不要把空間標成沒有使用 | asks that the space is not released after the sanitize
NDI | No-Deallocate Inhibited | 控制器做不到 NDAS 的要求 | the controller cannot honor NDAS
NODRM | No-Deallocate Response Mode | 做不到 NDAS 時，要拒絕命令還是照樣清除 | whether the command is rejected or carried out when NDAS cannot be honored
NODMMAS | No-Deallocate Modifies Media After Sanitize | 不釋放空間時，控制器會不會另外修改媒體 | whether the media is additionally modified when the space is kept
PREQ | Purge Required | 一定要清到連實驗室都還原不了的程度 | the data must be erased beyond recovery even in a laboratory
SPRRS | Sanitize Purge Request and Reporting Supported | 控制器支不支援 PREQ | whether the controller supports PREQ
OWPASS | Overwrite Pass Count | 覆寫幾次，填 0 代表 16 次 | the number of overwrite passes; zero means 16
OVRPAT | Overwrite Pattern | 覆寫時要寫入的內容 | the pattern written by an overwrite
OIPBP | Overwrite Invert Pattern Between Passes | 每覆寫一次，內容要不要反相 | whether the pattern is inverted with every pass
SANICAP | Sanitize Capabilities | Identify Controller 裡的一個欄位，列出支援哪些清除方法 | a field of Identify Controller listing the supported methods
SOS | Sanitize Operation Status | 最近一次清除的結果 | the result of the most recent sanitize
SSTAT | Sanitize Status | 狀態紀錄裡放結果和記號的欄位 | the field of the status log with the result and the marks
SSI | Sanitize State Information | 狀態紀錄裡說明目前階段和失敗階段的欄位 | the field of the status log with the current and the failed stage
SANS | Sanitize State | 現在在哪一個階段 | the current stage
FAILS | Failure State | 是在哪一個階段失敗的 | the stage in which the operation failed
SPROG | Sanitize Progress | 目前這個階段做了多少 | how far the current stage has progressed
SCDW10 | Sanitize Command Dword 10 Information | 留著當時命令的選項，之後可以查 | the options of the command, kept for later
MVCNCLD | Media Verification Canceled | 檢查被取消了，例如因為重設 | the check was cancelled, for example by a reset
MNSOIP | Maximum Namespace Sanitize Operations In Progress | 最多可以同時清除幾個 namespace | how many namespaces can be sanitized at the same time
PRCHK | Protection Information Check | 讀寫時要不要比對保護資訊 | whether protection information is checked during a read or write
''')

# Device self-test
add('''
STC | Self-test Code | 要做哪一種檢測，或是要取消 | the kind of test, or a request to abort
DSTS | Device Self-test Supported | OACS 裡的一個 bit，說支不支援自我檢測；檢測結果裡同名的欄位則是 Device Self-test Status | a bit in OACS for self-test support; in a result entry the same letters mean Device Self-test Status
EDSTT | Extended Device Self-test Time | 完整檢測大約要幾分鐘 | the nominal time of the extended test in minutes
DSTO | Device Self-test Options | 說明自我檢測有哪些選項 | the options of the self-test
SDSO | Single Device Self-test Operation | 同時間是整顆裝置只能有一個檢測，還是每個控制器各一個 | whether one test may run in the whole device or one per controller
DSTP | Device Self-test Parameter | 廠商自訂檢測的參數 | the parameter of a vendor-specific test
DSTOS | Device Self-test Operation Status | 現在在做哪一種檢測，0 是沒有 | the test in progress; zero means none
DSTCS | Device Self-test Completion Status | 目前檢測完成的百分比 | the percentage of the current test that is done
RDS1 | Result Data Structure 1 | 最近一次的檢測結果 | the most recent result
DSTC | Self-test Code | 檢測結果裡的欄位，記著當初要求的是哪一種 | the field of a result that keeps the kind of test requested
DSTR | Device Self-test Result | 這次檢測是怎麼結束的 | how the test ended
SEGN | Segment Number | 第一個失敗的是哪一段 | the first segment that failed
NSIDVLD | NSID Valid | namespace 編號那一格能不能用 | whether the namespace number is valid
FVLD | FLBA Valid | 失敗位置那一格能不能用 | whether the failing location is valid
SCTVLD | SCT Valid | 錯誤碼類型那一格能不能用 | whether the status code type is valid
SCVLD | SC Valid | 錯誤碼那一格能不能用 | whether the status code is valid
FLBA | Failing LBA | 其中一個失敗的區塊位址 | the address of one failing block
POH | Power On Hours | 檢測結束時，累計通電了幾小時 | the power-on hours when the test ended
''')

# Host Memory Buffer
add('''
HMPRE | Host Memory Buffer Preferred Size | 控制器想借多少，0 表示不支援 | how much the controller would like; zero means not supported
HMMIN | Host Memory Buffer Minimum Size | 控制器最少要借多少 | how much the controller needs at least
EHM | Enable Host Memory | 1 是借出去，0 是停用 | one lends the memory, zero disables it
HMDL | Host Memory Descriptor List | 清單，寫著借出去的每一段在哪裡、多長 | the list with the place and length of every lent range
HMDLEC | Host Memory Descriptor List Entry Count | 清單有幾項 | the number of items in the list
HSIZE | Host Memory Buffer Size | 總共借了多少，以記憶體頁為單位 | the total size lent, in memory pages
BADD | Buffer Address | 一段從哪裡開始 | where a range starts
BSIZE | Buffer Size | 一段有多長，以記憶體頁為單位 | how long a range is, in memory pages
HMMINDS | Host Memory Buffer Minimum Descriptor Entry Size | 一段至少要多大，控制器才用得上 | the smallest range the controller can use
HMMAXD | Host Memory Maximum Descriptors Entries | 清單最多用到幾項 | the largest number of items used
MR | Memory Return | 1 是還原來那一塊，0 是給新的 | one returns the earlier memory, zero gives new memory
HMNARE | Host Memory Non-operational Access Restriction Enable | 設定：主機讓裝置進入省電狀態後，不要碰借來的記憶體 | the setting that keeps the controller off the lent memory after the host selects a low power state
HMNAR | Host Memory Non-operational Access Restricted | 現況：現在是不是正在限制 | whether the restriction is in effect right now
HMBR | HMB Restrict Non-Operational Power State Access | 控制器支不支援上面這種限制 | whether the controller supports this restriction
RTD3 | Runtime D3 | 主機還在運作，先把裝置的電源關掉 | the device is powered off while the host keeps running
NOPPME | Non-Operational Power State Permissive Mode Enable | 另一項省電設定，和 HMB 的限制無關 | another low-power setting, unrelated to the restriction on HMB
DSTRD | Doorbell Stride | 兩個門鈴之間隔多遠 | the distance between two doorbells
NDT | Number of Dwords in Data Transfer | 廠商命令的資料有幾個 4 bytes | the data length of a vendor command in 4-byte units
NDM | Number of Dwords in Metadata Transfer | 廠商命令的附加資料有幾個 4 bytes | the metadata length of a vendor command in 4-byte units
AVSCC | Admin Vendor Specific Command Configuration | 說明管理類的廠商命令用什麼格式 | describes the format of vendor-specific admin commands
VSCF | Vendor Specific Command Format | AVSCC 裡的一個 bit：是不是照標準格式 | a bit in AVSCC: whether the standard format is used
ICSVSCC | I/O Command Set Vendor Specific Command Configuration | 說明讀寫類的廠商命令用什麼格式 | describes the format of vendor-specific I/O commands
SNVSCF | Same NVM Vendor Specific Command Format | ICSVSCC 裡的一個 bit：是不是照標準格式 | a bit in ICSVSCC: whether the standard format is used
''')

# SQ Associations
add('''
SQA | SQ Associations | 建立提交佇列時，說明它給哪一組用 | naming the group a submission queue serves when it is created
NSETS | NVM Sets | 支不支援把裝置分成幾組 | whether the device can be divided into groups
PLM | Predictable Latency Mode | 可預測延遲模式，讓讀寫時間比較算得準 | the mode in which read and write times are predictable
DTWIN | Deterministic Window | 速度穩定的時段 | the period with steady speed
NDWIN | Non-Deterministic Window | 裝置做背景整理、速度不保證的時段 | the period in which the device tidies up and promises nothing
NSETID | NVM Set Identifier | 組號，在組的清單裡這樣寫 | the group number, as written in the list of groups
NVMSETID | NVM Set Identifier | 組號，在 namespace 的說明和建立佇列的命令裡這樣寫 | the group number, as written in the namespace data and in the command that creates a queue
NUMENT | Number of Entries | 清單有幾項 | the number of items in the list
CQID | Completion Queue Identifier | 結果要送到哪一條完成佇列 | the completion queue that receives the results
QID | Queue Identifier | 佇列的編號 | the number of the queue
QSIZE | Queue Size | 佇列有幾格，從 0 算起 | the number of entries, counted from zero
''')

# Namespaces and their management
add('''
NSZE | Namespace Size | namespace 有多少個區塊可以編號，主機能用的位址就到這裡 | how many blocks can be addressed in a namespace
NCAP | Namespace Capacity | 最多可以真的占用多少個區塊 | how many blocks can be allocated at most
NUSE | Namespace Utilization | 現在已經占用多少個區塊 | how many blocks are allocated now
NSFEAT | Namespace Features | Identify Namespace 裡的一個欄位，列出這個 namespace 有哪些特性 | a field of Identify Namespace listing features of the namespace
THINP | Thin Provisioning | 精簡配置：可以宣稱的空間比真的準備的還大 | the namespace may appear larger than the space reserved for it
NMS | Namespace Management Supported | OACS 裡的一個 bit，說支不支援建立和刪除 namespace | a bit in OACS for creating and deleting namespaces
CSI | Command Set Identifier | 這個 namespace 用哪一套命令，一般讀寫區塊的那一套是 0 | which command set the namespace uses; zero is the ordinary block command set
DPTR | Data Pointer | 命令裡的欄位，寫著資料在主機記憶體的哪裡 | the field of a command with the place of the data in host memory
PRP | Physical Region Page | 說明資料在哪幾頁記憶體的一種寫法 | one way to describe which memory pages hold the data
FLBAS | Formatted LBA Size | 選擇區塊格式，也就是一塊多大、附加資料多少 | selects the block format: how large a block is and how much metadata it has
DPS | End-to-end Data Protection Type Settings | 要不要在每塊資料旁邊放保護資訊，放哪一種 | whether protection information accompanies every block, and which type
NMIC | Namespace Multi-path I/O and Namespace Sharing Capabilities | 這個 namespace 能不能給好幾個控制器共用 | whether several controllers may share the namespace
ANA | Asymmetric Namespace Access | 同一個 namespace 從不同控制器走，速度或可用狀態可以不同 | access to one namespace may differ between controllers
ANAGRPID | ANA Group Identifier | 這個 namespace 屬於哪一個 ANA 群組 | the ANA group of the namespace
ENDGID | Endurance Group Identifier | 耐用度群組的編號；一個群組共用磨損和備用空間 | the number of the endurance group, which shares wear and spare space
LBSTM | Logical Block Storage Tag Mask | 保護資訊裡的標籤，比對時要看哪幾個 bit | which bits of the storage tag are compared
LBAFEE | LBA Format Extension Enable | 主機說自己認得比較新的區塊格式 | the host says that it knows the extended block formats
STS | Storage Tag Size | 保護資訊裡的標籤有幾個 bit | the size of the storage tag in bits
FDP | Flexible Data Placement | 寫入時由主機指定放在一起的資料，減少裝置內部搬移 | the host says which data belongs together, so that the device moves less data
NPHNDLS | Number of Placement Handles | 建立時附上幾個放置代號（搭配 FDP） | how many placement handles are given at creation, for FDP
NSG | Namespace Size Granularity | 大小最好是多少 bytes 的倍數 | the size should be a multiple of this many bytes
NCG | Namespace Capacity Granularity | 容量最好是多少 bytes 的倍數 | the capacity should be a multiple of this many bytes
MAXDNA | Maximum Domain Namespace Attachments | 一個區域裡，所有控制器加起來最多附加幾次 | the most attachments of all controllers in a domain together
MAXCNA | Maximum I/O Controller Namespace Attachments | 一個控制器最多附加幾個 namespace | the most namespaces attached to one controller
RDNCS | Restore Default Namespace Configuration Supported | 支不支援恢復出廠的 namespace 配置 | whether the default namespace configuration can be restored
DNCS | Default Namespace Configuration Status | 現在是不是出廠的 namespace 配置 | whether the namespaces are in the default configuration
''')

# Write protection, endurance groups
add('''
NWPC | Namespace Write Protection Capabilities | Identify Controller 裡的一個欄位，說支援哪幾種保護狀態 | a field of Identify Controller listing the protection states supported
WPS | Write Protection State | 這個 namespace 現在的保護狀態 | the protection state of the namespace
WPC | Write Protection Control | RPMB 裡的一個欄位，決定准不准進入那兩種嚴格的狀態 | a field in the RPMB that permits entry into the two strict states
WPUPCC | Write Protect Until Power Cycle Control | 准不准進入「保護到斷電」 | permits entry into “until power cycle”
PWPC | Permanent Write Protect Control | 准不准進入「永久保護」 | permits entry into “permanent”
AMRO | All Media Read-Only | 健康紀錄裡的警告：整顆的媒體都變成只能讀 | the health warning that all media have become read-only
EGCW | Endurance Group Critical Warning | 這個群組目前有哪些警告 | the warnings that apply to the group now
EGASB | Endurance Group Available Spare Below | 警告：備用空間低於門檻 | the warning that spare space is below the threshold
EGDR | Endurance Group Degraded Reliability | 警告：可靠度下降 | the warning that reliability has degraded
EGRO | Endurance Group Read-Only | 警告：整個群組變成只能讀 | the warning that the whole group is read-only
AVSP | Available Spare | 備用空間還剩百分之幾 | the percentage of spare space left
AVSPT | Available Spare Threshold | 備用空間低於百分之幾要警告 | the percentage below which a warning may follow
PUSED | Percentage Used | 估計壽命用掉百分之幾，可以超過 100 | the estimated percentage of life used, which may exceed 100
EE | Endurance Estimate | 估計一輩子總共可以寫入多少 | the estimated total that can be written over the lifetime
DUR | Data Units Read | 主機要求讀了多少，不含內部整理 | what the host has read, without internal work
DUW | Data Units Written | 主機要求寫了多少，不含內部整理 | what the host has written, without internal work
MUW | Media Units Written | 實際寫進媒體多少，包含內部整理 | what was really written to the media, including internal work
HRC | Host Read Commands | 完成了幾個讀取類的命令 | the number of completed read-type commands
HWC | Host Write Commands | 完成了幾個寫入類的命令 | the number of completed write-type commands
TEGCAP | Total Endurance Group Capacity | 這個群組總共多大，單位是 bytes | the total capacity of the group in bytes
UEGCAP | Unallocated Endurance Group Capacity | 這個群組還有多少沒分出去，單位是 bytes | the capacity of the group not yet given out, in bytes
AER | Asynchronous Event Request | 主機先送來放著的命令，控制器有事要通知時才用它回報 | a command the host leaves with the controller, completed when there is something to report
LSI | Log Specific Identifier | 讀紀錄時另外指定的編號，例如要看哪一個群組 | an extra number given when reading a log, such as the group
ENDGIDMAX | Endurance Group Identifier Maximum | 群組編號最大是多少 | the largest endurance group number
''')
add('''
Endurance Group | - | 耐用度群組：一起計算磨損、共用備用空間的一塊儲存空間 | a part of the storage that shares its wear and spare space
power cycle | - | 斷電之後再上電；只重設控制器不算 | switching the power off and on again; a mere reset does not count
garbage collection | - | 裝置在背景搬移資料、騰出可以重新寫入的空間 | the device moves data in the background to make space writable again
write amplification | - | 寫入放大：主機寫一份，媒體實際寫了更多份 | the media is written more than the host asked for
''')

# Power, temperature, read recovery
add('''
NPSS | Number of Power States Supported | 裝置有幾種電源狀態 | how many power states the device has
PSD | Power State Descriptor | 一種電源狀態的說明：耗多少電、進出要多久、快慢如何 | the description of one power state: power, entry and exit times, relative speed
PS | Power State | 電源狀態的編號，0 最耗電 | the number of a power state; state 0 uses the most power
MP | Maximum Power | 這個狀態持續耗電的上限 | the sustained power limit of the state
IDLP | Idle Power | 閒著的時候通常耗多少電 | the typical power when idle
ACTP | Active Power | 照指定的工作量讀寫時，平均耗多少電 | the average power under a stated workload
ENLAT | Entry Latency | 進入這個狀態最多要多久 | the longest time to enter the state
EXLAT | Exit Latency | 離開這個狀態最多要多久 | the longest time to leave the state
NOPS | Non-Operational State | 這個狀態不處理讀寫命令 | the state does not process I/O commands
WH | Workload Hint | 主機先告訴裝置，接下來大概是哪一種工作 | tells the device which kind of work to expect
RTD3E | RTD3 Entry Latency | 關掉主電源之前，要準備多久 | the time to prepare for removing main power
RTD3R | RTD3 Resume Latency | 重新供電後，要多久才能處理讀寫 | the time from power on until I/O works again
APST | Autonomous Power State Transition | 閒置一段時間後，控制器自己換到更省電的狀態 | after some idle time the controller moves to a lower power state by itself
APSTE | Autonomous Power State Transition Enable | 打開 APST 的開關 | the switch for APST
ITPT | Idle Time Prior to Transition | 閒置多久才換，單位是毫秒 | the idle time before moving, in milliseconds
ITPS | Idle Transition Power State | 要換到哪一個狀態 | the state to move to
TTC | Temperature Threshold Condition | 健康紀錄裡的警告：溫度超過或低於門檻 | the health warning that a temperature has crossed its threshold
TMPTH | Temperature Threshold | 溫度門檻 | the temperature limit
TMPTHH | Temperature Threshold Hysteresis | 緩衝值：溫度要再退回多少，才算事情結束 | how far the temperature must move back before the event ends
TMPSEL | Threshold Temperature Select | 選哪一個溫度：綜合溫度或某個感測器 | selects the composite temperature or one sensor
THSEL | Threshold Type Select | 選「太熱」還是「太冷」的門檻 | selects the upper or the lower limit
HCTM | Host Controlled Thermal Management | 主機給兩個溫度，控制器到了就自己降速降溫 | the host gives two temperatures at which the controller slows itself down
TMT1 | Thermal Management Temperature 1 | 第一個溫度：開始輕微降速 | the first temperature, where light slowing begins
TMT2 | Thermal Management Temperature 2 | 第二個溫度：不管慢多少，先降溫再說 | the second temperature, where cooling comes before speed
MNTMT | Minimum Thermal Management Temperature | 這兩個溫度最低可以設多少 | the lowest value allowed for the two temperatures
MXTMT | Maximum Thermal Management Temperature | 這兩個溫度最高可以設多少 | the highest value allowed for the two temperatures
UUID | Universally Unique Identifier | 不會重複的識別碼 | an identifier that is never repeated
SCT | Status Code Type | 錯誤碼的類型，要和 SC 一起看 | the type of a status code, read together with SC
SC | Status Code | 錯誤碼 | the status code
RRL | Read Recovery Level | 讀取遇到困難時，要花多少力氣復原，0 最多，15 最少 | how much effort goes into recovering a difficult read; 0 is the most, 15 the least
RRLVLS | Read Recovery Levels | CTRATT 裡的一個 bit，說支不支援這個功能 | a bit in CTRATT for support of this feature
RRLS | Read Recovery Levels Supported | 一共 16 個 bit，每個等級一個，說支援哪幾級 | sixteen bits, one per level, listing the levels supported
SSFS | Save and Select Feature Support | 支不支援存設定，以及讀預設值、保存值、能力 | support for saving settings and for reading default, saved, and capability values
LR | Limited Retry | 讀寫命令裡的 bit，請裝置少試幾次就好 | a bit in I/O commands asking for fewer retries
''')
add('''
Runtime D3 | - | 主機還在運作，先把裝置的主電源關掉 | the main power of the device is removed while the host keeps running
Fast Fail | - | 讀不出來就快點放棄，回報失敗 | give up quickly on a difficult read and report the failure
hysteresis | - | 緩衝：開始和結束用不同的溫度，避免在門檻附近一直反覆 | different values for starting and ending, so that nothing flips back and forth near the limit
Composite Temperature | - | 綜合溫度，代表整個裝置目前的溫度 | one temperature that stands for the whole device
''')

# Firmware update, basic model
add('''
FRMW | Firmware Updates | Identify Controller 裡的一個欄位，說明更新韌體的能力 | a field of Identify Controller describing the abilities for firmware updates
SMUD | Support Multiple Update Detection | 會不會發現有兩個更新流程撞在一起 | whether overlapping updates are detected
FAWR | Firmware Activation Without Reset | 能不能不重設就換上新韌體 | whether new firmware can start without a reset
NOFS | Number Of Firmware Slots | 有幾個放韌體的位置，1 到 7 個 | the number of firmware slots, 1 to 7
FFSRO | First Firmware Slot Read Only | 1 號位置是不是只能讀 | whether slot 1 is read-only
FWUG | Firmware Update Granularity | 分段傳送時，每一段的大小和起點要對齊多少 | the unit for size and alignment of the parts
MTFA | Maximum Time for Firmware Activation | 換上新韌體時，最多暫停處理命令多久 | the longest pause while new firmware starts
MPTFAWR | Maximum Processing Time for Firmware Activation Without Reset | 不重設就換上新韌體的命令，最多要做多久 | the longest time of a command that starts new firmware without a reset
FS | Firmware Slot | 要用哪一個放韌體的位置 | which firmware slot to use
FR | Firmware Revision | 現在執行的韌體版本 | the version of the firmware running now
DID | Domain Identifier | 裝置內部某個部分的編號 | the number of a part of the device
MUD | Multiple Update Detected | 發現有別的更新流程撞在一起 | another update sequence was found to overlap
OFST | Offset | 這一段從整份映像檔的哪裡開始，以 4 bytes 為單位 | where this part begins in the image, in units of 4 bytes
AFI | Active Firmware Info | 紀錄的第一個 byte，說明用的是哪個位置 | the first byte of the log: which slot is used
CAFS | Current Active Firmware Slot | 現在執行的韌體來自哪個位置 | the slot the running firmware came from
NAFS | Next Active Firmware Slot | 下次重設之後要用哪個位置，0 表示沒有說 | the slot to be used after the next reset; zero means not stated
FRS1 | Firmware Revision for Slot 1 | 1 號位置裡的韌體版本 | the version stored in slot 1
CLR | Controller Level Reset | 重設一個控制器，有好幾種方法可以造成 | a reset of a controller, which several events can cause
SQID | Submission Queue Identifier | 命令來自哪一條提交佇列 | the submission queue a command came from
CID | Command Identifier | 命令的編號，由主機指定 | the number the host gives a command
SGL | Scatter Gather List | 說明資料放在哪幾段記憶體的一種寫法，每段長度可以不同 | a way to describe memory ranges of different lengths
PF | Physical Function | PCIe 裝置本來的功能 | the original function of a PCIe device
VF | Virtual Function | 從 PF 分出來、可以給虛擬機用的功能 | a function split from the PF, for example for a virtual machine
SR-IOV | Single Root I/O Virtualization | 一個 PCIe 裝置假裝成好幾個，分給不同的虛擬機 | one PCIe device appears as several, for different virtual machines
''')
add('''
firmware slot | - | 裝置裡放韌體的位置，最多 7 個，每個放一份 | a place in the device that holds one firmware image; there are up to seven
domain | - | 裝置內部的一個部分，有自己的電源和狀態；多數 SSD 只有一個 | a part of the device with its own power and state; most SSDs have only one
doorbell | - | 門鈴暫存器；主機寫它，通知控制器佇列有新進度 | the register a host writes to tell the controller about progress in a queue
Transport | - | 命令實際怎麼送到裝置，例如經過 PCIe | how commands physically reach the device, for example over PCIe
multi-path I/O | - | 同一台主機有兩條以上獨立的路，可以到同一個 namespace | one host has two or more independent paths to the same namespace
namespace sharing | - | 兩台以上的主機，經過不同的控制器使用同一個 namespace | two or more hosts use the same namespace through different controllers
''')
add('''
ULIST | UUID List | 控制器會不會提供 UUID 清單，用來分辨不同廠商定義的內容 | whether the controller provides a list of UUIDs that tell vendor definitions apart
LSP | Log Specific Parameter | 某些紀錄才用的額外選項 | an extra option that some logs use
LPOL | Log Page Offset Lower | 從紀錄的哪裡開始讀，低 32 bits | where reading begins in the log, low 32 bits
LPOU | Log Page Offset Upper | 從紀錄的哪裡開始讀，高 32 bits | where reading begins in the log, high 32 bits
OT | Offset Type | 上面的起點是幾個 bytes，還是第幾項 | whether the offset counts bytes or entries
UIDX | UUID Index | 用 UUID 清單裡的第幾個 | which entry of the UUID list is used
''')

# Controller life cycle and queues
add('''
CSTS | Controller Status | 控制器回報自己狀態的暫存器 | the register in which the controller reports its state
AQA | Admin Queue Attributes | 管理用佇列有多長 | how long the admin queues are
ASQ | Admin Submission Queue Base Address | 管理用提交佇列放在記憶體哪裡 | where the admin submission queue is in memory
ACQ | Admin Completion Queue Base Address | 管理用完成佇列放在記憶體哪裡 | where the admin completion queue is in memory
EN | Enable | CC 裡的開關，設成 1 控制器才開始工作 | the switch in CC that starts the controller
RDY | Ready | CSTS 裡的一個 bit，1 表示控制器可以處理命令了 | a bit in CSTS: the controller can process commands
CFS | Controller Fatal Status | CSTS 裡的一個 bit，1 表示控制器遇到嚴重錯誤 | a bit in CSTS: a serious error has occurred
SHN | Shutdown Notification | CC 裡的欄位，主機用它說「準備關機」 | the field in CC with which the host announces a shutdown
SHST | Shutdown Status | CSTS 裡的欄位，說明關機準備做到哪裡 | the field in CSTS that shows how far shutdown has got
CRTO | Controller Ready Timeouts | 啟用之後，最多要等多久才會準備好 | the longest times to wait after enabling
CRWMT | Controller Ready With Media Timeout | 等到儲存媒體也準備好，最多多久 | the longest wait until the media is ready as well
CRIMT | Controller Ready Independent of Media Timeout | 只等控制器準備好，不等儲存媒體，最多多久 | the longest wait for the controller alone
CRIME | Controller Ready Independent of Media Enable | 主機選擇不等儲存媒體，先開始管理命令 | the host chooses not to wait for the media
CC.CSS | I/O Command Set Selected | 主機在 CC 裡選用哪一種讀寫命令 | the I/O command sets the host selects in CC
AMS | Arbitration Mechanism Selected | 主機在 CC 裡選用哪一種輪流方式 | the way of taking turns that the host selects in CC
MQES | Maximum Queue Entries Supported | 一條佇列最多可以放幾格 | the largest number of slots in a queue
KATO | Keep Alive Timeout | 主機設定的時間：這麼久沒有消息，就當作對方不在了 | the time without a sign of life after which the other side counts as gone
KATT | Keep Alive Timeout Time | 控制器實際採用的 KATO 時間 | the KATO time in effect on the controller
KAS | Keep Alive Support | 支不支援 Keep Alive，時間的單位是多少 | whether Keep Alive is supported, and the unit of its time
NSSR | NVM Subsystem Reset | 重設整顆裝置 | a reset of the whole device
FLR | Function Level Reset | PCIe 定義的重設，只影響一個功能 | a PCIe reset of one function
CNTRLTYPE | Controller Type | 控制器是哪一種 | what kind of controller it is
TNVMCAP | Total NVM Capacity | 裝置總共有多少容量 | the total capacity
UNVMCAP | Unallocated NVM Capacity | 還沒分配出去的容量 | the capacity not yet allocated
''')
# Commands, results and data pointers
add('''
CDW0 | Command Dword 0 | 命令的最前面 4 bytes | the first 4 bytes of a command
OPC | Opcode | 這是哪一種命令，例如讀或寫 | which command it is, for example read or write
PSDT | PRP or SGL for Data Transfer | 資料位置用 PRP 還是 SGL 寫 | whether the data is described with PRPs or SGLs
MPTR | Metadata Pointer | 中繼資料放在記憶體哪裡 | where the metadata is in memory
PRP1 | PRP Entry 1 | 命令裡第一個指向資料的位址 | the first data address in a command
PRP2 | PRP Entry 2 | 命令裡第二個位址，可能指向資料，也可能指向一張清單 | the second address: either data or a list
SQHD | SQ Head Pointer | 控制器已經從提交佇列拿到哪裡 | how far the controller has taken commands from the submission queue
DNR | Do Not Retry | 1 表示重送同樣的命令，預期還是會失敗 | one means that the same command is expected to fail again
CRD | Command Retry Delay | 重送之前建議等多久 | how long to wait before a retry
VID | PCI Vendor ID | 做這個裝置的廠商編號，由 PCI-SIG 分配 | the vendor number, assigned by the PCI-SIG
SSVID | PCI Subsystem Vendor ID | 做成產品的廠商編號 | the number of the vendor of the finished product
SN | Serial Number | 序號，每一顆不同 | the serial number of one device
MN | Model Number | 型號 | the model
OUI | Organizationally Unique Identifier | IEEE 分配給公司的編號 | the number IEEE gives a company
EUI64 | IEEE Extended Unique Identifier | 8 bytes 的 namespace 識別碼 | an 8-byte identifier of a namespace
NGUID | Namespace Globally Unique Identifier | 16 bytes 的 namespace 識別碼 | a 16-byte identifier of a namespace
NUMCIDS | Number of Controller Identifiers | 清單裡有幾個控制器編號 | how many controllers the list contains
''')

# Event log and lockdown
add('''
Management Endpoint | - | 讓主機板上的管理晶片連進來的入口，和作業系統用的入口分開 | the entrance for a management chip on the board, separate from the one the operating system uses
CFLS | Command and Feature Lockdown Supported | 支不支援鎖定命令和設定 | whether commands and settings can be locked
CCFLS | Controller-scoped Command and Feature Lockdown Supported | 能不能只鎖某一個控制器 | whether a single controller can be locked
CNTTS | Contents | 要查「可以鎖的」還是「現在鎖住的」 | whether to list what can be locked or what is locked
SCP | Scope | 要處理的是命令，還是設定 | whether commands or settings are meant
IFC | Interface | 從哪個入口進來的才鎖 | which entrance the lock applies to
PRHBT | Prohibit | 1 是鎖住，0 是解開 | one locks, zero unlocks
OFI | Opcode or Feature Identifier | 要鎖的那個命令或設定的編號 | the number of the command or setting to lock
CSEL | Controller Select | 鎖全部控制器，還是某一個 | whether all controllers or one are locked
CSS | I/O Command Set Selected | 主機在 CC 裡選用哪一種命令集 | the command set the host has selected in CC
ELPF | Enhanced Log Page Format | 1 表示要比較詳細的格式 | one asks for the more detailed format
ACNTL | All Controllers | 1 表示每個控制器都有，0 表示只有一部分 | one means all controllers, zero only some of them
LDPE | Lockdown Persistence Enable | 1 表示斷電後還要繼續鎖住 | one keeps locks across a power cycle
''')

# Directives, Streams, Flexible Data Placement
add('''
DIRS | Directives Supported | 說明控制器支不支援 Directives 的一個 bit | the bit that says whether Directives are supported
DTYPE | Directive Type | 用的是哪一種 Directive | which kind of directive is meant
DOPER | Directive Operation | 要對這種 Directive 做什麼 | what to do with that directive
DSPEC | Directive Specific | 附帶的一個數字，意思由種類決定 | an extra number whose meaning depends on the type
ENDIR | Enable Directive | 1 是啟用，0 是停用 | one enables, zero disables
SDIRS | Streams Directive Supported | 支不支援 Streams | whether Streams is supported
SDIRE | Streams Directive Enabled | Streams 現在有沒有啟用 | whether Streams is enabled now
EXHID | Enable Extended Host Identifier | 主機編號用 128 bits，不是 64 bits | use a host number of 128 bits rather than 64
MSL | Max Streams Limit | 整顆裝置最多可以同時開幾條 stream | how many streams the whole device can have open
NSSA | NVM Subsystem Streams Available | 還沒有被誰專用的 stream 名額 | places for streams that nobody has reserved
NSSO | NVM Subsystem Streams Open | 用公用名額開著的 stream 有幾條 | how many streams are open in unreserved places
NSSC | NVM Subsystem Stream Capability | 說明 stream 怎麼共用的能力欄位 | the field that says how streams are shared
SRNZID | Streams Require Non-Zero Host Identifier | 要先登記不是 0 的主機編號，才能啟用 Streams | a nonzero host number is needed before Streams can be enabled
SSID | Shared Stream Identifiers | 不同主機的同一個 stream 編號，算不算同一條 | whether equal stream numbers of different hosts mean the same stream
NSR | Namespace Streams Requested | 想要保留幾個名額 | how many places are asked for
NSA | Namespace Streams Allocated | 這個 namespace 保留到幾個名額 | how many places are reserved for the namespace
NSO | Namespace Streams Open | 這個 namespace 現在開著幾條 stream | how many streams are open in the namespace
OSC | Open Stream Count | 清單裡有幾條開著的 stream | how many open streams the list holds
SWS | Stream Write Size | 建議一次寫多大，以 logical block 計 | the recommended size of a write, in logical blocks
SGS | Stream Granularity Size | 建議一次清掉多大，以 SWS 為單位 | the recommended size of a deallocation, counted in SWS
RUH | Reclaim Unit Handle | 指向「現在正在寫的那一塊」的把手 | the handle that refers to the unit being written now
RUHID | Reclaim Unit Handle Identifier | RUH 的編號 | the number of a reclaim unit handle
PHNDL | Placement Handle | 一個 namespace 自己的編號，對應到一個 RUH | a namespace’s own number, which refers to a reclaim unit handle
RGID | Reclaim Group Identifier | 哪一個 Reclaim Group | the number of a reclaim group
RGIF | Reclaim Group Identifier Format | PID 最前面有幾個 bits 是 RGID | how many of the top bits of the placement identifier are the group number
FDPS | Flexible Data Placement Support | 說明支不支援 FDP 的一個 bit | the bit that says whether FDP is supported
FDPE | Flexible Data Placement Enable | 1 是啟用 FDP | one enables FDP
FDPCIDX | Flexible Data Placement Configuration Index | 選第幾種配置，從 0 開始 | which configuration is chosen, counted from zero
FDPCV | FDP Configuration Valid | 這種配置現在能不能選 | whether this configuration can be chosen now
NUMFDPC | Number of FDP Configurations | 有幾種配置；存的數字是實際數量減 1 | how many configurations there are; one less than the real number is stored
NRG | Number of Reclaim Groups | 有幾個 Reclaim Group | the number of reclaim groups
NRUH | Number of Reclaim Unit Handles | 有幾個 RUH | the number of reclaim unit handles
RUHT | Reclaim Unit Handle Type | RUH 是哪一種隔離 | the kind of isolation of a reclaim unit handle
RUNS | Reclaim Unit Nominal Size | 一塊大約多大，以 bytes 計 | the nominal size of a reclaim unit in bytes
MAXPIDS | Max Placement Identifiers | 一個更新命令最多帶幾個 PID；存的數字是實際數量減 1 | how many placement identifiers one update may carry; one less is stored
NPID | Number of Placement Identifiers | 這個命令帶幾個 PID；存的數字是實際數量減 1 | how many placement identifiers the command carries; one less is stored
EARUTR | Estimated Active Reclaim Unit Time Remaining | 估計還有幾秒，控制器才會自己換一塊 | the estimated seconds until the controller may change the unit by itself
RUAMW | Reclaim Unit Available Media Writes | 現在這一塊還能寫幾個 logical block | how many logical blocks still fit into the current unit
RUHA | Reclaim Unit Handle Attributes | 這個 RUH 是誰指定的，或沒有人用 | who chose this handle, or that nobody uses it
HBMW | Host Bytes with Metadata Written | 主機寫了多少 bytes | the bytes written by the host
MBMW | Media Bytes with Metadata Written | 實際寫進快閃記憶體多少 bytes，包含控制器自己搬的 | the bytes really written to flash, including what the controller moved
NOET | Number of FDP Event Types | 有幾種事件 | the number of event types
ETYP | Event Type | 哪一種事件 | the type of an event
PIV | Placement Identifier Valid | 這筆紀錄裡的 PID 能不能看 | whether the placement identifier in this record is valid
NSIDV | NSID Valid | 這筆紀錄裡的 NSID 能不能看 | whether the namespace number in this record is valid
LBAV | LBA Valid | 這筆紀錄裡的 LBA 能不能看 | whether the LBA in this record is valid
NLBAM | Number of LBAs Moved | 搬了幾個 logical block | how many logical blocks were moved
FDPET | FDP Event Type | 選主機事件或控制器事件 | selects host events or controller events
''')

# Common words of the trade: not defined by the two specifications themselves, except LPO and FRS.
add('''
SMART | Self-Monitoring, Analysis and Reporting Technology | SSD 自己記錄的健康狀態：溫度、壽命、寫了多少 | the health record that a drive keeps about itself: temperature, wear, data written
TRIM | deallocate hint | 作業系統告訴 SSD「這些格子不要了」，NVMe 裡是 Dataset Management 的 AD | how an operating system says that blocks are free; in NVMe, AD of Dataset Management
LPO | Log Page Offset | 從紀錄的第幾個 byte 開始讀 | the byte of the log at which reading starts
FRS | Firmware Revision for Slot | 每一個韌體 slot 裡放的版本 | the firmware version kept in each slot
SCSI | Small Computer System Interface | 比 NVMe 更早的硬碟命令標準，有些做法沿用下來 | an older standard for drive commands; NVMe took over some of its methods
ASCII | American Standard Code for Information Interchange | 用一個 byte 表示一個英文字母、數字或符號 | one byte for each English letter, digit, or symbol
''')
