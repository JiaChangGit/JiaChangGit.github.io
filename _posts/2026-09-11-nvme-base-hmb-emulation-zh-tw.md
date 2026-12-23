---
permalink: /nvme/hmb-emulation-zh-tw/
detail: /DOCS/nvme-spec-report/base-hmb-emulation/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4：HMB、Doorbell Emulation 與 Vendor Commands"
date: 2026-09-11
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
[English]({% post_url 2026-09-11-nvme-base-hmb-emulation-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">平價的筆電 SSD 常常沒有自己的大記憶體。控制器要查「資料放在哪裡」的對照表時，得去比較慢的快閃記憶體裡找。主機的記憶體通常有剩，於是 SSD 開口借一塊。Host Memory Buffer（HMB）規定的就是這筆借貸：借多少、放在哪裡、借的期間誰能動、什麼時候還。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Host</dt><dd>主機，也就是電腦這一邊，負責送命令。</dd></div><div><dt>HMB</dt><dd>Host Memory Buffer。主機借給控制器用的記憶體。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>借出去就不能動</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">記憶體雖然在主機這邊，借出去之後由控制器專用，主機不能寫。要收回，得先說一聲，等控制器回報。</span></p></article>
<article><span class="axis-number">02</span><h3>用一張清單說明借了哪些</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">借出去的記憶體可以分散在好幾段，清單寫著每一段在哪裡、多長。</span></p></article>
<article><span class="axis-number">03</span><h3>重設之後要再借一次</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">控制器重設之後不記得借過什麼。主機要重新借，並說清楚這是原來那一塊，還是新的。</span></p></article>
</div>
<div class="overview-connections"><h3>一次借貸的經過</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">圖 1 是整個過程。控制器①先說想要多少、最少要多少，主機②準備記憶體和清單，③用一個命令借出去。從這時起由控制器專用。主機想拿回來時④送出停用的命令，控制器⑤先把還需要的資料拿走，再回報完成。早一步都不行：④送出去但⑤還沒回來時，控制器可能還在讀寫。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">借不到也沒關係。規格要求控制器就算一點都借不到，也必須正常工作，只是可能比較慢。所以主機可以少借，也可以不借。控制器拿這塊記憶體做什麼，規格沒有規定，由廠商決定。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 472" role="img"><title>一塊主機記憶體借出去，再收回來</title><desc>圖 1　一塊主機記憶體借出去，再收回來。粗綠框的期間由控制器專用，主機不能改裡面的內容；要到⑤完成回報，主機才能再用。</desc><text x="104" y="24" text-anchor="middle" font-size="16" font-weight="700">主機</text><text x="316" y="24" text-anchor="middle" font-size="16" font-weight="700">控制器</text><rect x="218" y="40" width="196" height="44" rx="6" class="v-object"/><text x="316" y="68" text-anchor="middle" font-size="14" font-weight="700">① 說想借多少</text><rect x="6" y="100" width="196" height="44" rx="6" class="v-command"/><text x="104" y="128" text-anchor="middle" font-size="14" font-weight="700">② 準備記憶體和清單</text><rect x="6" y="160" width="196" height="44" rx="6" class="v-command"/><text x="104" y="188" text-anchor="middle" font-size="14" font-weight="700">③ 借出去</text><rect x="6" y="296" width="196" height="44" rx="6" class="v-command"/><text x="104" y="324" text-anchor="middle" font-size="14" font-weight="700">④ 說要收回</text><rect x="218" y="356" width="196" height="44" rx="6" class="v-object"/><text x="316" y="384" text-anchor="middle" font-size="14" font-weight="700">⑤ 拿回需要的，再回報</text><path d="M218,62 L104,62 L104,100" class="v-line"/><path d="M99,93 L104,100 L109,93" class="v-line"/><path d="M104,144 L104,160" class="v-line"/><path d="M99,153 L104,160 L109,153" class="v-line"/><path d="M202,182 L316,182 L316,220" class="v-line"/><path d="M311,213 L316,220 L321,213" class="v-line"/><rect x="6" y="220" width="408" height="56" rx="6" class="v-success v-changed"/><text x="210" y="244" text-anchor="middle" font-size="15" font-weight="700">控制器專用</text><text x="210" y="264" text-anchor="middle" font-size="13" font-weight="400">主機不能寫，也不能拿去做別的事</text><path d="M104,276 L104,296" class="v-line"/><path d="M99,289 L104,296 L109,289" class="v-line"/><path d="M202,318 L316,318 L316,356" class="v-line"/><path d="M311,349 L316,356 L321,349" class="v-line"/><path d="M218,378 L104,378 L104,416" class="v-line"/><path d="M99,409 L104,416 L109,409" class="v-line"/><rect x="6" y="416" width="408" height="44" rx="6" class="v-object"/><text x="210" y="443" text-anchor="middle" font-size="14" font-weight="400">主機可以改內容，或拿去做別的事</text></svg></div><figcaption>圖 1　一塊主機記憶體借出去，再收回來。粗綠框的期間由控制器專用，主機不能改裡面的內容；要到⑤完成回報，主機才能再用。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-hmb-ownership-lifecycle"><h2 id="heading-hmb-ownership-lifecycle"><span class="section-number">01</span> 借的期間，誰可以動</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">同一塊記憶體，不同階段屬於不同的人。分界點不是「命令送出去」，而是「命令完成回報」。</span></p>
<!-- claim:BASEHMB-HMB-CAPABILITY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">HMPRE 是控制器想借多少，0 表示不支援；HMMIN 是最少要多少，兩個都以 4 KiB 為單位。HMMINDS 是一段至少要多大，HMMAXD 是清單最多幾項。主機可能給得少，也可能不給；就算完全沒有，控制器也必須正常工作。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>HMMINDS</dt><dd>Host Memory Buffer Minimum Descriptor Entry Size。一段至少要多大，控制器才用得上。</dd></div><div><dt>HMMAXD</dt><dd>Host Memory Maximum Descriptors Entries。清單最多用到幾項。</dd></div><div><dt>HMMIN</dt><dd>Host Memory Buffer Minimum Size。控制器最少要借多少。</dd></div><div><dt>HMPRE</dt><dd>Host Memory Buffer Preferred Size。控制器想借多少，0 表示不支援。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.14.2.1, 8.2.4</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.14.2.1, 8.2.4, 文件頁 357, 362, 744, PDF 頁 383, 388, 770</p></details>
<div class="table-wrap"><table><caption>不同階段由誰使用</caption><thead><tr><th scope="col">什麼時候</th><th scope="col">誰可以用</th><th scope="col">要等到什麼</th></tr></thead><tbody><tr><td>還沒借出去</td><td>主機</td><td>主機把記憶體和清單準備好</td></tr><tr><td>借出去的命令完成之後</td><td>只有控制器</td><td>主機要收回時，送停用的命令</td></tr><tr><td>停用的命令送出，還沒完成</td><td>控制器可能還在用</td><td>等停用命令完成</td></tr><tr><td>停用的命令完成之後</td><td>主機</td><td>可以改內容，也可以拿去做別的事</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">主機記憶體快不夠了，想把借出去的拿回來。送出停用命令後就急著把那塊給別的程式用，控制器這時還在寫，別的程式的資料就壞了。要等停用命令完成才能動手。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>借記憶體這個功能</td><td>Host Memory Buffer（HMB）</td><td>用 Set Features 0Dh 設定</td></tr><tr><td>想借多少、最少要多少</td><td>HMPRE（Host Memory Buffer Preferred Size）、HMMIN（Host Memory Buffer Minimum Size）</td><td>在 Identify Controller 裡；HMPRE 是 0 表示不支援</td></tr><tr><td>借出去、停用</td><td>EHM（Enable Host Memory）</td><td>1 是借出，0 是停用</td></tr><tr><td>已經借了又再借</td><td>Command Sequence Error</td><td>被拒絕的狀態碼</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-hmb-command-math"><h2 id="heading-hmb-command-math"><span class="section-number">02</span> 用清單說明借了哪幾段</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">主機很難找到一大塊連續的空記憶體，所以可以分成好幾段。清單裡每一項寫一段：從哪裡開始、有多長。</span></p>
<!-- claim:BASEHMB-HMB-SET-COMMAND -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">用 Set Features 0Dh 設定。CDW11 放借出或停用（EHM）、是不是還原來那一塊（MR）、省電時不要用（HMNARE）；CDW12 是總大小（HSIZE）；CDW13、14 是清單位址的低、高 32 位元；CDW15 是項數（HMDLEC）。清單位址必須對齊 16 bytes；項數是 0，必須回報 Invalid Field in Command。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Set Features</dt><dd>改控制器設定的命令。</dd></div><div><dt>HMDLEC</dt><dd>Host Memory Descriptor List Entry Count。清單有幾項。</dd></div><div><dt>HMNARE</dt><dd>Host Memory Non-operational Access Restriction Enable。設定：主機讓裝置進入省電狀態後，不要碰借來的記憶體。</dd></div><div><dt>CDW11</dt><dd>Command Dword 11。命令的第 11 個欄位，內容依命令而不同。</dd></div><div><dt>CDW12</dt><dd>Command Dword 12。命令的第 12 個欄位，內容依命令而不同。</dd></div><div><dt>CDW13</dt><dd>Command Dword 13。命令的第 13 個欄位，內容依命令而不同。</dd></div><div><dt>CDW15</dt><dd>Command Dword 15。命令的第 15 個欄位，內容依命令而不同。</dd></div><div><dt>HSIZE</dt><dd>Host Memory Buffer Size。總共借了多少，以記憶體頁為單位。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div><div><dt>EHM</dt><dd>Enable Host Memory。1 是借出去，0 是停用。</dd></div><div><dt>MR</dt><dd>Memory Return。1 是還原來那一塊，0 是給新的。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30, 5.2.30.2.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30, 5.2.30.2.3, 文件頁 456-459, 516-518, PDF 頁 482-485, 542-544</p></details>
<div class="table-wrap"><table><caption>借出去時要說清楚的四件事</caption><thead><tr><th scope="col">要告訴控制器的事</th><th scope="col">用什麼單位</th><th scope="col">要注意什麼</th></tr></thead><tbody><tr><td>總共借多少</td><td>主機設定的記憶體頁</td><td>和「想借多少」的單位可能不同</td></tr><tr><td>清單放在哪裡</td><td>記憶體位址</td><td>清單本身要連續，而且對齊</td></tr><tr><td>清單有幾項</td><td>直接算個數</td><td>不可以是 0</td></tr><tr><td>每一段在哪、多長</td><td>記憶體頁</td><td>起點要對齊一頁；長度 0 的那項會被略過</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">控制器想借 256 KiB。主機找不到連續的一整塊，但找到兩段各 128 KiB。清單就寫兩項，總大小填兩段加起來的頁數。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>清單</td><td>Host Memory Descriptor List（HMDL）</td><td>位址要對齊 16 bytes</td></tr><tr><td>清單有幾項</td><td>HMDLEC（Host Memory Descriptor List Entry Count）</td><td>填實際個數</td></tr><tr><td>總共借多少</td><td>HSIZE（Host Memory Buffer Size）</td><td>以 CC.MPS 設定的頁為單位</td></tr><tr><td>一段的起點、長度</td><td>BADD（Buffer Address）、BSIZE（Buffer Size）</td><td>每項 16 bytes</td></tr><tr><td>一段至少多大、最多幾項</td><td>HMMINDS（Host Memory Buffer Minimum Descriptor Entry Size）、HMMAXD（Host Memory Maximum Descriptors Entries）</td><td>控制器的限制</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-hmb-reset-power"><h2 id="heading-hmb-reset-power"><span class="section-number">03</span> 重設、睡眠之後怎麼辦</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">控制器重設之後，不記得借過哪塊記憶體，主機要再借一次。如果內容完全沒變，可以說「還給你」，控制器就不用從頭準備。</span></p>
<!-- claim:BASEHMB-HMB-NONOP -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">省電時不要用（HMNARE）要控制器支援（CTRATT 的 HMBR＝1）才能打開。打開後，主機讓控制器進入省電狀態時，控制器不可以碰那塊記憶體，直到回到可以工作的狀態；處理管理命令和它引發的背景工作例外。HMNAR 表示現在是不是真的在限制。另一項省電設定 NOPPME 不影響它。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CTRATT</dt><dd>Controller Attributes。Identify Controller 裡的一個欄位，列出控制器有哪些選用能力。</dd></div><div><dt>NOPPME</dt><dd>Non-Operational Power State Permissive Mode Enable。另一項省電設定，和 HMB 的限制無關。</dd></div><div><dt>HMNAR</dt><dd>Host Memory Non-operational Access Restricted。現況：現在是不是正在限制。</dd></div><div><dt>HMBR</dt><dd>HMB Restrict Non-Operational Power State Access。控制器支不支援上面這種限制。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.2.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.2.3, 文件頁 516-519, PDF 頁 542-545</p></details>
<div class="table-wrap"><table><caption>重設和省電時的處理</caption><thead><tr><th scope="col">情況</th><th scope="col">主機怎麼做</th><th scope="col">控制器怎麼看這塊記憶體</th></tr></thead><tbody><tr><td>重設之後，內容完全沒動</td><td>再借一次，說「還給你」</td><td>可以接著用原來的內容</td></tr><tr><td>重設之後，有任何一項變了</td><td>再借一次，說「這是新的」</td><td>內容不可信，從頭準備</td></tr><tr><td>主機要讓裝置斷電睡眠</td><td>先停用，睡醒再借</td><td>看主機說是還的還是新的</td></tr><tr><td>想在省電時少動用主機記憶體</td><td>打開「省電時不要用」</td><td>省電期間不碰，少數管理工作例外</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">睡醒之後，主機把同樣的記憶體再借一次，內容也沒變，只是清單搬到別的位置。這樣就不能說「還給你」，因為清單的位置也必須一樣；要當成新的借。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>還給你、這是新的</td><td>MR（Memory Return）</td><td>1 是還，0 是新的</td></tr><tr><td>省電時不要用（設定）</td><td>HMNARE（Host Memory Non-operational Access Restriction Enable）</td><td>裝置用 HMBR 說它支不支援</td></tr><tr><td>現在正在限制（現況）</td><td>HMNAR（Host Memory Non-operational Access Restricted）</td><td>用 Get Features 讀</td></tr><tr><td>省電狀態</td><td>non-operational power state</td><td>不能處理讀寫命令的狀態</td></tr><tr><td>斷電睡眠</td><td>Runtime D3（RTD3）</td><td>主機還在運作，裝置先關電</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-encoded-boundary-safety"><h2 id="heading-encoded-boundary-safety"><span class="section-number">04</span> 另外兩個小功能：門鈴間距和廠商命令</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">這兩個功能和 HMB 沒有直接關係，放在一起是因為都要小心長度怎麼算。第一次讀可以跳過這一節。</span></p>
<!-- claim:BASEHMB-DOORBELL-STRIDE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">門鈴的間距是 2 的（2＋CAP.DSTRD）次方 bytes，所以 DSTRD 是 0、2、4 時，分別是 4、16、64 bytes。拉開間距是為了讓軟體模擬的控制器，每個門鈴各占一條快取線；硬體裝置應該是 0。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>DSTRD</dt><dd>Doorbell Stride。兩個門鈴之間隔多遠。</dd></div><div><dt>CAP</dt><dd>Controller Capabilities。控制器用來說明自己能力的暫存器。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §3.1.4.1, 8.2.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §3.1.4.1, 8.2.3, 文件頁 56, 744, PDF 頁 82, 770</p></details>
<div class="table-wrap"><table><caption>兩個功能的長度算法</caption><thead><tr><th scope="col">功能</th><th scope="col">給誰用</th><th scope="col">長度怎麼算</th></tr></thead><tbody><tr><td>門鈴的間距</td><td>用軟體假裝成 SSD 的人</td><td>是 2 的次方，不是直接乘</td></tr><tr><td>廠商命令的資料長度</td><td>寫工具送廠商命令的人</td><td>直接是個數，不用加 1</td></tr><tr><td>廠商命令的附加資料長度</td><td>同上</td><td>分開算，也不用加 1</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">NVMe 很多長度欄位從 0 算起，填 0 代表 1 個。廠商命令的長度剛好相反，填多少就是多少。照習慣加 1，就會多傳 4 bytes，寫到別人的記憶體。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div></dl></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>門鈴的間距</td><td>CAP（Controller Capabilities）.DSTRD（Doorbell Stride）</td><td>間距是 2 的（2＋DSTRD）次方 bytes</td></tr><tr><td>廠商命令的資料、附加資料長度</td><td>NDT（Number of Dwords in Data Transfer）、NDM（Number of Dwords in Metadata Transfer）</td><td>每個單位 4 bytes，不用加 1</td></tr><tr><td>管理類、讀寫類是否照標準格式</td><td>AVSCC（Admin Vendor Specific Command Configuration）的 VSCF（Vendor Specific Command Format）、ICSVSCC（I/O Command Set Vendor Specific Command Configuration）的 SNVSCF（Same NVM Vendor Specific Command Format）</td><td>要分開看</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>借的期間，誰可以動</td><td>Base 2.4 §5.2.14.2.1, 8.2.4 · Base 2.4 §5.2.30.2.3, 8.2.4 · Base 2.4 §5.2.30.2.3 · Base 2.4 §8.2.4</td></tr><tr><td>用清單說明借了哪幾段</td><td>Base 2.4 §5.2.30, 5.2.30.2.3 · Base 2.4 §5.2.30.2.3 · Base 2.4 §5.2.12, 5.2.30.2.3</td></tr><tr><td>重設、睡眠之後怎麼辦</td><td>Base 2.4 §5.2.30.2.3 · Base 2.4 §8.2.4</td></tr><tr><td>另外兩個小功能：門鈴間距和廠商命令</td><td>Base 2.4 §3.1.4.1, 8.2.3 · Base 2.4 §5.2.14.2.1, 8.1.29 · Base 2.4 §4.1.1, 8.1.29</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-hmb-emulation/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-hmb-emulation-1 -->
<details class="review-question" id="qa-base-hmb-emulation-1"><summary>1. 借給 SSD 的那塊記憶體，主機臨時有急用，可以先拿來用嗎？</summary>
<div data-qa-answer="base-hmb-emulation-1"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">不行。要先送出停用的命令，等它完成回報，才能動那塊記憶體。記憶體在主機這邊，不代表現在歸主機用。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.2.3, 8.2.4, 文件頁 515-516, 744, PDF 頁 541-542, 770</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.2.3, 文件頁 515-516, PDF 頁 541-542</p>
</details></details>
<!-- qa:base-hmb-emulation-2 -->
<details class="review-question" id="qa-base-hmb-emulation-2"><summary>2. 知道清單有 4 項，就知道總共借了多少嗎？</summary>
<div data-qa-answer="base-hmb-emulation-2"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">還不知道。4 只是段數，每一段長度可以不同。要把每一段的長度加起來，再看主機的一頁是多大。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.2.3, 文件頁 517-518, PDF 頁 543-544</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.2.3, 文件頁 516-518, PDF 頁 542-544</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
