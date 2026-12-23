---
detail: /DOCS/nvme-spec-report/base-ch4/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4 第 4 章：SQE、CQE、Status、PRP 與 SGL"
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
[English]({% post_url 2026-08-28-nvme-base-ch4-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">主機寫一筆命令給 SSD，就像填一張固定格式的單子：要做什麼、對哪個 namespace、資料放在記憶體哪裡。SSD 做完，也回一張小單子：是哪一筆、成功還是失敗。規格的第 4 章就是這兩張單子的格式。看懂它，後面每個命令就只剩自己的幾格要看。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>命令的前面都一樣</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">每種命令的共同欄位在同樣的位置，後面幾格才是自己的。</span></p></article>
<article><span class="axis-number">02</span><h3>先看是不是新的，再看成不成功</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">完成佇列會重複使用，舊的結果還留在格子裡。先認出新的，再看內容。</span></p></article>
<article><span class="axis-number">03</span><h3>資料的位置有兩種寫法</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">PRP 一頁一頁寫，SGL 一段一段寫。命令會說明用的是哪一種。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>PRP</dt><dd>Physical Region Page。說明資料在哪幾頁記憶體的一種寫法。</dd></div><div><dt>SGL</dt><dd>Scatter Gather List。說明資料放在哪幾段記憶體的一種寫法，每段長度可以不同。</dd></div></dl></article>
</div>
<div class="overview-connections"><h3>一張單子去，一張單子回</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。命令（Submission Queue Entry，SQE）固定 64 bytes。前面是每種命令都有的：做什麼、命令編號、對哪個 namespace、資料在哪裡。後面留給這種命令自己用，例如讀取的起點和長度。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>SQE</dt><dd>Submission Queue Entry。提交佇列裡的一格，就是一個命令，64 bytes。</dd></div></dl>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">結果（Completion Queue Entry，CQE）是 16 bytes。因為完成的順序可能和送出的不同，結果一定要寫明回答的是哪一筆：哪條佇列、哪個編號。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CQE</dt><dd>Completion Queue Entry。完成佇列裡的一格，說明一個命令的結果。</dd></div></dl>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 386" role="img"><title>一筆命令和它的結果</title><desc>圖 1　命令固定 64 bytes，結果是 16 bytes。結果裡的佇列編號和命令編號，說明它回答的是哪一筆命令。</desc><text x="6" y="22" text-anchor="start" font-size="15" font-weight="700">命令（主機寫）</text><rect x="6" y="32" width="408" height="40" rx="6" class="v-command"/><text x="20" y="57" text-anchor="start" font-size="14" font-weight="400">要做什麼，和命令編號</text><text x="400" y="57" text-anchor="end" font-size="13" font-weight="400">CDW0</text><rect x="6" y="72" width="408" height="40" rx="6" class="v-command"/><text x="20" y="97" text-anchor="start" font-size="14" font-weight="400">對哪個 namespace</text><text x="400" y="97" text-anchor="end" font-size="13" font-weight="400">NSID</text><rect x="6" y="112" width="408" height="40" rx="6" class="v-command"/><text x="20" y="137" text-anchor="start" font-size="14" font-weight="400">資料在記憶體哪裡</text><text x="400" y="137" text-anchor="end" font-size="13" font-weight="400">DPTR</text><rect x="6" y="152" width="408" height="40" rx="6" class="v-command"/><text x="20" y="177" text-anchor="start" font-size="14" font-weight="400">這種命令自己的欄位</text><text x="400" y="177" text-anchor="end" font-size="13" font-weight="400">CDW10–15</text><path d="M210,192 L210,226" class="v-line"/><path d="M205,219 L210,226 L215,219" class="v-line"/><text x="222" y="214" text-anchor="start" font-size="13" font-weight="400">控制器做完</text><text x="6" y="246" text-anchor="start" font-size="15" font-weight="700">結果（控制器寫）</text><rect x="6" y="256" width="408" height="40" rx="6" class="v-success"/><text x="20" y="281" text-anchor="start" font-size="14" font-weight="400">是哪一筆命令</text><text x="400" y="281" text-anchor="end" font-size="13" font-weight="400">SQID ＋ CID</text><rect x="6" y="296" width="408" height="40" rx="6" class="v-success"/><text x="20" y="321" text-anchor="start" font-size="14" font-weight="400">成功還是失敗</text><text x="400" y="321" text-anchor="end" font-size="13" font-weight="400">SCT、SC</text><rect x="6" y="336" width="408" height="40" rx="6" class="v-success"/><text x="20" y="361" text-anchor="start" font-size="14" font-weight="400">這是不是新的結果</text><text x="400" y="361" text-anchor="end" font-size="13" font-weight="400">Phase Tag</text></svg></div><figcaption>圖 1　命令固定 64 bytes，結果是 16 bytes。結果裡的佇列編號和命令編號，說明它回答的是哪一筆命令。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-sqe"><h2 id="heading-sqe"><span class="section-number">01</span> 命令的格式</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">命令是固定大小的一張單子。先填共同的欄位，再填這種命令自己的欄位；用不到的填 0。</span></p>
<!-- claim:BASE4-SQE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">管理命令和讀寫命令共用同一種格式，固定 64 bytes。CDW0、NSID、中繼資料和資料的位址在固定位置，CDW10 到 CDW15 由每個命令自己定義。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CDW10</dt><dd>Command Dword 10。命令的第 10 個欄位，每個欄位 4 bytes；從這裡開始，內容依命令而不同。</dd></div><div><dt>CDW15</dt><dd>Command Dword 15。命令的第 15 個欄位，內容依命令而不同。</dd></div><div><dt>CDW0</dt><dd>Command Dword 0。命令的最前面 4 bytes。</dd></div><div><dt>NSID</dt><dd>Namespace Identifier。namespace 的編號，命令用它說明要找哪一個。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §4.1.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §4.1.1, 文件頁 139-143, PDF 頁 165-169</p></details>
<div class="table-wrap"><table><caption>主要的欄位</caption><thead><tr><th scope="col">欄位</th><th scope="col">主機填什麼</th><th scope="col">注意什麼</th></tr></thead><tbody><tr><td>OPC</td><td>做什麼，例如讀或寫</td><td>管理命令和讀寫命令各有一套號碼</td></tr><tr><td>CID</td><td>命令編號</td><td>同一條佇列裡，還沒完成的不能重複</td></tr><tr><td>NSID</td><td>對哪個 namespace</td><td>用不到就填 0</td></tr><tr><td>DPTR</td><td>資料在記憶體哪裡</td><td>先說明用 PRP 還是 SGL</td></tr><tr><td>CDW10 到 CDW15</td><td>這種命令自己的欄位</td><td>換一種命令，意思就不同</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>DPTR</dt><dd>Data Pointer。命令裡的欄位，寫著資料在主機記憶體的哪裡。</dd></div><div><dt>CID</dt><dd>Command Identifier。命令的編號，由主機指定。</dd></div><div><dt>OPC</dt><dd>Opcode。這是哪一種命令，例如讀或寫。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">要讀 1 號 namespace 的資料：做什麼＝讀，編號＝7，namespace＝1，資料放到某個記憶體位址，再填起點和長度。其他欄位都是 0。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>一筆命令</td><td>SQE（Submission Queue Entry）</td><td>64 bytes</td></tr><tr><td>前 4 bytes</td><td>CDW0（Command Dword 0）：OPC（Opcode）、FUSE、PSDT（PRP or SGL for Data Transfer）、CID（Command Identifier）</td><td>做什麼、是不是綁在一起、資料寫法、編號</td></tr><tr><td>資料、中繼資料的位置</td><td>DPTR（Data Pointer）、MPTR（Metadata Pointer）</td><td>不是每個命令都用到</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-cqe-status"><h2 id="heading-cqe-status"><span class="section-number">02</span> 結果的格式：先認新舊，再看成敗</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">完成佇列的格子會一圈一圈重複使用。主機先看 Phase Tag 認出新的結果，再用編號找回命令，最後看成功還是失敗。</span></p>
<!-- claim:BASE4-CQE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">CQE 至少 16 bytes。如果控制器分好幾次寫入，Phase Tag 必須在最後一次才寫，這樣主機看到新的 Phase Tag 時，整筆結果已經完整。</span></p><details class="source-note"><summary>來源：Base 2.4 §4.2.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §4.2.1, 文件頁 144-145, PDF 頁 170-171</p></details>
<div class="table-wrap"><table><caption>看結果的順序</caption><thead><tr><th scope="col">欄位</th><th scope="col">回答什麼</th><th scope="col">容易看錯</th></tr></thead><tbody><tr><td>Phase Tag</td><td>這一格是不是新的</td><td>以為 1 就是新的；每一圈會反過來</td></tr><tr><td>SQID、CID</td><td>是哪一筆命令</td><td>只看編號，不看佇列</td></tr><tr><td>SCT、SC</td><td>成功，或哪一種錯誤</td><td>只看 SC；同一個數字在不同種類意思不同</td></tr><tr><td>DNR</td><td>重送有沒有用</td><td>當成硬體壞了</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>SQID</dt><dd>Submission Queue Identifier。命令來自哪一條提交佇列。</dd></div><div><dt>DNR</dt><dd>Do Not Retry。1 表示重送同樣的命令，預期還是會失敗。</dd></div><div><dt>SCT</dt><dd>Status Code Type。錯誤碼的類型，要和 SC 一起看。</dd></div><div><dt>SC</dt><dd>Status Code。錯誤碼。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">收到一筆失敗：先看種類是「一般錯誤」，再看代碼是「欄位填錯」，而且 DNR 是 1。重送同樣的命令還是會失敗，應該去檢查填了什麼。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>一筆結果</td><td>CQE（Completion Queue Entry）</td><td>至少 16 bytes</td></tr><tr><td>錯誤的種類、代碼</td><td>SCT（Status Code Type）、SC（Status Code）</td><td>要一起讀</td></tr><tr><td>要不要重送、等多久</td><td>DNR（Do Not Retry）、CRD（Command Retry Delay）</td><td>CRD 要先打開功能才有效</td></tr><tr><td>拿到哪裡了</td><td>SQHD（SQ Head Pointer）</td><td>提交佇列空出來的格子</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-prp"><h2 id="heading-prp"><span class="section-number">03</span> PRP：一頁一頁寫</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">資料在程式看來是連續的，在實體記憶體裡卻可能分散在好幾頁。PRP 的做法是每一頁寫一個位址。</span></p>
<!-- claim:BASE4-PRP -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">PRP 是固定 8 bytes 的項目，指向一頁實體記憶體，頁的大小由 CC.MPS 決定。第一個可以從頁的中間開始，起點必須是 4 bytes 的倍數；之後指向資料的項目，在頁裡的位移必須是 0h。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>MPS</dt><dd>Memory Page Size。主機記憶體的一頁有多大，由主機在 CC 裡設定。</dd></div><div><dt>CC</dt><dd>Controller Configuration。主機用來啟用和設定控制器的暫存器。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §4.3.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §4.3.1, 文件頁 158-159, PDF 頁 184-185</p></details>
<div class="table-wrap"><table><caption>PRP2 有三種意思</caption><thead><tr><th scope="col">資料有多長</th><th scope="col">第二格（PRP2）放什麼</th></tr></thead><tbody><tr><td>在一頁以內</td><td>不用</td></tr><tr><td>跨到第二頁</td><td>第二頁的位址</td></tr><tr><td>超過兩頁</td><td>一張清單的位址，清單裡是其他各頁</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">自己算的例子：一頁 4 KiB，資料 8 KiB，從第一頁的中間開始。第一頁放得下 2 KiB，第二頁 4 KiB，還剩 2 KiB 在第三頁。所以要用清單，雖然資料只有兩頁那麼多。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>一頁的位址</td><td>PRP，Physical Region Page</td><td>固定 8 bytes</td></tr><tr><td>命令裡的兩格</td><td>PRP1（PRP Entry 1）、PRP2（PRP Entry 2）</td><td>放在 DPTR</td></tr><tr><td>其他各頁的清單</td><td>PRP List</td><td>超過兩頁才需要</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-sgl"><h2 id="heading-sgl"><span class="section-number">04</span> SGL：一段一段寫</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">SGL 的每一項寫明「從哪裡開始、多長」。每段可以不一樣長，也不用對齊到頁。</span></p>
<!-- claim:BASE4-SGL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">SGL 用一個以上的項目描述資料，每項說明種類、位址和長度。各段加起來的長度，必須大於或等於要傳的長度；不夠時，控制器必須以 Data SGL Length Invalid（或中繼資料的對應錯誤）中止命令。</span></p><details class="source-note"><summary>來源：Base 2.4 §4.3.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §4.3.2, 文件頁 159-166, PDF 頁 185-192</p></details>
<div class="table-wrap"><table><caption>三種常見的項目</caption><thead><tr><th scope="col">種類</th><th scope="col">這一項指向什麼</th><th scope="col">什麼時候用</th></tr></thead><tbody><tr><td>Data Block</td><td>一段資料</td><td>最常用</td></tr><tr><td>Segment、Last Segment</td><td>下一張清單，不是資料</td><td>一張放不下</td></tr><tr><td>Bit Bucket</td><td>沒有記憶體</td><td>讀出來但不要的部分</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">讀 12 KiB，前 8 KiB 放到一個地方，後 4 KiB 放到另一個地方，兩項就寫完。同樣的事用 PRP，要寫三頁。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>一整份描述</td><td>SGL，Scatter Gather List</td><td>由一項以上組成</td></tr><tr><td>一項</td><td>SGL（Scatter Gather List）descriptor</td><td>固定 16 bytes</td></tr><tr><td>用哪一種寫法</td><td>PSDT（PRP or SGL for Data Transfer）</td><td>00b 是 PRP，01b 和 10b 是 SGL</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-identity-text"><h2 id="heading-identity-text"><span class="section-number">05</span> 設定值、識別碼和清單</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">同一個設定可能有三個值，同一個 namespace 可能有好幾種識別碼。先分清楚自己看到的是哪一個。</span></p>
<!-- claim:BASE4-FEATURE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">支援保存（SSFS＝1）時，每個設定有 default、saved、current 三個值；default 不能改。能保存的設定，重設後回到 saved，沒有 saved 就回到 default。設定的範圍比重設的範圍大時（例如整顆裝置的設定，只重設一個控制器），值不變。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>SSFS</dt><dd>Save and Select Feature Support。支不支援存設定，以及讀預設值、保存值、能力。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §4.4</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §4.4, 文件頁 166-169, PDF 頁 192-195</p></details>
<div class="table-wrap"><table><caption>常見的識別碼</caption><thead><tr><th scope="col">識別碼</th><th scope="col">認的是什麼</th><th scope="col">長度</th></tr></thead><tbody><tr><td>SN</td><td>這一顆裝置</td><td>20 個字元</td></tr><tr><td>MN</td><td>型號，同型號都一樣</td><td>40 個字元</td></tr><tr><td>NSID</td><td>這顆裝置裡的 namespace</td><td>4 bytes</td></tr><tr><td>EUI64、NGUID、UUID</td><td>全世界唯一的 namespace</td><td>8、16、16 bytes</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>EUI64</dt><dd>IEEE Extended Unique Identifier。8 bytes 的 namespace 識別碼。</dd></div><div><dt>NGUID</dt><dd>Namespace Globally Unique Identifier。16 bytes 的 namespace 識別碼。</dd></div><div><dt>UUID</dt><dd>Universally Unique Identifier。不會重複的識別碼。</dd></div><div><dt>MN</dt><dd>Model Number。型號。</dd></div><div><dt>SN</dt><dd>Serial Number。序號，每一顆不同。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">兩條路都看到 1 號 namespace，是同一個嗎？只看編號不知道。比對 NGUID 或 UUID，一樣才是同一個。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>三種設定值</td><td>default、saved、current</td><td>支不支援保存，看 SSFS</td></tr><tr><td>廠商編號</td><td>VID（PCI Vendor ID）、SSVID（PCI Subsystem Vendor ID）</td><td>PCI-SIG 分配，各 2 bytes</td></tr><tr><td>控制器清單、namespace 清單</td><td>Controller List（NUMCIDS（Number of Controller Identifiers））、Namespace List</td><td>最多 2,047 個；沒有數量欄位</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>命令的格式</td><td>Base 2.4 §4.1.1</td></tr><tr><td>結果的格式：先認新舊，再看成敗</td><td>Base 2.4 §4.2.1 · Base 2.4 §4.2.3 · Base 2.4 §4.2.4</td></tr><tr><td>PRP：一頁一頁寫</td><td>Base 2.4 §4.3.1 · Base 2.4 §4.1.1</td></tr><tr><td>SGL：一段一段寫</td><td>Base 2.4 §4.3.2 · Base 2.4 §4.1.1</td></tr><tr><td>設定值、識別碼和清單</td><td>Base 2.4 §4.4 · Base 2.4 §4.5 · Base 2.4 §4.6 · Base 2.4 §4.8</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-ch4/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-ch4-command-id -->
<details class="review-question" id="qa-base-ch4-command-id"><summary>1. 兩條提交佇列都送出編號 5 的命令，怎麼分辨結果？</summary>
<div data-qa-answer="base-ch4-command-id"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">看結果裡的 SQID。佇列編號加命令編號，才是完整的身分。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.1.1, 文件頁 140, PDF 頁 166</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.2.1, 文件頁 144-145, PDF 頁 170-171</p>
</details></details>
<!-- qa:base-ch4-phase-status -->
<details class="review-question" id="qa-base-ch4-phase-status"><summary>2. Phase Tag 是預期的值，表示命令成功了嗎？</summary>
<div data-qa-answer="base-ch4-phase-status"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">只表示這是新的結果。成功還是失敗，要看 SCT 和 SC。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.2.4, 文件頁 155-158, PDF 頁 181-184</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.2.3, 文件頁 145-155, PDF 頁 171-181</p>
</details></details>
<!-- qa:base-ch4-prp-offset -->
<details class="review-question" id="qa-base-ch4-prp-offset"><summary>3. 資料從第一頁的中間開始，為什麼第二頁不能接著算？</summary>
<div data-qa-answer="base-ch4-prp-offset"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">因為兩頁在實體記憶體裡不一定相鄰。第二頁在哪裡，要另外寫。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.3.1, 文件頁 158-159, PDF 頁 184-185</p>
</details></details>
<!-- qa:base-ch4-pointer-format -->
<details class="review-question" id="qa-base-ch4-pointer-format"><summary>4. 讀 DPTR 之前，為什麼要先看 PSDT？</summary>
<div data-qa-answer="base-ch4-pointer-format"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.04">07.04.</span><span class="paragraph-text">同樣 16 bytes，可能是兩個頁位址（PRP），也可能是一個 SGL 項目。PSDT 說明是哪一種。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.1.1, 文件頁 140-142, PDF 頁 166-168</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.3.2, 文件頁 159-166, PDF 頁 185-192</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
