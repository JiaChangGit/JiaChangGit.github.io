---
detail: /DOCS/nvme-spec-report/base-ch1-2/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4 第 1、2 章：規格語言、PCIe 佇列與儲存模型"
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
[English]({% post_url 2026-08-28-nvme-base-ch1-2-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">你按下「開啟檔案」，作業系統請 SSD 讀一段資料，幾十微秒後就拿到了。中間主機和 SSD 說的就是 NVMe。規格有好幾百頁，第一次翻常常不知道從哪裡開始。這篇講規格第 1、2 章：先看一次讀取怎麼來回，再認識規格怎麼分工、儲存空間怎麼分層，最後是讀數字的規則。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>命令和結果都放在佇列裡</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">主機把命令放進一條佇列，控制器自己來拿；做完把結果放進另一條。</span></p></article>
<article><span class="axis-number">02</span><h3>讀寫的對象是 namespace</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">namespace 是一塊格式化好的空間，控制器是通往它的入口。兩個不是同一個東西。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div></dl></article>
<article><span class="axis-number">03</span><h3>先看單位，再讀數字</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">同一個 3，可能是 3，也可能是 4；可能是 bytes，也可能是 4 bytes 一組。</span></p></article>
</div>
<div class="overview-connections"><h3>一次讀取的來回</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。主機和控制器之間有兩條佇列，都放在記憶體裡。①主機把命令寫進提交佇列（Submission Queue，SQ），②寫一個叫 doorbell 的暫存器，告訴控制器「有新命令」。③控制器來拿命令，④讀出資料，直接寫到主機指定的記憶體，⑤最後把結果寫進完成佇列（Completion Queue，CQ）。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>doorbell</dt><dd>門鈴暫存器；主機寫它，通知控制器佇列有新進度。</dd></div><div><dt>CQ</dt><dd>Completion Queue。完成佇列，控制器把每個命令的結果放在這裡。</dd></div><div><dt>SQ</dt><dd>Submission Queue。提交佇列，主機把命令放在這裡，等控制器來拿。</dd></div></dl>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">這樣做的好處是不用一來一往地等。主機可以一次放很多命令，控制器也可以同時做好幾個，先做完的先回報。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 312" role="img"><title>讀一次檔案</title><desc>圖 1　一次讀取的來回。命令和結果都放在佇列裡，主機和控制器各自去拿；②的門鈴只是通知，裡面沒有命令。</desc><rect x="6" y="10" width="128" height="290" rx="6" class="v-command"/><text x="70" y="36" text-anchor="middle" font-size="17" font-weight="700">主機</text><rect x="286" y="10" width="128" height="290" rx="6" class="v-object"/><text x="350" y="36" text-anchor="middle" font-size="17" font-weight="700">控制器</text><rect x="18" y="76" width="104" height="44" rx="6" class="v-decision"/><text x="70" y="95" text-anchor="middle" font-size="13" font-weight="700">提交佇列</text><text x="70" y="112" text-anchor="middle" font-size="12" font-weight="400">SQ</text><rect x="18" y="238" width="104" height="44" rx="6" class="v-success"/><text x="70" y="257" text-anchor="middle" font-size="13" font-weight="700">完成佇列</text><text x="70" y="274" text-anchor="middle" font-size="12" font-weight="400">CQ</text><text x="70" y="66" text-anchor="middle" font-size="13" font-weight="400">① 寫下命令</text><path d="M134,60 L286,60" class="v-line"/><path d="M279,55 L286,60 L279,65" class="v-line"/><text x="210" y="53" text-anchor="middle" font-size="13" font-weight="400">② 按門鈴</text><path d="M286,108 L122,108" class="v-line"/><path d="M129,103 L122,108 L129,113" class="v-line"/><text x="210" y="101" text-anchor="middle" font-size="13" font-weight="400">③ 來拿命令</text><text x="350" y="176" text-anchor="middle" font-size="13" font-weight="400">④ 讀 namespace</text><text x="350" y="194" text-anchor="middle" font-size="13" font-weight="400">把資料送回</text><path d="M286,186 L134,186" class="v-line"/><path d="M141,181 L134,186 L141,191" class="v-line"/><text x="210" y="179" text-anchor="middle" font-size="13" font-weight="400">資料</text><path d="M286,260 L122,260" class="v-line"/><path d="M129,255 L122,260 L129,265" class="v-line"/><text x="210" y="253" text-anchor="middle" font-size="13" font-weight="400">⑤ 放下結果</text></svg></div><figcaption>圖 1　一次讀取的來回。命令和結果都放在佇列裡，主機和控制器各自去拿；②的門鈴只是通知，裡面沒有命令。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-family"><h2 id="heading-family"><span class="section-number">01</span> 哪一份規格管什麼</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">NVMe 不是一份規格，是一家。最常用三份：共同規則看 Base，讀寫命令看 I/O Command Set，PCIe 上怎麼送看 Transport。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Transport</dt><dd>命令實際怎麼送到裝置，例如經過 PCIe。</dd></div><div><dt>PCIe</dt><dd>PCI Express。主機和 SSD 之間的連線。</dd></div><div><dt>I/O</dt><dd>Input/Output，對 namespace 執行資料輸入與輸出的操作類別。</dd></div></dl>
<!-- claim:BASE12-FAMILY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">Base 規格定義共同的 NVMe 協定，Transport 規格說明怎麼搭配某種連線，I/O Command Set 規格擴充命令和資料結構。規格的 Figure 1 表示彼此的適用關係，不是階層，也不是協定堆疊。</span></p><details class="source-note"><summary>來源：Base 2.4 §1.1.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §1.1.1, 文件頁 1, PDF 頁 27</p></details>
<div class="table-wrap"><table><caption>先找對規格</caption><thead><tr><th scope="col">想查的事</th><th scope="col">看哪一份</th><th scope="col">例子</th></tr></thead><tbody><tr><td>佇列、管理命令、紀錄、設定</td><td>Base</td><td>怎麼更新韌體</td></tr><tr><td>讀寫命令、區塊格式</td><td>I/O Command Set</td><td>Read 命令的欄位</td></tr><tr><td>暫存器放在哪、中斷怎麼送</td><td>PCIe Transport</td><td>門鈴的位址</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">想知道 Read 命令要填什麼：欄位的意思在 NVM Command Set，命令共同的格式在 Base，命令放在哪裡的記憶體、怎麼通知控制器，則要看 PCIe Transport。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>共同的規格</td><td>NVM Express Base Specification</td><td>這篇講它的第 1、2 章</td></tr><tr><td>一定、建議、可以</td><td>shall、should、may</td><td>要求的強弱</td></tr><tr><td>保留、選用</td><td>reserved、optional</td><td>保留的要填 0</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-objects"><h2 id="heading-objects"><span class="section-number">02</span> 儲存空間怎麼分層，怎麼走進去</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">一顆 SSD 裡，從外到內可以分好幾層，最裡面才是 namespace，也就是作業系統看到的磁碟。控制器是走進去的門，一顆 SSD 可以有好幾扇。</span></p>
<!-- claim:BASE12-STORAGE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">儲存模型的層級：每個 domain 屬於一個 NVM subsystem，每個 Endurance Group 屬於一個 domain，裡面是 NVM Set 或 Reclaim Group，再裡面是 namespace。主機經過控制器存取的格式化空間，就是 namespace。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Endurance Group</dt><dd>耐用度群組：一起計算磨損、共用備用空間的一塊儲存空間。</dd></div><div><dt>NVM subsystem</dt><dd>主機對面的整個儲存裝置：裡面有 controller 和對外的 port，也可以有 namespace 和存放資料的媒體。</dd></div><div><dt>Reclaim Group</dt><dd>由一個或多個 Reclaim Unit 組成的一組儲存空間。</dd></div><div><dt>NVM Set</dt><dd>SSD 裡分開的一組空間，組和組之間互不影響速度，裡面可以放好幾個 namespace。</dd></div><div><dt>domain</dt><dd>裝置內部的一個部分，有自己的電源和狀態；多數 SSD 只有一個。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §2.3.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §2.3.1, 文件頁 26-33, PDF 頁 52-59</p></details>
<div class="table-wrap"><table><caption>三種常見的接法</caption><thead><tr><th scope="col">用法</th><th scope="col">誰、經過什麼、到哪裡</th><th scope="col">為了什麼</th></tr></thead><tbody><tr><td>多路徑（multi-path I/O）</td><td>一台主機，兩條獨立的路，同一個 namespace</td><td>一條斷了還有另一條</td></tr><tr><td>共用（namespace sharing）</td><td>兩台主機，不同的控制器，同一個 namespace</td><td>一起使用同一份資料</td></tr><tr><td>虛擬化（SR-IOV）</td><td>一個裝置變成好幾個功能</td><td>分給不同的虛擬機</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>namespace sharing</dt><dd>兩台以上的主機，經過不同的控制器使用同一個 namespace。</dd></div><div><dt>multi-path I/O</dt><dd>同一台主機有兩條以上獨立的路，可以到同一個 namespace。</dd></div><div><dt>SR-IOV</dt><dd>Single Root I/O Virtualization。一個 PCIe 裝置假裝成好幾個，分給不同的虛擬機。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">兩台主機各接一個控制器，都能用 5 號 namespace。資料只有一份，在兩邊的編號都是 5。兩台同時寫，順序要自己協調，裝置不管。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>整顆裝置</td><td>NVM（Non-Volatile Memory）subsystem</td><td>裡面有控制器、連接埠和儲存媒體</td></tr><tr><td>儲存的分層</td><td>domain、Endurance Group、NVM Set、namespace</td><td>從外到內</td></tr><tr><td>寫入時指定放哪裡的分法</td><td>Reclaim Group、Reclaim Unit</td><td>搭配 Flexible Data Placement，和 NVM Set 二選一</td></tr><tr><td>每條路不一樣</td><td>asymmetric controller behavior</td><td>第 2.4.2 節</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-queues"><h2 id="heading-queues"><span class="section-number">03</span> 兩條佇列，一來一回</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">命令走提交佇列（SQ），結果走完成佇列（CQ）。管理用的一對一定有；讀寫用的可以開很多，好幾條提交佇列也可以共用一條完成佇列。</span></p>
<!-- claim:BASE12-QUEUE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">在 PCIe 上，提交佇列和完成佇列都放在記憶體裡。多條讀寫用的提交佇列可以共用一條完成佇列；管理用的提交佇列和完成佇列永遠是一對一。</span></p><details class="source-note"><summary>來源：Base 2.4 §2.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §2.1, 文件頁 21-23, PDF 頁 47-49</p></details>
<div class="table-wrap"><table><caption>佇列的配法</caption><thead><tr><th scope="col">佇列</th><th scope="col">怎麼配對</th><th scope="col">用途</th></tr></thead><tbody><tr><td>管理用（Admin）</td><td>一定是一對一</td><td>設定、查詢、建立其他佇列</td></tr><tr><td>讀寫用（I/O），一對一</td><td>每個處理器核心一對</td><td>各做各的，不用搶</td></tr><tr><td>讀寫用，多對一</td><td>幾條提交佇列共用一條完成佇列</td><td>由同一個程式收結果</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>Admin</dt><dd>Administrative，建立、設定、查詢或管理 controller 與 queue 的控制路徑。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">3 號和 4 號提交佇列都送出編號 5 的命令，結果都回到同一條完成佇列。只看「命令 5 完成了」分不出是哪一個，要連佇列編號一起看。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>提交佇列、完成佇列</td><td>Submission Queue（SQ）、Completion Queue（CQ）</td><td>在 PCIe 上放在記憶體裡</td></tr><tr><td>一筆命令、一筆結果</td><td>SQE（Submission Queue Entry）、CQE（Completion Queue Entry）</td><td>命令固定 64 bytes</td></tr><tr><td>認出是哪個命令</td><td>SQID（Submission Queue Identifier）、CID（Command Identifier）</td><td>兩個一起看</td></tr><tr><td>資料放在哪裡</td><td>PRP（Physical Region Page）、SGL（Scatter Gather List）</td><td>兩種寫法</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-numbers"><h2 id="heading-numbers"><span class="section-number">04</span> 讀數字之前，先看三件事</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">規格裡的數字，要先看用哪種進位寫、單位是什麼、從 0 還是從 1 算起。三個都對，數字才有意義。</span></p>
<!-- claim:BASE12-NUMBERS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">十六進位的數字用 h 結尾，二進位用 b 結尾，其他是十進位。大小有十進位單位（k、M、G）和二進位單位（Ki、Mi、Gi），倍率不同。沒有特別說明時，數值是從 1 算起。</span></p><details class="source-note"><summary>來源：Base 2.4 §1.4.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §1.4.2, 文件頁 3-5, PDF 頁 29-31</p></details>
<div class="table-wrap"><table><caption>同樣幾個字，差很多</caption><thead><tr><th scope="col">寫法</th><th scope="col">是多少</th><th scope="col">怎麼看出來</th></tr></thead><tbody><tr><td>1000</td><td>一千</td><td>後面沒有字母，是十進位</td></tr><tr><td>1000b</td><td>八</td><td>b 是二進位</td></tr><tr><td>1000h</td><td>四千零九十六</td><td>h 是十六進位</td></tr><tr><td>從 0 算起的 3</td><td>四</td><td>欄位說明寫著 0’s based</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">自己算的例子：要讀 512 bytes，欄位以 4 bytes 為單位、從 0 算起。512 除以 4 是 128，再減 1，填 127。忘了減 1，就會多讀 4 bytes。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>從 0 算起</td><td>0’s based value</td><td>0 代表 1</td></tr><tr><td>4 bytes 一組</td><td>dword</td><td>規格裡最常見的單位</td></tr><tr><td>十進位、二進位的容量單位</td><td>KB、MB、GB；KiB、MiB、GiB</td><td>1,000 的倍數；1,024 的倍數</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>哪一份規格管什麼</td><td>Base 2.4 §1.1.1 · Base 2.4 §2.3.2</td></tr><tr><td>儲存空間怎麼分層，怎麼走進去</td><td>Base 2.4 §2.3.1 · Base 2.4 §2.3.3 · Base 2.4 §2.4.1 · Base 2.4 §2.4.2</td></tr><tr><td>兩條佇列，一來一回</td><td>Base 2.4 §2.1 · Base 2.4 §2.3.3</td></tr><tr><td>讀數字之前，先看三件事</td><td>Base 2.4 §1.4.2 · Base 2.4 §1.4.3</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-ch1-2/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-ch1-2-spec-family -->
<details class="review-question" id="qa-base-ch1-2-spec-family"><summary>1. 想完整了解一次讀取，為什麼要翻三份規格？</summary>
<div data-qa-answer="base-ch1-2-spec-family"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">因為分工不同：命令的意思在 NVM Command Set，佇列和共同格式在 Base，經過 PCIe 怎麼送在 Transport。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §1.1.1, 文件頁 1, PDF 頁 27</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §2.3.2, 文件頁 33, PDF 頁 59</p>
</details></details>
<!-- qa:base-ch1-2-queue-doorbell -->
<details class="review-question" id="qa-base-ch1-2-queue-doorbell"><summary>2. 主機按門鈴的時候，命令在哪裡？</summary>
<div data-qa-answer="base-ch1-2-queue-doorbell"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">已經在提交佇列裡了。門鈴只說尾端移到哪裡，控制器知道之後，再自己去佇列拿。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §2.1, 文件頁 21-23, PDF 頁 47-49</p>
</details></details>
<!-- qa:base-ch1-2-shared-namespace -->
<details class="review-question" id="qa-base-ch1-2-shared-namespace"><summary>3. 兩個控制器都看得到同一個 namespace，資料有兩份嗎？</summary>
<div data-qa-answer="base-ch1-2-shared-namespace"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">沒有，只有一份。控制器是入口，兩個入口通到同一個空間。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §2.3.3, 文件頁 33-35, PDF 頁 59-61</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §2.4.1, 文件頁 35-37, PDF 頁 61-63</p>
</details></details>
<!-- qa:base-ch1-2-units -->
<details class="review-question" id="qa-base-ch1-2-units"><summary>4. 長度欄位寫 3，就是 3 bytes 嗎？</summary>
<div data-qa-answer="base-ch1-2-units"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.04">06.04.</span><span class="paragraph-text">不一定。如果單位是 dword、從 0 算起，3 代表 4 個 dword，也就是 16 bytes。要先看欄位說明。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §1.4.2, 文件頁 3-5, PDF 頁 29-31</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §1.4.3, 文件頁 5, PDF 頁 31</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
