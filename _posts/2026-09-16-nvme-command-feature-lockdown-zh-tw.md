---
permalink: /nvme/command-feature-lockdown-zh-tw/
detail: /DOCS/nvme-spec-report/base-command-feature-lockdown/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Command and Feature Lockdown：查詢、限制範圍與持續性"
date: 2026-09-16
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
[English]({% post_url 2026-09-16-nvme-command-feature-lockdown-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">一台伺服器租給別人用。你希望租用的人可以正常讀寫，但不能更新 SSD 的韌體，也不能清除整顆資料。NVMe 可以把個別的管理命令或設定鎖起來，規格叫 Command and Feature Lockdown。這篇講可以鎖什麼、從哪個入口鎖、怎麼確認鎖住了，以及斷電之後還在不在。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Lockdown</dt><dd>本篇指 Command and Feature Lockdown：以操作種類、接收介面與控制器範圍限制管理操作的機制。</dd></div><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>鎖的是「命令＋入口＋控制器」</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">同一個命令，從作業系統來可以鎖住，從管理晶片來仍然可以用。</span></p></article>
<article><span class="axis-number">02</span><h3>可以鎖的，和已經鎖的，是兩份清單</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">每顆裝置能鎖的命令不同。先查能不能鎖，鎖了再查有沒有鎖上。</span></p></article>
<article><span class="axis-number">03</span><h3>斷電之後不一定還在</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">一般的鎖，整顆裝置斷電後就解開了。要留著，需要另外打開功能。</span></p></article>
</div>
<div class="overview-connections"><h3>鎖住一個命令</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。SSD 有兩種入口：作業系統用的 Admin 佇列，和主機板上管理晶片用的 Management Endpoint。管理員把「更新韌體」對第一個入口鎖起來。之後作業系統送來這個命令，控制器直接拒絕；管理晶片送來的，照樣執行。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Management Endpoint</dt><dd>讓主機板上的管理晶片連進來的入口，和作業系統用的入口分開。</dd></div><div><dt>Admin</dt><dd>Administrative，建立、設定、查詢或管理 controller 與 queue 的控制路徑。</dd></div></dl>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">鎖的是「執行命令」，不是資料。讀寫檔案、加密都不受影響。要保護資料內容，要用別的功能，例如 Namespace Write Protection 或加密。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 218" role="img"><title>鎖住一個入口的一個命令</title><desc>圖 1　管理員把「從作業系統來的更新韌體命令」鎖住。同樣的命令從管理晶片來，還是可以用；讀寫資料也不受影響。虛線是被擋下的。</desc><rect x="6" y="10" width="150" height="116" rx="6" class="v-command"/><text x="81" y="36" text-anchor="middle" font-size="15" font-weight="700">作業系統</text><text x="81" y="58" text-anchor="middle" font-size="13" font-weight="400">經過自己的佇列</text><rect x="6" y="146" width="150" height="60" rx="6" class="v-object"/><text x="81" y="171" text-anchor="middle" font-size="15" font-weight="700">管理晶片</text><text x="81" y="193" text-anchor="middle" font-size="12" font-weight="400">Management Endpoint</text><rect x="292" y="10" width="122" height="196" rx="6" class="v-object"/><text x="353" y="36" text-anchor="middle" font-size="16" font-weight="700">控制器</text><path d="M156,76 L246,76" class="v-line" stroke-dasharray="5 4"/><text x="204" y="68" text-anchor="middle" font-size="13" font-weight="400">更新韌體</text><text x="258" y="82" text-anchor="middle" font-size="18" font-weight="700">✕</text><text x="353" y="82" text-anchor="middle" font-size="13" font-weight="400">不做</text><path d="M156,112 L292,112" class="v-line"/><path d="M285,107 L292,112 L285,117" class="v-line"/><text x="222" y="104" text-anchor="middle" font-size="13" font-weight="400">讀寫資料</text><text x="353" y="117" text-anchor="middle" font-size="13" font-weight="400">照做</text><path d="M156,176 L292,176" class="v-line"/><path d="M285,171 L292,176 L285,181" class="v-line"/><text x="222" y="168" text-anchor="middle" font-size="13" font-weight="400">更新韌體</text><text x="353" y="181" text-anchor="middle" font-size="13" font-weight="400">照做</text></svg></div><figcaption>圖 1　管理員把「從作業系統來的更新韌體命令」鎖住。同樣的命令從管理晶片來，還是可以用；讀寫資料也不受影響。虛線是被擋下的。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-lockdown-model"><h2 id="heading-lockdown-model"><span class="section-number">01</span> 可以鎖什麼</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">可以鎖一整個管理命令，也可以只鎖「設定某一項」。後者比較精細：其他設定還是可以改，讀取設定也不受影響。</span></p>
<!-- claim:LOCKDOWN-MODEL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">Command and Feature Lockdown 可以禁止執行指定的 Admin 命令，或禁止用 Set Features 改某個 FID。禁止的範圍由命令或設定、接收的入口、控制器三者決定。LID 14h 用來查詢，Lockdown 命令用來改變。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Set Features</dt><dd>改控制器設定的命令。</dd></div><div><dt>FID</dt><dd>Feature Identifier。設定項目的編號。</dd></div><div><dt>LID</dt><dd>Log Page Identifier。紀錄的編號，讀紀錄時用它指定要哪一份。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.5</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.5, 文件頁 597-599, PDF 頁 623-625</p></details>
<div class="table-wrap"><table><caption>兩種粗細</caption><thead><tr><th scope="col">鎖的方式</th><th scope="col">擋下什麼</th><th scope="col">不影響什麼</th></tr></thead><tbody><tr><td>一個管理命令</td><td>那個命令的全部用法</td><td>其他命令</td></tr><tr><td>一項設定</td><td>用 Set Features 改這一項</td><td>改其他設定、讀取這一項</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">要避免有人關掉寫入快取，只鎖「設定寫入快取」就好。如果把整個 Set Features 鎖起來，連省電、溫度都不能調了。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>這個功能</td><td>Command and Feature Lockdown</td><td>選用</td></tr><tr><td>命令、設定的編號</td><td>opcode、FID（Feature Identifier）</td><td>用 SCP 說明是哪一種</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-capability"><h2 id="heading-lockdown-capability"><span class="section-number">02</span> 先查這顆支不支援</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">支援分兩級：基本的只能對整顆裝置鎖；進階的可以只鎖某一個控制器。</span></p>
<!-- claim:LOCKDOWN-CAPABILITY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">OACS 裡的 CFLS＝1 表示控制器必須支援 CSEL=0 的 Lockdown 命令和 LID 14h。CCFLS＝1 表示還必須支援 CSEL=1、CSEL=2 和詳細格式。每個命令或 FID 能不能禁止，由廠商決定，要查清單。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CCFLS</dt><dd>Controller-scoped Command and Feature Lockdown Supported。能不能只鎖某一個控制器。</dd></div><div><dt>CFLS</dt><dd>Command and Feature Lockdown Supported。支不支援鎖定命令和設定。</dd></div><div><dt>CSEL</dt><dd>Controller Select。鎖全部控制器，還是某一個。</dd></div><div><dt>OACS</dt><dd>Optional Admin Command Support。Identify Controller 裡的一個欄位，列出支援哪些選用的管理命令。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.5</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.5, 文件頁 599, PDF 頁 625</p></details>
<div class="table-wrap"><table><caption>兩級支援</caption><thead><tr><th scope="col">支援</th><th scope="col">可以做什麼</th></tr></thead><tbody><tr><td>基本（CFLS）</td><td>對全部控制器鎖，查一般清單</td></tr><tr><td>進階（CCFLS）</td><td>再加上：鎖某一個控制器，查詳細清單</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">裝置只有基本支援，你卻要求只鎖 7 號控制器。命令會失敗，得到的是「欄位填錯」，不是「不准鎖」。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>基本支援</td><td>CFLS（Command and Feature Lockdown Supported），在 OACS（Optional Admin Command Support）裡</td><td>bit 10</td></tr><tr><td>進階支援</td><td>CCFLS（Controller-scoped Command and Feature Lockdown Supported），在 OACS（Optional Admin Command Support）裡</td><td>bit 13</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-targets"><h2 id="heading-lockdown-targets"><span class="section-number">03</span> 哪個入口、哪個控制器</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">同一把鎖要回答兩個問題：從哪裡進來的命令要擋，哪些控制器要擋。兩個分開填。</span></p>
<!-- claim:LOCKDOWN-TARGETS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">IFC 選擇從哪個入口收到的命令要禁止：00b 是 Admin Submission Queue，01b 是它加上 Management Endpoint，10b 只有 Management Endpoint。CSEL 選擇全部控制器、一個控制器，或一個 primary controller 的所有 secondary controllers；CSS 填那個控制器的編號。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Admin Submission Queue</dt><dd>主機提交管理命令的佇列，本文也簡稱 Admin Queue。</dd></div><div><dt>controller</dt><dd>控制器；接收並處理 NVMe 命令的介面實體，同一 subsystem 可有多個。</dd></div><div><dt>secondary</dt><dd>附屬控制器；本篇只需知道其與 primary 的所屬關係，不以名稱推論效能或優先級。</dd></div><div><dt>primary</dt><dd>主要控制器；本篇 CSEL=2 用它的 Identifier 選其所屬 secondary 控制器集合。</dd></div><div><dt>CSS</dt><dd>Controller Select Specific。指定是哪一個控制器。</dd></div><div><dt>IFC</dt><dd>Interface。從哪個入口進來的才鎖。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.16</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.16, 文件頁 406-407, PDF 頁 432-433</p></details>
<div class="table-wrap"><table><caption>鎖的範圍</caption><thead><tr><th scope="col">要決定的</th><th scope="col">可以選</th><th scope="col">欄位</th></tr></thead><tbody><tr><td>哪個入口</td><td>作業系統、管理晶片，或兩個都要</td><td>IFC</td></tr><tr><td>哪些控制器</td><td>全部、某一個，或某個主控制器底下的</td><td>CSEL</td></tr><tr><td>是哪一個</td><td>控制器編號</td><td>CSS</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">從 1 號控制器送出「鎖住 7 號控制器」。被鎖的是 7 號，不是送命令的 1 號。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>入口</td><td>IFC（Interface）：00b、01b、10b</td><td>只有 Admin 佇列、兩個都要、只有 Management Endpoint</td></tr><tr><td>控制器的範圍</td><td>CSEL（Controller Select）：0h、1h、2h</td><td>全部、某一個、某個主控制器底下的副控制器</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-query"><h2 id="heading-lockdown-query"><span class="section-number">04</span> 查清單：可以鎖的，和現在鎖住的</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">同一份紀錄（LID 14h）可以問三個問題：哪些可以鎖？作業系統這邊現在鎖了哪些？管理晶片那邊現在鎖了哪些？</span></p>
<!-- claim:LOCKDOWN-QUERY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">讀 LID 14h 時，SCP 選種類（0h 是 Admin 命令，2h 是 FID），CNTTS 選內容：00b 可以禁止的、01b 在 Admin Submission Queue 目前禁止的、10b 在 Management Endpoint 目前禁止的。ELPF＝1 用詳細格式，並在 LSI 填控制器編號，FFFFh 表示全部。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CNTTS</dt><dd>Contents。要查「可以鎖的」還是「現在鎖住的」。</dd></div><div><dt>ELPF</dt><dd>Enhanced Log Page Format。1 表示要比較詳細的格式。</dd></div><div><dt>LSI</dt><dd>Log Specific Identifier。讀紀錄時另外指定的編號，例如要看哪一個群組。</dd></div><div><dt>SCP</dt><dd>Scope。要處理的是命令，還是設定。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.20</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.20, 文件頁 279-280, PDF 頁 305-306</p></details>
<div class="table-wrap"><table><caption>三個問題</caption><thead><tr><th scope="col">想問的</th><th scope="col">選哪個內容</th><th scope="col">還要說明</th></tr></thead><tbody><tr><td>哪些可以鎖</td><td>00b</td><td>命令還是設定</td></tr><tr><td>作業系統這邊鎖了哪些</td><td>01b</td><td>命令還是設定</td></tr><tr><td>管理晶片那邊鎖了哪些</td><td>10b</td><td>命令還是設定</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">鎖完「設定寫入快取」，要確認有沒有鎖上：內容選 01b、種類選設定，看清單裡有沒有 06。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>這份紀錄</td><td>Command and Feature Lockdown，LID（Log Page Identifier）14h</td><td>兩種格式</td></tr><tr><td>內容、種類、格式</td><td>CNTTS（Contents）、SCP（Scope）、ELPF（Enhanced Log Page Format）</td><td>在 CDW10 裡</td></tr><tr><td>查作業系統這邊鎖住的設定（自己算的例子）</td><td>CDW10=007F1214h</td><td>讀 512 bytes、CNTTS=1、SCP=2、LID 14h</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-basic"><h2 id="heading-lockdown-basic"><span class="section-number">05</span> 一般格式：一串編號</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">一般格式先說「這是哪一種清單、有幾個」，後面就是一個接一個的編號，由小到大。</span></p>
<!-- claim:LOCKDOWN-BASIC -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">一般格式固定 512 bytes。CFILA 說這是哪一種清單，LNGTH 是清單的長度（bytes），編號從 byte 4 開始，由小到大。可以禁止的和 Admin Submission Queue 目前禁止的清單，說的是所有控制器都符合的項目，不是任何一個控制器有就算。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CFILA</dt><dd>Command and Feature Identifier List Attributes。這是哪一種清單。</dd></div><div><dt>LNGTH</dt><dd>Length。清單有幾個 bytes。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.20</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.20, 文件頁 281, PDF 頁 307</p></details>
<div class="table-wrap"><table><caption>一般格式的三個部分</caption><thead><tr><th scope="col">位置</th><th scope="col">內容</th><th scope="col">容易看錯</th></tr></thead><tbody><tr><td>第 1 個 byte</td><td>是哪一種清單</td><td>當成編號</td></tr><tr><td>第 4 個 byte</td><td>有幾個</td><td>當成編號</td></tr><tr><td>第 5 個 byte 開始</td><td>編號</td><td>超過數量還繼續讀</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">讀到 12 00 00 02 06 07。12 說這是「作業系統這邊鎖住的設定」，02 說有兩個，就是 06 和 07。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>清單的種類</td><td>CFILA（Command and Feature Identifier List Attributes）</td><td>回報你問的內容和種類</td></tr><tr><td>數量、清單</td><td>LNGTH（Length）、CFIL（Command and Feature Identifier List）</td><td>編號由小到大</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-enhanced"><h2 id="heading-lockdown-enhanced"><span class="section-number">06</span> 詳細格式：看得出是不是全部都有</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">詳細格式可以問某一個控制器，也可以問全部。問全部時，只要有一個控制器符合就會列出來，並標明是不是全部都有。</span></p>
<!-- claim:LOCKDOWN-ENHANCED -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">詳細格式有 16 bytes 的開頭，NCFID 是項目數，CFIDS 是每項的長度，項目依 CFI 由小到大。查詢全部控制器（FFFFh）時，至少一個控制器符合就會列出；ACNTL＝1 表示全部都符合，0 表示不是全部。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>ACNTL</dt><dd>All Controllers。1 表示每個控制器都有，0 表示只有一部分。</dd></div><div><dt>CFIDS</dt><dd>Command and Feature Identifier Descriptors Size。每一項有多長。</dd></div><div><dt>NCFID</dt><dd>Number of Command and Feature Identifier Descriptors。清單有幾項。</dd></div><div><dt>CFI</dt><dd>Command and Feature Identifier。清單裡的一個編號。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.20</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.20, 文件頁 282-283, PDF 頁 308-309</p></details>
<div class="table-wrap"><table><caption>「全部都有」的標示</caption><thead><tr><th scope="col">標示</th><th scope="col">意思</th></tr></thead><tbody><tr><td>1</td><td>每個控制器都符合</td></tr><tr><td>0</td><td>至少一個，但不是全部</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">A 鎖了 06 和 07，B 只鎖 07。清單會有兩項：06 標 0，07 標 1。06 的 0 是「不是全部」，不是「沒鎖」。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>幾項、每項多長</td><td>NCFID（Number of Command and Feature Identifier Descriptors）、CFIDS（Command and Feature Identifier Descriptors Size）</td><td>開頭 16 bytes 之後是清單</td></tr><tr><td>全部都有</td><td>ACNTL（All Controllers）</td><td>每一項的標示</td></tr><tr><td>圖 2 的兩項</td><td>06 00、07 01</td><td>前面是編號，後面是標示</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-command"><h2 id="heading-lockdown-command"><span class="section-number">07</span> 鎖住，和解開</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">鎖和解用同一個命令，只差一個開關。其他欄位要填得一模一樣，才會解到同一把鎖。</span></p>
<!-- claim:LOCKDOWN-COMMAND -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">Lockdown 命令在 CDW10 填 CSEL、OFI、IFC、PRHBT、SCP，在 CDW14 填 CSS 和 UIDX。PRHBT＝1 禁止，0 允許。禁止已經禁止的，或允許已經允許的，不是錯誤。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CDW10</dt><dd>Command Dword 10。命令的第 10 個欄位，每個欄位 4 bytes；從這裡開始，內容依命令而不同。</dd></div><div><dt>CDW14</dt><dd>Command Dword 14。命令的第 14 個欄位，內容依命令而不同。</dd></div><div><dt>PRHBT</dt><dd>Prohibit。1 是鎖住，0 是解開。</dd></div><div><dt>UIDX</dt><dd>UUID Index。用 UUID 清單裡的第幾個。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div><div><dt>OFI</dt><dd>Opcode or Feature Identifier。要鎖的那個命令或設定的編號。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.16</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.16, 文件頁 405-407, PDF 頁 431-433</p></details>
<div class="table-wrap"><table><caption>鎖和解的差別</caption><thead><tr><th scope="col">要說明的</th><th scope="col">鎖住</th><th scope="col">解開</th></tr></thead><tbody><tr><td>開關</td><td>1</td><td>0</td></tr><tr><td>命令還是設定，和編號</td><td>例如設定 06</td><td>一樣</td></tr><tr><td>入口、控制器</td><td>例如作業系統、7 號</td><td>一樣</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">鎖了「7 號控制器的設定 06」，解的時候只填「設定 06」、忘了指定控制器，就變成對全部控制器解鎖，不是你要的那一把。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>這個命令</td><td>Lockdown</td><td>一個 Admin 命令</td></tr><tr><td>開關、編號</td><td>PRHBT（Prohibit）、OFI（Opcode or Feature Identifier）</td><td>1 是鎖，0 是解</td></tr><tr><td>對 7 號控制器鎖設定 06（自己算的例子）</td><td>CDW10=00010612h、CDW14=00070000h</td><td>CSEL=1、OFI=06h、PRHBT=1、SCP=2；CSS=7</td></tr><tr><td>解開同一把（自己算的例子）</td><td>CDW10=00010602h、CDW14=00070000h</td><td>只差 PRHBT=0</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-result"><h2 id="heading-lockdown-result"><span class="section-number">08</span> 兩種失敗，意思不同</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.01">08.01.</span><span class="paragraph-text">「鎖不成」和「被鎖擋下」都會得到錯誤，但前者表示鎖沒有上，後者表示鎖正在起作用。</span></p>
<!-- claim:LOCKDOWN-RESULT -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.02">08.02.</span><span class="paragraph-text">OFI 指定的命令或 FID 在這個控制器不能禁止時，命令必須以 Prohibition of Command Execution Not Supported（28h）中止。CSS 指定的不是 primary controller 時，以 Invalid Controller Identifier（1Fh）中止。CCFLS＝0 卻填了不是 0 的 CSEL，以 Invalid Field in Command 中止。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.16</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.16, 文件頁 407-408, PDF 頁 433-434</p></details>
<!-- claim:LOCKDOWN-PROHIBITED-EXECUTION -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="08.03">08.03.</span><span class="paragraph-text">從 Admin Submission Queue 收到被禁止的命令，控制器必須以 Command Prohibited by Command and Feature Lockdown 中止。從 Management Endpoint 收到的，則中止並回覆 Access Denied Error Response。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.5</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.5, 文件頁 598, PDF 頁 624</p></details>
<div class="table-wrap"><table><caption>四種錯誤</caption><thead><tr><th scope="col">發生什麼</th><th scope="col">得到什麼</th><th scope="col">表示</th></tr></thead><tbody><tr><td>這個命令不能鎖</td><td>不支援禁止</td><td>鎖沒有上</td></tr><tr><td>指定的控制器不對</td><td>控制器編號無效</td><td>鎖沒有上</td></tr><tr><td>從作業系統送了被鎖的命令</td><td>被 Lockdown 禁止</td><td>鎖有效</td></tr><tr><td>從管理晶片送了被鎖的命令</td><td>拒絕存取</td><td>鎖有效</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="08.04">08.04.</span><span class="paragraph-text">更新韌體的工具說「Command Prohibited」。這不是 SSD 壞了，也不是韌體檔有問題，是有人鎖住了。去查清單，再找管理員。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>不能鎖</td><td>Prohibition of Command Execution Not Supported</td><td>SCT=1、SC=28h</td></tr><tr><td>控制器無效</td><td>Invalid Controller Identifier</td><td>SCT=1、SC=1Fh</td></tr><tr><td>被擋下</td><td>Command Prohibited by Command and Feature Lockdown</td><td>SCT=0、SC=23h</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-persistence"><h2 id="heading-lockdown-persistence"><span class="section-number">09</span> 斷電之後，鎖還在嗎</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="09.01">09.01.</span><span class="paragraph-text">一般的鎖在整顆裝置斷電後就沒了。對全部控制器的鎖，可以另外打開「持續」功能，斷電後還在。</span></p>
<!-- claim:LOCKDOWN-PERSISTENCE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="09.02">09.02.</span><span class="paragraph-text">CSEL=0 的禁止，在 Lockdown Persistence 打開（LDPE＝1）時跨過斷電仍然有效，直到有人解開；沒打開時，到 NVM subsystem 斷電再通電，或有人解開為止。CSEL=1 和 CSEL=2 的禁止，一律到斷電再通電，或有人解開為止。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVM subsystem</dt><dd>NVMe 中的儲存子系統，可以包含多個控制器；本篇的全體控制器以這個範圍計算。</dd></div><div><dt>LDPE</dt><dd>Lockdown Persistence Enable。1 表示斷電後還要繼續鎖住。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.5</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.5, 文件頁 598-599, PDF 頁 624-625</p></details>
<!-- claim:LOCKDOWN-PERSISTENCE-EXCEPTIONS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="09.03">09.03.</span><span class="paragraph-text">Lockdown Persistence 打開，而且它的 personality 沒有凍結，或不支援認證解凍時，要求禁止 Set Features 命令或 Configurable Device Personality 這個 FID，必須以 Prohibition of Command Execution Not Supported 中止。只要有任何 personality 支援認證解凍，用於 CDP Authentication 的 Security Send 和 Security Receive 就必須仍然允許。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>personality</dt><dd>規格中的一組裝置配置；本篇只用 Lockdown Persistence 這一種配置及其必要條件。</dd></div><div><dt>CDP</dt><dd>Configurable Device Personality；將裝置配置分為可查詢、設定或凍結的 personality。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.25.4.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.25.4.1, 文件頁 494, PDF 頁 520</p></details>
<div class="table-wrap"><table><caption>斷電前後的鎖</caption><thead><tr><th scope="col">鎖的範圍</th><th scope="col">沒有打開持續</th><th scope="col">打開持續</th></tr></thead><tbody><tr><td>全部控制器</td><td>斷電後解開</td><td>斷電後還在</td></tr><tr><td>某一個，或一組副控制器</td><td>斷電後解開</td><td>一樣，斷電後解開</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="09.04">09.04.</span><span class="paragraph-text">伺服器重新插電之後，租用的人又可以更新韌體了。原因是當初只鎖了 7 號控制器，那種鎖不會跨過斷電。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>持續功能</td><td>Lockdown Persistence，LDPE（Lockdown Persistence Enable）</td><td>只對 CSEL=0 的鎖有用</td></tr><tr><td>單一控制器、副控制器的鎖</td><td>CSEL=1、CSEL=2</td><td>斷電就結束</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-lockdown-uuid"><h2 id="heading-lockdown-uuid"><span class="section-number">10</span> 廠商自己的設定，要說明是哪一家的</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="10.01">10.01.</span><span class="paragraph-text">廠商可以自己加設定，兩家可能用了同一個編號。要鎖這種設定，得說明是哪一家的定義。</span></p>
<!-- claim:LOCKDOWN-UUID -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="10.02">10.02.</span><span class="paragraph-text">SCP=2，而且 Lockdown 命令、Set Features 和那個廠商 FID 都支援選擇 UUID 時，CDW14 的 UIDX 指定 UUID List 的第幾項。讀 LID 14h 時也可以用；SCP 不是 2 時會忽略。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>UUID</dt><dd>Universally Unique Identifier。不會重複的識別碼。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.16</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.16, 文件頁 406-407, PDF 頁 432-433</p></details>
<!-- claim:LOCKDOWN-UUID-VALIDITY -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="10.03">10.03.</span><span class="paragraph-text">UIDX＝0 表示沒有指定 UUID。不是 0 時，它是 UUID List 的索引；那一項如果是 0h、NVMe Invalid UUID，或控制器對這項資訊不支援它，必須以 Invalid Field in Command 中止。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.31.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.31.2, 文件頁 737-738, PDF 頁 763-764</p></details>
<div class="table-wrap"><table><caption>兩個欄位各說一件事</caption><thead><tr><th scope="col">欄位</th><th scope="col">填什麼</th><th scope="col">不要填</th></tr></thead><tbody><tr><td>設定的編號（OFI）</td><td>廠商設定的編號</td><td>清單的位置</td></tr><tr><td>哪一家（UIDX）</td><td>UUID 清單的第幾項</td><td>設定的編號、第幾個 byte</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="10.04">10.04.</span><span class="paragraph-text">兩家都用編號 C0 的設定。UUID 清單的第 2 項是你要的那一家，就在 UIDX 填 2。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>哪一家的定義</td><td>UIDX（UUID Index），UUID List</td><td>SCP=2 才有用</td></tr><tr><td>作廢的項目</td><td>NVMe Invalid UUID（Universally Unique Identifier）</td><td>佔住位置，不能選</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><section id="spec-route"><h2>想看規格原文，照這個順序翻（第一次讀可以跳過）</h2>
<p class="reader-paragraph"><span class="paragraph-number figure-paragraph-number" aria-label="R-1">R-1</span><span class="paragraph-text">先用本文的全貌、流程與案例說明目的，再依下列 Base PDF 檢視器頁碼向後翻。共用頁只讀指定起始標題到停止標題；不必為每個必要引用往返翻頁，中文教學已集中解釋其欄位與條件。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">翻頁順序</th><th scope="col">主範圍</th><th scope="col">重點與停止位置</th></tr></thead><tbody><tr><td>R1 · Base PDF 305–309</td><td>§5.2.13.1.20</td><td>從 Command and Feature Lockdown 標題起：查詢選擇 → 一般清單 → 增強外框與描述器。用 A／B 例子比較全體共同項目與部分控制器項目。 在 §5.2.13.1.21 前停下。</td></tr><tr><td>R2 · Base PDF 431–434</td><td>§5.2.16</td><td>從 Lockdown command 標題起：用 controller7／FID06h 算 CDW10、14，再分清設定失敗與後續命令被禁止。 在 §5.2.17 前停下。</td></tr><tr><td>R3 · Base PDF 623–625</td><td>§8.1.5</td><td>從 Command and Feature Lockdown 標題起，收束介面、能力與持續性規則；以 CSEL0 對照 CSEL1/2 的 power cycle 結果。 在 §8.1.6 前停下。</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>power cycle</dt><dd>斷電之後再上電；只重設控制器不算。</dd></div></dl>
</section></section>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-command-feature-lockdown/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:lockdown-eligibility -->
<details class="review-question" id="qa-lockdown-eligibility"><summary>1. 「可以鎖」的清單裡有 06，表示 06 已經鎖住了嗎？</summary>
<div data-qa-answer="lockdown-eligibility"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.01">12.01.</span><span class="paragraph-text">沒有。那只說可以鎖。要看現在的狀態，要問「目前鎖住的」那一份。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.20, 文件頁 279-280, PDF 頁 305-306</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.20, 文件頁 281, PDF 頁 307</p>
</details></details>
<!-- qa:lockdown-union -->
<details class="review-question" id="qa-lockdown-union"><summary>2. 問全部控制器，06 的標示是 0，表示 06 沒鎖嗎？</summary>
<div data-qa-answer="lockdown-union"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.02">12.02.</span><span class="paragraph-text">不是。會列出來，就表示至少一個控制器鎖了；0 是說「不是全部」。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.20, 文件頁 282-283, PDF 頁 308-309</p>
</details></details>
<!-- qa:lockdown-encoding -->
<details class="review-question" id="qa-lockdown-encoding"><summary>3. 要解開「7 號控制器的設定 06」，只把開關填 0 就好嗎？</summary>
<div data-qa-answer="lockdown-encoding"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.03">12.03.</span><span class="paragraph-text">不夠。種類、編號、入口、控制器都要跟鎖的時候一樣，不然解的是別的東西。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.16, 文件頁 405-407, PDF 頁 431-433</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.16, 文件頁 406-407, PDF 頁 432-433</p>
</details></details>
<!-- qa:lockdown-persist -->
<details class="review-question" id="qa-lockdown-persist"><summary>4. 打開持續功能，每一種鎖斷電後都還在嗎？</summary>
<div data-qa-answer="lockdown-persist"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.04">12.04.</span><span class="paragraph-text">不是。只有對全部控制器的鎖會留下。只鎖某一個控制器的，斷電就沒了。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.5, 文件頁 598-599, PDF 頁 624-625</p>
</details></details>
<!-- qa:lockdown-offset -->
<details class="review-question" id="qa-lockdown-offset"><summary>5. UUID 清單的「第 2 項」，和詳細清單的「第 2 個 byte」，是同一種 2 嗎？</summary>
<div data-qa-answer="lockdown-offset"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="12.05">12.05.</span><span class="paragraph-text">不是。索引是第幾項；要換成位置，得乘上每一項的長度，再加上開頭。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.20, 文件頁 282-283, PDF 頁 308-309</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.20, 文件頁 279-280, PDF 頁 305-306</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.16, 文件頁 406-407, PDF 頁 432-433</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
