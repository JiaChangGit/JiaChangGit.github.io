---
permalink: /nvme/sq-associations-zh-tw/
detail: /DOCS/nvme-spec-report/base-sq-associations/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe SQ Associations：從儲存歸屬到 I/O 佇列分流"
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
[English]({% post_url 2026-09-22-nvme-sq-associations-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">一顆大容量 SSD 給兩個服務共用：線上訂單怕慢，夜間備份一次寫一大堆。備份一開始，訂單就跟著變慢。有些 SSD 可以把內部分成幾組，組和組之間互不影響。SQ Associations 讓主機在建立命令佇列時多說一句「這條佇列只送第幾組的命令」，控制器就能事先安排，讓速度更穩定。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>SQ Associations</dt><dd>提交佇列關聯；建立 SQ 時，提示控制器這個佇列預計服務哪個 NVM Set。</dd></div><div><dt>SQ</dt><dd>Submission Queue。提交佇列，主機把命令放在這裡，等控制器來拿。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>它是提示，不是門鎖</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">主機告訴控制器哪條佇列給哪一組用。送錯了不一定會被擋下，但穩定的速度可能就沒了。</span></p></article>
<article><span class="axis-number">02</span><h3>先查清楚誰在哪一組</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">每個 namespace（一塊格式化好的儲存空間）屬於哪一組，要問過裝置才知道。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div></dl></article>
<article><span class="axis-number">03</span><h3>建立佇列時說一次</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">組號在建立佇列時就填好。之後主機要記得把命令送進對的佇列。</span></p></article>
</div>
<div class="overview-connections"><h3>兩個服務怎麼分開走</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">圖 1 的主機①先問出訂單的資料在第 7 組、備份的在第 9 組，②建立佇列時說好 3 號和 4 號給第 7 組、5 號給第 9 組，③之後訂單的命令只走 3 號和 4 號，備份的只走 5 號。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">這個功能只有在「可預測延遲模式」打開時才有意義。那個模式不靠它也能運作，它只是讓控制器多知道一點，做得更好。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 326" role="img"><title>兩個服務各走各的佇列</title><desc>圖 1　兩個服務各走各的佇列。①主機先查清楚資料在哪一組，②建立佇列時說好它給哪一組用，③之後照著送。虛線是送錯的情形：規格沒有要求控制器擋下來，但可預測的速度可能就沒了。</desc><rect x="6" y="10" width="170" height="60" rx="6" class="v-command"/><text x="91" y="36" text-anchor="middle" font-size="16" font-weight="700">線上訂單</text><text x="91" y="57" text-anchor="middle" font-size="13" font-weight="400">① 資料在第 7 組</text><rect x="6" y="132" width="170" height="60" rx="6" class="v-success"/><text x="91" y="158" text-anchor="middle" font-size="16" font-weight="700">佇列 3、4</text><text x="91" y="179" text-anchor="middle" font-size="13" font-weight="400">② 說好給第 7 組用</text><rect x="6" y="254" width="170" height="60" rx="6" class="v-success"/><text x="91" y="280" text-anchor="middle" font-size="16" font-weight="700">第 7 組</text><text x="91" y="301" text-anchor="middle" font-size="13" font-weight="400">SSD 裡分開的空間</text><path d="M91,70 L91,132" class="v-line"/><path d="M86,125 L91,132 L96,125" class="v-line"/><path d="M91,192 L91,254" class="v-line"/><path d="M86,247 L91,254 L96,247" class="v-line"/><text x="99" y="106" text-anchor="start" font-size="14" font-weight="700">③</text><rect x="244" y="10" width="170" height="60" rx="6" class="v-command"/><text x="329" y="36" text-anchor="middle" font-size="16" font-weight="700">夜間備份</text><text x="329" y="57" text-anchor="middle" font-size="13" font-weight="400">① 資料在第 9 組</text><rect x="244" y="132" width="170" height="60" rx="6" class="v-object"/><text x="329" y="158" text-anchor="middle" font-size="16" font-weight="700">佇列 5</text><text x="329" y="179" text-anchor="middle" font-size="13" font-weight="400">② 說好給第 9 組用</text><rect x="244" y="254" width="170" height="60" rx="6" class="v-object"/><text x="329" y="280" text-anchor="middle" font-size="16" font-weight="700">第 9 組</text><text x="329" y="301" text-anchor="middle" font-size="13" font-weight="400">SSD 裡分開的空間</text><path d="M329,70 L329,132" class="v-line"/><path d="M324,125 L329,132 L334,125" class="v-line"/><path d="M329,192 L329,254" class="v-line"/><path d="M324,247 L329,254 L334,247" class="v-line"/><text x="337" y="106" text-anchor="start" font-size="14" font-weight="700">③</text><path d="M260,70 L260,96 L150,96 L150,132" class="v-line" stroke-dasharray="5 4"/><path d="M145,125 L150,132 L155,125" class="v-line"/><text x="210" y="118" text-anchor="middle" font-size="13" font-weight="400">送錯</text></svg></div><figcaption>圖 1　兩個服務各走各的佇列。①主機先查清楚資料在哪一組，②建立佇列時說好它給哪一組用，③之後照著送。虛線是送錯的情形：規格沒有要求控制器擋下來，但可預測的速度可能就沒了。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-sqa-model"><h2 id="heading-sqa-model"><span class="section-number">01</span> 把佇列的用途先講清楚</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">控制器收到命令時，只看得到它從哪條佇列來。主機事先說好每條佇列給哪一組用，控制器就能提早安排資源。</span></p>
<!-- claim:SQA-MODEL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">主機在建立讀寫用的提交佇列時，可以說明它和哪個 NVM Set 關聯，讓控制器在可預測延遲模式（Predictable Latency Mode）下表現更好。這是選用的能力，那個模式不依賴它。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Predictable Latency Mode</dt><dd>可預測延遲模式，讓讀寫要花多久比較算得準，以 NVM Set 為單位打開。</dd></div><div><dt>NVM Set</dt><dd>SSD 裡分開的一組空間，組和組之間互不影響速度，裡面可以放好幾個 namespace。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.28</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.28, 文件頁 732-733, PDF 頁 758-759</p></details>
<div class="table-wrap"><table><caption>三個名詞</caption><thead><tr><th scope="col">名詞</th><th scope="col">是什麼</th><th scope="col">打個比方</th></tr></thead><tbody><tr><td>提交佇列</td><td>主機放命令的地方，可以有很多條</td><td>排隊的隊伍</td></tr><tr><td>組（NVM Set）</td><td>SSD 裡分開的一塊；打開可預測延遲模式後，組和組互不影響速度</td><td>不同的廚房</td></tr><tr><td>關聯</td><td>說好這條佇列只送某一組的命令</td><td>隊伍前面掛的牌子</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">第 7 組放訂單用的兩個 namespace，第 9 組放備份用的一個。主機開三條佇列：兩條掛第 7 組的牌子，一條掛第 9 組的。同一組可以有很多條佇列，一條佇列只能掛一個牌子。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>這個功能</td><td>SQ Associations</td><td>Base 2.4 第 8.1.28 節</td></tr><tr><td>提交佇列</td><td>Submission Queue（SQ）</td><td>放命令</td></tr><tr><td>組</td><td>NVM Set</td><td>每組有自己的編號</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-sqa-support"><h2 id="heading-sqa-support"><span class="section-number">02</span> 裝置支不支援，現在有沒有打開</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">「支援」和「現在正在穩定的時段」是兩回事。裝置說支援，只代表有這個能力。</span></p>
<!-- claim:SQA-SUPPORT -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">支援 SQ Associations 的控制器，必須在 CTRATT 同時表示支援 SQ Associations、NVM Sets 和 Predictable Latency Mode。這些記號只表示有能力，不表示每一組都已經打開模式，也不表示現在就是速度穩定的時段。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CTRATT</dt><dd>Controller Attributes。Identify Controller 裡的一個欄位，列出控制器有哪些選用能力。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.28</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.28, 文件頁 732-733, PDF 頁 758-759</p></details>
<div class="table-wrap"><table><caption>從支援到真的穩定</caption><thead><tr><th scope="col">要確認什麼</th><th scope="col">為什麼</th><th scope="col">只看它夠不夠</th></tr></thead><tbody><tr><td>三種能力都有：佇列關聯、分組、可預測延遲</td><td>少一種就用不了</td><td>不夠，只代表做得到</td></tr><tr><td>那一組已經打開可預測延遲模式</td><td>模式要一組一組打開</td><td>不夠，還有不穩定的時段</td></tr><tr><td>現在在速度穩定的時段</td><td>整理的時段裡不保證</td><td>還要遵守讀寫量的限制</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">裝置說三種能力都有，主機也建好了關聯，但這一組正在整理的時段。這時送出的讀取，可能比平常慢。這不是故障。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>三種能力</td><td>CTRATT（Controller Attributes）的 SQA（SQ Associations）、NSETS（NVM Sets）、PLM（Predictable Latency Mode）</td><td>在 Identify Controller 裡</td></tr><tr><td>可預測延遲模式</td><td>Predictable Latency Mode</td><td>用 Set Features 一組一組打開</td></tr><tr><td>速度穩定的時段</td><td>Deterministic Window（DTWIN）</td><td>有讀寫量和時間的上限</td></tr><tr><td>整理的時段</td><td>Non-Deterministic Window（NDWIN）</td><td>做背景工作</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-sqa-inventory"><h2 id="heading-sqa-inventory"><span class="section-number">03</span> 先查誰在哪一組</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">主機要問兩件事：裝置有哪些組，每個 namespace 屬於哪一組。問完記成一張對照表，後面都靠它。</span></p>
<!-- claim:SQA-INVENTORY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">主機需要兩份資料：NVM Set List 說明控制器可以用哪些組，Identify Namespace 說明一個 namespace 屬於哪一組。清單中的順序、組號（NVM Set Identifier）、namespace 編號（NSID）是三種不同的數字，不能互相代替。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Identify Namespace</dt><dd>一個 namespace 的說明，例如多大、用什麼格式。</dd></div><div><dt>NSID</dt><dd>Namespace Identifier。namespace 的編號，命令用它說明要找哪一個。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.14.2.4</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.14.2.4, 文件頁 388-389, PDF 頁 414-415</p></details>
<div class="table-wrap"><table><caption>兩個問題，和一個陷阱</caption><thead><tr><th scope="col">問什麼</th><th scope="col">得到什麼</th><th scope="col">容易弄錯的地方</th></tr></thead><tbody><tr><td>有哪些組</td><td>一份清單，每項寫著組號</td><td>清單的第 1 項不等於第 1 組</td></tr><tr><td>這個 namespace 在哪一組</td><td>它的說明裡寫的組號</td><td>namespace 編號和組號無關</td></tr><tr><td>沒有啟用的 namespace</td><td>內容全是 0</td><td>0 不代表第 0 組</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">清單有兩項，寫的組號是 7 和 9。查 namespace 11 和 12，都在第 7 組；查 21，在第 9 組。對照表就記這三筆，不要記「第 0 項、第 1 項」。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>組的清單</td><td>NVM Set List</td><td>用 Identify 讀，CNS＝04h</td></tr><tr><td>組號</td><td>NVM Set Identifier</td><td>清單裡叫 NSETID，namespace 說明裡叫 NVMSETID</td></tr><tr><td>清單有幾項</td><td>NUMENT（Number of Entries）</td><td>0 表示沒有</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-sqa-create"><h2 id="heading-sqa-create"><span class="section-number">04</span> 建立佇列時，順便說給哪一組用</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">建立一條提交佇列時，要填的東西裡有兩個編號最容易混：一個是給哪一組用，一個是完成的結果送到哪條完成佇列。</span></p>
<!-- claim:SQA-CREATE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">Create I/O Submission Queue 的 CDW12（NVMSETID）說明佇列和哪一組關聯，CDW11（CQID）說明結果送到哪條完成佇列，兩個用途不同。NVMSETID 是 0，或裝置不支援 SQ Associations，就沒有特定的關聯。裝置支援時，填了清單上沒有的非零組號，命令必須以 Invalid Field in Command 中止。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVMSETID</dt><dd>NVM Set Identifier。組號，在 namespace 的說明和建立佇列的命令裡這樣寫。</dd></div><div><dt>CDW11</dt><dd>Command Dword 11。命令的第 11 個欄位，內容依命令而不同。</dd></div><div><dt>CDW12</dt><dd>Command Dword 12。命令的第 12 個欄位，內容依命令而不同。</dd></div><div><dt>CQID</dt><dd>Completion Queue Identifier。結果要送到哪一條完成佇列。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div><div><dt>I/O</dt><dd>Input/Output，對 namespace 執行資料輸入與輸出的操作類別。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.3.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.3.2, 文件頁 529-531, PDF 頁 555-557</p></details>
<div class="table-wrap"><table><caption>組號填不同的值會怎樣</caption><thead><tr><th scope="col">組號填什麼</th><th scope="col">結果</th><th scope="col">意思</th></tr></thead><tbody><tr><td>清單上有的組號</td><td>建立成功</td><td>這條佇列給那一組用</td></tr><tr><td>0</td><td>建立成功</td><td>沒有說給哪一組，不是「全部都可以」</td></tr><tr><td>清單上沒有的數字</td><td>裝置支援這功能時，命令被拒絕</td><td>填錯了，查對照表</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">要建立 3 號佇列給第 7 組，完成結果送到 2 號完成佇列。組號那一格填 7，完成佇列那一格填 2。兩條提交佇列可以共用同一條完成佇列，但各有各的組號。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>建立提交佇列</td><td>Create I/O Submission Queue</td><td>也可以在網路連線時用 Connect 命令指定</td></tr><tr><td>給哪一組用</td><td>CDW12（Command Dword 12）的 NVMSETID（NVM Set Identifier）</td><td>0 是沒有特定一組</td></tr><tr><td>結果送到哪條完成佇列</td><td>CDW11（Command Dword 11）的 CQID（Completion Queue Identifier）</td><td>和組號無關</td></tr><tr><td>佇列編號、長度</td><td>CDW10（Command Dword 10）的 QID（Queue Identifier）、QSIZE（Queue Size）</td><td>長度從 0 算起，64 格要填 63</td></tr><tr><td>自己算的例子</td><td>CDW10=003F0003h、CDW11=00020001h、CDW12=00000007h</td><td>64 格的 3 號佇列，結果送 2 號，給第 7 組</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-sqa-routing"><h2 id="heading-sqa-routing"><span class="section-number">05</span> 之後每個命令都要送對佇列</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">建好關聯只是開始。主機每送一個命令，都要看它的 namespace 在哪一組，再選掛著那一組牌子的佇列。</span></p>
<!-- claim:SQA-ROUTING -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">要得到好處，主機必須讓每條讀寫用的提交佇列和某個 NVM Set 關聯，而且只把命令送進和它的 namespace 同一組的佇列。沒有照做，可能影響可預測的延遲。這一節沒有要求控制器拒絕送錯的命令，所以它不是存取保護。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.28</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.28, 文件頁 733, PDF 頁 759</p></details>
<div class="table-wrap"><table><caption>照著圖 1 分流</caption><thead><tr><th scope="col">命令要找哪個 namespace</th><th scope="col">它在哪一組</th><th scope="col">可以走哪條佇列</th></tr></thead><tbody><tr><td>11</td><td>第 7 組</td><td>3 號或 4 號</td></tr><tr><td>12</td><td>第 7 組</td><td>3 號或 4 號</td></tr><tr><td>21</td><td>第 9 組</td><td>只有 5 號</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">namespace 21 的讀取命令送進了 3 號佇列，也成功讀到資料。這仍然是送錯：3 號說好給第 7 組。資料沒錯，但兩組的速度可能都受影響。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>命令要找哪個 namespace</td><td>NSID（Namespace Identifier）</td><td>每個讀寫命令都有</td></tr><tr><td>走不同的佇列</td><td>每條 SQ（Submission Queue）各自的 NVMSETID（NVM Set Identifier）</td><td>建立時決定</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><section id="spec-route"><h2>想看規格原文，照這個順序翻（第一次讀可以跳過）</h2>
<p class="reader-paragraph"><span class="paragraph-number figure-paragraph-number" aria-label="R-1">R-1</span><span class="paragraph-text">先用本文的全貌與案例說明機制，再按下列 Base PDF 檢視器頁碼往後讀。共用頁從指定標題開始，在停止標題前結束；必要背景已在中文教學說明，不必為每個引用往返翻頁。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">頁碼順序</th><th scope="col">章節起點</th><th scope="col">重點與停止位置</th></tr></thead><tbody><tr><td>R1 · Base PDF 363–365</td><td>§5.2.14</td><td>只讀 Figures 333／334 的 CNS 與 CNSSID，再用 Figure 336 的 01h／04h／08h 三列說明三種查詢；到表格註腳即停止，不展開其他 CNS。 在 §5.2.14.1 前停止。</td></tr><tr><td>R2 · Base PDF 370–372</td><td>§5.2.14.2.1</td><td>在 Figure 338 只找 bytes 99:96 的 CTRATT，讀 SQA bit 8、PLM bit 5、NSETS bit 2。讀完這三個 bit 就停止，不讀完整 Identify Controller 表。 在 §5.2.14.2.2 前停止。</td></tr><tr><td>R3 · Base PDF 414–415</td><td>§5.2.14.2.4</td><td>從 NVM Set List 標題起，用兩筆 Set 7／9 說明起始 ID、NUMENT 與 entry；分清 128-byte 步距和實際 Set ID。 在 §5.2.14.2.5 前停止。</td></tr><tr><td>R4 · Base PDF 416–419</td><td>§5.2.14.2.8</td><td>先確認 active NSID 的回覆條件，再直接在 Figure 346 找 bytes 11:10 的 NVMSETID 與相鄰 ENDGID；讀完歸屬欄即停止。 在 §5.2.14.2.9 前停止。</td></tr><tr><td>R5 · Base PDF 555–557</td><td>§5.3.2</td><td>以 SQ3、CQ2、Set 7 串起 Figures 575～579；重點在 CDW12 與 CDW11 不同用途，以及非法 Set 的建立結果。 在 §5.3.3 前停止。</td></tr><tr><td>R6 · Base PDF 708–709</td><td>§8.1.21</td><td>只補模式開頭、Figure 751 與 §8.1.21.1 的操作條件；在 Figure 752 前停止。視窗名稱與模式啟用分開，不展開完整模式設定。 在 §8.1.21.2 前停止。</td></tr><tr><td>R7 · Base PDF 758–759</td><td>§8.1.28</td><td>從 Submission Queue (SQ) Associations 標題開始，最後完整講主範圍：選用提示、支援前提、建立時關聯，以及兩項主機分流規則。 在 §8.1.29 前停止。</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>Identify Controller</dt><dd>控制器的自我介紹，主機用 Identify 命令讀，上面寫著支援哪些功能。</dd></div><div><dt>CNSSID</dt><dd>CNS Specific Identifier；用途由 CNS 選項決定的識別欄位。</dd></div><div><dt>ENDGID</dt><dd>Endurance Group Identifier。耐用度群組的編號；一個群組共用磨損和備用空間。</dd></div><div><dt>NUMENT</dt><dd>Number of Entries。清單有幾項。</dd></div><div><dt>NSETS</dt><dd>NVM Sets。支不支援把裝置分成幾組。</dd></div><div><dt>entry</dt><dd>清單中的一筆資料；此處每筆 NVM Set Attributes Entry 為 128 bytes。</dd></div><div><dt>CNS</dt><dd>Controller or Namespace Structure。用 Identify 命令時，說明要哪一種資料。</dd></div><div><dt>PLM</dt><dd>Predictable Latency Mode。可預測延遲模式，讓讀寫時間比較算得準。</dd></div><div><dt>SQA</dt><dd>SQ Associations。建立提交佇列時，說明它給哪一組用。</dd></div></dl>
</section></section>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-sq-associations/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:sqa-support -->
<details class="review-question" id="qa-sqa-support"><summary>1. 裝置說三種能力都有，能不能保證下一次讀取多快完成？</summary>
<div data-qa-answer="sqa-support"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">不能。那只表示做得到。還要那一組打開了模式、現在在速度穩定的時段、主機也沒有超過讀寫量。而且保證的範圍不包括 PCIe 這段路。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.28, 文件頁 732-733, PDF 頁 758-759</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.21, 文件頁 682-683, PDF 頁 708-709</p>
</details></details>
<!-- qa:sqa-list -->
<details class="review-question" id="qa-sqa-list"><summary>2. 清單的第 1 項寫著組號 9。建立佇列時要填 1 還是 9？</summary>
<div data-qa-answer="sqa-list"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">填 9。1 只是它在清單裡的順序。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.14.2.4, 文件頁 388-389, PDF 頁 414-415</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.3.2, 文件頁 529-531, PDF 頁 555-557</p>
</details></details>
<!-- qa:sqa-route -->
<details class="review-question" id="qa-sqa-route"><summary>3. 3 號和 5 號佇列的結果都送到同一條完成佇列。第 9 組的命令可以隨便選一條嗎？</summary>
<div data-qa-answer="sqa-route"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">不行，要選建立時說給第 9 組的 5 號。共用完成佇列，只代表結果送到同一個地方。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.28, 文件頁 733, PDF 頁 759</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §3.3, 文件頁 88, PDF 頁 114</p>
</details></details>
<!-- qa:sqa-zero -->
<details class="review-question" id="qa-sqa-zero"><summary>4. 建立佇列時組號填 0，是不是表示所有組都可以用？</summary>
<div data-qa-answer="sqa-zero"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.04">07.04.</span><span class="paragraph-text">不是。0 表示沒有說給哪一組用，控制器得不到任何提示。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.3.2, 文件頁 529-531, PDF 頁 555-557</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.28, 文件頁 733, PDF 頁 759</p>
</details></details>
<!-- qa:sqa-errors -->
<details class="review-question" id="qa-sqa-errors"><summary>5. 命令送錯佇列，但是成功完成了。這樣算對嗎？</summary>
<div data-qa-answer="sqa-errors"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.05">07.05.</span><span class="paragraph-text">不算。資料是對的，但速度可能不再穩定，而且規格沒有要求控制器回報錯誤。建立佇列時填錯組號才一定會被拒絕。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.28, 文件頁 733, PDF 頁 759</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.3.2, 文件頁 529-531, PDF 頁 555-557</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
