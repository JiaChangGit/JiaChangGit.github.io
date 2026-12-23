---
detail: /DOCS/nvme-spec-report/base-ch3/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4 第 3 章：Controller、Queue、初始化與重設"
date: 2026-08-28
description: "從主題主軸到關鍵機制、條件與例子的 NVMe 技術報告。"
lang: zh-Hant-TW
img: posts/2026/dogMC_title.jpg
tags: [NVMe, PCIe, Specification]
category: NVMe
author: Jia-Chang
github: JiaChangGit/JiaChangGit.github.io/tree/main/DOCS/nvme-spec-report
toc: yes
nvme_notes: true
---
[English]({% post_url 2026-08-28-nvme-base-ch3-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">電腦開機時，作業系統要先叫醒 SSD，才能讀出第一個檔案；關機時，也不能說斷電就斷電。中間 SSD 還可能沒有回應，需要重設。規格的第 3 章講的就是控制器從開機到關機的一生。這篇照時間順序講，再補上佇列怎麼排隊、記憶體和容量怎麼分。</span></p>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>每一步都要等到回應</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">主機改設定之後，要等控制器說「好了」才能做下一步。只等固定的秒數，遲早會出錯。</span></p></article>
<article><span class="axis-number">02</span><h3>送出的順序，不是完成的順序</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">控制器可以同時做很多命令，先做完的先回報。有先後關係的，主機要自己等。</span></p></article>
<article><span class="axis-number">03</span><h3>重設有大有小</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">重設一條佇列、一個控制器、整顆裝置，影響的範圍不同。先選小的。</span></p></article>
</div>
<div class="overview-connections"><h3>從開機到關機</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。主機和控制器用兩個暫存器對話：CC（Controller Configuration）由主機寫，CSTS（Controller Status）由控制器回報。①先設定管理用佇列放在哪裡，②打開 EN，等 RDY 變成 1，③這時才能送命令，建立讀寫用的佇列，開始工作。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CSTS</dt><dd>Controller Status。控制器回報自己狀態的暫存器。</dd></div><div><dt>RDY</dt><dd>Ready。CSTS 裡的一個 bit，1 表示控制器可以處理命令了。</dd></div><div><dt>CC</dt><dd>Controller Configuration。主機用來啟用和設定控制器的暫存器。</dd></div><div><dt>EN</dt><dd>Enable。CC 裡的開關，設成 1 控制器才開始工作。</dd></div></dl>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">④關機時，主機先停止送命令，再用 SHN 通知控制器。控制器把還在暫存區的資料寫好，才在 SHST 回報完成。⑤這時斷電最安全。直接拔掉電源，控制器就沒有機會收尾。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>SHST</dt><dd>Shutdown Status。CSTS 裡的欄位，說明關機準備做到哪裡。</dd></div><div><dt>SHN</dt><dd>Shutdown Notification。CC 裡的欄位，主機用它說「準備關機」。</dd></div></dl>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 356" role="img"><title>控制器的一天</title><desc>圖 1　從開機到關機。右邊是主機要等到的訊號：②等到 RDY 變成 1 才能送命令，④等到「關機完成」才能斷電。</desc><rect x="6" y="8" width="236" height="50" rx="6" class="v-command"/><text x="124" y="30" text-anchor="middle" font-size="15" font-weight="700">① 設定</text><text x="124" y="49" text-anchor="middle" font-size="13" font-weight="400">管理用佇列放哪裡</text><text x="256" y="39" text-anchor="start" font-size="13" font-weight="400">先等 RDY＝0</text><path d="M124,58 L124,80" class="v-line"/><path d="M119,73 L124,80 L129,73" class="v-line"/><rect x="6" y="80" width="236" height="50" rx="6" class="v-command"/><text x="124" y="102" text-anchor="middle" font-size="15" font-weight="700">② 啟用</text><text x="124" y="121" text-anchor="middle" font-size="13" font-weight="400">打開 EN</text><text x="256" y="111" text-anchor="start" font-size="13" font-weight="400">等 RDY＝1</text><path d="M124,130 L124,152" class="v-line"/><path d="M119,145 L124,152 L129,145" class="v-line"/><rect x="6" y="152" width="236" height="50" rx="6" class="v-object"/><text x="124" y="174" text-anchor="middle" font-size="15" font-weight="700">③ 工作</text><text x="124" y="193" text-anchor="middle" font-size="13" font-weight="400">建立佇列，讀寫資料</text><text x="256" y="183" text-anchor="start" font-size="13" font-weight="400">每個命令的結果</text><path d="M124,202 L124,224" class="v-line"/><path d="M119,217 L124,224 L129,217" class="v-line"/><rect x="6" y="224" width="236" height="50" rx="6" class="v-decision"/><text x="124" y="246" text-anchor="middle" font-size="15" font-weight="700">④ 準備關機</text><text x="124" y="265" text-anchor="middle" font-size="13" font-weight="400">停止送命令，通知控制器</text><text x="256" y="255" text-anchor="start" font-size="13" font-weight="400">等 SHST＝完成</text><path d="M124,274 L124,296" class="v-line"/><path d="M119,289 L124,296 L129,289" class="v-line"/><rect x="6" y="296" width="236" height="50" rx="6" class="v-success"/><text x="124" y="327" text-anchor="middle" font-size="15" font-weight="700">⑤ 斷電</text></svg></div><figcaption>圖 1　從開機到關機。右邊是主機要等到的訊號：②等到 RDY 變成 1 才能送命令，④等到「關機完成」才能斷電。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-identity"><h2 id="heading-identity"><span class="section-number">01</span> 先認識這個控制器</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">控制器有不同種類，能做的事不同。先看種類，再逐項看支援哪些命令，不要因為有管理用佇列就以為它能讀寫資料。</span></p>
<!-- claim:BASE3-STATIC -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">PCIe 上的控制器（memory-based controller）必須只支援 static controller model：控制器編號、存起來的設定等狀態，在 Controller Level Reset 之後還在。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Controller Level Reset</dt><dd>重設一個控制器；裝置不一定斷電。</dd></div><div><dt>controller</dt><dd>控制器，主機和儲存裝置之間的介面：從佇列取出主機的命令來執行，再回報結果。</dd></div><div><dt>PCIe</dt><dd>PCI Express。主機和 SSD 之間的連線。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §3.1.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §3.1.1, 文件頁 38, PDF 頁 64</p></details>
<div class="table-wrap"><table><caption>兩種控制器</caption><thead><tr><th scope="col">種類</th><th scope="col">能做什麼</th><th scope="col">不能推論什麼</th></tr></thead><tbody><tr><td>讀寫用（I/O controller）</td><td>讀寫資料，也可能支援管理命令</td><td>每個選用命令都有</td></tr><tr><td>管理用（Administrative controller）</td><td>只做管理</td><td>有管理用佇列，所以能讀寫</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>Administrative controller</dt><dd>只用來管理的 controller：沒有 I/O 佇列，不能讀寫使用者資料。</dd></div><div><dt>I/O controller</dt><dd>有 I/O 佇列、可以用來讀寫資料的 controller。</dd></div><div><dt>I/O</dt><dd>Input/Output，對 namespace 執行資料輸入與輸出的操作類別。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">連到一個管理用的控制器，建立管理用佇列、查詢資訊都成功，卻找不到任何可以讀寫的 namespace。這不是壞掉，是它本來就不做讀寫。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div></dl></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>控制器的種類</td><td>CNTRLTYPE（Controller Type）：I/O controller、Administrative controller</td><td>Identify Controller</td></tr><tr><td>固定的控制器</td><td>static controller model</td><td>PCIe 上只有這一種</td></tr><tr><td>必須、選用、不准</td><td>M、O、P</td><td>支援表裡的縮寫</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-properties-init"><h2 id="heading-properties-init"><span class="section-number">02</span> 開機：從設定到準備好</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">主機讀控制器的能力（CAP），照著填好設定（CC），打開 EN，再等 CSTS 裡的 RDY 變成 1。順序不能換。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CAP</dt><dd>Controller Capabilities。控制器用來說明自己能力的暫存器。</dd></div></dl>
<!-- claim:BASE3-PROPERTY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">主機必須用規定的寬度，從暫存器（property）的開頭存取，除非傳輸規格另有說明。保留的 bits 讀出來是 0；一次存取不可以跨兩個暫存器。</span></p><details class="source-note"><summary>來源：Base 2.4 §3.1.4</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §3.1.4, 文件頁 52-54, PDF 頁 78-80</p></details>
<div class="table-wrap"><table><caption>開機時用到的暫存器</caption><thead><tr><th scope="col">暫存器</th><th scope="col">誰寫的</th><th scope="col">說什麼</th></tr></thead><tbody><tr><td>CAP</td><td>控制器</td><td>我能做到哪裡</td></tr><tr><td>AQA、ASQ、ACQ</td><td>主機</td><td>管理用佇列多長、放在哪裡</td></tr><tr><td>CC</td><td>主機</td><td>選用的設定，還有 EN 開關</td></tr><tr><td>CSTS</td><td>控制器</td><td>準備好了沒、有沒有出事</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>ACQ</dt><dd>Admin Completion Queue Base Address。管理用完成佇列放在記憶體哪裡。</dd></div><div><dt>AQA</dt><dd>Admin Queue Attributes。管理用佇列有多長。</dd></div><div><dt>ASQ</dt><dd>Admin Submission Queue Base Address。管理用提交佇列放在記憶體哪裡。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">主機打開 EN，等了 2 秒還沒有準備好。先別急著重設：看控制器說最多要等多久，也看 CFS 有沒有變成 1。如果它說 10 秒，2 秒還在範圍內。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CFS</dt><dd>Controller Fatal Status。CSTS 裡的一個 bit，1 表示控制器遇到嚴重錯誤。</dd></div></dl></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>能力、設定、狀態</td><td>CAP（Controller Capabilities）、CC（Controller Configuration）、CSTS（Controller Status）</td><td>三個最常看的暫存器</td></tr><tr><td>管理用佇列</td><td>AQA（Admin Queue Attributes）、ASQ（Admin Submission Queue Base Address）、ACQ（Admin Completion Queue Base Address）</td><td>EN 打開之前寫好</td></tr><tr><td>最多等多久</td><td>CRTO（Controller Ready Timeouts）：CRWMT（Controller Ready With Media Timeout）、CRIMT（Controller Ready Independent of Media Timeout）</td><td>較舊的控制器看 CAP 裡的 Timeout</td></tr><tr><td>不等儲存媒體</td><td>CRIME（Controller Ready Independent of Media Enable），Controller Ready Independent of Media</td><td>1 表示採用</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-queue-arbitration"><h2 id="heading-queue-arbitration"><span class="section-number">03</span> 排隊：佇列怎麼用，誰先做</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">提交佇列是一圈格子，主機從尾巴放，控制器從頭拿。有很多條時，控制器要決定先從哪一條拿，叫做 arbitration。</span></p>
<!-- claim:BASE3-QUEUE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">PCIe 上的佇列是記憶體裡的一圈格子，用 head 和 tail 記住位置。head 等於 tail 是空的；head 等於 tail 加一是滿的，所以最多放「格數減一」個。主機要先建立完成佇列，再建立使用它的提交佇列，之後用 doorbell 告訴控制器進度。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>doorbell</dt><dd>門鈴暫存器；主機寫它，通知控制器佇列有新進度。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §3.3.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §3.3.1, 文件頁 88-91, PDF 頁 114-117</p></details>
<div class="table-wrap"><table><caption>兩種輪流的方式</caption><thead><tr><th scope="col">輪流的方式</th><th scope="col">怎麼決定</th><th scope="col">要小心什麼</th></tr></thead><tbody><tr><td>輪流（Round Robin）</td><td>每條佇列輪一次</td><td>一定要支援，也是最常用的</td></tr><tr><td>加權，外加緊急</td><td>管理用最先，緊急的其次，其他照權重</td><td>緊急的太多，其他會一直輪不到</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">先送一個寫入，馬上再送同一個位置的讀取。兩個可能同時在做，讀到的可能是舊資料。要讀到新的，主機得等寫入回報完成，再送讀取。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>頭、尾</td><td>head、tail</td><td>控制器從頭拿，主機從尾放</td></tr><tr><td>輪流的方式</td><td>Round Robin、Weighted Round Robin with Urgent Priority Class</td><td>主機在 CC 裡用 AMS 選</td></tr><tr><td>一次最多拿幾個</td><td>Arbitration Burst</td><td>輪到時可以連拿的數量</td></tr><tr><td>綁在一起的命令</td><td>fused operation</td><td>選用的功能</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-memory-capacity"><h2 id="heading-memory-capacity"><span class="section-number">04</span> 控制器裡的記憶體，不是儲存容量</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">控制器可能有一塊主機也能存取的記憶體，可以拿來放佇列或資料。它跟你買的 1 TB 是兩回事。儲存容量則要一層一層看。</span></p>
<!-- claim:BASE3-CAPACITY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">容量可以分別回報給整個 NVM subsystem、domain、Endurance Group、NVM Set 和 namespace，支援哪幾層由裝置決定。建立東西時，看的是它上一層剩下多少；不同層的數字不能直接比較。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Endurance Group</dt><dd>耐用度群組：一起計算磨損、共用備用空間的一塊儲存空間。</dd></div><div><dt>NVM subsystem</dt><dd>主機對面的整個儲存裝置：裡面有 controller 和對外的 port，也可以有 namespace 和存放資料的媒體。</dd></div><div><dt>NVM Set</dt><dd>SSD 裡分開的一組空間，組和組之間互不影響速度，裡面可以放好幾個 namespace。</dd></div><div><dt>domain</dt><dd>裝置內部的一個部分，有自己的電源和狀態；多數 SSD 只有一個。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §3.8</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §3.8, 文件頁 125-129, PDF 頁 151-155</p></details>
<div class="table-wrap"><table><caption>三種空間</caption><thead><tr><th scope="col">哪一種</th><th scope="col">用來做什麼</th><th scope="col">斷電之後</th></tr></thead><tbody><tr><td>CMB</td><td>放佇列或等著傳送的資料</td><td>不保證還在</td></tr><tr><td>PMR</td><td>放需要留著的資料</td><td>內容還在</td></tr><tr><td>namespace 的容量</td><td>存檔案</td><td>內容還在</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>CMB</dt><dd>Controller Memory Buffer。控制器裡的一塊記憶體，主機也能存取。</dd></div><div><dt>PMR</dt><dd>Persistent Memory Region。控制器裡的一塊記憶體，斷電後內容還在。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">裝置總容量還有 200 GB 沒分配，但建立 namespace 還是失敗。因為那 200 GB 分在兩個 NVM Set 裡，每個只剩 100 GB，而一個 namespace 不能跨兩個。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>控制器裡的記憶體</td><td>CMB（Controller Memory Buffer）、PMR（Persistent Memory Region）</td><td>都是選用的</td></tr><tr><td>裝置的總量、剩下的</td><td>TNVMCAP（Total NVM Capacity）、UNVMCAP（Unallocated NVM Capacity）</td><td>Identify Controller</td></tr><tr><td>存在的、接上的</td><td>allocated、active</td><td>namespace 編號的兩種狀態</td></tr><tr><td>所有 namespace</td><td>NSID（Namespace Identifier）＝FFFFFFFFh</td><td>不是每個命令都接受</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lifecycle"><h2 id="heading-lifecycle"><span class="section-number">05</span> 關機、重設，和「你還在嗎」</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">關機是好好收尾，重設是重新開始，Keep Alive 是定期確認對方還在。三個都會讓命令停下來，但原因和處理方法不同。</span></p>
<!-- claim:BASE3-SHUTDOWN -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">主機寫 CC.SHN 通知正常或快速（abrupt）關機，控制器用 CSTS.SHST 回報進行中或完成。建議主機至少等 RTD3E 說的時間，沒有說就至少 1 秒。整顆裝置的 NVM Subsystem Shutdown 是另一種範圍更大的功能，CSTS.ST 會說現在是哪一種。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>RTD3E</dt><dd>RTD3 Entry Latency。關掉主電源之前，要準備多久。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §3.6.1, 3.6.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §3.6.1, 3.6.3, 文件頁 113-120, PDF 頁 139-146</p></details>
<div class="table-wrap"><table><caption>讓命令停下來的四件事</caption><thead><tr><th scope="col">發生什麼</th><th scope="col">目的</th><th scope="col">之後要做什麼</th></tr></thead><tbody><tr><td>正常關機</td><td>斷電前收尾</td><td>等到回報完成再斷電</td></tr><tr><td>重設一個控制器</td><td>讓它重新開始</td><td>重新啟用，重建讀寫用佇列</td></tr><tr><td>重設整顆裝置</td><td>處理嚴重的錯誤</td><td>每個控制器都要重來</td></tr><tr><td>Keep Alive 時間到</td><td>發現對方不見了</td><td>控制器停下來，需要重設</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">關機時送出通知，等了 1 秒沒完成就斷電，結果下次開機變慢。控制器其實有說它需要多久（RTD3E）；照它說的等，就不會變成不正常斷電。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>通知關機、回報進度</td><td>CC（Controller Configuration）.SHN（Shutdown Notification）、CSTS（Controller Status）.SHST（Shutdown Status）</td><td>主機寫、控制器回報</td></tr><tr><td>三種大小的重設</td><td>NVM Subsystem Reset、Controller Level Reset、Queue Level Reset</td><td>由大到小</td></tr><tr><td>確認對方還在</td><td>Keep Alive，KATO（Keep Alive Timeout）、KATT（Keep Alive Timeout Time）</td><td>時間到，CFS 會變成 1</td></tr><tr><td>整顆裝置一起關機</td><td>NVM Subsystem Shutdown</td><td>選用的功能</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>先認識這個控制器</td><td>Base 2.4 §3.1.1 · Base 2.4 §3.1.3-3.1.3.2 · Base 2.4 §3.1.3</td></tr><tr><td>開機：從設定到準備好</td><td>Base 2.4 §3.1.4 · Base 2.4 §3.5.1, 3.5.3-3.5.4</td></tr><tr><td>排隊：佇列怎麼用，誰先做</td><td>Base 2.4 §3.3.1 · Base 2.4 §3.4.1-3.4.5 · Base 2.4 §3.1.3</td></tr><tr><td>控制器裡的記憶體，不是儲存容量</td><td>Base 2.4 §3.1.4 · Base 2.4 §3.8 · Base 2.4 §3.2.2-3.2.4</td></tr><tr><td>關機、重設，和「你還在嗎」</td><td>Base 2.4 §3.6.1, 3.6.3 · Base 2.4 §3.7 · Base 2.4 §3.9 · Base 2.4 §3.10-3.11</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-ch3/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-ch3-ready -->
<details class="review-question" id="qa-base-ch3-ready"><summary>1. 控制器說支援某個功能，現在就能用了嗎？</summary>
<div data-qa-answer="base-ch3-ready"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">不一定。支援是能力，還要等開機完成、RDY 變成 1，有的功能還要先打開。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.1.4, 文件頁 52-54, PDF 頁 78-80</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.5.1, 3.5.3-3.5.4, 文件頁 105-113, PDF 頁 131-139</p>
</details></details>
<!-- qa:base-ch3-queue-order -->
<details class="review-question" id="qa-base-ch3-queue-order"><summary>2. 同一條佇列裡先送的命令，一定先完成嗎？</summary>
<div data-qa-answer="base-ch3-queue-order"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">不一定。控制器可以同時做好幾個，先做完的先回報。有先後關係，主機要等前一個完成再送。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.3.1, 文件頁 88-91, PDF 頁 114-117</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.4.1-3.4.5, 文件頁 101-105, PDF 頁 127-131</p>
</details></details>
<!-- qa:base-ch3-shutdown-reset -->
<details class="review-question" id="qa-base-ch3-shutdown-reset"><summary>3. 都會停下來，關機和重設差在哪裡？</summary>
<div data-qa-answer="base-ch3-shutdown-reset"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">關機是收尾：把該寫的寫好，回報完成，準備斷電。重設是重新開始：丟掉做到一半的命令，清掉佇列。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.6.1, 3.6.3, 文件頁 113-120, PDF 頁 139-146</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.7, 文件頁 120-125, PDF 頁 146-151</p>
</details></details>
<!-- qa:base-ch3-memory-regions -->
<details class="review-question" id="qa-base-ch3-memory-regions"><summary>4. 控制器有 64 MB 的 CMB，可以多存 64 MB 的檔案嗎？</summary>
<div data-qa-answer="base-ch3-memory-regions"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.04">07.04.</span><span class="paragraph-text">不行。CMB 是工作用的記憶體，斷電後不保證還在，也不能當磁碟用讀寫命令存取。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.2.2-3.2.4, 文件頁 80-85, PDF 頁 106-111</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.8, 文件頁 125-129, PDF 頁 151-155</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
