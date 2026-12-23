---
permalink: /nvme/directives-streams-zh-tw/
detail: /DOCS/nvme-spec-report/base-directives-streams/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Directives 與 Streams：從主機分組到寫入與資源管理"
date: 2026-09-15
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
[English]({% post_url 2026-09-15-nvme-directives-streams-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">你的電腦同時在寫兩種資料：馬上會刪掉的暫存檔，和會放好幾年的照片。SSD 只看到一筆一筆的寫入，分不出來。Directives 讓主機多給 SSD 一點提示，其中的 Streams 就是告訴它「這些資料是同一批的」。這篇講怎麼打開這個功能、怎麼給編號、用完怎麼收。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Directives</dt><dd>主機與控制器交換附加資訊的機制；依類型定義查詢、設定與 I/O 附加資訊。</dd></div><div><dt>Streams</dt><dd>以串流編號標示相關寫入資料的 Directive；不直接指定 NAND 實體位置。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>編號只是「同一批」的意思</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">主機給寫入加一個編號。編號一樣的，控制器可以放在一起；它不是位址，也不指定放在哪裡。</span></p></article>
<article><span class="axis-number">02</span><h3>編號是誰的，要先講清楚</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">兩台主機都用 7 號，可能是同一條，也可能不是。先登記主機，再看裝置怎麼規定。</span></p></article>
<article><span class="axis-number">03</span><h3>名額和開著的不一樣</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">可以先保留名額；真的寫入之後，那一條才算開著。</span></p></article>
</div>
<div class="overview-connections"><h3>同一批的放在一起</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">快閃記憶體只能整塊清除。看圖 1 的左邊：一塊裡面混著暫存檔和照片，暫存檔刪掉以後，SSD 要先把照片搬到別的地方，才能清空這一塊。右邊把同一批的放在一起，暫存檔刪掉後，整塊都沒用了，不必搬。搬得少，SSD 就比較快，也比較耐用。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">Streams 是提示。圖是說明用的理想情況，控制器真的怎麼放，由它自己決定。所以有沒有用，要量了才知道。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 200" role="img"><title>同樣的資料，混著放和分組放</title><desc>圖 1　暫存檔很快就刪掉。混著放，要清空一塊之前，得先把照片搬走。分組放，整塊都是沒用的資料，直接清掉就好。</desc><text x="105" y="26" text-anchor="middle" font-size="15" font-weight="700">沒有分組</text><rect x="6" y="44" width="198" height="50" rx="6" class="v-object"/><rect x="13" y="52" width="43" height="34" rx="6" class="v-decision"/><text x="34" y="74" text-anchor="middle" font-size="12" font-weight="400">暫存</text><rect x="60" y="52" width="43" height="34" rx="6" class="v-success"/><text x="81" y="74" text-anchor="middle" font-size="12" font-weight="400">照片</text><rect x="107" y="52" width="43" height="34" rx="6" class="v-decision"/><text x="128" y="74" text-anchor="middle" font-size="12" font-weight="400">暫存</text><rect x="154" y="52" width="43" height="34" rx="6" class="v-success"/><text x="175" y="74" text-anchor="middle" font-size="12" font-weight="400">照片</text><rect x="6" y="106" width="198" height="50" rx="6" class="v-object"/><rect x="13" y="114" width="43" height="34" rx="6" class="v-success"/><text x="34" y="136" text-anchor="middle" font-size="12" font-weight="400">照片</text><rect x="60" y="114" width="43" height="34" rx="6" class="v-decision"/><text x="81" y="136" text-anchor="middle" font-size="12" font-weight="400">暫存</text><rect x="107" y="114" width="43" height="34" rx="6" class="v-success"/><text x="128" y="136" text-anchor="middle" font-size="12" font-weight="400">照片</text><rect x="154" y="114" width="43" height="34" rx="6" class="v-decision"/><text x="175" y="136" text-anchor="middle" font-size="12" font-weight="400">暫存</text><text x="105" y="186" text-anchor="middle" font-size="13" font-weight="400">清空之前要先搬照片</text><text x="315" y="26" text-anchor="middle" font-size="15" font-weight="700">用 stream 分組</text><rect x="216" y="44" width="198" height="50" rx="6" class="v-object"/><rect x="223" y="52" width="43" height="34" rx="6" class="v-decision"/><text x="244" y="74" text-anchor="middle" font-size="12" font-weight="400">暫存</text><rect x="270" y="52" width="43" height="34" rx="6" class="v-decision"/><text x="291" y="74" text-anchor="middle" font-size="12" font-weight="400">暫存</text><rect x="317" y="52" width="43" height="34" rx="6" class="v-decision"/><text x="338" y="74" text-anchor="middle" font-size="12" font-weight="400">暫存</text><rect x="364" y="52" width="43" height="34" rx="6" class="v-decision"/><text x="385" y="74" text-anchor="middle" font-size="12" font-weight="400">暫存</text><rect x="216" y="106" width="198" height="50" rx="6" class="v-object"/><rect x="223" y="114" width="43" height="34" rx="6" class="v-success"/><text x="244" y="136" text-anchor="middle" font-size="12" font-weight="400">照片</text><rect x="270" y="114" width="43" height="34" rx="6" class="v-success"/><text x="291" y="136" text-anchor="middle" font-size="12" font-weight="400">照片</text><rect x="317" y="114" width="43" height="34" rx="6" class="v-success"/><text x="338" y="136" text-anchor="middle" font-size="12" font-weight="400">照片</text><rect x="364" y="114" width="43" height="34" rx="6" class="v-success"/><text x="385" y="136" text-anchor="middle" font-size="12" font-weight="400">照片</text><text x="315" y="186" text-anchor="middle" font-size="13" font-weight="400">第一塊可以直接清掉</text></svg></div><figcaption>圖 1　暫存檔很快就刪掉。混著放，要清空一塊之前，得先把照片搬走。分組放，整塊都是沒用的資料，直接清掉就好。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-streams-model"><h2 id="heading-streams-model"><span class="section-number">01</span> Directives 和 Streams</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">Directives 是一個通道，讓主機和控制器交換額外的提示。Streams 是其中一種提示：這筆資料屬於第幾批。</span></p>
<!-- claim:STREAMS-MODEL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">Directives 是主機和控制器交換額外資訊的機制。Streams 讓主機用 stream identifier 指出寫入資料屬於同一組相關資料；控制器可以用這個資訊把相關資料放在一起，或做其他效能改善。所在的 Endurance Group 啟用了 Flexible Data Placement 時，控制器不得啟用 Streams。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Flexible Data Placement</dt><dd>另一種資料配置能力；本篇只使用「已啟用它的 Endurance Group 內不能啟用 Streams」這項限制。</dd></div><div><dt>Endurance Group</dt><dd>耐用度群組：一起計算磨損、共用備用空間的一塊儲存空間。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.9, 8.1.9.1, 8.1.9.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9, 8.1.9.1, 8.1.9.3, 文件頁 616-623, PDF 頁 642-649</p></details>
<div class="table-wrap"><table><caption>通道，和兩種提示</caption><thead><tr><th scope="col">名稱</th><th scope="col">是什麼</th><th scope="col">例子</th></tr></thead><tbody><tr><td>Directives</td><td>交換提示的通道</td><td>查支援、打開某一種提示</td></tr><tr><td>Streams</td><td>一種提示</td><td>這筆寫入屬於 7 號</td></tr><tr><td>Data Placement</td><td>另一種提示</td><td>這筆寫入放到哪一塊</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">暫存檔寫入時標 7，照片標 40。編號可以跳著用，7 和 40 沒有大小或先後的意思。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>查詢和傳送</td><td>Directive Receive、Directive Send</td><td>兩個 Admin 命令</td></tr><tr><td>種類</td><td>DTYPE（Directive Type）</td><td>00h 是 Identify，01h 是 Streams，02h 是 Data Placement</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-streams-host"><h2 id="heading-streams-host"><span class="section-number">02</span> 先說我是哪一台主機</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">一台主機可能經過好幾個控制器用同一份資料。主機在每個控制器上登記一樣的編號，控制器才知道是同一台。</span></p>
<!-- claim:STREAMS-HOST -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">Host Identifier（FID 81h）讓控制器判斷其他控制器是不是連到同一台主機。0h 表示這台主機和其他控制器都沒有關聯；使用 Streams 之前，應該把 0h 改成不是 0 的值。這個 Feature 不可保存。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Host Identifier</dt><dd>主機識別值；用來判斷不同控制器是否服務同一主機，與串流編號不同。</dd></div><div><dt>Host</dt><dd>主機，也就是電腦這一邊，負責送命令。</dd></div><div><dt>FID</dt><dd>Feature Identifier。設定項目的編號。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.35, 5.2.30.1.35.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.35, 5.2.30.1.35.1, 文件頁 508-510, PDF 頁 534-536</p></details>
<div class="table-wrap"><table><caption>主機編號怎麼比</caption><thead><tr><th scope="col">登記的編號</th><th scope="col">控制器怎麼看</th></tr></thead><tbody><tr><td>兩個一樣，而且不是 0</td><td>同一台主機</td></tr><tr><td>兩個不一樣</td><td>不同的主機</td></tr><tr><td>都是 0</td><td>不算同一台</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">筆電裡只有一條路，不登記可能也能用；雲端主機走兩條路到同一顆 SSD，就要在兩邊都登記同一個編號。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>主機編號</td><td>Host Identifier，FID（Feature Identifier）81h</td><td>不能保存</td></tr><tr><td>強制要登記</td><td>SRNZID（Streams Require Non-Zero Host Identifier）</td><td>沒有登記就啟用，會得到 Host Identifier Not Initialized</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-streams-enable"><h2 id="heading-streams-enable"><span class="section-number">03</span> 查支援，再打開</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">支援和已經打開是兩件事。先查有沒有，再對要用的 namespace 打開。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div></dl>
<!-- claim:STREAMS-ENABLE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">支不支援 Directives 看 OACS 的 DIRS，支不支援 Streams 用 Identify Directive 的 Return Parameters 查。Enable Directive 對一個 namespace 生效，範圍是登記同一個 Host Identifier 的所有控制器。控制器重設後 Streams 會停用，除非同一個 Host Identifier 還有其他啟用中的控制器。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>DIRS</dt><dd>Directives Supported。說明控制器支不支援 Directives 的一個 bit。</dd></div><div><dt>OACS</dt><dd>Optional Admin Command Support。Identify Controller 裡的一個欄位，列出支援哪些選用的管理命令。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.9, 8.1.9.2, 8.1.9.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9, 8.1.9.2, 8.1.9.3, 文件頁 616-624, PDF 頁 642-650</p></details>
<div class="table-wrap"><table><caption>打開 Streams 的三步</caption><thead><tr><th scope="col">順序</th><th scope="col">做什麼</th><th scope="col">結果</th></tr></thead><tbody><tr><td>1</td><td>看控制器有沒有 Directives</td><td>有，才能往下</td></tr><tr><td>2</td><td>查支援哪些提示</td><td>有沒有 Streams</td></tr><tr><td>3</td><td>對 namespace 打開 Streams</td><td>可以開始用編號</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">打開命令裡，種類會出現兩次：外面說「我在用管理功能」，裡面說「我要打開的是 Streams」。兩個數字不一樣是對的。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>有沒有 Directives</td><td>OACS（Optional Admin Command Support）裡的 DIRS（Directives Supported）</td><td>bit 5</td></tr><tr><td>查支援</td><td>Directive Receive：DTYPE=00h、DOPER=01h</td><td>看 SDIRS、SDIRE</td></tr><tr><td>打開 Streams（自己算的例子）</td><td>CDW11=00000001h、CDW12=00000101h</td><td>外面 DTYPE=00h、DOPER=01h；裡面 DTYPE=01h、ENDIR=1</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-streams-commands"><h2 id="heading-streams-commands"><span class="section-number">04</span> 兩個命令，方向相反</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">要從控制器拿資訊，用 Directive Receive；要告訴控制器，用 Directive Send。做什麼事，由「種類」和「動作」兩個欄位一起決定。</span></p>
<!-- claim:STREAMS-COMMANDS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">Directive Receive 把資料從控制器送到主機，Directive Send 相反。CDW11 的 DTYPE 是種類，DOPER 是動作，DSPEC 的意思由種類決定。NUMD 是要傳送的 dword 數減 1。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CDW11</dt><dd>Command Dword 11。命令的第 11 個欄位，內容依命令而不同。</dd></div><div><dt>DOPER</dt><dd>Directive Operation。要對這種 Directive 做什麼。</dd></div><div><dt>DSPEC</dt><dd>Directive Specific。附帶的一個數字，意思由種類決定。</dd></div><div><dt>DTYPE</dt><dd>Directive Type。用的是哪一種 Directive。</dd></div><div><dt>Dword</dt><dd>Dword（Double word）；32 bits，也就是 4 bytes。對比 word=16 bits；例如 zero-based dword count=3 代表 4 個 Dwords，也就是 16 bytes。</dd></div><div><dt>NUMD</dt><dd>Number of Dwords。要讀多長，以 4 bytes 為單位，從 0 算起。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.7, 5.2.8</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.7, 5.2.8, 文件頁 201-202, PDF 頁 227-228</p></details>
<div class="table-wrap"><table><caption>Streams 的五個動作</caption><thead><tr><th scope="col">要做的事</th><th scope="col">命令</th><th scope="col">有沒有資料</th></tr></thead><tbody><tr><td>看名額、建議大小</td><td>Receive</td><td>有</td></tr><tr><td>看哪些開著</td><td>Receive</td><td>有</td></tr><tr><td>保留名額</td><td>Receive</td><td>沒有，答案在完成結果裡</td></tr><tr><td>結束一條、還名額</td><td>Send</td><td>沒有</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">保留名額用的是 Receive，看起來像「讀」，其實會改變狀態。不要當成可以隨便重送的查詢。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>種類、動作、附帶的數字</td><td>DTYPE（Directive Type）、DOPER（Directive Operation）、DSPEC（Directive Specific）</td><td>都在 CDW11</td></tr><tr><td>Receive 的動作</td><td>Return Parameters 01h、Get Status 02h、Allocate Resources 03h</td><td>DTYPE=01h</td></tr><tr><td>Send 的動作</td><td>Release Identifier 01h、Release Resources 02h</td><td>DTYPE=01h</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-streams-resources"><h2 id="heading-streams-resources"><span class="section-number">05</span> 公用名額，和保留的名額</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">裝置能同時記住的 stream 數量有限。可以直接用公用的名額，也可以先替某個 namespace 保留幾個。</span></p>
<!-- claim:STREAMS-RESOURCES -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">Allocate Resources 替 namespace 保留專用的 stream 資源，實際給的數量可以少於要求的；已經有專用資源時再要求，會以 Invalid Field in Command 中止。寫入用了還沒開著的編號，控制器就開啟這條 stream。專用資源用完時，控制器會任選這個 namespace 的一個編號結束，讓出資源。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.9.3, 8.1.9.3.1.1, 8.1.9.3.1.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.3, 8.1.9.3.1.1, 8.1.9.3.1.3, 文件頁 621-626, PDF 頁 647-652</p></details>
<div class="table-wrap"><table><caption>四個不同的數字</caption><thead><tr><th scope="col">想知道</th><th scope="col">看哪個數字</th></tr></thead><tbody><tr><td>整顆最多幾條</td><td>MSL</td></tr><tr><td>公用的還剩幾個</td><td>NSSA</td></tr><tr><td>這個 namespace 保留幾個</td><td>NSA</td></tr><tr><td>現在開著幾條</td><td>NSO</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>NSSA</dt><dd>NVM Subsystem Streams Available。還沒有被誰專用的 stream 名額。</dd></div><div><dt>MSL</dt><dd>Max Streams Limit。整顆裝置最多可以同時開幾條 stream。</dd></div><div><dt>NSA</dt><dd>Namespace Streams Allocated。這個 namespace 保留到幾個名額。</dd></div><div><dt>NSO</dt><dd>Namespace Streams Open。這個 namespace 現在開著幾條 stream。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">最多 8 條，要求保留 4 個，實際只給 3 個。這樣算成功。公用的剩 5 個；還沒寫入，開著的是 0。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>保留</td><td>Allocate Resources，填 NSR（Namespace Streams Requested）</td><td>完成結果的 DW0 回覆 NSA</td></tr><tr><td>保留不到</td><td>Stream Resource Allocation Failed</td><td>SC=7Fh</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-streams-sharing"><h2 id="heading-streams-sharing"><span class="section-number">06</span> 兩台主機都用 7 號</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">編號 7 是不是同一條，要看 namespace、主機，還有裝置的規定。</span></p>
<!-- claim:STREAMS-SHARING -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">多個控制器登記同一個不是 0 的 Host Identifier，就代表同一台主機，同一個 namespace 的同一個編號指同一條 stream。Host Identifier 不同時，SSID＝0 表示編號各自獨立，SSID＝1 表示共用同一條。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>SSID</dt><dd>Shared Stream Identifiers。不同主機的同一個 stream 編號，算不算同一條。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.9.3, 8.1.9.3.1.1, 8.1.9.3.1.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.3, 8.1.9.3.1.1, 8.1.9.3.1.2, 文件頁 621-626, PDF 頁 647-652</p></details>
<div class="table-wrap"><table><caption>同一個 namespace 裡的同一個編號</caption><thead><tr><th scope="col">情況</th><th scope="col">裝置規定不共用</th><th scope="col">裝置規定共用</th></tr></thead><tbody><tr><td>同一台主機，兩個控制器</td><td>同一條</td><td>同一條</td></tr><tr><td>不同主機，都登記了</td><td>各自一條</td><td>同一條</td></tr><tr><td>沒有登記的主機</td><td>自己一條</td><td>自己一條</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">兩台主機共用一個 namespace，而裝置規定共用編號。A 用 7 放暫存檔，B 用 7 放照片，兩種資料又混在一起了。要先講好誰用哪些編號。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>編號共用的規定</td><td>NSSC（NVM Subsystem Stream Capability）裡的 SSID（Shared Stream Identifiers）</td><td>0 是每台主機分開，1 是共用</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-streams-write"><h2 id="heading-streams-write"><span class="section-number">07</span> 寫入時加上編號</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">寫入命令跟平常一樣，只多兩個欄位：說這是 Streams，和編號是多少。第一次用到的編號，寫入時就會開一條。</span></p>
<!-- claim:STREAMS-WRITE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">寫入命令用 DTYPE=01h 表示 Streams，DSPEC 放 stream identifier（0001h 到 FFFFh）。DSPEC 是 0h 時當成一般寫入。沒有啟用任何 I/O Command Directive 時，兩個欄位都被忽略；啟用了某一種、卻指定沒有啟用的種類，會以 Invalid Field in Command 中止。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>I/O</dt><dd>Input/Output，對 namespace 執行資料輸入與輸出的操作類別。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.9.1, 8.1.9.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.1, 8.1.9.3, 文件頁 617-623, PDF 頁 643-649</p></details>
<div class="table-wrap"><table><caption>三種寫法</caption><thead><tr><th scope="col">種類</th><th scope="col">編號</th><th scope="col">結果</th></tr></thead><tbody><tr><td>Streams</td><td>7</td><td>歸到第 7 批</td></tr><tr><td>Streams</td><td>0</td><td>當成一般寫入</td></tr><tr><td>沒有填</td><td>不看</td><td>一般寫入</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">你以為標了 7，其實忘了打開 Streams。如果這個 namespace 沒有打開任何提示，寫入照樣成功，只是編號被忽略。看不到錯誤，也沒有效果。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>種類、編號</td><td>DTYPE=1、DSPEC=編號</td><td>編號可以是 0001h 到 FFFFh</td></tr><tr><td>寫 8 個 blocks 到第 7 批（自己算的例子）</td><td>CDW12=00100007h、CDW13=00070000h</td><td>長度填 8−1=7，編號 7 在 CDW13 的上半</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-streams-sizes"><h2 id="heading-streams-sizes"><span class="section-number">08</span> 一次寫多大、清多大比較好</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.01">08.01.</span><span class="paragraph-text">裝置會建議兩個大小：一次寫多大最順，以及一次釋放多大最省事。不照做也可以，只是效果差一點。</span></p>
<!-- claim:STREAMS-SIZES -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.02">08.02.</span><span class="paragraph-text">寫入對齊 SWS，而且長度是它的倍數，寫入效能最好。NVM Command Set 的 SWS 以 logical block 為單位；SGS 以 SWS 為單位。釋放 stream 的資料時，起點和長度應該對齊 SGS。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>logical block</dt><dd>邏輯區塊；namespace 可定址的基本單位，其資料大小由使用中的格式決定。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div><div><dt>SGS</dt><dd>Stream Granularity Size。建議一次清掉多大，以 SWS 為單位。</dd></div><div><dt>SWS</dt><dd>Stream Write Size。建議一次寫多大，以 logical block 計。</dd></div></dl><details class="source-note"><summary>來源：NVM Command Set 1.3 §5.13</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §5.13, 文件頁 175, PDF 頁 175</p></details>
<div class="table-wrap"><table><caption>兩種大小</caption><thead><tr><th scope="col">做什麼</th><th scope="col">用哪個大小</th><th scope="col">注意</th></tr></thead><tbody><tr><td>寫入</td><td>小的那個（SWS）</td><td>開頭和長度都要對齊</td></tr><tr><td>刪掉一整段</td><td>大的那個（SGS×SWS）</td><td>開頭和長度都要對齊</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="08.03">08.03.</span><span class="paragraph-text">裝置建議一次寫 32 KiB、一次清 128 KiB。你刪掉 64 KiB，可以做，但那一整塊還有另一半在用，省不到搬資料的工夫。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>兩個大小</td><td>SWS（Stream Write Size）、SGS（Stream Granularity Size）</td><td>SWS 以 logical blocks 計，SGS 以 SWS 計</td></tr><tr><td>自己算的例子</td><td>4 KiB block、SWS=8、SGS=4</td><td>寫 32 KiB，清 128 KiB</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-streams-lifetime"><h2 id="heading-streams-lifetime"><span class="section-number">09</span> 用完了，結束一條</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="09.01">09.01.</span><span class="paragraph-text">一批寫完了，可以告訴控制器「7 號用完了」。這不會刪掉資料，只是下次再用 7，算是新的一批。</span></p>
<!-- claim:STREAMS-LIFETIME -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="09.02">09.02.</span><span class="paragraph-text">Release Identifier 表示主機不再使用這個編號，之後再用就是另一條 stream；namespace 的專用資源仍然保留。Release Resources 把專用資源還回去，NSA 變成 0h。停用 Streams、刪除 namespace 或變成寫入保護時，stream 資源和編號都會釋放；格式化會釋放受影響 namespace 所有開著的編號。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.9.2.2.1, 8.1.9.3, 8.1.9.3.1.2, 8.1.9.3.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.2.2.1, 8.1.9.3, 8.1.9.3.1.2, 8.1.9.3.2, 文件頁 619-627, PDF 頁 645-653</p></details>
<div class="table-wrap"><table><caption>四個動作各改變什麼</caption><thead><tr><th scope="col">做了什麼</th><th scope="col">開著的編號</th><th scope="col">保留的名額</th><th scope="col">資料</th></tr></thead><tbody><tr><td>結束 7 號</td><td>少了 7</td><td>不變</td><td>還在</td></tr><tr><td>還掉名額</td><td>看裝置，要再查</td><td>變成 0</td><td>還在</td></tr><tr><td>停用 Streams</td><td>全部結束</td><td>全部還掉</td><td>還在</td></tr><tr><td>格式化</td><td>全部結束</td><td>要再查</td><td>沒了</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="09.03">09.03.</span><span class="paragraph-text">保留 3 個名額，開著 7 和 40。結束 7 之後，40 還開著，名額還是 3 個。再用 7 寫入，是新的一批，和之前的 7 沒有關係。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>結束一條</td><td>Release Identifier</td><td>編號放在 DSPEC</td></tr><tr><td>結束第 7 批（自己算的例子）</td><td>CDW11=00070101h</td><td>DSPEC=7、DTYPE=01h、DOPER=01h</td></tr><tr><td>還名額</td><td>Release Resources</td><td>NSA 變成 0</td></tr><tr><td>開著的清單</td><td>Get Status：先是 OSC（Open Stream Count），接著是一個一個的 SID（Stream Identifier）</td><td>每個編號 2 bytes</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><section id="spec-route"><h2>想看規格原文，照這個順序翻（第一次讀可以跳過）</h2>
<p class="reader-paragraph"><span class="paragraph-number figure-paragraph-number" aria-label="R-1">R-1</span><span class="paragraph-text">先用本文的例子建立全貌，再開 Base PDF 第 227 頁。下面依實際 PDF 頁碼往後走，最後只切換一次到 NVM。章節共用同一頁時，以標題為停止位置；不要使用目錄中的舊頁碼代替 PDF 檢視器頁碼。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">翻頁順序</th><th scope="col">章節</th><th scope="col">在這裡講清楚什麼</th></tr></thead><tbody><tr><td>R1 · Base PDF 227–228</td><td>§5.2.7 → §5.2.8</td><td>先比較 Receive／Send 的 DPTR、NUMD、DTYPE／DOPER；在 §5.2.9 Firmware Commit 前停下。</td></tr><tr><td>R2 · Base PDF 534–536</td><td>§5.2.30.1.35 → .35.1</td><td>讀 Host Identifier 與 PCIe 規則：EXHID、HOSTID、0h、非零身分、不可保存；在 .35.2 標題前停下。</td></tr><tr><td>R3 · Base PDF 642–646</td><td>§8.1.9 → §8.1.9.2</td><td>從 Directives 標題開始；用 702／703 看類型，再用 704–707 看查詢與啟用。</td></tr><tr><td>R4 · Base PDF 646–653</td><td>§8.1.9.3</td><td>708 大小組成 → 709 操作 → 710 共享 → 711–715 參數／狀態／配置 → 兩個 Release；在 §8.1.9.4 前停下。</td></tr><tr><td>R5 · NVM PDF 175</td><td>§5.13</td><td>確認 SWS 的單位是 logical blocks，帶入 4 KiB、SWS=8、SGS=4 完成換算。</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>HOSTID</dt><dd>Host Identifier 資料結構中的實際身分值。</dd></div><div><dt>EXHID</dt><dd>Enable Extended Host Identifier。主機編號用 128 bits，不是 64 bits。</dd></div><div><dt>DPTR</dt><dd>Data Pointer。命令裡的欄位，寫著資料在主機記憶體的哪裡。</dd></div><div><dt>PCIe</dt><dd>PCI Express。主機和 SSD 之間的連線。</dd></div></dl>
</section></section>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-directives-streams/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:streams-stages -->
<details class="review-question" id="qa-streams-stages"><summary>1. 支援 Streams、保留了 3 個名額、開著的是 0，這樣矛盾嗎？</summary>
<div data-qa-answer="streams-stages"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="11.01">11.01.</span><span class="paragraph-text">不矛盾。名額是先保留的，還沒有寫入，所以一條都沒開。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9, 8.1.9.2, 8.1.9.3, 文件頁 616-624, PDF 頁 642-650</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.3, 8.1.9.3.1.1, 8.1.9.3.1.3, 文件頁 621-626, PDF 頁 647-652</p>
</details></details>
<!-- qa:streams-host-zero -->
<details class="review-question" id="qa-streams-host-zero"><summary>2. 兩個控制器的主機編號都是 0，能當成同一台主機嗎？</summary>
<div data-qa-answer="streams-host-zero"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="11.02">11.02.</span><span class="paragraph-text">不能。0 是沒有登記。要登記同一個不是 0 的編號，才算同一台。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.35, 5.2.30.1.35.1, 文件頁 508-510, PDF 頁 534-536</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.3, 8.1.9.3.1.1, 8.1.9.3.1.2, 文件頁 621-626, PDF 頁 647-652</p>
</details></details>
<!-- qa:streams-allocation -->
<details class="review-question" id="qa-streams-allocation"><summary>3. 已經保留 3 個名額，再要 2 個，會變成 5 個嗎？</summary>
<div data-qa-answer="streams-allocation"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="11.03">11.03.</span><span class="paragraph-text">不會，第二次會被拒絕。先還掉 3 個，再一次要 5 個。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.3, 8.1.9.3.1.1, 8.1.9.3.1.3, 文件頁 621-626, PDF 頁 647-652</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.2.2.1, 8.1.9.3, 8.1.9.3.1.2, 8.1.9.3.2, 文件頁 619-627, PDF 頁 645-653</p>
</details></details>
<!-- qa:streams-sizing -->
<details class="review-question" id="qa-streams-sizing"><summary>4. 建議一次清 32 個 blocks，你從第 136 個開始清 16 個，會失敗嗎？</summary>
<div data-qa-answer="streams-sizing"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="11.04">11.04.</span><span class="paragraph-text">不會失敗，只是沒有對齊，省不到搬資料。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §5.13, 文件頁 175, PDF 頁 175</p>
</details></details>
<!-- qa:streams-scope -->
<details class="review-question" id="qa-streams-scope"><summary>5. 查整顆裝置，清單裡 7 只出現一次，表示只有一個 namespace 在用嗎？</summary>
<div data-qa-answer="streams-scope"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="11.05">11.05.</span><span class="paragraph-text">不一定。查整顆時，同一個編號只列一次，而且只列用公用名額的。要一個一個 namespace 查。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.9.2.2.1, 8.1.9.3, 8.1.9.3.1.2, 8.1.9.3.2, 文件頁 619-627, PDF 頁 645-653</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p><p>NVM Express NVM Command Set Specification, Revision 1.3</p></details></footer>
</div>
