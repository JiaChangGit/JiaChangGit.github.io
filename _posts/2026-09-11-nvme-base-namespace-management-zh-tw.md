---
permalink: /nvme/namespace-management-zh-tw/
detail: /DOCS/nvme-spec-report/base-namespace-management/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4：Namespace Management：容量、建立與附加"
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
[English]({% post_url 2026-09-11-nvme-base-namespace-management-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">一顆大容量 SSD 要給兩個部門各用一塊，彼此看不到對方的資料。在 NVMe 裡，這樣的一塊叫 namespace，作業系統通常把它顯示成一顆磁碟。管理員先從空間裡建立一個 namespace，再指定哪個控制器看得到它。這篇講的就是這幾個動作，以及做錯順序時會發生什麼。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>建立和附加是兩個動作</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">建立（create）只是把空間分出來、給它編號。附加（attach）之後，控制器才看得到，主機才能讀寫。</span></p></article>
<article><span class="axis-number">02</span><h3>大小有三種</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">主機可以用的位址、最多能占用的空間、現在占了多少，是三個數字，不要混用。</span></p></article>
<article><span class="axis-number">03</span><h3>收到通知，要重新查清單</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">通知只說「有變動」。現在有哪些 namespace，要再問一次裝置才知道。</span></p></article>
</div>
<div class="overview-connections"><h3>一個 namespace 的一生</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">圖 1 從上往下走。管理員①建立一個 namespace，裝置分好空間、回報一個編號（NSID，Namespace Identifier），但這時沒有任何控制器看得到它。②附加到控制器之後，主機那邊才多出一顆磁碟。不用了，就反過來走：③先卸下，再④刪除。卸下只是看不到，資料還在；刪除之後，空間還給裝置。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NSID</dt><dd>Namespace Identifier。namespace 的編號，命令用它說明要找哪一個。</dd></div></dl>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">這些動作通常只有管理員或工廠會做。執行時，裝置仍然處理其他 namespace 的讀寫。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 372" role="img"><title>一個 namespace 的三種狀態</title><desc>圖 1　一個 namespace 的三種狀態。做完①還不能讀寫，要到②附加之後才可以。虛線是跳過③直接刪除：做得到，但規格建議先卸下。</desc><rect x="6" y="10" width="330" height="62" rx="6" class="v-object"/><text x="171" y="37" text-anchor="middle" font-size="16" font-weight="700">不存在</text><text x="171" y="59" text-anchor="middle" font-size="13" font-weight="400">空間還沒有分出來</text><rect x="6" y="154" width="330" height="62" rx="6" class="v-decision"/><text x="171" y="181" text-anchor="middle" font-size="16" font-weight="700">存在，但沒有人看得到</text><text x="171" y="203" text-anchor="middle" font-size="13" font-weight="400">有編號，空間也分好了</text><rect x="6" y="298" width="330" height="62" rx="6" class="v-success"/><text x="171" y="325" text-anchor="middle" font-size="16" font-weight="700">控制器看得到，可以讀寫</text><text x="171" y="347" text-anchor="middle" font-size="13" font-weight="400">主機看到一顆磁碟</text><path d="M80,72 L80,154" class="v-line"/><path d="M75,147 L80,154 L85,147" class="v-line"/><text x="90" y="118" text-anchor="start" font-size="15" font-weight="700">① 建立</text><path d="M230,154 L230,72" class="v-line"/><path d="M225,79 L230,72 L235,79" class="v-line"/><text x="240" y="118" text-anchor="start" font-size="15" font-weight="700">④ 刪除</text><path d="M80,216 L80,298" class="v-line"/><path d="M75,291 L80,298 L85,291" class="v-line"/><text x="90" y="262" text-anchor="start" font-size="15" font-weight="700">② 附加</text><path d="M230,298 L230,216" class="v-line"/><path d="M225,223 L230,216 L235,223" class="v-line"/><text x="240" y="262" text-anchor="start" font-size="15" font-weight="700">③ 卸下</text><path d="M336,330 L372,330 L372,40 L336,40" class="v-line" stroke-dasharray="5 4"/><path d="M343,35 L336,40 L343,45" class="v-line"/><text x="366" y="118" text-anchor="end" font-size="13" font-weight="400">直接刪除</text></svg></div><figcaption>圖 1　一個 namespace 的三種狀態。做完①還不能讀寫，要到②附加之後才可以。虛線是跳過③直接刪除：做得到，但規格建議先卸下。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-capacity-granularity-math"><h2 id="heading-capacity-granularity-math"><span class="section-number">01</span> 大小、容量和已占用</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">建立時要填兩個數字：大小（NSZE）和容量（NCAP）。之後還會看到第三個：已占用（NUSE）。都以區塊計，不是 bytes。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NCAP</dt><dd>Namespace Capacity。最多可以真的占用多少個區塊。</dd></div><div><dt>NSZE</dt><dd>Namespace Size。namespace 有多少個區塊可以編號，主機能用的位址就到這裡。</dd></div><div><dt>NUSE</dt><dd>Namespace Utilization。現在已經占用多少個區塊。</dd></div></dl>
<!-- claim:BASENAMESPACE-CAPACITY-MODEL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">大小（NSZE）是可以編號的區塊總數，從 0 到 n−1；容量（NCAP）是任何時候最多可以配置的區塊數；已占用（NUSE）是目前配置的區塊數。一定是 NSZE ≥ NCAP ≥ NUSE。</span></p><details class="source-note"><summary>來源：NVM Command Set 1.3 §2.1.1</summary><p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §2.1.1, 文件頁 13-14, PDF 頁 13-14</p></details>
<div class="table-wrap"><table><caption>三種大小，和一個建議</caption><thead><tr><th scope="col">數字</th><th scope="col">回答什麼問題</th><th scope="col">單位</th></tr></thead><tbody><tr><td>大小（NSZE）</td><td>主機可以用到哪個位址</td><td>區塊</td></tr><tr><td>容量（NCAP）</td><td>最多可以真的占用多少</td><td>區塊</td></tr><tr><td>已占用（NUSE）</td><td>現在占了多少</td><td>區塊</td></tr><tr><td>建議的倍數（NSG、NCG）</td><td>填多少比較不浪費</td><td>bytes</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>NCG</dt><dd>Namespace Capacity Granularity。容量最好是多少 bytes 的倍數。</dd></div><div><dt>NSG</dt><dd>Namespace Size Granularity。大小最好是多少 bytes 的倍數。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">自己算的例子：裝置建議大小是 1 MiB 的倍數，區塊是 4 KiB。填 1,024 個區塊剛好 4 MiB，沒有浪費。填 1,000 個，裝置可能仍然占掉 4 MiB，多的部分用不到；但命令不會只因為這樣被拒絕。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>大小、容量、已占用</td><td>NSZE（Namespace Size）、NCAP（Namespace Capacity）、NUSE（Namespace Utilization）</td><td>一定是大小 ≥ 容量 ≥ 已占用</td></tr><tr><td>精簡配置</td><td>THINP（Thin Provisioning）</td><td>在 NSFEAT 欄位裡</td></tr><tr><td>建議的倍數</td><td>NSG（Namespace Size Granularity）、NCG（Namespace Capacity Granularity）</td><td>分別管大小和容量</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-namespace-create-payload"><h2 id="heading-namespace-create-payload"><span class="section-number">02</span> 建立時要交代什麼</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">建立命令附上一份固定大小的資料，寫著多大、用什麼格式、能不能共用、放在哪一群。填之前先問裝置支援什麼。</span></p>
<!-- claim:BASENAMESPACE-CREATE-BASE-COMMAND -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">建立時，SEL＝0h，NSID 填 0，CSI 填 00h（NVM Command Set）。DPTR 指向 4,096 bytes 的資料：0 到 511 由命令集定義，512 到 1023 保留，1024 到 4095 由廠商定義。保留的地方主機要清為 0。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>DPTR</dt><dd>Data Pointer。命令裡的欄位，寫著資料在主機記憶體的哪裡。</dd></div><div><dt>CSI</dt><dd>Command Set Identifier。這個 namespace 用哪一套命令，一般讀寫區塊的那一套是 0。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div><div><dt>SEL</dt><dd>Select。在這兩個命令裡，用來選動作：建立、刪除、恢復，或附加、卸下。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.25</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.25, 文件頁 446-448, PDF 頁 472-474</p></details>
<div class="table-wrap"><table><caption>空間放在哪裡，由誰決定</caption><thead><tr><th scope="col">指定 NVM Set 嗎</th><th scope="col">指定耐用度群組嗎</th><th scope="col">結果</th></tr></thead><tbody><tr><td>沒有</td><td>沒有</td><td>兩個都由控制器選</td></tr><tr><td>沒有</td><td>有</td><td>控制器在那個群組裡選一個 NVM Set</td></tr><tr><td>有</td><td>沒有</td><td>命令被拒絕</td></tr><tr><td>有</td><td>有</td><td>兩個真的有包含關係才成功</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>NVM Set</dt><dd>SSD 裡分開的一組空間，組和組之間互不影響速度，裡面可以放好幾個 namespace。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">要建一個 4 MiB 的 namespace，區塊 4 KiB，大小和容量都填 1,024。耐用度群組填 5、NVM Set 不填，控制器就在第 5 群裡自己找。反過來只填 NVM Set 不填群組，命令會被拒絕。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>管理 namespace 的命令</td><td>Namespace Management</td><td>SEL 選建立、刪除或恢復</td></tr><tr><td>區塊格式、保護、共用</td><td>FLBAS（Formatted LBA Size）、DPS（End-to-end Data Protection Type Settings）、NMIC（Namespace Multi-path I/O and Namespace Sharing Capabilities）</td><td>在建立資料裡</td></tr><tr><td>放在哪裡</td><td>NVMSETID（NVM Set Identifier）、ENDGID（Endurance Group Identifier）</td><td>填 0 表示讓控制器選</td></tr><tr><td>放置代號</td><td>NPHNDLS（Number of Placement Handles）</td><td>只有 FDP 打開時才用得到</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-namespace-lifecycle"><h2 id="heading-namespace-lifecycle"><span class="section-number">03</span> 建立之後，還要附加</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">建立成功時，裝置回報新的編號，但沒有控制器看得到它。要用另一個命令附加，指定哪些控制器可以用。</span></p>
<!-- claim:BASENAMESPACE-NSMGMT-CAPABILITY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">支援 Namespace Management 的控制器，必須同時支援管理和附加兩個命令，把 OACS 的 NMS 設為 1，並支援「看得到的清單變了」的通知。「存在的清單變了」的通知是建議支援；建議倍數和恢復出廠配置可以不支援。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>OACS</dt><dd>Optional Admin Command Support。Identify Controller 裡的一個欄位，列出支援哪些選用的管理命令。</dd></div><div><dt>NMS</dt><dd>Namespace Management Supported。OACS 裡的一個 bit，說支不支援建立和刪除 namespace。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.17</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.17, 文件頁 660, PDF 頁 686</p></details>
<div class="table-wrap"><table><caption>四個動作各改變什麼</caption><thead><tr><th scope="col">動作</th><th scope="col">改變什麼</th><th scope="col">沒有改變什麼</th></tr></thead><tbody><tr><td>建立</td><td>分出空間，有了編號</td><td>沒有控制器看得到</td></tr><tr><td>附加</td><td>指定的控制器看得到了</td><td>其他控制器還是看不到</td></tr><tr><td>卸下</td><td>指定的控制器看不到了</td><td>資料和空間都還在</td></tr><tr><td>刪除</td><td>編號和空間都收回</td><td>其他 namespace 不受影響</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">建立後拿到編號 7，附加到 3 號和 5 號控制器。之後只從 3 號卸下，3 號就看不到它，5 號照常讀寫。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>附加和卸下的命令</td><td>Namespace Attachment</td><td>SEL：0 附加，1 卸下</td></tr><tr><td>存在、看得到</td><td>allocated、active</td><td>前者看整顆裝置，後者看一個控制器</td></tr><tr><td>附加的上限</td><td>MAXCNA（Maximum I/O Controller Namespace Attachments）、MAXDNA（Maximum Domain Namespace Attachments）</td><td>0 表示沒有回報限制</td></tr><tr><td>只能給一個控制器用</td><td>Namespace Is Private</td><td>附加第二個時的錯誤</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-delete-restore-state"><h2 id="heading-delete-restore-state"><span class="section-number">04</span> 刪除，和恢復出廠配置</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">刪除可以一次刪一個，也可以全部刪。恢復出廠配置是另一個動作，而且要先把所有 namespace 刪光才能做。</span></p>
<!-- claim:BASENAMESPACE-DELETE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">刪除時，NSID 指定要刪哪一個；FFFFFFFFh 是全部刪除，就算本來一個都沒有也會成功。刪除會讓 namespace 從整顆裝置消失，也等於從所有控制器卸下；規格建議主機先自己卸下。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.25, 8.1.17.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.25, 8.1.17.1, 文件頁 446, 448, 662, PDF 頁 472, 474, 688</p></details>
<div class="table-wrap"><table><caption>刪除和恢復</caption><thead><tr><th scope="col">動作</th><th scope="col">要先做什麼</th><th scope="col">做完要確認什麼</th></tr></thead><tbody><tr><td>刪除一個</td><td>最好先從所有控制器卸下</td><td>清單裡沒有它了</td></tr><tr><td>全部刪除</td><td>同上</td><td>清單是空的；本來就沒有也算成功</td></tr><tr><td>恢復出廠配置</td><td>所有 namespace 都已刪除</td><td>狀態記號，和重新查到的清單</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">裝置裡還剩一個 namespace，就要求恢復出廠配置，命令會失敗，回報順序不對。先全部刪掉，再要求一次。恢復的是切分的方式，不是以前的資料。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>刪除</td><td>SEL（Select）＝1h</td><td>NSID 填 FFFFFFFFh 表示全部</td></tr><tr><td>恢復出廠配置</td><td>Restore Default Namespace Configuration，SEL（Select）＝2h</td><td>RDNCS 說支不支援</td></tr><tr><td>還有 namespace 沒刪</td><td>Command Sequence Error</td><td>恢復時的錯誤</td></tr><tr><td>現在是出廠配置</td><td>DNCS（Default Namespace Configuration Status）</td><td>只是記號，不是配置的內容</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-namespace-events"><h2 id="heading-namespace-events"><span class="section-number">05</span> 有變動時，誰會收到通知</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">namespace 有變動，裝置會通知主機。有兩種清單：整顆裝置有哪些，以及這個控制器看得到哪些；通知也分兩種。</span></p>
<!-- claim:BASENAMESPACE-NAMESPACE-EVENTS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">建立會改變「存在的清單」；附加和卸下會改變「看得到的清單」；刪除可能兩份都變。收到通知後，主機應該用 Identify 重新讀，不要只看事件代碼猜。刪除時，處理命令的那個控制器和其他控制器，發通知的規定不同（8.1.17.2 節）。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.17.1-8.1.17.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.17.1-8.1.17.2, 文件頁 662-663, PDF 頁 688-689</p></details>
<div class="table-wrap"><table><caption>動作、清單和通知</caption><thead><tr><th scope="col">做了什麼</th><th scope="col">哪一份清單會變</th><th scope="col">收到通知後</th></tr></thead><tbody><tr><td>建立</td><td>整顆裝置的清單</td><td>查出新的編號；還不能讀寫</td></tr><tr><td>附加、卸下</td><td>那個控制器的清單</td><td>查出現在看得到哪些</td></tr><tr><td>刪除</td><td>整顆的一定變，看得到它的控制器也會變</td><td>兩份都查一次</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">管理員透過 3 號控制器刪掉 7 號 namespace。5 號控制器會發通知，3 號不會，因為命令就是它處理的，主機看命令的結果就知道。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>看得到的清單</td><td>Active Namespace ID list，CNS（Controller or Namespace Structure）02h</td><td>每個控制器一份</td></tr><tr><td>存在的清單</td><td>Allocated Namespace ID list，CNS（Controller or Namespace Structure）10h</td><td>整顆裝置</td></tr><tr><td>兩種通知</td><td>Attached／Allocated Namespace Attribute Changed</td><td>要先用 Set Features 打開</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>大小、容量和已占用</td><td>NVM 1.3 §2.1.1 · Base 2.4 §8.1.17 · NVM 1.3 §5.8</td></tr><tr><td>建立時要交代什麼</td><td>Base 2.4 §5.2.25 · NVM 1.3 §4.1.6.4 · NVM 1.3 §4.1.6.2 · NVM 1.3 §4.1.6.3 · Base 2.4 §8.1.17</td></tr><tr><td>建立之後，還要附加</td><td>Base 2.4 §8.1.17 · Base 2.4 §5.2.24 · Base 2.4 §5.2.25, 8.1.17.1</td></tr><tr><td>刪除，和恢復出廠配置</td><td>Base 2.4 §5.2.25, 8.1.17.1 · Base 2.4 §5.2.25.1 · Base 2.4 §8.1.17.1-8.1.17.2</td></tr><tr><td>有變動時，誰會收到通知</td><td>Base 2.4 §8.1.17 · Base 2.4 §8.1.17.1-8.1.17.2 · Base 2.4 §5.2.25, 8.1.17.1 · Base 2.4 §5.2.24-5.2.25</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-namespace-management/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-namespace-management-1 -->
<details class="review-question" id="qa-base-namespace-management-1"><summary>1. 建立成功，也拿到編號了，為什麼主機還看不到新磁碟？</summary>
<div data-qa-answer="base-namespace-management-1"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">因為還沒有附加。建立只是分出空間；要用 Namespace Attachment 把它附加到主機使用的那個控制器，才看得到。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.25, 8.1.17.1, 文件頁 446-448, 662, PDF 頁 472-474, 688</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.24, 文件頁 444-445, PDF 頁 470-471</p>
</details></details>
<!-- qa:base-namespace-management-2 -->
<details class="review-question" id="qa-base-namespace-management-2"><summary>2. 裝置建議大小是 1 MiB 的倍數，你填的不是。命令會失敗嗎？</summary>
<div data-qa-answer="base-namespace-management-2"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">不會只因為這樣失敗。它是建議，不照做可能浪費一點空間。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.17, 文件頁 661, PDF 頁 687</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §5.8, 文件頁 165, PDF 頁 165</p>
</details></details>
<!-- qa:base-namespace-management-3 -->
<details class="review-question" id="qa-base-namespace-management-3"><summary>3. 不小心刪掉 namespace，用「恢復出廠配置」能救回資料嗎？</summary>
<div data-qa-answer="base-namespace-management-3"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">不能。它只把切分方式變回出廠的樣子，和資料無關，而且要先刪光所有 namespace 才能做。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.25.1, 文件頁 447-448, PDF 頁 473-474</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.25, 8.1.17.1, 文件頁 446, 448, 662, PDF 頁 472, 474, 688</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express NVM Command Set Specification, Revision 1.3</p><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
