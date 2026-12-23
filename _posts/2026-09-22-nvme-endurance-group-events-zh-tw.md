---
permalink: /nvme/endurance-group-events-zh-tw/
detail: /DOCS/nvme-spec-report/base-endurance-group-events/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Endurance Group：健康資訊、事件清單與通知設定"
date: 2026-09-22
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
[English]({% post_url 2026-09-22-nvme-endurance-group-events-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">一顆大容量 SSD 分給幾個客戶用，其中一個每天寫入特別多。快閃記憶體能寫的次數有限，他那一塊會比別人先磨損。只看整顆的健康狀況，會被平均掉，看不出來。NVMe 可以把空間分成幾個耐用度群組（Endurance Group），每一群各算各的磨損和備用空間，出問題時也分開通知。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Endurance Group</dt><dd>耐用度群組：一起計算磨損、共用備用空間的一塊儲存空間。</dd></div><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>先選，才會通知</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">哪一群的哪種警告要通知，主機要先設定。沒選的警告照樣存在，只是不會通知。</span></p></article>
<article><span class="axis-number">02</span><h3>通知不會說是哪一群</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">通知只說「名單變了」。看名單才知道是哪一群，讀那一群的資料才知道是什麼警告。</span></p></article>
<article><span class="axis-number">03</span><h3>看過不等於修好</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">主機說「看過了」，只是把這一群從名單拿掉。備用空間不夠還是不夠。</span></p></article>
</div>
<div class="overview-connections"><h3>從警告到處理完</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。管理員先替每一群①選好要知道的警告。某一天 7 號群組的備用空間不夠了②，裝置把 7 號加進一份名單，再發通知③。主機收到通知後④先讀名單，看到 7 號，再讀 7 號的詳細資料，才知道是備用空間的問題。處理完，⑤告訴裝置「看過了」，7 號就離開名單。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">為什麼要多一份名單？因為群組可能很多，通知又很小，放不下是哪一群。先看名單，就不必一群一群問。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 414" role="img"><title>從警告到處理完</title><desc>圖 1　主機先選好要知道哪些警告。發生之後，通知只說「名單變了」，主機要自己看名單是哪一群，再去讀那一群的詳細資料。</desc><rect x="30" y="8" width="360" height="60" rx="6" class="v-command"/><text x="210" y="34" text-anchor="middle" font-size="16" font-weight="700">① 主機選好要知道的警告</text><text x="210" y="56" text-anchor="middle" font-size="13" font-weight="400">每一群各設一次</text><path d="M210,68 L210,92" class="v-line"/><path d="M205,85 L210,92 L215,85" class="v-line"/><rect x="30" y="92" width="360" height="60" rx="6" class="v-decision"/><text x="210" y="118" text-anchor="middle" font-size="16" font-weight="700">② 7 號群組出現警告</text><text x="210" y="140" text-anchor="middle" font-size="13" font-weight="400">例如備用空間不夠</text><path d="M210,152 L210,176" class="v-line"/><path d="M205,169 L210,176 L215,169" class="v-line"/><rect x="30" y="176" width="360" height="60" rx="6" class="v-object"/><text x="210" y="202" text-anchor="middle" font-size="16" font-weight="700">③ 裝置把 7 號加進名單，發通知</text><text x="210" y="224" text-anchor="middle" font-size="13" font-weight="400">通知沒有說是哪一群</text><path d="M210,236 L210,260" class="v-line"/><path d="M205,253 L210,260 L215,253" class="v-line"/><rect x="30" y="260" width="360" height="60" rx="6" class="v-command"/><text x="210" y="286" text-anchor="middle" font-size="16" font-weight="700">④ 主機讀名單，看到 7 號</text><text x="210" y="308" text-anchor="middle" font-size="13" font-weight="400">再讀 7 號的詳細資料</text><path d="M210,320 L210,344" class="v-line"/><path d="M205,337 L210,344 L215,337" class="v-line"/><rect x="30" y="344" width="360" height="60" rx="6" class="v-success"/><text x="210" y="370" text-anchor="middle" font-size="16" font-weight="700">⑤ 處理完，說「看過了」</text><text x="210" y="392" text-anchor="middle" font-size="13" font-weight="400">7 號離開名單</text></svg></div><figcaption>圖 1　主機先選好要知道哪些警告。發生之後，通知只說「名單變了」，主機要自己看名單是哪一群，再去讀那一群的詳細資料。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-ege-model"><h2 id="heading-ege-model"><span class="section-number">01</span> 什麼是耐用度群組</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">一個耐用度群組是一塊一起計算磨損的空間。群組裡可以再分 NVM Set，NVM Set 裡才是 namespace。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div><div><dt>NVM Set</dt><dd>SSD 裡分開的一組空間，組和組之間互不影響速度，裡面可以放好幾個 namespace。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl>
<!-- claim:EGE-MODEL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">LID 09h 是一個耐用度群組的詳細資料，512 bytes；LID 0Fh 列出有事件等著處理的群組；FID 18h 替每一群選擇哪些警告要列進去。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>FID</dt><dd>Feature Identifier。設定項目的編號。</dd></div><div><dt>LID</dt><dd>Log Page Identifier。紀錄的編號，讀紀錄時用它指定要哪一份。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.10, 5.2.13.1.15, 5.2.30.1.17</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.10, 5.2.13.1.15, 5.2.30.1.17, 文件頁 237-239,270,478, PDF 頁 263-265,296,504</p></details>
<div class="table-wrap"><table><caption>三個問題，三個地方</caption><thead><tr><th scope="col">想知道</th><th scope="col">去哪裡看</th><th scope="col">怎麼指定是哪一群</th></tr></thead><tbody><tr><td>這一群現在怎麼樣</td><td>群組的詳細資料</td><td>讀的時候給群組編號</td></tr><tr><td>有哪些群組在等人處理</td><td>事件名單</td><td>不用指定，名單會列出來</td></tr><tr><td>這一群的哪些警告要通知</td><td>事件設定</td><td>每一群各設一次</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">7 號群組裡有 Set A 和 Set B。想看它的磨損，要給群組編號 7，不能給 Set B 的編號，也不能給某個 namespace 的編號。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>耐用度群組</td><td>Endurance Group，ENDGID（Endurance Group Identifier）</td><td>編號 0 不能用</td></tr><tr><td>群組的詳細資料</td><td>Endurance Group Information，LID（Log Page Identifier）09h</td><td>一群一份</td></tr><tr><td>事件名單</td><td>Endurance Group Event Aggregate，LID（Log Page Identifier）0Fh</td><td>整顆一份</td></tr><tr><td>事件設定</td><td>Endurance Group Event Configuration，FID（Feature Identifier）18h</td><td>用 Set Features 設</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-ege-health"><h2 id="heading-ege-health"><span class="section-number">02</span> 看懂警告和壽命百分比</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">群組的詳細資料最前面是警告（EGCW），一共三種。後面有備用空間（AVSP）和估計用掉的壽命（PUSED），這兩個是百分比。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>PUSED</dt><dd>Percentage Used。估計壽命用掉百分之幾，可以超過 100。</dd></div><div><dt>AVSP</dt><dd>Available Spare。備用空間還剩百分之幾。</dd></div><div><dt>EGCW</dt><dd>Endurance Group Critical Warning。這個群組目前有哪些警告。</dd></div></dl>
<!-- claim:EGE-HEALTH -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">LID 09h 的警告（EGCW）是處理 Get Log Page 那一刻的狀態，可能和通知發生時不同。bit 0 是備用空間低於門檻，bit 2 是可靠度下降，bit 3 是整群的 namespace 因為寫入保護設定以外的原因變成只能讀。PUSED＝100 表示估計的耐用度用完了，不一定表示已經故障。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Get Log Page</dt><dd>讀紀錄的命令，用編號說明要哪一份。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.10</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.10, 文件頁 238, PDF 頁 264</p></details>
<div class="table-wrap"><table><caption>三種警告</caption><thead><tr><th scope="col">警告</th><th scope="col">意思</th><th scope="col">怎麼辦</th></tr></thead><tbody><tr><td>備用空間低於門檻</td><td>壞掉的區塊快沒有替補了</td><td>安排更換</td></tr><tr><td>可靠度下降</td><td>發生不少媒體或內部錯誤</td><td>先備份</td></tr><tr><td>整群只能讀</td><td>不是有人設了保護，是裝置自己擋下寫入</td><td>把資料搬走</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">7 號群組說備用空間剩 8%，門檻是 10%，壽命已用 103%。前兩個數字說明為什麼有警告。103% 只表示超過廠商原先估計的壽命，不代表已經壞了。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>三種警告</td><td>EGCW（Endurance Group Critical Warning）：EGASB（Endurance Group Available Spare Below）、EGDR（Endurance Group Degraded Reliability）、EGRO（Endurance Group Read-Only）</td><td>可以同時成立</td></tr><tr><td>備用空間和門檻</td><td>AVSP（Available Spare）、AVSPT（Available Spare Threshold）</td><td>百分比</td></tr><tr><td>用掉的壽命</td><td>PUSED（Percentage Used）</td><td>超過 254 一律寫成 255</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-ege-traffic"><h2 id="heading-ege-traffic"><span class="section-number">03</span> 寫了多少，要看清楚算的是誰</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">同樣是「寫了多少」，有一個只算主機要求的（DUW），有一個連裝置自己搬資料都算（MUW）。後者通常比較大。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>DUW</dt><dd>Data Units Written。主機要求寫了多少，不含內部整理。</dd></div><div><dt>MUW</dt><dd>Media Units Written。實際寫進媒體多少，包含內部整理。</dd></div></dl>
<!-- claim:EGE-TRAFFIC -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">EE、DUR、DUW、MUW 以 1,000,000,000 bytes 為單位，往上進位，0 表示不回報。DUR 和 DUW 不含控制器內部的讀寫，MUW 包含主機和控制器的寫入。HRC、HWC 是完成的命令數。TEGCAP、UEGCAP 是容量，單位是 bytes，0 也是不回報。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>TEGCAP</dt><dd>Total Endurance Group Capacity。這個群組總共多大，單位是 bytes。</dd></div><div><dt>UEGCAP</dt><dd>Unallocated Endurance Group Capacity。這個群組還有多少沒分出去，單位是 bytes。</dd></div><div><dt>DUR</dt><dd>Data Units Read。主機要求讀了多少，不含內部整理。</dd></div><div><dt>HRC</dt><dd>Host Read Commands。完成了幾個讀取類的命令。</dd></div><div><dt>HWC</dt><dd>Host Write Commands。完成了幾個寫入類的命令。</dd></div><div><dt>EE</dt><dd>Endurance Estimate。估計一輩子總共可以寫入多少。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.10</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.10, 文件頁 238-239, PDF 頁 264-265</p></details>
<div class="table-wrap"><table><caption>幾種容易混淆的數字</caption><thead><tr><th scope="col">數字</th><th scope="col">算什麼</th><th scope="col">注意</th></tr></thead><tbody><tr><td>讀了多少、寫了多少（DUR、DUW）</td><td>主機要求的</td><td>不含內部整理</td></tr><tr><td>媒體實際寫了多少（MUW）</td><td>主機加上裝置自己的</td><td>磨損看這個</td></tr><tr><td>命令數（HRC、HWC）</td><td>完成了幾個</td><td>不是資料量</td></tr><tr><td>容量（TEGCAP、UEGCAP）</td><td>總共、還沒分出去的</td><td>單位是 bytes</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">自己算的例子：數字以十億 bytes 為單位，而且無條件進位。看到 3，實際是 2,000,000,001 到 3,000,000,000 bytes 之間。主機寫 3、媒體寫 5，只能說大約多寫了三分之二，不能說剛好是 1.667 倍。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>主機讀寫的量</td><td>DUR（Data Units Read）、DUW（Data Units Written）</td><td>單位是十億 bytes，往上進位</td></tr><tr><td>媒體寫入的量</td><td>MUW（Media Units Written）</td><td>包含裝置內部的寫入</td></tr><tr><td>數字是 3 時（自己算的例子）</td><td>DUW=3</td><td>2,000,000,001 到 3,000,000,000 bytes 之間</td></tr><tr><td>估計一輩子可以寫多少</td><td>EE（Endurance Estimate）</td><td>假設沒有寫入放大</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-ege-configure"><h2 id="heading-ege-configure"><span class="section-number">04</span> 選哪些警告要通知</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">用 Set Features 替每一群各設一次。這是開關通知，不是開關警告：沒選的警告一樣會出現在詳細資料裡。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Set Features</dt><dd>改控制器設定的命令。</dd></div></dl>
<!-- claim:EGE-CONFIGURE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">FID 18h 的 CDW11 低 16 bits 是群組編號，bits 23:16 選擇警告，位置和 LID 09h 的警告一樣。打開的時候條件已經成立，也會送出事件。選了保留的警告 bit，或指定不存在的群組，必須以 Invalid Field in Command 中止。編號填 0 時，警告的選擇沒有作用，不是套用到全部。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CDW11</dt><dd>Command Dword 11。命令的第 11 個欄位，內容依命令而不同。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.17</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.17, 文件頁 478, PDF 頁 504</p></details>
<div class="table-wrap"><table><caption>選和沒選的差別</caption><thead><tr><th scope="col">設定</th><th scope="col">結果</th><th scope="col">注意</th></tr></thead><tbody><tr><td>選了，情況之後才發生</td><td>發生時加進名單</td><td>正常的用法</td></tr><tr><td>選了，情況早就存在</td><td>設定完馬上收到</td><td>不是新的問題</td></tr><tr><td>沒選</td><td>不會加進名單</td><td>警告還是在</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">7 號群組選了備用空間和可靠度兩種。之後嫌可靠度的通知太多，只留備用空間。通知變少了，可靠度的問題沒有因此消失。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>事件設定</td><td>FID（Feature Identifier）18h 的 EGCW（Endurance Group Critical Warning）</td><td>每個 bit 一種警告</td></tr><tr><td>通知的總開關</td><td>Asynchronous Event Configuration，FID（Feature Identifier）0Bh</td><td>bit 14 管這份名單</td></tr><tr><td>替 7 號選兩種警告（自己算的例子）</td><td>Set Features FID=18h、CDW11=00050007h</td><td>05 是備用空間和可靠度，0007 是群組</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-ege-aggregate"><h2 id="heading-ege-aggregate"><span class="section-number">05</span> 從名單找出是哪一群</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">名單前面寫有幾個，後面是一個個群組編號，從小到大排。順序和發生的先後無關。</span></p>
<!-- claim:EGE-AGGREGATE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">LID 0Fh 依群組編號從小到大排列，不是發生的順序。前 8 bytes 是項目數 NUMENT，之後每項 2 bytes。最多幾項看 ENDGIDMAX。讀超過結尾的部分，必須補 0。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>ENDGIDMAX</dt><dd>Endurance Group Identifier Maximum。群組編號最大是多少。</dd></div><div><dt>NUMENT</dt><dd>Number of Entries。清單有幾項。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.15</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.15, 文件頁 270, PDF 頁 296</p></details>
<div class="table-wrap"><table><caption>名單怎麼讀</caption><thead><tr><th scope="col">名單裡的東西</th><th scope="col">意思</th><th scope="col">容易看錯成</th></tr></thead><tbody><tr><td>開頭的數字</td><td>有幾群在等</td><td>最大的群組編號</td></tr><tr><td>一個項目</td><td>群組的編號</td><td>第幾個發生</td></tr><tr><td>後面的 0</td><td>讀太長，補滿用的</td><td>0 號群組</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">7 號、1 號、2 號先後出現警告，名單還是 1、2、7。要查 7 號，用的是名單裡寫的編號 7，不是它排在第三個。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>名單有幾項</td><td>NUMENT（Number of Entries）</td><td>直接就是數量</td></tr><tr><td>群組編號最大是多少</td><td>ENDGIDMAX（Endurance Group Identifier Maximum）</td><td>在 Identify Controller 裡</td></tr><tr><td>三項的長度（自己算的例子）</td><td>NUMENT=3：開頭 8 加上 3 個 2 bytes</td><td>14 bytes；一次讀 4 bytes 的倍數，要讀 16 bytes</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-ege-service"><h2 id="heading-ege-service"><span class="section-number">06</span> 處理完，怎麼說「看過了」</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">有兩個東西要分別說「看過了」：那一群的事件，和「名單變了」這個通知。做了一個，不會順便做另一個。</span></p>
<!-- claim:EGE-SERVICE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">成功讀取某一群的 LID 09h、而且 RAE＝0，會清除那一群等待中的事件，並把它從 LID 0Fh 移除。RAE＝1 會保留；讀取失敗也保留。用 RAE＝0 讀 LID 0Fh，清除的是「名單變了」的通知，不能代替每一群的確認。確認了事件，不代表警告的原因消失了。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>RAE</dt><dd>Retain Asynchronous Event。讀紀錄時要不要保留通知：1 保留，0 表示已經看過了。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.15, 3.2.3, 5.2.13, 5.2.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.15, 3.2.3, 5.2.13, 5.2.2, 文件頁 84,183-187,213,270, PDF 頁 110,209-213,239,296</p></details>
<div class="table-wrap"><table><caption>兩種「看過了」</caption><thead><tr><th scope="col">做了什麼</th><th scope="col">會怎樣</th><th scope="col">不會怎樣</th></tr></thead><tbody><tr><td>讀 7 號的詳細資料，說看過了</td><td>7 號離開名單</td><td>警告的原因不會消失</td></tr><tr><td>讀名單，說看過了</td><td>之後名單再變才會有新通知</td><td>名單裡的群組不會因此離開</td></tr><tr><td>讀，但要求保留</td><td>內容拿到了</td><td>什麼都沒有清掉</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">收到通知後，先用保留的方式讀名單、讀 7 號的詳細資料，存下來。安排好更換，再讀一次 7 號，這次說看過了；最後對名單也說看過了。中途程式當掉，事件還在，重來就好。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>要不要保留事件</td><td>RAE（Retain Asynchronous Event）</td><td>1 保留，0 表示看過了</td></tr><tr><td>先放著等的命令</td><td>Asynchronous Event Request（AER）</td><td>有事才完成</td></tr><tr><td>通知的內容（自己算的例子）</td><td>DW0=000F0602h</td><td>0F 是該讀哪一份紀錄，06 是「名單變了」</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><section id="spec-route"><h2>想看規格原文，照這個順序翻（第一次讀可以跳過）</h2>
<p class="reader-paragraph"><span class="paragraph-number figure-paragraph-number" aria-label="R-1">R-1</span><span class="paragraph-text">先用本文的全貌與案例說明機制，再按下列 Base PDF 檢視器頁碼往後讀。共用頁從指定標題開始，在停止標題前結束；必要背景已在中文教學說明，不必為每個引用往返翻頁。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">頁碼順序</th><th scope="col">章節起點</th><th scope="col">重點與停止位置</th></tr></thead><tbody><tr><td>R1 · Base PDF 108–110</td><td>§3.2.3</td><td>從 Endurance Groups 標題開始，用 Figure 69 說明分組，再講三個操作的關係；不回翻 NVM Set 細節。 在 §3.2.4 前停止。</td></tr><tr><td>R2 · Base PDF 209–213</td><td>§5.2.2</td><td>只補 AER、RAE 與 Figure 151 的三個通知欄位；Figure 155 只讀 06h 這列，到該列說明結束即停止。 在 §5.2.3 前停止。</td></tr><tr><td>R3 · Base PDF 235–241</td><td>§5.2.12</td><td>只補 Get Features 的 SEL、能力回覆，再接 Get Log Page 的 LID、LSI、RAE、NUMD 與 offset；Figure 209 只讀 09h／0Fh。 在 §5.2.13.1 前停止。</td></tr><tr><td>R4 · Base PDF 263–265</td><td>§5.2.13.1.10</td><td>從本節標題開始完整講 Figures 224／225：指定 Group、警告 bit、壽命估計、流量與容量。用 DUW=3 的區間算例。 在 §5.2.13.1.11 前停止。</td></tr><tr><td>R5 · Base PDF 296</td><td>§5.2.13.1.15</td><td>只讀本節及 Figure 261；用 [1,2,7] 算 14-byte 內容與 16-byte 傳輸，再分清逐組項目的移除。 在 §5.2.13.1.16 前停止。</td></tr><tr><td>R6 · Base PDF 369–398</td><td>§5.2.14.2.1</td><td>在 Figure 338 向後依序只找 PDF369 的 OAES bit14、372 的 CTRATT bit4、379 的 AERL、388 的 ENDGIDMAX、398 的 ONCS bit4；跳過其餘欄位，不逐頁朗讀。 在 §5.2.14.2.2 前停止。</td></tr><tr><td>R7 · Base PDF 483–485</td><td>§5.2.30</td><td>只讀 Figure 464 的 FID／SV、Figure 466 的 18h 與 0Bh 列及註腳2；保存能力與目前值不要混在一起。 在 §5.2.30.1.1 前停止。</td></tr><tr><td>R8 · Base PDF 492–493</td><td>§5.2.30.1.6</td><td>在 Figure 474 只讀 EGEALCN bit14 與支援限制，到該 bit 的敘述結束便停止。 在 §5.2.30.1.7 前停止。</td></tr><tr><td>R9 · Base PDF 504</td><td>§5.2.30.1.17</td><td>完整講 FID18h 與 Figure 493，以 00050007h 收束設定例子，再用已畫好的流程連回兩種確認，不向前翻頁。 在 §5.2.30.1.18 前停止。</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>Get Features</dt><dd>把設定讀回來的命令。</dd></div><div><dt>EGEALCN</dt><dd>Endurance Group Event Aggregate Log Change Notices；FID0Bh 中啟用清單變更通知的位元。</dd></div><div><dt>CTRATT</dt><dd>Controller Attributes。Identify Controller 裡的一個欄位，列出控制器有哪些選用能力。</dd></div><div><dt>offset</dt><dd>偏移量；相對起點的位置。byte offset 以 bytes 計距離，index offset 以項目計位置。</dd></div><div><dt>AERL</dt><dd>Asynchronous Event Request Limit；同時未完成的 AER 上限採數量減 1 編碼。</dd></div><div><dt>NUMD</dt><dd>Number of Dwords。要讀多長，以 4 bytes 為單位，從 0 算起。</dd></div><div><dt>OAES</dt><dd>Optional Asynchronous Events Supported；回報控制器支援哪些選用非同步事件。</dd></div><div><dt>ONCS</dt><dd>Optional NVM Command Support。Identify Controller 裡的一個欄位，列出支援哪些選用的功能。</dd></div><div><dt>AER</dt><dd>Asynchronous Event Request。主機先送來放著的命令，控制器有事要通知時才用它回報。</dd></div><div><dt>LSI</dt><dd>Log Specific Identifier。讀紀錄時另外指定的編號，例如要看哪一個群組。</dd></div><div><dt>SEL</dt><dd>Select。用 Get Features 時，選擇要讀目前的值、預設值、存起來的值，還是支援的能力。</dd></div><div><dt>SV</dt><dd>Save。改設定時，要求連斷電後都保留。</dd></div></dl>
</section></section>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-endurance-group-events/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:ege-units -->
<details class="review-question" id="qa-ege-units"><summary>1. 主機寫入顯示 3，媒體寫入顯示 5。能說寫入放大剛好是 5 除以 3 嗎？</summary>
<div data-qa-answer="ege-units"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.01">08.01.</span><span class="paragraph-text">不能。兩個數字都以十億 bytes 為單位往上進位，3 可能只比 2 多一點點。隔久一點取兩次相減，才比較準。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.10, 文件頁 238-239, PDF 頁 264-265</p>
</details></details>
<!-- qa:ege-mask -->
<details class="review-question" id="qa-ege-mask"><summary>2. 不再選可靠度的警告之後，7 號群組的可靠度就恢復了嗎？</summary>
<div data-qa-answer="ege-mask"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.02">08.02.</span><span class="paragraph-text">沒有。只是不再通知，警告還是寫在群組的詳細資料裡。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.17, 文件頁 478, PDF 頁 504</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.10, 文件頁 238, PDF 頁 264</p>
</details></details>
<!-- qa:ege-position -->
<details class="review-question" id="qa-ege-position"><summary>3. 名單是 1、2、7，第三個項目的詳細資料要用哪個編號去讀？</summary>
<div data-qa-answer="ege-position"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.03">08.03.</span><span class="paragraph-text">用 7。項目的內容才是群組編號，它排第幾個沒有意義。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.15, 文件頁 270, PDF 頁 296</p>
</details></details>
<!-- qa:ege-ack -->
<details class="review-question" id="qa-ege-ack"><summary>4. 讀了名單，也說看過了，為什麼 7 號群組還在名單裡？</summary>
<div data-qa-answer="ege-ack"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.04">08.04.</span><span class="paragraph-text">清掉的只是「名單變了」的通知。要讓 7 號離開，得讀 7 號自己的詳細資料，並說看過了。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.15, 3.2.3, 5.2.13, 5.2.2, 文件頁 84,183-187,213,270, PDF 頁 110,209-213,239,296</p>
</details></details>
<!-- qa:ege-state -->
<details class="review-question" id="qa-ege-state"><summary>5. 收到通知，去讀時卻沒有警告；另一群說壽命用了 103%。各代表什麼？</summary>
<div data-qa-answer="ege-state"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.05">08.05.</span><span class="paragraph-text">第一個：讀到的是現在的狀態，通知之後情況可能變了。第二個：超過廠商估計的壽命，不等於壞了，要看有沒有警告。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.10, 文件頁 238, PDF 頁 264</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p><p>NVM Express NVM Command Set Specification, Revision 1.3</p></details></footer>
</div>
