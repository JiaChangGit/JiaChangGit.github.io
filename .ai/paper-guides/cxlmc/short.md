=== top
機器當掉時，還沒寫回的資料會消失。CXLMC 實際執行程式，在每一個「當不當機會讀到不同結果」的地方都試一次，找出其他機器會讀到壞資料的錯。
When a machine crashes, data that was not written back is lost. CXLMC runs the real program and tries a crash at every place where it would change what is read later. That exposes bugs in which other machines read broken data.
=== 1
機器當掉，寫進 CXL 共享記憶體的資料為什麼會不見？
剛寫的資料還在那台機器自己的 cache 裡，寫回之後才到共享記憶體。寫回之前當掉，最新的內容就消失，其他機器卻繼續執行。
Why can data written to CXL shared memory disappear when a machine crashes?
New data stays in that machine's own cache until it is written back. If the machine crashes first, the latest values are gone, while the other machines keep running.
=== 2
不是有 GPF 會把 cache 寫回去嗎？
GPF 是斷電前的寫回，主機板、CPU、電源供應器或線材故障時可能做不完。論文假設當掉的機器不會寫回；就算 GPF 每次都成功，仍然找得到兩個錯。
Does GPF not write the cache back?
GPF writes back before power is lost. It may not finish when the board, the CPU, the power supply or a cable fails. The paper assumes that a crashed machine writes nothing back; even if GPF always worked, two of the bugs would remain.
=== 3
這和持久性記憶體的當機問題，差在哪裡？
持久性記憶體的程式假設整個系統一起停，重開之後先恢復再工作。這裡可能只有一台當掉，所以恢復要和正常的工作同時進行。
How does this differ from crashes with persistent memory?
Programs for persistent memory assume that the whole system stops, recovers and then works again. Here a single machine may crash, so recovery has to run alongside normal work.
=== 4
程式通常錯在哪裡？為什麼測試不容易發現？
最常見的是少了一次 flush：「資料準備好了」的標記先寫回，資料卻還在 cache 裡。當機要剛好落在那一小段時間才看得到，所以平常測試都正常。
What usually goes wrong, and why do tests miss it?
Most often a flush is missing: the "data is ready" mark is written back while the data is still in the cache. The crash has to fall into that short gap, so ordinary tests pass.
=== 5
當機後的狀態那麼多，為什麼不用全部試？
很多狀態對後面的程式沒有差別。CXLMC 只替每條 cache line 記住最後一次寫回可能在哪一段時間，等到有人讀取，才決定讀到哪個值。
There are so many states after a crash. Why not try them all?
Many of them make no difference to the program. For each cache line CXLMC only records the interval in which the last write-back may have happened, and picks a value when something reads it.
=== 6
另一台機器讀了資料，會改變什麼？
會讓不確定的範圍變小。別台機器讀到剛寫的值時，那條 cache line 會寫回共享記憶體，這個值之後不會因為寫的那台當機而消失。
What changes when another machine reads the data?
Less stays uncertain. When another machine reads a new value, that cache line is written back to shared memory, so a later crash of the writer cannot lose it.
=== 7
工具怎麼決定要在哪裡讓機器當掉？
只在會讀到不同結果的地方：一台機器的 flush 正要生效之前，以及讀到別台還沒寫回的值的時候。每個地方當和不當都走一次。
How does the tool decide where a machine crashes?
Only where it changes what is read: just before a flush takes effect, and when a machine reads a value that another one has not written back. Both ways, crash and no crash, are followed.
=== 8
真的程式要怎麼放進去跑？
編譯時用 LLVM 把記憶體讀寫、fence 和 flush 換成呼叫 CXLMC。執行時一個 process 代表一台機器，不需要 CXL 硬體。
How does a real program run in it?
An LLVM pass replaces memory accesses, fences and flushes with calls to CXLMC. At run time one process stands for one machine; no CXL hardware is needed.
=== 9
找到了哪些錯？
論文的表 3 和表 4：8 個程式、24 個錯。22 個在 RECIPE 的 6 個索引結構，大多少了 flush；2 個在記憶體配置器 CXL-SHM。
Which bugs did it find?
Tables 3 and 4 of the paper: 24 bugs in 8 programs. 22 are in the six index structures of RECIPE, mostly missing flushes; 2 are in the memory allocator CXL-SHM.
=== 10
跑一次要多久？
論文的表 5：最慢的約 43 秒，其他都不到 6 秒。這是作者量的，設定很小，只有 2 個 process 和 10 個 key；這裡沒有重跑。
How long does a run take?
Table 5 of the paper: about 43 seconds for the slowest program and under 6 seconds for the others. The authors measured this with a small setup of 2 processes and 10 keys; it was not repeated here.
=== 11
結果可以信到什麼程度？
報出來的錯，在論文的模型裡都會發生。沒有報錯不等於程式正確：它沒有試完 thread 的各種執行順序，也只認得 crash 和 assertion 失敗。
How far can the result be trusted?
Every reported bug can happen in the paper's model. No report does not mean the program is correct: not every thread order is tried, and only crashes and failed assertions count as bugs.
=== 12
自己寫這類程式，可以帶走什麼？
先寫資料並等它寫回，再寫標記。拿到 lock 時，先確認前一個持有者是正常放開，還是當掉了。
What can you use in your own programs?
Write the data, wait until it is written back, then write the mark. When you get a lock, first check whether the last holder released it or crashed.
=== 13
還有哪些類似的研究？各自關注什麼？
分成五個方向：找錯的工具、預防錯誤、當機的規則、撐得過當機的系統，以及硬體和協定。詳細版列出每一篇在做什麼。
What related work is there?
Five directions: tools that find bugs, ways to prevent them, rules for crashes, systems that survive crashes, and hardware and protocols. The full guide says what each paper does.
