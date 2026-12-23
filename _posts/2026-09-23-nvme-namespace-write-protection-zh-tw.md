---
permalink: /nvme/namespace-write-protection-zh-tw/
detail: /DOCS/nvme-spec-report/base-namespace-write-protection/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Namespace Write Protection：狀態、控制與命令行為"
date: 2026-09-23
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
[English]({% post_url 2026-09-23-nvme-namespace-write-protection-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">一份出廠映像檔或稽核紀錄寫好之後，就不該再有人改到它。與其靠每個程式都小心，不如請 SSD 自己擋。NVMe 可以把一個 namespace 設成只能讀，叫做 Namespace Write Protection。設定之後，不管從哪個控制器送來的寫入，都會被拒絕。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Namespace Write Protection</dt><dd>namespace寫入保護；控制一份namespace能否接受受限制的修改操作。</dd></div><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>保護有四種狀態</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">沒有保護、保護中、保護到斷電、永久保護。差別在於怎麼解開。</span></p></article>
<article><span class="axis-number">02</span><h3>重設不等於斷電</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">「保護到斷電」要真的斷電再上電才會解開。只重設控制器，保護還在。</span></p></article>
<article><span class="axis-number">03</span><h3>看會改到誰，不只看指定誰</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">有些命令指定的是別的 namespace，卻會連帶改到受保護的這一個，一樣會被擋。</span></p></article>
</div>
<div class="overview-connections"><h3>四種狀態怎麼轉換</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。平常在上面兩格之間切換：要保護就設成「保護中」（Write Protect），要更新內容再改回「沒有保護」（No Write Protect）。擔心有人下命令解開，就用左下的「保護到斷電」（Write Protect Until Power Cycle）：下命令也解不開，要斷電再上電，而且上電後是「沒有保護」，需要的話要再設一次。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">右下的「永久保護」（Permanent Write Protect）沒有出路。下錯了就救不回來，所以裝置另外設了一道許可，後面會說。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 246" role="img"><title>寫入保護的四種狀態</title><desc>圖 1　四種狀態。新的 namespace 從「沒有保護」開始。實線是主機下命令；虛線是斷電再上電。永久保護沒有任何箭頭出來，一設就回不去。</desc><rect x="6" y="10" width="160" height="64" rx="6" class="v-object"/><text x="86" y="38" text-anchor="middle" font-size="16" font-weight="700">沒有保護</text><text x="86" y="60" text-anchor="middle" font-size="13" font-weight="400">可以讀寫</text><rect x="254" y="10" width="160" height="64" rx="6" class="v-success"/><text x="334" y="38" text-anchor="middle" font-size="16" font-weight="700">保護中</text><text x="334" y="60" text-anchor="middle" font-size="13" font-weight="400">只能讀</text><path d="M166,32 L254,32" class="v-line"/><path d="M247,27 L254,32 L247,37" class="v-line"/><path d="M254,54 L166,54" class="v-line"/><path d="M173,49 L166,54 L173,59" class="v-line"/><rect x="6" y="170" width="190" height="64" rx="6" class="v-decision"/><text x="101" y="198" text-anchor="middle" font-size="16" font-weight="700">保護到斷電</text><text x="101" y="220" text-anchor="middle" font-size="13" font-weight="400">下命令也解不開</text><rect x="224" y="170" width="190" height="64" rx="6" class="v-decision"/><text x="319" y="198" text-anchor="middle" font-size="16" font-weight="700">永久保護</text><text x="319" y="220" text-anchor="middle" font-size="13" font-weight="400">永遠解不開</text><path d="M40,170 L40,74" class="v-line" stroke-dasharray="5 4"/><path d="M35,81 L40,74 L45,81" class="v-line"/><text x="48" y="126" text-anchor="start" font-size="13" font-weight="400">斷電再上電</text><path d="M140,74 L140,170" class="v-line"/><path d="M135,163 L140,170 L145,163" class="v-line"/><path d="M156,74 L156,122 L250,122 L250,170" class="v-line"/><path d="M245,163 L250,170 L255,163" class="v-line"/><path d="M270,74 L270,146 L180,146 L180,170" class="v-line"/><path d="M175,163 L180,170 L185,163" class="v-line"/><path d="M380,74 L380,170" class="v-line"/><path d="M375,163 L380,170 L385,163" class="v-line"/></svg></div><figcaption>圖 1　四種狀態。新的 namespace 從「沒有保護」開始。實線是主機下命令；虛線是斷電再上電。永久保護沒有任何箭頭出來，一設就回不去。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-nwp-model"><h2 id="heading-nwp-model"><span class="section-number">01</span> 保護的是哪一塊、對誰有效</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">保護的單位是一個 namespace，不是整顆 SSD，也不是一個檔案。設定跟著 namespace 走，看得到它的控制器都要遵守。</span></p>
<!-- claim:NWP-MODEL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">Namespace Write Protection 是選用的功能，讓主機控制一個 namespace 的寫入保護狀態。支援的話，No Write Protect 和 Write Protect 一定要有，另外兩種可以沒有。新建立的 namespace 從 No Write Protect 開始。只要有一個控制器支援，所有附加這個 namespace 的控制器都必須照狀態擋。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.18</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18, 文件頁 664-666, PDF 頁 690-692</p></details>
<div class="table-wrap"><table><caption>四種狀態</caption><thead><tr><th scope="col">狀態</th><th scope="col">怎麼解開</th><th scope="col">一定要支援嗎</th></tr></thead><tbody><tr><td>沒有保護</td><td>不需要</td><td>要，新建立的從這裡開始</td></tr><tr><td>保護中</td><td>下命令</td><td>要</td></tr><tr><td>保護到斷電</td><td>斷電再上電</td><td>可以不支援</td></tr><tr><td>永久保護</td><td>沒有辦法</td><td>可以不支援</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">7 號 namespace 有兩個控制器在用，A 和 B。管理員從 A 設成保護中，從 B 送來的寫入也會被拒絕，因為保護的是 namespace，不是某條路。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>這個功能</td><td>Namespace Write Protection</td><td>Base 2.4 第 8.1.18 節</td></tr><tr><td>目前的狀態</td><td>WPS（Write Protection State）</td><td>0 到 3，依圖 1 是：沒有、保護中、到斷電、永久</td></tr><tr><td>支援哪幾種</td><td>NWPC（Namespace Write Protection Capabilities）</td><td>在 Identify Controller 裡</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nwp-transitions"><h2 id="heading-nwp-transitions"><span class="section-number">02</span> 什麼時候會解開，什麼時候不會</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">只有兩條解開的路：從「保護中」下命令，或是從「保護到斷電」斷電再上電。其他情況，狀態都會留著。</span></p>
<!-- claim:NWP-TRANSITIONS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">Set Features 可以在狀態 0 和 1 之間切換，也可以從 0 或 1 進入有支援、有許可的 2 或 3。已經在 2 或 3 時再要求改變，必須以 Feature Not Changeable 中止。狀態 2 在斷電再上電後回到 0；不是斷電造成的 Controller Level Reset 不會解開它。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Controller Level Reset</dt><dd>重設一個控制器；裝置不一定斷電。</dd></div><div><dt>Set Features</dt><dd>改控制器設定的命令。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.18; 5.2.30.1.38</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18; 5.2.30.1.38, 文件頁 512-513,664-665, PDF 頁 538-539,690-691</p></details>
<div class="table-wrap"><table><caption>重設和斷電之後</caption><thead><tr><th scope="col">狀態</th><th scope="col">只重設控制器</th><th scope="col">斷電再上電</th></tr></thead><tbody><tr><td>保護中</td><td>還在</td><td>還在</td></tr><tr><td>保護到斷電</td><td>還在</td><td>解開</td></tr><tr><td>永久保護</td><td>還在</td><td>還在</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">設成「保護到斷電」之後重新載入驅動程式，控制器重設了，但沒有斷電，保護還在。整台機器關掉電源再開，才會變回沒有保護。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>不能改變</td><td>Feature Not Changeable</td><td>從後兩種狀態要求改變時的錯誤</td></tr><tr><td>斷電再上電</td><td>power cycle</td><td>只重設不算</td></tr><tr><td>恢復出廠設定</td><td>Revert to Subsystem Manufacturing Settings Personality</td><td>除了永久保護，都變回沒有保護</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nwp-controls"><h2 id="heading-nwp-controls"><span class="section-number">03</span> 會不會、准不准、現在是什麼</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">「保護到斷電」和「永久保護」很難回頭，所以除了裝置要支援，還要先拿到許可。許可放在 RPMB，一塊要用金鑰才能改的空間。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>RPMB</dt><dd>Replay Protected Memory Block。需要金鑰才能寫入的一小塊安全空間。</dd></div></dl>
<!-- claim:NWP-CONTROLS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">NWPC 說控制器支援哪些狀態；RPMB 裡的 WPC 決定准不准進入狀態 2 或 3；FID 84h 的 WPS 才是目前的狀態。WPUPCC＝0 會擋下進入狀態 2，PWPC＝0 會擋下進入狀態 3。MDS＝1 的裝置不可以使用狀態 2，就算支援和許可都有。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>WPUPCC</dt><dd>Write Protect Until Power Cycle Control。准不准進入「保護到斷電」。</dd></div><div><dt>NWPC</dt><dd>Namespace Write Protection Capabilities。Identify Controller 裡的一個欄位，說支援哪幾種保護狀態。</dd></div><div><dt>PWPC</dt><dd>Permanent Write Protect Control。准不准進入「永久保護」。</dd></div><div><dt>FID</dt><dd>Feature Identifier。設定項目的編號。</dd></div><div><dt>MDS</dt><dd>Multi-Domain Subsystem。說明裝置內部是不是分成幾個各有自己狀態的部分。</dd></div><div><dt>WPC</dt><dd>Write Protection Control。RPMB 裡的一個欄位，決定准不准進入那兩種嚴格的狀態。</dd></div><div><dt>WPS</dt><dd>Write Protection State。這個 namespace 現在的保護狀態。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.18; 5.2.30.1.38</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18; 5.2.30.1.38, 文件頁 512-513,664-665, PDF 頁 538-539,690-691</p></details>
<div class="table-wrap"><table><caption>三個問題，三個地方</caption><thead><tr><th scope="col">要問的事</th><th scope="col">去哪裡看</th><th scope="col">斷電或重設後</th></tr></thead><tbody><tr><td>裝置支援哪幾種</td><td>NWPC</td><td>不變</td></tr><tr><td>准不准進入嚴格的狀態</td><td>WPC，在 RPMB 裡</td><td>許可收回</td></tr><tr><td>現在是什麼狀態</td><td>WPS，用 Get Features 讀</td><td>照上一節的表</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>Get Features</dt><dd>把設定讀回來的命令。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">裝置說支援永久保護，許可卻沒有打開。這時要求永久保護會被拒絕，namespace 還是原來的狀態。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>支援哪幾種</td><td>NWPC（Namespace Write Protection Capabilities）</td><td>Identify Controller</td></tr><tr><td>准不准</td><td>WPC（Write Protection Control）：WPUPCC（Write Protect Until Power Cycle Control）、PWPC（Permanent Write Protect Control）</td><td>RPMB 的裝置設定區</td></tr><tr><td>內部分成幾個部分</td><td>MDS（Multi-Domain Subsystem）</td><td>在 CTRATT 裡；1 就不能用「到斷電」</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nwp-configure"><h2 id="heading-nwp-configure"><span class="section-number">04</span> 怎麼設定、怎麼確認</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">用 Set Features 設定，用 Get Features 讀回來。命令成功時，之前還留在快取裡、沒有真的寫進媒體的資料，也都已經寫好了。</span></p>
<!-- claim:NWP-CONFIGURE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">用有效、而且附加在這個控制器上的 NSID 選 namespace。Get Features（FID 84h，SEL＝0）讀目前的狀態；Set Features 把新狀態放在 CDW11 的 bits 2:0。不可以要求保存（SV＝1）；讀預設值（SEL＝1）會得到 Invalid Field in Command。改成保護狀態時，控制器必須把這個 namespace 在揮發性寫入快取裡的資料和 metadata 都寫進非揮發媒體。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>metadata</dt><dd>隨 logical block 儲存的附加資料，可包含資料保護資訊，也可有其他用途。</dd></div><div><dt>CDW11</dt><dd>Command Dword 11。命令的第 11 個欄位，內容依命令而不同。</dd></div><div><dt>NSID</dt><dd>Namespace Identifier。namespace 的編號，命令用它說明要找哪一個。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div><div><dt>SEL</dt><dd>Select。用 Get Features 時，選擇要讀目前的值、預設值、存起來的值，還是支援的能力。</dd></div><div><dt>SV</dt><dd>Save。改設定時，要求連斷電後都保留。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.38</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.38, 文件頁 512-513, PDF 頁 538-539</p></details>
<div class="table-wrap"><table><caption>設定保護的順序</caption><thead><tr><th scope="col">步驟</th><th scope="col">做什麼</th><th scope="col">為什麼</th></tr></thead><tbody><tr><td>1</td><td>等進行中的寫入都完成</td><td>晚送和早送的命令才不會混在一起</td></tr><tr><td>2</td><td>送出設定，等它成功</td><td>成功之後送的命令，一定照新狀態處理</td></tr><tr><td>3</td><td>讀回目前的狀態</td><td>確認真的變了</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">要把 7 號設成保護中：先停掉寫它的程式，等命令都做完，送出設定，成功後再讀回來確認是「保護中」。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>設定項目</td><td>Namespace Write Protection Config，FID（Feature Identifier）84h</td><td>用 Set Features 和 Get Features</td></tr><tr><td>讀目前的值、讀能力</td><td>SEL（Select）</td><td>0 是目前的值，3 是支援的能力</td></tr><tr><td>設成保護中的命令（自己算的例子）</td><td>CDW10=00000084h、CDW11=00000001h</td><td>前一個選設定項目，後一個是新的狀態</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nwp-commands"><h2 id="heading-nwp-commands"><span class="section-number">05</span> 保護之後，哪些命令還能用</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">讀取照常。會改到資料的都被擋，包括指定別人、卻會連帶改到它的命令。</span></p>
<!-- claim:NWP-COMMANDS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">Figure 737 列出對受保護的 NSID 仍正常處理的命令；註腳規定，其中有些如果會改到非揮發媒體，就必須失敗。Flush 成功但沒有作用；想用 Directive Receive 配置 Streams 資源，會得到 Namespace is Write Protected。沒有列出的命令，只要指定了受保護的 namespace，或執行後會改到受保護的 namespace，都必須中止。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.18.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18.2, 文件頁 665-666, PDF 頁 691-692</p></details>
<div class="table-wrap"><table><caption>保護之後的命令</caption><thead><tr><th scope="col">命令</th><th scope="col">結果</th><th scope="col">原因</th></tr></thead><tbody><tr><td>讀取、比對、查資料</td><td>照常</td><td>不會改到資料</td></tr><tr><td>寫入</td><td>被拒絕</td><td>會改到資料</td></tr><tr><td>Flush（把快取寫進媒體）</td><td>成功，但沒有事要做</td><td>進入保護時已經寫好了</td></tr><tr><td>格式化別的 namespace，卻會連它一起改</td><td>被拒絕</td><td>看實際會改到誰</td></tr><tr><td>清除整顆（Sanitize）</td><td>被拒絕</td><td>沒指定誰，但會改到它</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">7 號受保護，8 號沒有。要格式化 8 號，但這顆裝置一次會格式化全部的 namespace，也會改到 7 號，所以整個命令被拒絕。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>被保護擋下</td><td>Namespace is Write Protected</td><td>錯誤碼 20h</td></tr><tr><td>還能用的命令</td><td>Commands Allowed when Specifying a Write Protected NSID（Namespace Identifier）</td><td>規格的 Figure 737</td></tr><tr><td>配置串流資源</td><td>Directive Receive</td><td>會被拒絕，因為要動用新的資源</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-nwp-observe"><h2 id="heading-nwp-observe"><span class="section-number">06</span> 寫不進去時，怎麼找原因</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">寫入失敗，可能是有人設了保護，也可能是裝置壞到只能讀。兩者看的地方不同，錯誤也不同。</span></p>
<!-- claim:NWP-OBSERVE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">主機可以用 Get Features（FID 84h）查目前的保護狀態。如果只能讀是這個機制造成的，控制器不可以把健康紀錄的 All Media Read-Only（AMRO）設為 1；反過來，AMRO＝0 也不能證明沒有保護。和外部的寫入保護系統一起用會怎樣，不在這份規格的範圍。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>AMRO</dt><dd>All Media Read-Only。健康紀錄裡的警告：整顆的媒體都變成只能讀。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.18.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18.1, 文件頁 665, PDF 頁 691</p></details>
<div class="table-wrap"><table><caption>三種線索</caption><thead><tr><th scope="col">看到什麼</th><th scope="col">代表什麼</th><th scope="col">接著做什麼</th></tr></thead><tbody><tr><td>錯誤說受保護</td><td>有人設了寫入保護</td><td>讀目前的保護狀態</td></tr><tr><td>錯誤說不能改變</td><td>現在的狀態不准改，或沒有許可</td><td>看是哪一種狀態、許可有沒有開</td></tr><tr><td>健康紀錄說整顆只能讀</td><td>裝置本身出問題</td><td>趕快備份</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">寫入失敗，健康紀錄卻完全正常。這不矛盾：規格不准控制器因為有人設了保護，就在健康紀錄說「整顆只能讀」。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>整顆的媒體只能讀</td><td>AMRO（All Media Read-Only）</td><td>在 SMART／Health Information 紀錄裡</td></tr><tr><td>設定不能存</td><td>Feature Identifier Not Saveable</td><td>要求保存時的錯誤</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><section id="spec-route"><h2>想看規格原文，照這個順序翻（第一次讀可以跳過）</h2>
<p class="reader-paragraph"><span class="paragraph-number figure-paragraph-number" aria-label="R-1">R-1</span><span class="paragraph-text">先用本文的全貌與案例說明機制，再按下列 Base PDF 檢視器頁碼往後讀。共用頁從指定標題開始，在停止標題前結束；必要背景已在中文教學說明，不必為每個引用往返翻頁。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">頁碼順序</th><th scope="col">章節起點</th><th scope="col">重點與停止位置</th></tr></thead><tbody><tr><td>R1 · Base PDF 538–539</td><td>§5.2.30.1.38</td><td>從 Namespace Write Protection Config 開始，用 Figure541 讀WPS編碼，再說不可保存、沒有default、拒絕轉換的條件，以及下一頁的快取提交。 在 §5.2.30.1.39 前停止。</td></tr><tr><td>R2 · Base PDF 690–692</td><td>§8.1.18</td><td>從 Namespace Write Protection 標題開始。Figure735比較四種狀態，Figure736沿箭頭解釋事件，Theory of Operation接能力與共享保護，Figure737連同下一頁三項註腳說明命令。 在 §8.1.19 前停止。</td></tr><tr><td>R3 · Base PDF 718</td><td>§8.1.24 · Figure756 byte2</td><td>最後只補看Device Configuration Block的WPC byte2，對照PWPC、WPUPCC與重設清零。不要從此展開其餘RPMB訊息表。 在 Figure757 前停止。</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>Device Configuration Block</dt><dd>RPMB target0的裝置設定資料結構，WPC位於其中byte2。</dd></div></dl>
</section></section>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-namespace-write-protection/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:nwp-reset -->
<details class="review-question" id="qa-nwp-reset"><summary>1. 設成「保護到斷電」之後重設控制器，但沒有斷電。能下命令解開嗎？</summary>
<div data-qa-answer="nwp-reset"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.01">08.01.</span><span class="paragraph-text">不能。這種重設之後保護還在，下命令會得到 Feature Not Changeable。要斷電再上電才會解開。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18; 5.2.30.1.38, 文件頁 512-513,664-665, PDF 頁 538-539,690-691</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.24, 文件頁 691-692, PDF 頁 717-718</p>
</details></details>
<!-- qa:nwp-support -->
<details class="review-question" id="qa-nwp-support"><summary>2. 裝置支援永久保護，許可也打開了。是不是任何 namespace 現在都能設成永久保護？</summary>
<div data-qa-answer="nwp-support"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.02">08.02.</span><span class="paragraph-text">不一定，還要看它現在的狀態。沒有保護或保護中可以；「保護到斷電」的不行，圖 1 上沒有這條路。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18; 5.2.30.1.38, 文件頁 512-513,664-665, PDF 頁 538-539,690-691</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18; 5.2.30.1.38, 文件頁 512-513,664-665, PDF 頁 538-539,690-691</p>
</details></details>
<!-- qa:nwp-capability -->
<details class="review-question" id="qa-nwp-capability"><summary>3. 讀能力的時候，裝置說這項設定「可以改」。現在是永久保護，解得開嗎？</summary>
<div data-qa-answer="nwp-capability"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.03">08.03.</span><span class="paragraph-text">解不開。「可以改」說的是這個設定項目有些值可以改，不是現在這個狀態改得了。要知道目前的狀態，得用另一種讀法讀目前的值。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.12; 5.2.12.2; 5.2.30.1.38, 文件頁 209-212,512, PDF 頁 235-238,538</p>
</details></details>
<!-- qa:nwp-flush -->
<details class="review-question" id="qa-nwp-flush"><summary>4. 受保護之後送 Flush，為什麼會成功？不是不能寫嗎？</summary>
<div data-qa-answer="nwp-flush"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.04">08.04.</span><span class="paragraph-text">因為沒有東西要寫。進入保護的時候，控制器已經把這個 namespace 留在快取裡的資料都寫進媒體了。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.38, 文件頁 512-513, PDF 頁 538-539</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18.2, 文件頁 665-666, PDF 頁 691-692</p>
</details></details>
<!-- qa:nwp-scope -->
<details class="review-question" id="qa-nwp-scope"><summary>5. 7 號受保護，8 號沒有。格式化 8 號一定會成功嗎？</summary>
<div data-qa-answer="nwp-scope"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="08.05">08.05.</span><span class="paragraph-text">不一定。有些裝置一次會格式化全部的 namespace，那就會改到 7 號，整個命令會被拒絕。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.18.2, 文件頁 665-666, PDF 頁 691-692</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
