---
permalink: /nvme/nvm-command-set-1-3-zh-tw/
detail: /DOCS/nvme-spec-report/nvm-command-set-1.3/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVM Command Set 1.3：邏輯區塊、I/O 命令與資料保護"
date: 2026-09-03
description: "從主題主軸到關鍵機制、條件與例子的 NVMe 技術報告。"
lang: zh-Hant-TW
img: posts/2026/dogMC_title.jpg
tags: [NVMe, PCIe, Specification]
category: NVMe
author: Jia-Chang
github: JiaChangGit/JiaChangGit.github.io/tree/main/DOCS/nvme-spec-report
toc: yes
nvme_notes: true
spec_teaching: true
last_modified_at: 2026-10-23
---
[English]({% post_url 2026-09-03-nvme-nvm-command-set-1-3-en %})


<div class="nvme-note spec-teaching" data-spec-series="nvme">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div><section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">你按下存檔，作業系統要把檔案交給 SSD。寫到哪裡？寫多少？寫到一半斷電，會剩下什麼？怎麼知道讀回來的沒有壞？NVM Command Set 規格就是在回答這些問題：它說明一般 SSD 怎麼讀、寫、比對、複製和清除一格一格的資料。命令怎麼排隊、怎麼回報，則是另一份 Base 規格的事。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>資料是一格一格的</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">一格叫 logical block。讀寫只要說從第幾格開始、總共幾格。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>logical block</dt><dd>邏輯區塊；namespace 可定址的基本單位，其資料大小由使用中的格式決定。</dd></div></dl></article>
<article><span class="axis-number">02</span><h3>命令成功，要看它保證了什麼</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">寫入成功、斷電後還在、不會只寫一半，是三件不同的事。</span></p></article>
<article><span class="axis-number">03</span><h3>保護和管理是選用的</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">檢查碼、複製、限速，每顆 SSD 支援的不同，用之前先查。</span></p></article>
</div>
<div class="overview-connections"><h3>一次寫入，從頭看到尾</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。檔案有 32 KiB，一格 4 KiB，所以是 8 格。命令說「從第 100 格開始，寫 8 格，資料在記憶體這裡」。SSD 自己去記憶體拿資料，寫好以後回報。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">後面每一節都是在這張圖上多問一個問題：格子多大（格式）、兩個人同時寫怎麼辦（原子性）、內容壞了怎麼發現（保護資訊）、搬大量資料能不能不經過主機（Copy）。先看有興趣的就好，不必照順序。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 216" role="img"><title>存一個 32 KiB 的檔案</title><desc>圖 1　作業系統把資料放在記憶體，再用一個寫入命令說清楚三件事：從第幾格開始、寫幾格、資料在記憶體的哪裡。SSD 寫好後回報結果。</desc><rect x="6" y="8" width="176" height="92" rx="6" class="v-object"/><text x="94" y="32" text-anchor="middle" font-size="15" font-weight="700">主機記憶體</text><text x="94" y="58" text-anchor="middle" font-size="13" font-weight="400">檔案資料 32 KiB</text><text x="94" y="80" text-anchor="middle" font-size="13" font-weight="400">命令：寫入</text><rect x="238" y="8" width="176" height="92" rx="6" class="v-command"/><text x="326" y="32" text-anchor="middle" font-size="15" font-weight="700">控制器</text><text x="326" y="58" text-anchor="middle" font-size="13" font-weight="400">從 100 開始，寫 8 格</text><text x="326" y="80" text-anchor="middle" font-size="13" font-weight="400">寫好後回報</text><path d="M182,42 L238,42" class="v-line"/><path d="M231,37 L238,42 L231,47" class="v-line"/><path d="M238,76 L182,76" class="v-line"/><path d="M189,71 L182,76 L189,81" class="v-line"/><text x="210" y="34" text-anchor="middle" font-size="12" font-weight="400">拿</text><text x="210" y="94" text-anchor="middle" font-size="12" font-weight="400">回報</text><path d="M326,100 L326,140" class="v-line"/><path d="M321,133 L326,140 L331,133" class="v-line"/><text x="6" y="132" text-anchor="start" font-size="13" font-weight="700">namespace：一格一格編號</text><rect x="6" y="142" width="39" height="40" rx="6" class="v-object"/><text x="25" y="167" text-anchor="middle" font-size="13" font-weight="400">99</text><rect x="47" y="142" width="39" height="40" rx="6" class="v-success"/><text x="66" y="167" text-anchor="middle" font-size="13" font-weight="400">100</text><rect x="88" y="142" width="39" height="40" rx="6" class="v-success"/><text x="107" y="167" text-anchor="middle" font-size="13" font-weight="400">101</text><rect x="129" y="142" width="39" height="40" rx="6" class="v-success"/><text x="148" y="167" text-anchor="middle" font-size="13" font-weight="400">102</text><rect x="170" y="142" width="39" height="40" rx="6" class="v-success"/><text x="189" y="167" text-anchor="middle" font-size="13" font-weight="400">103</text><rect x="211" y="142" width="39" height="40" rx="6" class="v-success"/><text x="230" y="167" text-anchor="middle" font-size="13" font-weight="400">104</text><rect x="252" y="142" width="39" height="40" rx="6" class="v-success"/><text x="271" y="167" text-anchor="middle" font-size="13" font-weight="400">105</text><rect x="293" y="142" width="39" height="40" rx="6" class="v-success"/><text x="312" y="167" text-anchor="middle" font-size="13" font-weight="400">106</text><rect x="334" y="142" width="39" height="40" rx="6" class="v-success"/><text x="353" y="167" text-anchor="middle" font-size="13" font-weight="400">107</text><rect x="375" y="142" width="39" height="40" rx="6" class="v-object"/><text x="394" y="167" text-anchor="middle" font-size="13" font-weight="400">108</text><text x="210" y="204" text-anchor="middle" font-size="13" font-weight="400">一格是一個 logical block，這裡是 4 KiB</text></svg></div><figcaption>圖 1　作業系統把資料放在記憶體，再用一個寫入命令說清楚三件事：從第幾格開始、寫幾格、資料在記憶體的哪裡。SSD 寫好後回報結果。</figcaption></figure>
</div>
</section>
<nav class="st-route" aria-label="相關教材"><h3>接著用情境練習</h3>
<p><a href="/nvme/question-bank/data-io/zh-tw/#q-321">自問自答：如何檢查 Read／Write 的長度與範圍？</a></p>
<p><a href="/nvme/figure-reference/io/zh-tw/#exercise-io-01">圖表情境：正常原子性與斷電原子性有什麼不同？</a></p>
</nav>
<section class="lesson" id="module-nvmcs-capacity"><h2 id="heading-nvmcs-capacity"><span class="section-number">01</span> 編號到哪裡、能放多少、放了多少</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">一個 namespace 有三個大小：編號有幾格、最多能同時放幾格、現在放了幾格。三個可以不一樣。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div></dl>
<!-- claim:NVMCS13-CAPACITY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">NSZE 是 namespace 的總格數，NCAP 是任何時候最多能配置的格數，NUSE 是目前配置的格數，而且 NSZE ≥ NCAP ≥ NUSE。THINP＝0 時，NCAP 必須等於 NSZE；THINP＝1 時，NCAP 可以小於 NSZE，而且 NUSE 必須追蹤實際配置的數量。NVMCAP 以 bytes 計。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div><div><dt>NVMCAP</dt><dd>NVM Capacity；以 bytes 計，不能與 NSZE／NCAP 的 logical-block 數直接比較。</dd></div><div><dt>THINP</dt><dd>Thin Provisioning。精簡配置：可以宣稱的空間比真的準備的還大。</dd></div><div><dt>NCAP</dt><dd>Namespace Capacity。最多可以真的占用多少個區塊。</dd></div><div><dt>NSZE</dt><dd>Namespace Size。namespace 有多少個區塊可以編號，主機能用的位址就到這裡。</dd></div><div><dt>NUSE</dt><dd>Namespace Utilization。現在已經占用多少個區塊。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §2.1.1; 4.1.5.1</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.1; 4.1.5.1, 文件頁 13-14,85-93, PDF 頁 13-14,85-93</p></details>
<div class="table-wrap"><table><caption>三個大小</caption><thead><tr><th scope="col">大小</th><th scope="col">回答什麼</th></tr></thead><tbody><tr><td>NSZE</td><td>編號有幾格</td></tr><tr><td>NCAP</td><td>最多能同時放幾格</td></tr><tr><td>NUSE</td><td>現在放了幾格</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>NCAP</dt><dd>Namespace Capacity。最多可以真的占用多少個區塊。</dd></div><div><dt>NSZE</dt><dd>Namespace Size。namespace 有多少個區塊可以編號，主機能用的位址就到這裡。</dd></div><div><dt>NUSE</dt><dd>Namespace Utilization。現在已經占用多少個區塊。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">編號到 999，寫第 900 格卻得到「空間不足」。編號沒有錯，是已經放滿 800 格了。刪掉一些不要的，就能再寫。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>支援 thin provisioning</td><td>THINP（Thin Provisioning）</td><td>是 1 才可能 NCAP 小於 NSZE</td></tr><tr><td>有幾 bytes</td><td>NVMCAP</td><td>和前三個單位不同</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nvmcs-metadata"><h2 id="heading-nvmcs-metadata"><span class="section-number">02</span> 附加資料怎麼送</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">有的格式，每一格另外帶幾個 bytes 的附加資料。它在主機記憶體裡有兩種放法，格式化時就決定了。</span></p>
<!-- claim:NVMCS13-METADATA -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">metadata 有兩種傳法：接在每一格資料後面（extended LBA），或放在 MPTR 指向的另一塊記憶體。格式化時為每個 namespace 選一種，不支援一部分用這種、一部分用另一種。用 PRP 傳分開的 metadata 時，那塊記憶體的實體位址必須連續。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>metadata</dt><dd>隨 logical block 儲存的附加資料，可包含資料保護資訊，也可有其他用途。</dd></div><div><dt>MPTR</dt><dd>Metadata Pointer。中繼資料放在記憶體哪裡。</dd></div><div><dt>LBA</dt><dd>Logical Block Address。區塊的位址，從 0 開始編號。</dd></div><div><dt>PRP</dt><dd>Physical Region Page。說明資料在哪幾頁記憶體的一種寫法。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §2.1.6; 5.2.3; 5.3</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.6; 5.2.3; 5.3, 文件頁 22,129-131, PDF 頁 22,129-131</p></details>
<div class="table-wrap"><table><caption>兩種放法</caption><thead><tr><th scope="col">放法</th><th scope="col">記憶體的樣子</th></tr></thead><tbody><tr><td>接在後面</td><td>一格資料、一份附加資料，一直重複</td></tr><tr><td>分開放</td><td>資料一塊，附加資料另一塊</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">程式以為是分開放，其實格式是接在後面。讀回來的第一格是對的，從第二格開始全部錯開 8 bytes。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>接在後面</td><td>extended LBA（Logical Block Address）</td><td>DPTR 指向整串</td></tr><tr><td>分開放</td><td>separate buffer</td><td>MPTR 指向附加資料</td></tr><tr><td>8 格、4096＋16 bytes（自己算的例子）</td><td>接在後面 32896 bytes</td><td>分開放是 32768 和 128 bytes</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nvmcs-read-write"><h2 id="heading-nvmcs-read-write"><span class="section-number">03</span> 讀和寫</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">讀寫命令說三件事：從第幾格、幾格、記憶體在哪裡。寫入成功不一定表示斷電也不怕；要這個保證，得多說一句。</span></p>
<!-- claim:NVMCS13-READ-WRITE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">Read 和 Write 用 SLBA 和 NLB 指定連續的範圍，NLB 是格數減 1。FUA＝1 的 Write，控制器必須先把資料和 metadata 寫到不怕斷電的媒體，再回報完成。FUA 不表示和其他命令有先後關係。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>metadata</dt><dd>隨 logical block 儲存的附加資料，可包含資料保護資訊，也可有其他用途。</dd></div><div><dt>SLBA</dt><dd>Starting LBA；指定命令範圍的起點。</dd></div><div><dt>FUA</dt><dd>Force Unit Access；要求 nonvolatile-media 語意，不自動建立其他命令的順序。</dd></div><div><dt>NLB</dt><dd>Number of Logical Blocks；本報告命令／status descriptors 的該欄為 0-based。DSM 的 LLB 另為1-based。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §3.3.4; 3.3.6</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §3.3.4; 3.3.6, 文件頁 48-51,53-56, PDF 頁 48-51,53-56</p></details>
<div class="table-wrap"><table><caption>三種寫入</caption><thead><tr><th scope="col">寫入方式</th><th scope="col">成功表示什麼</th><th scope="col">斷電後</th></tr></thead><tbody><tr><td>一般寫入，有快取</td><td>SSD 收到了</td><td>可能不見</td></tr><tr><td>一般寫入，再送 Flush</td><td>都存好了</td><td>還在</td></tr><tr><td>加上 FUA 的寫入</td><td>這一筆存好了</td><td>還在</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>FUA</dt><dd>Force Unit Access；要求 nonvolatile-media 語意，不自動建立其他命令的順序。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">資料庫記下「交易完成」之前，會用 FUA 或 Flush，因為這句話寫下去，就不能再不見。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>起點、幾格</td><td>SLBA、NLB</td><td>NLB 填數量減 1</td></tr><tr><td>8 格、從 100 開始（自己算的例子）</td><td>SLBA=100、NLB=7</td><td>LBA 100 到 107</td></tr><tr><td>存進不怕斷電的地方</td><td>FUA</td><td>1 是要求</td></tr><tr><td>少試幾次</td><td>LR，Limited Retry</td><td>讀不到時早點放棄</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nvmcs-atomic"><h2 id="heading-nvmcs-atomic"><span class="section-number">04</span> 不會只寫一半</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">SSD 會保證一個大小：不超過它的寫入，要嘛全部是新的，要嘛全部是舊的。平常的保證，和斷電時的保證，是兩個數字。</span></p>
<!-- claim:NVMCS13-ATOMIC -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">寫入的大小不超過 AWUN／NAWUN，而且沒有跨過 atomic boundary，就保證對其他讀寫命令是原子的；不超過 AWUPF／NAWUPF 時，斷電後讀到的必須全部是舊資料，或全部是新資料。Single Atomicity Mode 裡，跨過邊界的寫入沒有保證；Multiple Atomicity Mode 裡，邊界切出來的每一段各自保證。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NAWUPF</dt><dd>Namespace Atomic Write Unit Power Fail；namespace 失敗條件的原子寫入大小；依適用與零值規則判讀。</dd></div><div><dt>AWUPF</dt><dd>Atomic Write Unit Power Fail；失敗條件原子大小的0-based欄位。</dd></div><div><dt>NAWUN</dt><dd>Namespace Atomic Write Unit Normal；namespace 正常情況原子寫入大小；依適用與零值規則判讀。</dd></div><div><dt>AWUN</dt><dd>Atomic Write Unit Normal；controller 正常原子寫入大小的 0-based 欄位。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §2.1.4; 4.1.3.4; 5.9</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.4; 4.1.3.4; 5.9, 文件頁 15-21,66-67,165, PDF 頁 15-21,66-67,165</p></details>
<div class="table-wrap"><table><caption>兩種保證</caption><thead><tr><th scope="col">情況</th><th scope="col">保證什麼</th><th scope="col">看哪個</th></tr></thead><tbody><tr><td>兩個人同時寫</td><td>不會混在一起</td><td>AWUN、NAWUN</td></tr><tr><td>寫到一半斷電</td><td>全新或全舊</td><td>AWUPF、NAWUPF</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>NAWUPF</dt><dd>Namespace Atomic Write Unit Power Fail；namespace 失敗條件的原子寫入大小；依適用與零值規則判讀。</dd></div><div><dt>AWUPF</dt><dd>Atomic Write Unit Power Fail；失敗條件原子大小的0-based欄位。</dd></div><div><dt>NAWUN</dt><dd>Namespace Atomic Write Unit Normal；namespace 正常情況原子寫入大小；依適用與零值規則判讀。</dd></div><div><dt>AWUN</dt><dd>Atomic Write Unit Normal；controller 正常原子寫入大小的 0-based 欄位。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">資料庫一頁 16 KiB，SSD 斷電時只保證 4 KiB。斷電後那一頁可能一半新一半舊，所以資料庫要另外留一份。保證有 16 KiB，就可以省掉。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>數字怎麼讀</td><td>AWUN=7</td><td>表示 8 格，存的是數量減 1</td></tr><tr><td>邊界</td><td>NABSN、NABSPF、NABO</td><td>平常的間隔、斷電的間隔、第一條線的位置</td></tr><tr><td>每段各自保證</td><td>Multiple Atomicity Mode，MAM</td><td>不適用綁成一組的命令</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nvmcs-compare-verify"><h2 id="heading-nvmcs-compare-verify"><span class="section-number">05</span> 比對內容，和檢查好壞</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">Compare 問「跟我手上的一樣嗎」，主機要給資料。Verify 問「讀得出來、檢查碼對嗎」，不用給，也不會把資料送回來。</span></p>
<!-- claim:NVMCS13-COMPARE-VERIFY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">Compare 讀出指定的範圍，和主機提供的資料比較，不同時以 Compare Failure 結束。Verify 檢查存著的資料和 metadata 能不能讀、是否完整，不傳資料給主機。兩個命令的 PRACT 都要是 0。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>PRACT</dt><dd>Protection Information Action。保護資訊由主機準備，還是由控制器處理。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §3.3.1; 3.3.5</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §3.3.1; 3.3.5, 文件頁 27-30,51-53, PDF 頁 27-30,51-53</p></details>
<div class="table-wrap"><table><caption>三個命令</caption><thead><tr><th scope="col">命令</th><th scope="col">主機要給資料</th><th scope="col">會知道什麼</th></tr></thead><tbody><tr><td>Compare</td><td>要</td><td>內容一不一樣</td></tr><tr><td>Verify</td><td>不用</td><td>有沒有壞</td></tr><tr><td>Read</td><td>不用，會收到資料</td><td>內容本身</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">每個月檢查一次備份有沒有壞，用 Verify，不必把幾 TB 讀回主機。要確認跟原檔一樣，才用 Compare 或讀回來比。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>不一樣</td><td>Compare Failure</td><td>SCT=2、SC=85h</td></tr><tr><td>一次多大</td><td>VSL</td><td>Verify 的大小上限或建議</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nvmcs-copy"><h2 id="heading-nvmcs-copy"><span class="section-number">06</span> 在 SSD 裡面複製</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">Copy 給 SSD 一張清單：把這幾段接起來，寫到那裡。資料不用先讀到主機再寫回去。</span></p>
<!-- claim:NVMCS13-COPY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">Copy 把一個以上的來源範圍，依清單順序寫到一段連續的目的範圍。來源的描述格式 2h 和 3h 可以指定其他 namespace；用這兩種時，來源和目的重疊必須以 Overlapping I/O Range 中止。段數超過 MSRC、一段超過 MSSRL、總數超過 MCL，都以 Command Size Limit Exceeded 中止。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>I/O</dt><dd>Input/Output，對 namespace 執行資料輸入與輸出的操作類別。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §3.3.2</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §3.3.2, 文件頁 30-44, PDF 頁 30-44</p></details>
<div class="table-wrap"><table><caption>Copy 的三個問題</caption><thead><tr><th scope="col">問題</th><th scope="col">答案</th></tr></thead><tbody><tr><td>來源可以散開嗎</td><td>可以，好幾段</td></tr><tr><td>目的呢</td><td>一段連續的</td></tr><tr><td>失敗了，前面的有複製嗎</td><td>可能有一部分，不要假設</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">資料庫整理檔案，把散在各處的 160 格收成連續一段。自己讀寫要來回兩趟，Copy 只送一個命令。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>來源清單</td><td>Source Range Entries，格式 0h 到 3h</td><td>2h、3h 可以跨 namespace</td></tr><tr><td>三個上限</td><td>MSRC、MSSRL、MCL</td><td>幾段、一段、全部</td></tr><tr><td>只要快的</td><td>FCO</td><td>做不到會回 Fast Copy Not Possible</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nvmcs-pi-checking"><h2 id="heading-nvmcs-pi-checking"><span class="section-number">07</span> 誰準備、誰檢查</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">保護資訊可以由主機準備，也可以請控制器代勞。要檢查哪幾樣，則另外指定。</span></p>
<!-- claim:NVMCS13-PI-CHECKING -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">PRACT＝0 時，保護資訊在主機和 SSD 之間照原樣傳，途中檢查。PRACT＝1 的 Write 由控制器產生或蓋掉保護資訊，不檢查；PRACT＝1 的 Read 仍然檢查，metadata 只有保護資訊時才不傳給主機。Type 1 和 Type 2 的 Application Tag 是 FFFFh 時，全部檢查都停用。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>PRACT</dt><dd>Protection Information Action。保護資訊由主機準備，還是由控制器處理。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §2.1.5; 5.3.2-5.3.3</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.5; 5.3.2-5.3.3, 文件頁 21-22,141-152, PDF 頁 21-22,141-152</p></details>
<div class="table-wrap"><table><caption>附加資料只有保護資訊時</caption><thead><tr><th scope="col">命令</th><th scope="col">主機自己準備</th><th scope="col">請控制器代勞</th></tr></thead><tbody><tr><td>寫入</td><td>控制器檢查後存起來</td><td>控制器產生，主機不用給</td></tr><tr><td>讀取</td><td>檢查後連保護資訊一起給主機</td><td>檢查後只給資料</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">主機沒有算檢查碼的能力，也想要保護，就請控制器代勞。不過主機到 SSD 這一段，就沒有檢查了。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>誰準備</td><td>PRACT（Protection Information Action）</td><td>0 是主機，1 是控制器</td></tr><tr><td>檢查哪幾樣</td><td>PRCHK（Protection Information Check）、STC（Self-test Code）</td><td>Guard、Application、Reference；Storage</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nvmcs-rate-modes"><h2 id="heading-nvmcs-rate-modes"><span class="section-number">08</span> 硬上限，和可以借用</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.01">08.01.</span><span class="paragraph-text">上限有兩種：Hard 是最多就這樣；Soft 是別人沒用到的，可以先借來用。</span></p>
<!-- claim:NVMCS13-RATE-MODES -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.02">08.02.</span><span class="paragraph-text">Hard Limit 是主機要求的上限。Soft Limit 相同，但有沒用到的頻寬或 IOPS 時，允許使用。NVM subsystem 達不到所有上限時，依照各對象設定的上限比例分配。Appendix A 的 token bucket 是實作範例。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVM subsystem</dt><dd>主機對面的整個儲存裝置：裡面有 controller 和對外的 port，也可以有 namespace 和存放資料的媒體。</dd></div><div><dt>token bucket</dt><dd>權杖桶；以累積的額度限制操作速率，執行操作時扣除所需額度。</dd></div><div><dt>IOPS</dt><dd>Input/Output Operations Per Second；每秒 I/O 操作數，與每秒傳輸 bytes 的頻寬不同。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §5.10.1-5.10.2; Appendix A</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §5.10.1-5.10.2; Appendix A, 文件頁 166-168,176-177, PDF 頁 166-168,176-177</p></details>
<div class="table-wrap"><table><caption>兩種上限</caption><thead><tr><th scope="col">種類</th><th scope="col">別人閒著時</th><th scope="col">大家都忙時</th></tr></thead><tbody><tr><td>Hard</td><td>還是不能超過</td><td>按比例分</td></tr><tr><td>Soft</td><td>可以超過</td><td>按比例分</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="08.03">08.03.</span><span class="paragraph-text">設 500 MiB/s，量到 800。設成 Soft 時這是正常的，因為別人沒在用。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>模式</td><td>RLM：0 是 Hard，1 是 Soft</td><td>支援看 HLS、SLS</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="09.01">09.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>一格有多大</td><td>NVM 1.3 §1.1-1.6; 4.1.3.9; 4.1.4.8; 4.1.5</td></tr><tr><td>編號到哪裡、能放多少、放了多少</td><td>NVM 1.3 §2.1.1; 4.1.5.1</td></tr><tr><td>去哪裡查這個 namespace</td><td>NVM 1.3 §4.1.5</td></tr><tr><td>支援哪些格式</td><td>NVM 1.3 §4.1.5.1; 4.1.5.3; 5.6</td></tr><tr><td>換格式，會清掉資料</td><td>NVM 1.3 §4.1.2; 4.1.3.7</td></tr><tr><td>建立 namespace 時多填的</td><td>NVM 1.3 §4.1.6; 4.1.5.8; 5.8</td></tr><tr><td>附加資料怎麼送</td><td>NVM 1.3 §2.1.6; 5.2.3; 5.3</td></tr><tr><td>有哪些命令，失敗了怎麼看</td><td>NVM 1.3 §2.2; 3.1; 3.3</td></tr><tr><td>讀和寫</td><td>NVM 1.3 §3.3.4; 3.3.6</td></tr><tr><td>先後，和「一樣才改」</td><td>NVM 1.3 §2.1.2-2.1.3</td></tr><tr><td>不會只寫一半</td><td>NVM 1.3 §2.1.4; 4.1.3.4; 5.9</td></tr><tr><td>比對內容，和檢查好壞</td><td>NVM 1.3 §3.3.1; 3.3.5</td></tr><tr><td>在 SSD 裡面複製</td><td>NVM 1.3 §3.3.2</td></tr><tr><td>複製到不同格式</td><td>NVM 1.3 §3.3.2.3-3.3.2.4; 5.3.2.5</td></tr><tr><td>告訴 SSD 這些不要了</td><td>NVM 1.3 §3.3.3</td></tr><tr><td>讀已經釋放的格子</td><td>NVM 1.3 §3.3.3.2.1; 4.1.3.3</td></tr><tr><td>直接清零，或標成壞的</td><td>NVM 1.3 §3.3.7-3.3.8</td></tr><tr><td>保護資訊有哪三樣</td><td>NVM 1.3 §5.3.1; 4.1.5.3</td></tr><tr><td>檢查碼怎麼算才一樣</td><td>NVM 1.3 §5.3.1.1-5.3.1.3</td></tr><tr><td>標籤在命令裡怎麼放</td><td>NVM 1.3 §5.3.1.4</td></tr><tr><td>誰準備、誰檢查</td><td>NVM 1.3 §2.1.5; 5.3.2-5.3.3</td></tr><tr><td>幾個基本設定</td><td>NVM 1.3 §4.1.3.1-4.1.3.4</td></tr><tr><td>錯誤紀錄裡的 LBA</td><td>NVM 1.3 §1.4.2; 4.1.1; 4.1.3.5; 4.1.4.1-4.1.4.4</td></tr><tr><td>先找出可能壞掉的格子</td><td>NVM 1.3 §4.1.3.6; 4.1.4.5; 4.2.1; 5.2.1</td></tr><tr><td>清除整顆之後</td><td>NVM 1.3 §4.1.7; 5.12</td></tr><tr><td>對齊了比較快</td><td>NVM 1.3 §5.2.2</td></tr><tr><td>SSD 說自己有多快</td><td>NVM 1.3 §4.1.3.8</td></tr><tr><td>限制每個人用多快</td><td>NVM 1.3 §4.1.3.9; 4.1.5.4; 5.10</td></tr><tr><td>硬上限，和可以借用</td><td>NVM 1.3 §5.10.1-5.10.2; Appendix A</td></tr><tr><td>頻寬卡在哪裡</td><td>NVM 1.3 §4.1.4.8; 5.10.3</td></tr><tr><td>決定資料放在一起</td><td>NVM 1.3 §3.2.1; 4.1.4.6-4.1.4.7; 4.1.6.3</td></tr><tr><td>Streams 的大小怎麼算</td><td>NVM 1.3 §5.2.2.3; 5.13</td></tr><tr><td>路通不通，和准不准</td><td>NVM 1.3 §5.1; 5.11</td></tr><tr><td>每筆讀寫用不同的金鑰</td><td>NVM 1.3 §5.5; 4.1.5</td></tr><tr><td>搬家時，記下哪些改過</td><td>NVM 1.3 §4.1.8; 5.7</td></tr><tr><td>給虛擬機一個標準的樣子</td><td>NVM 1.3 §5.4.1-5.4.1.1</td></tr><tr><td>把控制器的狀態帶走</td><td>NVM 1.3 §5.4.1.2</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>LBA</dt><dd>Logical Block Address。區塊的位址，從 0 開始編號。</dd></div></dl>
<a class="reading-link" href="/DOCS/nvme-spec-report/nvm-command-set-1.3/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">把本篇的觀念接起來</h2>
<!-- qa:nvm-command-set-1.3-capacity -->
<details open class="review-question" id="qa-nvm-command-set-1.3-capacity"><summary>1. 編號有 1000 格、最多放 800 格、現在放了 600 格。第 900 格能寫嗎？</summary>
<div data-qa-answer="nvm-command-set-1.3-capacity"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="10.01">10.01.</span><span class="paragraph-text">可以。編號在範圍裡，而且還有 200 格的空間。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.1; 4.1.5.1, 文件頁 13-14,85-93, PDF 頁 13-14,85-93</p>
</details></details>
<!-- qa:nvm-command-set-1.3-fused -->
<details open class="review-question" id="qa-nvm-command-set-1.3-fused"><summary>2. 把 Compare 和 Write 一前一後放進佇列，中間就不會有別人改嗎？</summary>
<div data-qa-answer="nvm-command-set-1.3-fused"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="10.02">10.02.</span><span class="paragraph-text">不一定。要標明是綁成一組的 fused operation，範圍一樣，大小也在保證裡。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.2-2.1.3, 文件頁 14-15, PDF 頁 14-15</p>
</details></details>
<!-- qa:nvm-command-set-1.3-atomic-persistent -->
<details open class="review-question" id="qa-nvm-command-set-1.3-atomic-persistent"><summary>3. 寫入大小在原子性保證裡，斷電後就一定是新的資料嗎？</summary>
<div data-qa-answer="nvm-command-set-1.3-atomic-persistent"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="10.03">10.03.</span><span class="paragraph-text">不一定。保證的是全新或全舊。要確定已經存好，用 FUA 或 Flush。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.4; 4.1.3.4; 5.9, 文件頁 15-21,66-67,165, PDF 頁 15-21,66-67,165</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §3.3.4; 3.3.6, 文件頁 48-51,53-56, PDF 頁 48-51,53-56</p>
</details></details>
<!-- qa:nvm-command-set-1.3-compare-verify -->
<details open class="review-question" id="qa-nvm-command-set-1.3-compare-verify"><summary>4. 想確認 SSD 上的內容和你手上的一樣，用 Compare 還是 Verify？</summary>
<div data-qa-answer="nvm-command-set-1.3-compare-verify"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="10.04">10.04.</span><span class="paragraph-text">Compare。Verify 只查有沒有壞，不知道你要的是什麼內容。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §3.3.1; 3.3.5, 文件頁 27-30,51-53, PDF 頁 27-30,51-53</p>
</details></details>
<!-- qa:nvm-command-set-1.3-zero-allocation -->
<details open class="review-question" id="qa-nvm-command-set-1.3-zero-allocation"><summary>5. 讀到全是 0，表示這些格子有人寫過 0 嗎？</summary>
<div data-qa-answer="nvm-command-set-1.3-zero-allocation"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="10.05">10.05.</span><span class="paragraph-text">不一定。釋放掉的格子，很多 SSD 也回 0。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §3.3.3.2.1; 4.1.3.3, 文件頁 47-48,66, PDF 頁 47-48,66</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §3.3.7-3.3.8, 文件頁 56-61, PDF 頁 56-61</p>
</details></details>
<!-- qa:nvm-command-set-1.3-format -->
<details open class="review-question" id="qa-nvm-command-set-1.3-format"><summary>6. 只知道一格 4096 bytes，能算出記憶體要準備多大嗎？</summary>
<div data-qa-answer="nvm-command-set-1.3-format"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="10.06">10.06.</span><span class="paragraph-text">還不夠。要知道有沒有附加資料、多大，以及是接在後面還是分開放。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §1.1-1.6; 4.1.3.9; 4.1.4.8; 4.1.5, 文件頁 9-12,73-75,79-83, PDF 頁 9-12,73-75,79-83</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §4.1.5.1; 4.1.5.3; 5.6, 文件頁 85-94,96-102,160-162, PDF 頁 85-94,96-102,160-162</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.6; 5.2.3; 5.3, 文件頁 22,129-131, PDF 頁 22,129-131</p>
</details></details>
<!-- qa:nvm-command-set-1.3-pi-checks -->
<details open class="review-question" id="qa-nvm-command-set-1.3-pi-checks"><summary>7. 請控制器代勞（PRACT＝1），就是關掉檢查嗎？</summary>
<div data-qa-answer="nvm-command-set-1.3-pi-checks"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="10.07">10.07.</span><span class="paragraph-text">不是。它只決定由誰準備；讀取時還是會檢查你指定的那幾樣。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.5; 5.3.2-5.3.3, 文件頁 21-22,141-152, PDF 頁 21-22,141-152</p>
</details></details>
<!-- qa:nvm-command-set-1.3-rate-modes -->
<details open class="review-question" id="qa-nvm-command-set-1.3-rate-modes"><summary>8. 設定每秒 500 MiB，卻量到 800，是壞了嗎？</summary>
<div data-qa-answer="nvm-command-set-1.3-rate-modes"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="10.08">10.08.</span><span class="paragraph-text">不一定。Soft 模式可以用別人沒用到的頻寬。要固定上限就用 Hard。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §5.10.1-5.10.2; Appendix A, 文件頁 166-168,176-177, PDF 頁 166-168,176-177</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express NVM Command Set Specification, Revision 1.3</p><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
