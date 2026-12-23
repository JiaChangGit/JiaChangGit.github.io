---
permalink: /nvme/persistent-event-log-zh-tw/
detail: /DOCS/nvme-spec-report/base-persistent-event-log/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Persistent Event Log：讀取流程、事件格式與歷史判讀"
date: 2026-09-25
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
[English]({% post_url 2026-09-25-nvme-persistent-event-log-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">伺服器昨晚突然重開，早上你想知道 SSD 發生過什麼事。作業系統的紀錄剛好斷在那一刻。SSD 自己有一本斷電也不會消失的紀錄，記下換韌體、斷電、溫度過高、格式化這類重大事件，就像飛機的黑盒子。規格叫它 Persistent Event Log。這篇講怎麼讀，以及每種事件能證明什麼、不能證明什麼。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Persistent Event Log</dt><dd>持久事件紀錄；保存subsystem重要事件的LID 0Dh紀錄。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>先固定一份再讀</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">紀錄隨時會增加。先請控制器固定一份，讀到一半才不會前後對不起來。</span></p></article>
<article><span class="axis-number">02</span><h3>每一筆長度不同</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">要照每一筆開頭寫的長度往下走，不能假設每筆一樣大。</span></p></article>
<article><span class="axis-number">03</span><h3>沒有紀錄，不等於沒發生</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">空間有限，滿了就要淘汰一些，淘汰哪些由廠商決定；同樣的事太常發生，也可能不再記。</span></p></article>
</div>
<div class="overview-connections"><h3>怎麼讀這本紀錄</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。這本紀錄可能要分好幾次才讀得完，中間又可能發生新的事。所以①先請控制器固定一份，規格叫 reporting context。②之後發生的事照樣記下來，只是不會出現在這一份。③讀完放掉，下次才能固定新的一份。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>reporting context</dt><dd>一次回報所用的事件集合、資料位置及讀取追蹤資訊；不是整份持久紀錄本身。</dd></div><div><dt>context</dt><dd>本次讀取使用的回報內容與追蹤資訊；建立後新增的事件不加入其中。</dd></div></dl>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">怎麼確定手上的幾段屬於同一份？紀錄開頭有一個編號（Generation Number）。讀之前記下來，讀完再看一次，一樣才算數。不一樣，就整份重讀。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 266" role="img"><title>先固定一份，再慢慢讀</title><desc>圖 1　①固定的那一刻有三筆事件。②讀的時候又發生第 4 筆，它會記下來，但不會出現在這一份裡。③讀完要放掉，下次才能固定新的一份。</desc><text x="94" y="22" text-anchor="middle" font-size="15" font-weight="700">裝置裡的紀錄</text><text x="326" y="22" text-anchor="middle" font-size="15" font-weight="700">你在讀的這一份</text><rect x="6" y="34" width="176" height="42" rx="6" class="v-object"/><text x="94" y="60" text-anchor="middle" font-size="14" font-weight="400">1 換韌體</text><rect x="238" y="34" width="176" height="42" rx="6" class="v-success"/><text x="326" y="60" text-anchor="middle" font-size="14" font-weight="400">1 換韌體</text><rect x="6" y="76" width="176" height="42" rx="6" class="v-object"/><text x="94" y="102" text-anchor="middle" font-size="14" font-weight="400">2 斷電</text><rect x="238" y="76" width="176" height="42" rx="6" class="v-success"/><text x="326" y="102" text-anchor="middle" font-size="14" font-weight="400">2 斷電</text><rect x="6" y="118" width="176" height="42" rx="6" class="v-object"/><text x="94" y="144" text-anchor="middle" font-size="14" font-weight="400">3 溫度過高</text><rect x="238" y="118" width="176" height="42" rx="6" class="v-success"/><text x="326" y="144" text-anchor="middle" font-size="14" font-weight="400">3 溫度過高</text><path d="M182,97 L238,97" class="v-line"/><path d="M231,92 L238,97 L231,102" class="v-line"/><text x="210" y="88" text-anchor="middle" font-size="15" font-weight="700">①</text><rect x="6" y="172" width="176" height="42" rx="6" class="v-decision"/><text x="94" y="198" text-anchor="middle" font-size="14" font-weight="400">② 4 又斷電</text><text x="326" y="190" text-anchor="middle" font-size="13" font-weight="400">沒有第 4 筆</text><path d="M326,200 L326,232" class="v-line"/><path d="M321,225 L326,232 L331,225" class="v-line"/><text x="326" y="252" text-anchor="middle" font-size="15" font-weight="700">③ 讀完，放掉</text></svg></div><figcaption>圖 1　①固定的那一刻有三筆事件。②讀的時候又發生第 4 筆，它會記下來，但不會出現在這一份裡。③讀完要放掉，下次才能固定新的一份。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-pel-purpose"><h2 id="heading-pel-purpose"><span class="section-number">01</span> 這本紀錄記什麼，不記什麼</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">它只記重大事件，不記每一次讀寫。斷電、重設之後都還在，但空間有限，滿了就要淘汰一些，重要的可能留比較久。</span></p>
<!-- claim:PEL-PURPOSE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">Persistent Event Log（LID 0Dh）記錄整個 NVM subsystem 的重大事件，斷電和重設之後必須保留。它不記每一筆讀寫，也不保證完整：支援幾筆、滿了刪哪些、太頻繁時少記，都由廠商決定；Sanitize 也可能刪改內容。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVM subsystem</dt><dd>主機對面的整個儲存裝置：裡面有 controller 和對外的 port，也可以有 namespace 和存放資料的媒體。</dd></div><div><dt>LID</dt><dd>Log Page Identifier。紀錄的編號，讀紀錄時用它指定要哪一份。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14, 文件頁 244-245, PDF 頁 270-271</p></details>
<div class="table-wrap"><table><caption>先看這本紀錄的範圍</caption><thead><tr><th scope="col">想知道</th><th scope="col">看哪裡</th><th scope="col">小心什麼</th></tr></thead><tbody><tr><td>有沒有這本紀錄</td><td>Identify Controller</td><td>沒有就讀不到</td></tr><tr><td>最多能多大</td><td>PELS</td><td>是上限，不是這次的長度</td></tr><tr><td>這一份多長、幾筆</td><td>紀錄的開頭</td><td>每次固定都可能不同</td></tr><tr><td>會記哪些種類</td><td>紀錄開頭的清單（SEB）</td><td>支援不代表發生過</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>Identify Controller</dt><dd>控制器的自我介紹，主機用 Identify 命令讀，上面寫著支援哪些功能。</dd></div><div><dt>PELS</dt><dd>Persistent Event Log Size。這本紀錄最多可以多大。</dd></div><div><dt>SEB</dt><dd>Supported Events Bitmap。支援哪些種類的事件。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">紀錄裡沒有任何「溫度過高」。先看支援清單有沒有這一種；有支援，才能說「紀錄裡沒看到」，但還是不能保證從來沒發生。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>這本紀錄</td><td>Persistent Event Log（PEL），LID（Log Page Identifier）0Dh</td><td>整顆裝置共用</td></tr><tr><td>有沒有支援</td><td>LPA（Log Page Attributes）裡的 Persistent Event Support</td><td>Identify Controller</td></tr><tr><td>最大、這次、幾筆</td><td>PELS（Persistent Event Log Size）、TLL（Total Log Length）、TNEV（Total Number of Events）</td><td>PELS 以 64 KiB 為單位</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-context"><h2 id="heading-pel-context"><span class="section-number">02</span> 固定一份、讀取、放掉</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">讀這本紀錄的命令，多了一個動作欄位（ACT）：固定並讀取、讀已經固定的、放掉，還有「固定並只給我開頭」。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>ACT</dt><dd>Action。要固定一份、讀取，還是放掉。</dd></div></dl>
<!-- claim:PEL-CONTEXT -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">ACT＝01b 固定一份並讀取，已經有一份時失敗；ACT＝00b 讀已經固定的，沒有時失敗，兩種失敗都是 Command Sequence Error；ACT＝10b 放掉，沒有也不算錯；ACT＝11b 沒有就固定一份，一律回傳開頭的 512 bytes。固定之後發生的事件必須記錄，但不可以出現在這一份。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14, 文件頁 245-246,251, PDF 頁 271-272,277</p></details>
<div class="table-wrap"><table><caption>四種動作</caption><thead><tr><th scope="col">動作</th><th scope="col">結果</th><th scope="col">什麼時候會失敗</th></tr></thead><tbody><tr><td>固定並讀取</td><td>固定一份，開始給資料</td><td>已經有一份了</td></tr><tr><td>讀取</td><td>從固定的那份給資料</td><td>還沒有固定</td></tr><tr><td>放掉</td><td>不給資料</td><td>不會失敗，沒有也沒關係</td></tr><tr><td>固定並給開頭</td><td>給 512 bytes 的開頭</td><td>有沒有都可以</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">用「固定並給開頭」讀到 GNUM 是 41，看到總長 4 KiB，再分兩次讀完。最後再看一次開頭，還是 41，這份就可以用。中間新增的事件，下次再讀。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>GNUM</dt><dd>Generation Number。這一份的編號，用來確認前後讀到的是同一份。</dd></div></dl></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>固定的一份</td><td>persistent event log reporting context</td><td>重設控制器就會消失</td></tr><tr><td>四種動作</td><td>ACT（Action）＝01b、00b、10b、11b</td><td>照上表的順序</td></tr><tr><td>沒有固定，或重複固定</td><td>Command Sequence Error</td><td>不是裝置壞掉</td></tr><tr><td>讀 512 bytes 開頭（自己算的例子）</td><td>CDW10=007F030Dh</td><td>512 除以 4 減 1 是 7Fh</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-layout"><h2 id="heading-pel-layout"><span class="section-number">03</span> 從一筆走到下一筆</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">每一筆事件有自己的長度。算錯一次，後面全部都會讀錯。所以先算這一筆多長，再找下一筆。</span></p>
<!-- claim:PEL-LAYOUT -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">整份的開頭長 LHL＋20 bytes；一筆事件的開頭長 EHL＋3 bytes；整筆長 EHL＋3＋EL。EL 已經包含廠商資料（VSIL），所以事件內容是 EL－VSIL。LREV 是外層格式的版本，ETR 是事件內容格式的版本。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>LREV</dt><dd>Log Revision。外層格式的版本。</dd></div><div><dt>VSIL</dt><dd>Vendor Specific Information Length。廠商資料有多長。</dd></div><div><dt>EHL</dt><dd>Event Header Length。一筆事件的開頭有多長。</dd></div><div><dt>ETR</dt><dd>Event Type Revision。這種事件內容的格式版本。</dd></div><div><dt>LHL</dt><dd>Log Header Length。整份紀錄的開頭有多長。</dd></div><div><dt>EL</dt><dd>Event Length。開頭之後還有多長，包含廠商資料。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14, 文件頁 247-251, PDF 頁 273-277</p></details>
<div class="table-wrap"><table><caption>三個長度</caption><thead><tr><th scope="col">哪一段</th><th scope="col">多長</th><th scope="col">容易算錯</th></tr></thead><tbody><tr><td>整份的開頭</td><td>LHL 加 20</td><td>忘記加 20</td></tr><tr><td>一筆的開頭</td><td>EHL 加 3</td><td>忘記加 3</td></tr><tr><td>廠商資料加事件內容</td><td>EL</td><td>把廠商資料再加一次</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">自己算的例子：EHL 是 21，EL 是 20，其中廠商資料 4。開頭是 21＋3＝24，事件內容是 20－4＝16，整筆是 24＋20＝44。從 512 開始，下一筆就在 556。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>種類、格式版本</td><td>ET（Event Type）、ETR（Event Type Revision）</td><td>決定內容怎麼讀</td></tr><tr><td>三個長度</td><td>EHL（Event Header Length）、EL（Event Length）、VSIL（Vendor Specific Information Length）</td><td>整筆是 EHL＋3＋EL</td></tr><tr><td>什麼時候發生</td><td>Event Timestamp</td><td>每筆的開頭都有</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-health"><h2 id="heading-pel-health"><span class="section-number">04</span> 健康、診斷資料和溫度</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">三種和健康有關的事件：定期拍下的健康狀態、診斷資料的開頭、溫度跨過門檻的那一刻。它們說的都是當時，不是現在。</span></p>
<!-- claim:PEL-HEALTH -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">種類 01h 是整份 SMART / Health 資料的快照，每 24 個開機小時至少必須有一次。種類 0Ch 可以在產生 Telemetry 時記下前 512 bytes，不是完整內容。種類 0Dh 記錄溫度跨過門檻，裡面的數字是和門檻差幾度（Kelvin），不是溫度本身。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Telemetry</dt><dd>控制器或subsystem內部狀態的診斷資料；本篇事件只保存其header。</dd></div><div><dt>SMART</dt><dd>Self-Monitoring, Analysis and Reporting Technology。SSD 自己記錄的健康狀態：溫度、壽命、寫了多少。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14.2.1; 5.2.13.1.14.2.12; 5.2.13.1.14.2.13</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.1; 5.2.13.1.14.2.12; 5.2.13.1.14.2.13, 文件頁 252,264-266, PDF 頁 278,290-292</p></details>
<div class="table-wrap"><table><caption>三種和健康有關的事件</caption><thead><tr><th scope="col">事件</th><th scope="col">留下什麼</th><th scope="col">沒有什麼</th></tr></thead><tbody><tr><td>健康快照</td><td>當時整份 SMART 資料</td><td>兩次快照之間的變化</td></tr><tr><td>產生了診斷資料</td><td>只有開頭 512 bytes</td><td>完整的診斷內容</td></tr><tr><td>溫度跨過門檻</td><td>哪個門檻、差幾度</td><td>溫度本身要自己加回去</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">自己算的例子：警告溫度是 70 °C，事件說超過這個門檻 5 度，當時就是 75 °C。同一天稍早的健康快照寫 27 °C，兩個不衝突，因為時間不同。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>健康快照</td><td>SMART（Self-Monitoring, Analysis and Reporting Technology）/ Health Log Snapshot，種類 01h</td><td>512 bytes</td></tr><tr><td>產生了診斷資料</td><td>Telemetry Log Created，種類 0Ch</td><td>選用</td></tr><tr><td>溫度跨過門檻</td><td>Thermal Excursion，種類 0Dh</td><td>選用；差距以 Kelvin 表示，也就是差幾度</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-time"><h2 id="heading-pel-time"><span class="section-number">05</span> 換韌體、改時間、重新開機</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">這三種事件常常要一起看：要求換韌體，不代表換成功；重新開機那一筆，才會說實際用哪一版。時鐘如果改過，前後的時間不能直接相減。</span></p>
<!-- claim:PEL-TIME -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">種類 02h 在 Firmware Commit 完成時必須記錄，但不代表新韌體已經生效。種類 04h 在開機或重設完成時必須記錄，寫著生效的版本，以及每個控制器換韌體的結果。種類 03h 的內容是改變之前的時間，事件開頭的時間是改變之後的。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14.2.2; 5.2.13.1.14.2.3; 5.2.13.1.14.2.4; 5.2.30.1.8</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.2; 5.2.13.1.14.2.3; 5.2.13.1.14.2.4; 5.2.30.1.8, 文件頁 252-254,470-471, PDF 頁 278-280,496-497</p></details>
<div class="table-wrap"><table><caption>三種事件，各證明一件事</caption><thead><tr><th scope="col">事件</th><th scope="col">能證明</th><th scope="col">不能證明</th></tr></thead><tbody><tr><td>韌體命令完成</td><td>有人要求換成某一版，和命令的結果</td><td>新版已經在執行</td></tr><tr><td>時鐘改變</td><td>改之前是幾點、重設後過了多久</td><td>為什麼改</td></tr><tr><td>開機或重設</td><td>實際生效的版本、換韌體有沒有成功</td><td>為什麼重設</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">第一筆說要求換成 B 版，命令成功。下一筆開機事件說換韌體失敗，生效的還是 A 版。結論是更新沒有成功，雖然紀錄裡找得到 B。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>韌體命令完成</td><td>Firmware Commit，種類 02h</td><td>一定要支援</td></tr><tr><td>時鐘改變</td><td>Timestamp Change，種類 03h</td><td>一定要支援</td></tr><tr><td>開機或重設</td><td>Power-on or Reset，種類 04h</td><td>一定要支援</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-namespace"><h2 id="heading-pel-namespace"><span class="section-number">06</span> 誰建立、刪除、格式化了 namespace</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">磁碟不見了，或資料突然變空，可以從這裡找線索：什麼時候建立、刪除、格式化，當時指定了什麼。</span></p>
<!-- claim:PEL-NAMESPACE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">種類 06h 記錄成功的 Namespace Management 命令。NVM Command Set 規格補充了其中的 FLBAS（byte 32）和 DPS（byte 33）：建立時是主機指定的值，刪除一個 namespace 時是它原本的值，刪除全部時這兩個欄位保留。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div><div><dt>FLBAS</dt><dd>Formatted LBA Size。選擇區塊格式，也就是一塊多大、附加資料多少。</dd></div><div><dt>DPS</dt><dd>End-to-end Data Protection Type Settings。要不要在每塊資料旁邊放保護資訊，放哪一種。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §4.1.4.4</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §4.1.4.4, 文件頁 76-77, PDF 頁 76-77</p></details>
<div class="table-wrap"><table><caption>三種 namespace 事件</caption><thead><tr><th scope="col">事件</th><th scope="col">什麼時候記</th><th scope="col">要注意</th></tr></thead><tbody><tr><td>建立或刪除</td><td>命令成功之後</td><td>全部刪除時，有些欄位沒有意義</td></tr><tr><td>開始格式化</td><td>檢查過參數，動手之前</td><td>不代表已經格式化</td></tr><tr><td>格式化結束</td><td>已經動過資料，命令結束時</td><td>可能是失敗結束</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">有「開始格式化」，沒有「結束」，接著是一筆開機事件。很可能格式化到一半斷電了，那個 namespace 的資料不能再相信。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>建立或刪除</td><td>Change Namespace，種類 06h</td><td>支援那個命令就一定要記</td></tr><tr><td>格式化開始、結束</td><td>Format NVM Start、Format NVM Completion，種類 07h、08h</td><td>同上</td></tr><tr><td>格式、保護資訊的設定</td><td>FLBAS（Formatted LBA Size）、DPS（End-to-end Data Protection Type Settings）</td><td>由 NVM Command Set 規格定義</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-sanitize"><h2 id="heading-pel-sanitize"><span class="section-number">07</span> 清除資料：開始、驗證、結束</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">清除整顆 SSD 要很久。紀錄裡開始和結束是兩筆，要求驗證時中間還有一筆。要證明清乾淨，看結束那筆的結果。</span></p>
<!-- claim:PEL-SANITIZE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">種類 09h 在清除開始時必須記錄，種類 0Ah 在清除結束、進入 Idle 或失敗狀態時必須記錄。種類 0Eh 記錄進入 Media Verification，沒有事件內容。開始和結束事件的 NSID 是清除的對象，FFFFFFFFh 表示整個 NVM subsystem。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NSID</dt><dd>Namespace Identifier。namespace 的編號，命令用它說明要找哪一個。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14.2.9; 5.2.13.1.14.2.10; 5.2.13.1.14.2.14</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.9; 5.2.13.1.14.2.10; 5.2.13.1.14.2.14, 文件頁 261-262,266, PDF 頁 287-288,292</p></details>
<div class="table-wrap"><table><caption>三種清除事件</caption><thead><tr><th scope="col">事件</th><th scope="col">能說什麼</th><th scope="col">不能說什麼</th></tr></thead><tbody><tr><td>開始</td><td>清除已經開始，和要求了什麼</td><td>已經清完</td></tr><tr><td>媒體驗證</td><td>進入驗證階段</td><td>對象是誰；這一筆沒有內容</td></tr><tr><td>結束</td><td>成功或失敗，和對象</td><td>只看進度數字就說成功</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">結束事件的進度是最大值，但狀態寫著失敗。結論是失敗。進度到底，只表示不再進行了。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>開始、結束</td><td>Sanitize Start、Sanitize Completion，種類 09h、0Ah</td><td>支援 Sanitize 就一定要記</td></tr><tr><td>驗證</td><td>Sanitize Media Verification，種類 0Eh</td><td>選用，沒有內容</td></tr><tr><td>結果、進度</td><td>SSTAT（Sanitize Status）（裡面的 SOS（Sanitize Operation Status））、SPROG（Sanitize Progress）</td><td>先看 SOS</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-hardware"><h2 id="heading-pel-hardware"><span class="section-number">08</span> 硬體錯誤：先看是哪一種</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.01">08.01.</span><span class="paragraph-text">所有硬體錯誤都是同一種事件，裡面再用一個代碼分細項。後面的補充資料，格式跟著代碼改變。</span></p>
<!-- claim:PEL-HARDWARE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.02">08.02.</span><span class="paragraph-text">種類 05h 用 NSHEEC 區分硬體錯誤，AHEI 的格式和長度跟著改變：01h 到 03h 是 PCIe 的錯誤，08h 是沒有預告的斷電，0Bh 是超過時間還沒準備好；有些代碼沒有 AHEI。支援哪些代碼由廠商決定。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NSHEEC</dt><dd>NVM Subsystem Hardware Error Event Code。是哪一種硬體錯誤。</dd></div><div><dt>AHEI</dt><dd>Additional Hardware Error Information。硬體錯誤的補充資料，格式跟著錯誤種類改變。</dd></div><div><dt>PCIe</dt><dd>PCI Express。主機和 SSD 之間的連線。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14.2.5</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.5, 文件頁 254-258, PDF 頁 280-284</p></details>
<div class="table-wrap"><table><caption>幾類硬體錯誤</caption><thead><tr><th scope="col">哪一類</th><th scope="col">例子</th><th scope="col">補充資料</th></tr></thead><tbody><tr><td>PCIe 連線</td><td>收到錯誤、連線中斷</td><td>PCIe 的錯誤暫存器，或沒有</td></tr><tr><td>健康警告</td><td>備用空間不夠、變成唯讀</td><td>警告的種類</td></tr><tr><td>斷電</td><td>沒有預告的斷電</td><td>累計次數</td></tr><tr><td>開機太慢</td><td>超過說好的時間還沒準備好</td><td>是誰沒準備好</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="08.03">08.03.</span><span class="paragraph-text">紀錄裡連續好幾筆「沒有預告的斷電」，時間都在半夜三點。該查的是電源或排程，而不是 SSD 本身。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>硬體錯誤</td><td>NVM Subsystem Hardware Error，種類 05h</td><td>一定要支援，細項由廠商決定</td></tr><tr><td>代碼</td><td>NSHEEC（NVM Subsystem Hardware Error Event Code）</td><td>01h 到 03h 是 PCIe 錯誤，08h 是斷電，0Bh 是開機太慢</td></tr><tr><td>補充資料</td><td>AHEI（Additional Hardware Error Information）</td><td>有些代碼沒有</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-features"><h2 id="heading-pel-features"><span class="section-number">09</span> 誰改過設定</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="09.01">09.01.</span><span class="paragraph-text">有些設定改變時會記一筆，內容是當時的命令和資料。但不是每個設定都會記，找不到不代表沒改過。</span></p>
<!-- claim:PEL-FEATURES -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="09.02">09.02.</span><span class="paragraph-text">種類 0Bh：Set Features 成功、支援記錄這個設定，而且值真的改變時，必須記錄；值相同時可以記錄。規格的 O、P、NR 說的是記錄的要求，不是支不支援那個設定。SFEL 說明有幾個命令欄位、多少資料，以及有沒有結果的 DW0。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Set Features</dt><dd>改控制器設定的命令。</dd></div><div><dt>SFEL</dt><dd>Set Feature Event Layout。設定事件裡記了哪些東西、多長。</dd></div><div><dt>DW0</dt><dd>Dword 0。完成項目的第一個欄位，有些命令用它帶回少量結果。</dd></div><div><dt>P</dt><dd>Phase Tag，讓 host 判斷 CQ slot 是否包含新 completion 的翻轉 bit。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14.2.11</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.11, 文件頁 262-264, PDF 頁 288-290</p></details>
<div class="table-wrap"><table><caption>什麼時候會記</caption><thead><tr><th scope="col">情況</th><th scope="col">會不會記</th></tr></thead><tbody><tr><td>成功，而且值變了</td><td>支援記錄這個設定，就一定記</td></tr><tr><td>成功，但值跟原來一樣</td><td>可以不記</td></tr><tr><td>失敗</td><td>不記</td></tr><tr><td>不准記的設定</td><td>不記</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="09.03">09.03.</span><span class="paragraph-text">想知道誰改了溫度門檻，紀錄裡沒有。先查這顆會不會記這個設定；如果會，再想是不是太久以前被淘汰了。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>設定改變</td><td>Set Feature，種類 0Bh</td><td>選用</td></tr><tr><td>內容怎麼切</td><td>SFEL（Set Feature Event Layout）</td><td>命令欄位最多 6 格</td></tr><tr><td>裝置特性改變</td><td>Configurable Device Personality Change，種類 0Fh</td><td>選用</td></tr><tr><td>記錄的要求</td><td>O、P、NR</td><td>選用、不准、不建議</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-pel-extensions"><h2 id="heading-pel-extensions"><span class="section-number">10</span> 廠商自己加的事件</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="10.01">10.01.</span><span class="paragraph-text">廠商可以記自己的事件。看不懂內容沒關係，照長度跳過，不影響後面的事件。</span></p>
<!-- claim:PEL-EXTENSIONS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="10.02">10.02.</span><span class="paragraph-text">種類 10h 記錄 Exported NVM Subsystem 的建立、刪除和對照的改變。種類 DEh 由一串廠商描述組成，每段長 6＋VSEDL bytes，用 VSEDT 說明是名稱、文字、二進位還是整數。這和每筆事件都可能帶的廠商資料（VSI）是不同的兩層。種類 DFh 的內容由 TCG 定義。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>VSEDL</dt><dd>Vendor Specific Event Data Length。一小段廠商事件資料有多長。</dd></div><div><dt>VSEDT</dt><dd>Vendor Specific Event Data Type。一小段廠商事件資料是文字、數字還是別的。</dd></div><div><dt>TCG</dt><dd>Trusted Computing Group。制定儲存裝置加密和鎖定標準的組織。</dd></div><div><dt>VSI</dt><dd>Vendor Specific Information。任何事件都可能附帶的廠商資料。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.14.2.16; 5.2.13.1.14.2.17; 5.2.13.1.14.2.18</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.16; 5.2.13.1.14.2.17; 5.2.13.1.14.2.18, 文件頁 267-270, PDF 頁 293-296</p></details>
<div class="table-wrap"><table><caption>不是 NVMe 定義的內容</caption><thead><tr><th scope="col">種類</th><th scope="col">內容由誰定義</th><th scope="col">看不懂時</th></tr></thead><tbody><tr><td>廠商事件</td><td>廠商，用小段組成</td><td>照長度跳過</td></tr><tr><td>每筆都可能有的廠商資料</td><td>廠商</td><td>照長度跳過</td></tr><tr><td>TCG 事件</td><td>TCG 這個組織</td><td>看 TCG 的規格</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="10.03">10.03.</span><span class="paragraph-text">廠商事件的第一小段是名稱「TEMP」，第二小段是一個整數。沒有廠商文件，只能說「有一個叫 TEMP 的值」，不能猜它是溫度幾度。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>廠商事件</td><td>Vendor Specific Event，種類 DEh</td><td>由 Vendor Specific Event Descriptor 組成</td></tr><tr><td>TCG 事件</td><td>TCG Defined，種類 DFh</td><td>內容由 TCG 定義</td></tr><tr><td>對照事件</td><td>Exported NVM Subsystem Change，種類 10h</td><td>選用</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><section id="spec-route"><h2>想看規格原文，照這個順序翻（第一次讀可以跳過）</h2>
<p class="reader-paragraph"><span class="paragraph-number figure-paragraph-number" aria-label="R-1">R-1</span><span class="paragraph-text">用上面的全貌與案例先講清楚問題，再依PDF檢視器頁碼往後讀。Base完整走完這一節後，只切一次到NVM；中文教學已解釋必要引用，不需要為每個欄位來回翻頁。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">頁碼順序</th><th scope="col">起點標題</th><th scope="col">講解重點與停止位置</th></tr></thead><tbody><tr><td>R1 · Base PDF 270–272</td><td>5.2.13.1.14</td><td>先講保存範圍與限制，再沿ACT四種動作說明context生命週期。270頁從本節標題開始，略過前面的ANA表尾。 停止於 Figure233 之前。</td></tr><tr><td>R2 · Base PDF 273–277</td><td>Figure233</td><td>由log header走到共同event header，再用ECRH與事件類型表收束。只讀本篇範圍內的欄位。 停止於 5.2.13.1.14.2.1 之前。</td></tr><tr><td>R3 · Base PDF 278–284</td><td>5.2.13.1.14.2.1</td><td>SMART快照→韌體→時鐘→重設→硬體。先說每種事件能證明什麼，再看該種附加資料。 停止於 5.2.13.1.14.2.6 之前。</td></tr><tr><td>R4 · Base PDF 284–290</td><td>5.2.13.1.14.2.6</td><td>Namespace、Format、Sanitize與Set Feature，再到Telemetry。Figure247的FLBAS／DPS先說用途，最後切NVM時補格式。 停止於 5.2.13.1.14.2.13 之前。</td></tr><tr><td>R5 · Base PDF 291–296</td><td>5.2.13.1.14.2.13</td><td>溫度、Media Verification、Personality、實體映射與廠商描述子。296頁讀完TCG事件段落，在下一log標題前停止。 停止於 5.2.13.1.15 之前。</td></tr><tr><td>R6 · NVM PDF 76–77</td><td>4.1.4.4</td><td>只切一次文件，從Persistent Event Log標題讀到Figure112，補齊Create／單一Delete／Delete All的FLBAS與DPS來源。 停止於 4.1.4.5 之前。</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>header</dt><dd>資料前端的共同說明區，記載種類、大小、版本等讀取內容所需資訊。</dd></div><div><dt>ECRH</dt><dd>Establish Context and Read Header，支援ACT3及GNUM的能力位。</dd></div><div><dt>ANA</dt><dd>Asymmetric Namespace Access。同一個 namespace 從不同控制器走，速度或可用狀態可以不同。</dd></div></dl>
</section></section>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-persistent-event-log/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:pel-existing -->
<details class="review-question" id="qa-pel-existing"><summary>1. 「固定並給開頭」成功了，開頭說之前沒有固定的一份。還要再固定一次嗎？</summary>
<div data-qa-answer="pel-existing"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.01">12.01.</span><span class="paragraph-text">不用。它說的是命令之前沒有，現在已經固定好了。再固定一次反而會失敗，直接讀取就好。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14, 文件頁 245-246,251, PDF 頁 271-272,277</p>
</details></details>
<!-- qa:pel-length -->
<details class="review-question" id="qa-pel-length"><summary>2. 開頭 24 bytes，EL 是 20，其中廠商資料 4。整筆是 44 還是 48？</summary>
<div data-qa-answer="pel-length"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.02">12.02.</span><span class="paragraph-text">44。EL 已經把廠商資料算進去了，不能再加一次。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14, 文件頁 247-251, PDF 頁 273-277</p>
</details></details>
<!-- qa:pel-snapshot -->
<details class="review-question" id="qa-pel-snapshot"><summary>3. 事件裡有一份 Telemetry 的開頭，能從這裡讀到完整的診斷資料嗎？</summary>
<div data-qa-answer="pel-snapshot"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.03">12.03.</span><span class="paragraph-text">不行。這裡只有 512 bytes 的開頭。完整內容要另外讀 Telemetry，而且現在的可能已經是新的一份。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.1; 5.2.13.1.14.2.12; 5.2.13.1.14.2.13, 文件頁 252,264-266, PDF 頁 278,290-292</p>
</details></details>
<!-- qa:pel-mapping -->
<details class="review-question" id="qa-pel-mapping"><summary>4. 刪除 namespace 的事件裡有格式編號 2，表示區塊大小是 2 嗎？</summary>
<div data-qa-answer="pel-mapping"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.04">12.04.</span><span class="paragraph-text">不是。2 是「第幾種格式」，大小要查裝置的格式表。而且如果是刪除全部，這個欄位沒有意義。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §4.1.4.4, 文件頁 76-77, PDF 頁 76-77</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §4.1.5.1; 4.1.6, 文件頁 85-87,112-113, PDF 頁 85-87,112-113</p>
</details></details>
<!-- qa:pel-completion -->
<details class="review-question" id="qa-pel-completion"><summary>5. 清除結束的事件，進度是最大值，可以說清乾淨了嗎？</summary>
<div data-qa-answer="pel-completion"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.05">12.05.</span><span class="paragraph-text">不行，要看狀態。失敗時進度也可能是最大值。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.9; 5.2.13.1.14.2.10; 5.2.13.1.14.2.14, 文件頁 261-262,266, PDF 頁 287-288,292</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.38, 文件頁 314-316, PDF 頁 340-342</p>
</details></details>
<!-- qa:pel-missing -->
<details class="review-question" id="qa-pel-missing"><summary>6. 找不到某個設定改變的事件，能說沒有人改過嗎？</summary>
<div data-qa-answer="pel-missing"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.06">12.06.</span><span class="paragraph-text">不能。可能這顆不記這個設定，也可能被淘汰了，或發生在你固定這一份之後。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14.2.11, 文件頁 262-264, PDF 頁 288-290</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14, 文件頁 244-245, PDF 頁 270-271</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.14, 文件頁 245-246,251, PDF 頁 271-272,277</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p><p>NVM Express NVM Command Set Specification, Revision 1.3</p></details></footer>
</div>
