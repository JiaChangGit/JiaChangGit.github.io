---
layout: post
title: "NVMe 自問自答題庫：總索引 · Q1–328"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/zh-tw/
lang: zh-TW
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching" data-spec-series="nvme">
<nav class="qr-top" aria-label="題庫與版本"><a href="#content">跳到內容</a><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/nvme/question-bank/en/">English</a><a href="/DOCS/nvme-question-bank/index.html">繁中教學 HTML</a></nav>
<main id="content"><p class="qr-eyebrow">NVMe · Q1–328</p>
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<h1>NVMe Base 2.4 自問自答題庫</h1><p class="qr-intro">原本的 328 題整理成 191 題，依主題分成 26 冊。每題先給答案，再說明答案寫在規格的哪幾張圖表、為什麼是這樣，最後列出容易搞混的地方。合併過的舊題號仍然可以連到新的題目。</p><div class="qr-series">
<article><h2><a href="/nvme/question-bank/initialization/zh-tw/">Controller 初始化與停用</a></h2><p class="qr-tags">Q1–Q9</p><p>controller 剛上電時還不能處理命令。Host 要先了解它的能力、告訴它管理用的 queue 放在哪裡，再請它啟用，等它回報就緒。這一冊從這裡講起，接著說明怎麼停用、出了嚴重錯誤怎麼辦，最後比較幾種重設。</p></article>
<article><h2><a href="/nvme/question-bank/queues/zh-tw/">I/O Queue 的建立與刪除</a></h2><p class="qr-tags">Q10–Q21</p><p>controller 就緒之後，手上只有一組 Admin Queue。讀寫資料用的 I/O queue 要由 Host 自己建立：先談好數量，再決定長度和記憶體，最後把 SQ 和 CQ 配在一起。這一冊照這個順序講，後半談建立失敗時怎麼看原因，以及刪除 queue 時，裡面的命令會怎樣。</p><dl class="st-terms" aria-label="本段名詞"><div><dt>SQ</dt><dd>Submission Queue，提交佇列</dd></div><div><dt>CQ</dt><dd>Completion Queue，完成佇列</dd></div></dl></article>
<article><h2><a href="/nvme/question-bank/doorbells/zh-tw/">Doorbell、Phase Tag 與 CQ 滿載</a></h2><dl class="st-terms" aria-label="本段名詞"><div><dt>CQ</dt><dd>Completion Queue，完成佇列</dd></div></dl><p class="qr-tags">Q22–Q30</p><p>queue 放在 Host 的記憶體裡，Host 和 controller 各自往前走，誰也看不到對方走到哪裡。這一冊講雙方怎麼互相通知：Host 用 Doorbell，controller 用 CQE 裡的欄位。接著看 queue 繞回開頭時怎麼分辨新舊，CQ 滿了會怎樣，以及寫錯 Doorbell 的後果。</p><dl class="st-terms" aria-label="本段名詞"><div><dt>CQE</dt><dd>Completion Queue Entry，佇列中的完成項目</dd></div></dl></article>
<article><h2><a href="/nvme/question-bank/commands/zh-tw/">命令、CQE 與執行順序</a></h2><dl class="st-terms" aria-label="本段名詞"><div><dt>CQE</dt><dd>Completion Queue Entry，佇列中的完成項目</dd></div></dl><p class="qr-tags">Q31–Q43</p><p>Admin 命令和 I/O 命令都用同一種格式送出，也用同一種格式回報。這一冊先看一筆命令和一筆 CQE 各寫了什麼，再看 Status 怎麼讀、欄位填錯時會怎樣。最後兩題談很多命令同時存在的情況：誰先開始、誰先完成。</p></article>
<article><h2><a href="/nvme/question-bank/identify/zh-tw/">Identify：認識 controller 和 namespace</a></h2><p class="qr-tags">Q44–Q53</p><p>暫存器只能說明最基本的能力，其他資料要靠 Identify 命令查詢。這一冊先講怎麼選對要查的資料、怎麼看懂常用欄位，再講 namespace 的清單為什麼有好幾種。後半談三個實際會遇到的問題：宣告支援和實際行為不同怎麼看、namespace 變動後要重查什麼、更新韌體後哪些資料會變。</p></article>
<article><h2><a href="/nvme/question-bank/features/zh-tw/">Feature：讀取和修改 controller 的設定</a></h2><p class="qr-tags">Q54–Q68</p><p>Feature 是 controller 可以調整的設定，用 Get Features 讀、用 Set Features 改。前半冊講所有 Feature 共通的規則：一個設定有哪幾種值、作用在誰身上、什麼時候改不了、重設之後會變成什麼。後半冊挑幾個容易混在一起的 Feature 來比較。</p></article>
<article><h2><a href="/nvme/question-bank/logs/zh-tw/">Log Page：查詢狀態、記錄和支援能力</a></h2><p class="qr-tags">Q69–Q81</p><p>Log Page 是 controller 整理好的資料，用 Get Log Page 命令讀取。這一冊先講怎麼知道有哪些 Log、一件事該查哪一份，再講怎麼指定對象、怎麼把很大的 Log 分段讀完整。最後談記錄滿了或重設之後，還剩下什麼。</p></article>
<article><h2><a href="/nvme/question-bank/asynchronous-events/zh-tw/">非同步事件：controller 怎麼主動通知 Host</a></h2><p class="qr-tags">Q82–Q92</p><p>controller 平常只能回答 Host 送來的命令，不能自己開口。非同步事件的做法是：Host 先送一筆命令放在那裡等，有事情發生時，controller 再用它回答。這一冊從這個方法講起，接著看怎麼讀懂事件、收到後要做什麼，最後談收不到事件或對不上資料的情況。</p></article>
<article><h2><a href="/nvme/question-bank/errors/zh-tw/">錯誤：看懂命令為什麼失敗</a></h2><p class="qr-tags">Q93–Q106</p><p>命令失敗時，controller 會在 CQE 的 Status 裡說明原因，有時還會在 Log 裡留下更多資料。這一冊先講幾組容易看錯的 Status，再講一筆錯誤會影響多大的範圍，最後是怎麼用 Log 找出原因，以及幾種紀錄對不起來時該怎麼判斷。Status 各個欄位的讀法，在「命令」那一冊。</p></article>
<article><h2><a href="/nvme/question-bank/recovery/zh-tw/">恢復：命令沒有回應時怎麼辦</a></h2><p class="qr-tags">Q107–Q117</p><p>命令遲遲沒有完成，有可能只是比較慢，也可能是哪裡壞了。這一冊先教怎麼看出卡在哪一段、該等多久，再講 Abort 命令能做到什麼、不能保證什麼，最後是恢復的方法有哪些，以及重設之後哪些命令可以重送。</p></article>
<article><h2><a href="/nvme/question-bank/format-sanitize/zh-tw/">Format 與 Sanitize：改格式和清除資料</a></h2><p class="qr-tags">Q118–Q135</p><p>兩個命令都會讓原來的資料不見，目的卻不同：Format 用來改變資料的格式，Sanitize 用來把資料徹底清掉。這一冊先比較兩者，再分別說明它們能做什麼、會被什麼擋住、進行中不能做什麼，以及怎麼確認結果。最後幾題處理失敗、重設和只清除一個 namespace 的情況。</p></article>
<article><h2><a href="/nvme/question-bank/firmware-boot/zh-tw/">韌體更新與 Boot Partition</a></h2><p class="qr-tags">Q136–Q148</p><p>更新韌體的流程是：下載、Commit、啟用，三步都可能在現場出狀況。這一冊從回報的現象開始，說明要看 slot 的哪些資訊、下載的片段有哪些規則、Commit 的動作怎麼選，以及斷電或載入失敗之後裝置會怎樣。最後兩題談 Boot Partition，它和 controller 的韌體用同一組命令更新，但用途不同。</p></article>
<article><h2><a href="/nvme/question-bank/self-test/zh-tw/">自我測試：讓裝置檢查自己</a></h2><p class="qr-tags">Q149–Q156</p><p>Device Self-test 讓 controller 在背景檢查自己和儲存媒體。命令只負責開始，結果要另外去 log 裡看。這一冊每題只講一件事。</p></article>
<article><h2><a href="/nvme/question-bank/namespace-management/zh-tw/">Namespace：建立、附加、刪除</a></h2><p class="qr-tags">Q157–Q173</p><p>namespace 的一生分成幾步：建立、附加到 controller、分離、刪除。每一步由不同的命令負責，Host 看到的結果也不同，所以最常見的問題都是「做了，卻看不到」。這一冊從現場會遇到的狀況開始，說明怎麼確認支援、建立時怎麼填大小、失敗時怎麼讀 Status，以及附加、分離、刪除之後，Host 和其他 controller 會看到什麼。最後談重設之後還在不在，和私有、共享 namespace 的差別。</p></article>
<article><h2><a href="/nvme/question-bank/reset-shutdown/zh-tw/">關機、斷電與重設之後</a></h2><p class="qr-tags">Q174–Q187</p><p>重設和關機有什麼不同，「Controller 初始化與停用」的第 8 題已經說明。這一冊從工作上會遇到的狀況開始，說明準備斷電時要等什麼、突然斷電之後要看什麼，以及重設之後，做到一半的工作還在不在。</p></article>
<article><h2><a href="/nvme/question-bank/health/zh-tw/">省電、溫度與 SMART 健康狀態</a></h2><p class="qr-tags">Q188–Q204</p><p>裝置變慢、變熱、快要用完壽命時，controller 都會留下線索。這一冊從這些狀況開始，說明線索在哪裡，以及哪些數字容易看錯。</p></article>
<article><h2><a href="/nvme/question-bank/persistent-events/zh-tw/">Persistent Event Log：事後還原發生過什麼</a></h2><p class="qr-tags">Q205–Q216</p><p>裝置送回來分析時，最想知道的是它經歷過什麼。Persistent Event Log 把重大事件留在裝置裡，斷電和重設都不會消失。這一冊說明它記了哪些事、怎麼完整讀出來，以及時間看起來不對時該怎麼想。</p></article>
<article><h2><a href="/nvme/question-bank/keep-alive/zh-tw/">Keep Alive：確認對方還在</a></h2><p class="qr-tags">Q217–Q222</p><p>Keep Alive 是一個倒數的計時器。只要 Host 還有消息，時間就重新開始算；太久沒有消息，controller 就認定失去聯繫並停下來。這一冊從設定它、以及莫名其妙逾時的狀況開始。</p></article>
<article><h2><a href="/nvme/question-bank/memory/zh-tw/">HMB、CMB 與 PMR：記憶體借來借去</a></h2><dl class="st-terms" aria-label="本段名詞"><div><dt>HMB</dt><dd>Host Memory Buffer，主機記憶體緩衝</dd></div><div><dt>CMB</dt><dd>Controller Memory Buffer，控制器記憶體緩衝</dd></div><div><dt>PMR</dt><dd>Persistent Memory Region，持久性記憶體區域</dd></div></dl><p class="qr-tags">Q223–Q236</p><p>命令、資料和 queue 通常放在 Host 的記憶體。NVMe 另外有三種選配的安排，有的讓 controller 借用 Host 的記憶體，有的讓 Host 使用 controller 的記憶體。這一冊每題用一張主圖說明，文字照著圖上的編號走。</p></article>
<article><h2><a href="/nvme/question-bank/security/zh-tw/">安全：上鎖、解鎖與禁止命令</a></h2><p class="qr-tags">Q237–Q245</p><p>NVMe 有兩套不同的限制。一套保護資料，由 TCG 這類安全協定負責，NVMe 只幫忙傳遞；另一套禁止某些命令，叫做 Lockdown，由 NVMe 自己定義。先分清楚是哪一套，才知道要去哪裡解除。</p></article>
<article><h2><a href="/nvme/question-bank/virtualization/zh-tw/">多個 controller 與虛擬化</a></h2><p class="qr-tags">Q246–Q255</p><p>一個 NVM subsystem 裡可以有好幾個 controller，用途有兩種：給 Host 多條路徑，或是分給多台虛擬機各自使用。這一冊先說明 primary 和 secondary controller 的關係、資源怎麼分、secondary 什麼時候能用、重設之後資源還在不在。後半談多條路徑：一個 controller 重設時，其他路徑會不會受影響，以及有好幾條路徑時，怎麼用 ANA 判斷該走哪一條。</p></article>
<article><h2><a href="/nvme/question-bank/capacity/zh-tw/">容量：從整個裝置分到每個 namespace</a></h2><p class="qr-tags">Q256–Q267</p><p>容量可以先分成幾大塊，再從裡面切出 namespace。這一冊每題只講一件事，先認識各層，再看怎麼查、怎麼分、分完會改變什麼。</p></article>
<article><h2><a href="/nvme/question-bank/media/zh-tw/">媒體與資源歸屬：資料放在哪一塊</a></h2><p class="qr-tags">Q268–Q275</p><p>同一顆裝置可以從好幾個角度切開，有的依故障範圍，有的依磨損，有的依寫入位置。這一冊每題只講一件事，把這些名稱分清楚。</p></article>
<article><h2><a href="/nvme/question-bank/pointers/zh-tw/">PRP 與 SGL：告訴 controller 資料在哪裡</a></h2><dl class="st-terms" aria-label="本段名詞"><div><dt>PRP</dt><dd>Physical Region Page，描述資料頁位置的指標</dd></div><div><dt>SGL</dt><dd>Scatter Gather List，描述分散資料區段的清單</dd></div></dl><p class="qr-tags">Q276–Q285</p><p>命令裡放不下資料，只能寫資料在記憶體的哪裡。寫法有兩種，PRP 以 memory page 為單位，SGL 以任意長度的區塊為單位。這一冊用圖說明兩種寫法怎麼指到資料，以及寫錯時會發生什麼事。</p><dl class="st-terms" aria-label="本段名詞"><div><dt>PRP</dt><dd>Physical Region Page，描述資料頁位置的指標</dd></div><div><dt>SGL</dt><dd>Scatter Gather List，描述分散資料區段的清單</dd></div></dl></article>
<article><h2><a href="/nvme/question-bank/interrupts/zh-tw/">中斷：controller 怎麼提醒 Host 來看結果</a></h2><p class="qr-tags">Q286–Q296</p><p>controller 寫好 CQE 之後，用中斷提醒 Host 來看。中斷只是提醒，結果永遠在 CQ 裡。這一冊每題用一張圖，說明提醒怎麼送、怎麼擋住，以及提醒和結果對不起來時要看哪裡。</p></article>
<article><h2><a href="/nvme/question-bank/data-io/zh-tw/">讀寫資料：成功到底保證了什麼</a></h2><p class="qr-tags">Q321–Q328</p><p>一筆讀寫成功，代表的事比想像中少。資料可能還在快取、可能和別人的寫入混在一起，也可能根本沒有檢查過內容。這一冊從實際碰到的疑問出發，說明每一種命令保證了什麼、沒有保證什麼。</p></article>
</div><section><h2>怎麼使用這份題庫</h2><ol><li>工作時查閱，先用下面的搜尋找 Status 名稱、欄位縮寫或關鍵字，再看那一題的答案。</li><li>要引用規格時，打開詳細版，照「答案在哪幾張圖表」列的頁碼去看原文。</li><li>判斷韌體是否符合規格前，先確認條件成立，再看用詞。shall 是必須，should 是建議，may 是可以。undefined 表示規格沒有規定結果，不能自己指定一個。</li></ol><p>範圍是 PCIe SSD 用到的三份規格，不含 NVMe over Fabrics、PCIe Link 與封包細節。</p></section>
<div class="qa-controls" hidden><label>搜尋本頁 <input type="search" id="qa-search" placeholder="題號、欄位或關鍵字"></label><output id="qa-count" aria-live="polite"></output></div>
<section id="question-index"><h2>全部題目</h2><ol class="qa-index">
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/zh-tw/#q-001">Q1 · 從 CAP 和 VS 可以知道 controller 的哪些能力？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/zh-tw/#q-002">Q2 · Q10 · Admin Queue 為什麼用暫存器設定？設定順序有什麼道理？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/zh-tw/#q-003">Q3 · Q7 · EN 設為 1 之後要等多久才算就緒？兩種 ready mode 差在哪？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/zh-tw/#q-004">Q4 · Q177 · 清除 CC.EN 之後，什麼時候才能重新啟用？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/zh-tw/#q-005">Q5 · RDY=0 時，可以送命令或寫 Doorbell 嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/zh-tw/#q-006">Q6 · Q105 · Q181 · Q311 · CSTS.CFS=1 表示什麼？Host 要怎麼恢復？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/zh-tw/#q-008">Q8 · Q174 · Q250 · Q318 · 停用、各種重設和關機，差在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/initialization/zh-tw/#q-009">Q9 · Q21 · Q178 · Q314 · Controller Reset 之後，什麼還在、什麼不見了？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/zh-tw/#q-011">Q11 · Q14 · queue 的長度和記憶體有什麼限制？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/zh-tw/#q-012">Q12 · I/O queue 怎麼建立？為什麼 CQ 要比 SQ 先建？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/zh-tw/#q-013">Q13 · Q30 · 幾個 SQ 可以共用一個 CQ 嗎？怎麼知道結果是誰的？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/zh-tw/#q-015">Q15 · 建立 queue 失敗時，Status 說明了什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/zh-tw/#q-016">Q16 · Number of Queues 回報的數量代表什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/zh-tw/#q-017">Q17 · Q18 · 為什麼要先刪 SQ，才能刪 CQ？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/queues/zh-tw/#q-019">Q19 · Q20 · Q313 · 刪除 SQ 時，還沒完成的命令會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/zh-tw/#q-022">Q22 · SQ 和 CQ 的 Doorbell 各在什麼時候寫？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/zh-tw/#q-023">Q23 · Q25 · Doorbell 寫錯值或寫錯 queue，會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/zh-tw/#q-024">Q24 · 每個 queue 的 Doorbell 放在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/zh-tw/#q-026">Q26 · Q27 · queue 繞回開頭之後，Host 怎麼分辨新舊結果？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/doorbells/zh-tw/#q-028">Q28 · Q29 · Q40 · CQ 滿了會怎樣？之後怎麼恢復？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/zh-tw/#q-031">Q31 · 一筆命令裡寫了哪些事？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/zh-tw/#q-032">Q32 · Q93 · 命令的內容填錯時，會得到什麼 Status？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/zh-tw/#q-033">Q33 · NSID 填錯時，為什麼有兩種 Status？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/zh-tw/#q-034">Q34 · Q37 · CQE 告訴 Host 哪些事？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/zh-tw/#q-035">Q35 · Q36 · Q98 · Status 怎麼讀？失敗後可以直接重送嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/zh-tw/#q-038">Q38 · Q39 · 命令會照送出的順序完成嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/commands/zh-tw/#q-041">Q41 · Q42 · Q43 · 很多個 SQ 都有命令時，controller 先處理哪一個？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/zh-tw/#q-044">Q44 · Q46 · Q47 · Q48 · 一個 Identify 命令，怎麼查到這麼多種資料？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/zh-tw/#q-045">Q45 · Active 和 Allocated 的 namespace 清單差在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/zh-tw/#q-049">Q49 · Identify Controller 的識別資訊和能力欄位怎麼看？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/zh-tw/#q-050">Q50 · Q53 · Q297 · Q298 · Identify 說支援，實際卻失敗，是誰錯了？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/zh-tw/#q-051">Q51 · Q304 · namespace 變動之後，要重新查哪些資料？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/identify/zh-tw/#q-052">Q52 · 更新韌體或重設之後，哪些 Identify 資料會改變？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-054">Q54 · 同一個 Feature，為什麼可以讀出四種不同的內容？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-055">Q55 · Q67 · Q303 · 重設或斷電之後，Feature 會變成什麼值？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-056">Q56 · Set Features 被拒絕，可能是哪幾種原因？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-057">Q57 · 設定 Feature 時，什麼時候要填 NSID？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-058">Q58 · 為什麼有些 Feature 要在初始化時就設定好？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-059">Q59 · Q288 · Q289 · 中斷合併是什麼？設定了就一定會照做嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-060">Q60 · 關掉寫入快取，和寫入的原子性有什麼關係？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-062">Q62 · 三種省電和控溫的 Feature，差別在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-064">Q64 · 遇到讀寫錯誤時，Host 可以先交代 controller 怎麼做嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-065">Q65 · Q171 · Q172 · Q173 · Namespace 的寫入保護有哪幾種？重設後還在嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/features/zh-tw/#q-066">Q66 · Q63 · Q68 · Q299 · Set Features 成功了，讀回來的值為什麼可能不一樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-069">Q69 · Q80 · 怎麼知道 controller 有哪些 Log？讀不到代表不支援嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-070">Q70 · Q203 · Error Information 和 SMART 差在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-071">Q71 · Q72 · Q73 · 想查一件事，該看哪一份 Log？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-074">Q74 · Q76 · 讀 Log 時，怎麼指定要看誰的資料？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-075">Q75 · 很大的 Log 怎麼分段讀？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-077">Q77 · 讀到一半，Log 的內容變了怎麼辦？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-078">Q78 · Q210 · 記錄滿了，舊的會不會不見？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-079">Q79 · 重設或斷電之後，哪些 Log 還在？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/logs/zh-tw/#q-081">Q81 · Q319 · 執行命令之前，怎麼知道它會影響什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-082">Q82 · Q85 · 為什麼要先送一筆命令，等事件發生？可以送幾筆？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-083">Q83 · 收到事件之後，怎麼知道發生了什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-084">Q84 · Q90 · 收到事件之後，Host 要做哪兩件事？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-086">Q86 · Q87 · 沒有 AER 在等時發生事件，會不會漏掉？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-088">Q88 · Q61 · Q309 · 狀況改變了，卻沒有收到事件，先看什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-089">Q89 · Q154 · Q211 · 每一種操作完成時，都會有事件通知嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-091">Q91 · 不想再等事件時，AER 怎麼收回？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-092">Q92 · Q300 · 收到事件，但 Log 裡看不到對應的內容，是怎麼回事？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/zh-tw/#q-094">Q94 · Q95 · Status 的名稱很像時，怎麼知道該改哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/zh-tw/#q-096">Q96 · Data Transfer Error、Internal Error、Namespace Not Ready，問題各在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/zh-tw/#q-097">Q97 · 命令被中止時，怎麼從 Status 看出是誰造成的？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/zh-tw/#q-099">Q99 · Q103 · Q301 · 命令失敗了，Error Information log 一定會多一筆紀錄嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/zh-tw/#q-100">Q100 · Q101 · Q102 · 怎麼把一筆錯誤紀錄，對回出錯的命令和欄位？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/zh-tw/#q-104">Q104 · 一筆命令失敗，會不會影響其他命令？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/errors/zh-tw/#q-106">Q106 · Q204 · Q302 · Q320 · 幾種紀錄對不起來時，怎麼判斷是不是韌體有問題？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/zh-tw/#q-107">Q107 · Q109 · Abort 怎麼指定要中止的命令？一次可以送幾筆？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/zh-tw/#q-110">Q110 · Q108 · Q111 · Abort 成功完成，目標命令就一定停了嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/zh-tw/#q-112">Q112 · Q312 · 送出 Abort 之後，會收到幾筆 CQE？順序是什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/zh-tw/#q-113">Q113 · Q114 · 命令逾時之後，有哪些恢復方法？要照順序做嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/zh-tw/#q-115">Q115 · Q179 · 重設之後，還沒完成的命令怎麼辦？可以直接重送嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/zh-tw/#q-116">Q116 · 該等多久才算逾時？規格有沒有規定？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/recovery/zh-tw/#q-117">Q117 · 命令一直沒有完成，怎麼看出卡在哪一段？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-118">Q118 · Q126 · 怎麼知道裝置支援哪些清除方法？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-119">Q119 · Format、Secure Erase 和 Sanitize 差在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-120">Q120 · Q124 · Format 會改變什麼？做完之後要重新讀哪些資料？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-121">Q121 · Format 被拒絕，通常是什麼原因？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-122">Q122 · Q129 · Format 或清除進行中，還能送哪些命令？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-123">Q123 · Q125 · Format 中途斷電或重設，怎麼知道有沒有做完？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-127">Q127 · 清除之後，讀出來會是什麼？NDAS 有什麼用？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-128">Q128 · Q306 · Sanitize 的命令已經成功，為什麼還在進行中？怎麼看進度？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-130">Q130 · 清除到一半重設或斷電，會停下來嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-131">Q131 · Q132 · 清除失敗之後，要怎麼恢復？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-133">Q133 · 清除結束時，Host 會怎麼知道？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/format-sanitize/zh-tw/#q-134">Q134 · Q135 · 怎麼只清除一個 namespace？會影響其他的嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/zh-tw/#q-136">Q136 · 更新之前，怎麼知道有幾個 slot、哪個可以寫、現在用哪一個？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/zh-tw/#q-137">Q137 · Q138 · 下載分成好幾段，漏了一段或重疊會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/zh-tw/#q-139">Q139 · Q140 · Firmware Commit 的動作怎麼選？馬上啟用和等重設差在哪？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/zh-tw/#q-141">Q141 · Q145 · 不重設就啟用時，Host 會看到什麼？之後要重新查什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/zh-tw/#q-142">Q142 · Q143 · 更新到一半斷電，或新韌體載入失敗，裝置會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/zh-tw/#q-144">Q144 · Q305 · Firmware Commit 已經回報成功，版本為什麼還是舊的？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/zh-tw/#q-146">Q146 · Q148 · Boot Partition 是什麼？和韌體更新有什麼不同？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/firmware-boot/zh-tw/#q-147">Q147 · 更新 Boot Partition 時，怎麼避免開不了機？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/zh-tw/#q-149">Q149 · 自我測試會測到哪些東西？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/zh-tw/#q-150">Q150 · 短測試和完整測試，該選哪一種？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/zh-tw/#q-151">Q151 · 測試還在進行，又送一次會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/zh-tw/#q-152">Q152 · 怎麼知道測試做到哪裡了？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/zh-tw/#q-153">Q153 · 測試結束了，怎麼分辨通過、失敗和中止？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/zh-tw/#q-155">Q155 · 測試失敗了，怎麼知道壞在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/self-test/zh-tw/#q-156">Q156 · Q307 · 測試做完了，清單裡卻找不到這次的結果，為什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-157">Q157 · 要做 namespace 管理之前，怎麼確認支援？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-158">Q158 · 建立 namespace 時，大小和容量為什麼要分開填？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-159">Q159 · 建立失敗，怎麼從 Status 看出原因？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-160">Q160 · Q162 · Q248 · 建立成功了，Host 為什麼看不到它？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-161">Q161 · Q163 · 附加和分離時，怎麼指定 controller？重複附加會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-164">Q164 · Q165 · Q315 · 分離之後，為什麼還有命令成功？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-166">Q166 · 刪除 namespace，要先分離嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-167">Q167 · Q168 · Q251 · namespace 變了，其他 controller 上的 Host 怎麼知道？清單放不下怎麼辦？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-169">Q169 · 重設或斷電之後，namespace 和附加關係還在嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/namespace-management/zh-tw/#q-170">Q170 · Q247 · 私有和共享的 namespace 差在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/zh-tw/#q-175">Q175 · 更新韌體後重設了，版本卻沒變。重設的種類有關係嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/zh-tw/#q-176">Q176 · Q180 · 工作做到一半被重設，回來之後怎麼知道還在不在？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/zh-tw/#q-182">Q182 · Q185 · 準備關機了，還有命令沒有完成，該怎麼辦？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/zh-tw/#q-183">Q183 · 通知關機之後，什麼時候才可以真的斷電？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/zh-tw/#q-184">Q184 · 正常關機、緊急關機和直接斷電，差在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/zh-tw/#q-186">Q186 · Q308 · 明明有正常關機，非預期斷電次數為什麼還是增加？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/reset-shutdown/zh-tw/#q-187">Q187 · 突然斷電之後，先看哪幾份紀錄？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/zh-tw/#q-188">Q188 · Q189 · 想讓裝置省電，怎麼知道有哪些 power state 可以選？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/zh-tw/#q-190">Q190 · Q192 · Q317 · 閒置一陣子之後，第一筆讀取特別慢，正常嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/zh-tw/#q-191">Q191 · Q195 · 開了自動省電，裝置為什麼一直沒有進入省電狀態？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/zh-tw/#q-193">Q193 · Q194 · 效能忽然掉下來，怎麼看是不是在降溫？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/zh-tw/#q-196">Q196 · Q202 · SMART 出現 Critical Warning，代表發生了什麼事？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/zh-tw/#q-197">Q197 · 這顆碟還能用多久？要看哪個數字？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/zh-tw/#q-198">Q198 · Q199 · 想用 SMART 看裝置有多忙，哪些數字可以用？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/health/zh-tw/#q-200">Q200 · Q201 · 感測器的溫度和 SMART 的溫度不一樣，該看哪一個？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/zh-tw/#q-205">Q205 · 這顆碟有記錄溫度過高，那顆沒有，是壞了嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/zh-tw/#q-206">Q206 · Q207 · Q212 · 讀到一半出現 Command Sequence Error，做錯了什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/zh-tw/#q-208">Q208 · Q209 · 想查一件過去的事，該找哪一種事件？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/zh-tw/#q-213">Q213 · 怎麼確定這份 log 有完整讀完？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/zh-tw/#q-214">Q214 · Q215 · 設定了時間，過一陣子讀回來卻慢了，為什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/persistent-events/zh-tw/#q-216">Q216 · Q310 · 兩筆事件的時間前後顛倒，是紀錄錯了嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/keep-alive/zh-tw/#q-217">Q217 · 用 PCIe 接的裝置，也需要 Keep Alive 嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/keep-alive/zh-tw/#q-218">Q218 · Q221 · 設定的 Keep Alive 時間，讀回來為什麼不一樣？重設後還在嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/keep-alive/zh-tw/#q-219">Q219 · Q222 · 一直都有讀寫，為什麼還是 Keep Alive 逾時？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/keep-alive/zh-tw/#q-220">Q220 · Keep Alive 逾時之後，Host 會看到什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/zh-tw/#q-223">Q223 · Q236 · HMB、CMB 和 PMR，到底是誰的記憶體、給誰用？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/zh-tw/#q-224">Q224 · Q225 · Host 要怎麼把記憶體借給 controller？給得不合要求會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/zh-tw/#q-226">Q226 · Q227 · 借出去的 HMB，什麼時候才能拿回來？重設之後呢？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/zh-tw/#q-228">Q228 · Q229 · Q230 · 把 queue 或資料放進 CMB 有什麼好處？放錯會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/zh-tw/#q-231">Q231 · 重設之後，CMB 的設定和內容還在嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/zh-tw/#q-232">Q232 · Q233 · Q234 · PMR 什麼時候才能讀寫？太早寫進去會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/memory/zh-tw/#q-235">Q235 · 斷電之後，怎麼知道 PMR 的資料真的還在？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/zh-tw/#q-237">Q237 · 想用 TCG 上鎖，NVMe 的命令負責哪一部分？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/zh-tw/#q-238">Q238 · Q239 · 命令顯示成功，為什麼還是沒有解鎖？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/zh-tw/#q-240">Q240 · Q241 · 裝置被鎖住時，會看到什麼錯誤？重新開機會解開嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/zh-tw/#q-242">Q242 · Lockdown 可以禁止哪些事？不能禁止哪些？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/zh-tw/#q-243">Q243 · Q316 · 已經 Lockdown 了，為什麼命令還能執行？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/zh-tw/#q-244">Q244 · 怎麼查現在禁止了哪些命令？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/security/zh-tw/#q-245">Q245 · 斷電之後，Lockdown 還有效嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/zh-tw/#q-246">Q246 · Primary 和 secondary controller 是什麼關係？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/zh-tw/#q-249">Q249 · 一個 controller 重設了，其他路徑還能存取同一個 namespace 嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/zh-tw/#q-252">Q252 · 有好幾條路徑時，怎麼知道該走哪一條？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/zh-tw/#q-253">Q253 · Secondary controller 什麼時候能用？Online 和 Offline 差在哪？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/zh-tw/#q-254">Q254 · 要把 queue 和中斷分給 secondary controller，資源怎麼分？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/virtualization/zh-tw/#q-255">Q255 · 重設或斷電之後，分配好的資源還在嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-256">Q256 · NVM Set、Endurance Group 和 namespace，誰包含誰？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-257">Q257 · 想知道有哪些 Set 和 Group，要去哪裡查？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-258">Q258 · Q259 · 建立 namespace 時，怎麼指定要放在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-260">Q260 · Endurance Group 的健康資料，和 SMART 有什麼不同？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-261">Q261 · 某一組快用完了，怎麼收到通知？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-262">Q262 · 還剩多少容量可以用，該看哪個數字？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-263">Q263 · Q266 · 刪除 namespace 之後，容量回到哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-264">Q264 · Q267 · Endurance Group 和 NVM Set 可以自己建立或刪除嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/capacity/zh-tw/#q-265">Q265 · 建立失敗，是容量不夠還是編號用完了？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/zh-tw/#q-268">Q268 · Domain、Set、Group、Media Unit，是一層包一層嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/zh-tw/#q-269">Q269 · Domain 是什麼？什麼時候要在意它？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/zh-tw/#q-270">Q270 · Reclaim Unit 是什麼？為什麼要讓 Host 知道它？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/zh-tw/#q-271">Q271 · 寫入時，怎麼說「這筆放那一堆」？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/zh-tw/#q-272">Q272 · Q273 · 某個 Media Unit 快用完了，上面的 namespace 就不能用了嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/zh-tw/#q-274">Q274 · 媒體狀況變差時，會從哪裡知道？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/media/zh-tw/#q-275">Q275 · 編號一樣，指的就是同一個東西嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/zh-tw/#q-276">Q276 · Q277 · PRP2 有時候是資料，有時候是清單，怎麼分？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/zh-tw/#q-278">Q278 · Q279 · 資料很大時，PRP List 怎麼接下去？哪些位址要對齊？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/zh-tw/#q-280">Q280 · Q282 · Q284 · Q285 · 資料的位址填錯了，會看到什麼錯誤？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/zh-tw/#q-281">Q281 · SGL 怎麼把散在各處的資料串起來？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/pointers/zh-tw/#q-283">Q283 · 什麼時候用 PRP，什麼時候可以用 SGL？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/zh-tw/#q-286">Q286 · Q287 · 每個 CQ 一定要有自己的中斷嗎？可以共用嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/zh-tw/#q-290">Q290 · Interrupt Vector Configuration 可以用來關掉中斷嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/zh-tw/#q-291">Q291 · Q292 · 把中斷遮起來的時候，有新結果會漏掉嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/zh-tw/#q-293">Q293 · Q294 · Q295 · 想換 vector、刪除 CQ，或重設之後，中斷要怎麼處理？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/interrupts/zh-tw/#q-296">Q296 · 有結果卻沒有中斷，或有中斷卻沒有結果，問題在哪裡？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/zh-tw/#q-321">Q321 · 讀寫長度要符合哪些限制？超過會怎樣？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/zh-tw/#q-322">Q322 · 寫入已經成功，斷電後資料一定還在嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/zh-tw/#q-323">Q323 · 兩個程式同時寫同一個地方，會不會各留一半？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/zh-tw/#q-324">Q324 · Read、Compare、Verify 都成功了，各能證明什麼？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/zh-tw/#q-325">Q325 · 刪除過的資料，讀出來一定是 0 嗎？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/zh-tw/#q-326">Q326 · 資料已經壞了，PI 檢查為什麼沒有發現？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/zh-tw/#q-327">Q327 · Copy 做到一半失敗，怎麼知道哪些已經複製了？</a></li>
<li class="qa-search-item"><a href="/nvme/question-bank/data-io/zh-tw/#q-328">Q328 · 讀取出現 Unrecovered Read Error，一定是媒體壞了嗎？</a></li>
</ol></section>
</main>
<nav class="qr-top" aria-label="題庫與版本"><a href="#content">跳到內容</a><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/nvme/question-bank/en/">English</a><a href="/DOCS/nvme-question-bank/index.html">繁中教學 HTML</a></nav>
</div>
<script>
(function(){
 const root=document.querySelector('.nvme-qa'); if(!root)return;
 root.querySelectorAll('.qa-controls').forEach(x=>x.hidden=false);
 root.querySelectorAll('[data-expand]').forEach(b=>b.addEventListener('click',()=>root.querySelectorAll('.qa-answer').forEach(d=>d.open=b.dataset.expand==='true')));
 const input=root.querySelector('#qa-search'),items=[...root.querySelectorAll('.qa-question,.qa-search-item')],output=root.querySelector('#qa-count');
 if(input)input.addEventListener('input',()=>{const q=input.value.trim().toLowerCase();let n=0;items.forEach(el=>{el.hidden=!el.textContent.toLowerCase().includes(q);if(!el.hidden)n++;});output.textContent=n+' / '+items.length;});
 function reveal(){let el=document.getElementById(decodeURIComponent(location.hash.slice(1)));if(el){for(let p=el;p;p=p.parentElement){if(p.tagName==='DETAILS')p.open=true;}el.hidden=false;}}
 addEventListener('hashchange',reveal);reveal();
 let printState=[];addEventListener('beforeprint',()=>{printState=[...root.querySelectorAll('details')].map(d=>[d,d.open]);printState.forEach(([d])=>d.open=true);});addEventListener('afterprint',()=>printState.forEach(([d,open])=>d.open=open));
 const toggle=root.querySelector('[data-theme-toggle]');if(toggle)toggle.addEventListener('click',()=>{const dark=document.documentElement.dataset.theme?document.documentElement.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;document.documentElement.dataset.theme=dark?'light':'dark';});
})();
</script>
