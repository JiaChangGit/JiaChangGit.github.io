---
permalink: /nvme/read-recovery-level-zh-tw/
detail: /DOCS/nvme-spec-report/base-read-recovery-level/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Read Recovery Level：讀取復原、作用範圍與設定"
date: 2026-09-21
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
[English]({% post_url 2026-09-21-nvme-read-recovery-level-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">SSD 讀到一塊狀況不好的資料，會自己多試幾次、調整讀法，想辦法救回來，這時命令就會突然變得很慢。如果這是唯一一份資料，等久一點很值得。可是如果別台機器還有一份一樣的，不如快點說讀不到，改去讀那一份。NVMe 讓主機用一個等級表達這個選擇，叫 Read Recovery Level（RRL）。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div><div><dt>RRL</dt><dd>Read Recovery Level。讀取遇到困難時，要花多少力氣復原，0 最多，15 最少。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>等級越大，越快放棄</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">0 是盡力救，4 是一般，15 是快點放棄。規格沒有說每一級要花幾毫秒。</span></p></article>
<article><span class="axis-number">02</span><h3>設定管的是一整組</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">不能只對一個 namespace 設。同一組（NVM Set）裡的都會一起變。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div><div><dt>NVM Set</dt><dd>SSD 裡分開的一組空間，組和組之間互不影響速度，裡面可以放好幾個 namespace。</dd></div><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl></article>
<article><span class="axis-number">03</span><h3>換了之後才送的才算數</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">改設定成功之前就送出的讀取，不保證用新的等級。</span></p></article>
</div>
<div class="overview-connections"><h3>要救多久，由你決定</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。左邊的等級從上到下，花在復原的力氣越來越少。只有一份的資料適合往上靠；有備份、又怕等待的服務適合往下靠，最下面的 15 叫 Fast Fail，意思就是快點失敗。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Fast Fail</dt><dd>讀不出來就快點放棄，回報失敗。</dd></div></dl>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">平常讀得出來的資料，不管哪一級都差不多。差別只出現在遇到困難的時候。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 292" role="img"><title>從盡力救到快點放棄</title><desc>圖 1　等級越大，花在復原的力氣越少。4 和 15 一定要支援，0 可以沒有。右邊是兩個服務各自適合的位置；規格沒有規定每一級要花多久。</desc><path d="M34,24 L34,262" class="v-line"/><path d="M29,255 L34,262 L39,255" class="v-line"/><text x="22" y="20" text-anchor="start" font-size="12" font-weight="400">力氣多</text><text x="22" y="282" text-anchor="start" font-size="12" font-weight="400">力氣少</text><rect x="52" y="30" width="170" height="60" rx="6" class="v-object"/><text x="68" y="68" text-anchor="start" font-size="20" font-weight="700">0</text><text x="148" y="57" text-anchor="middle" font-size="14" font-weight="700">救到底</text><text x="148" y="77" text-anchor="middle" font-size="12" font-weight="400">可以不支援</text><rect x="52" y="112" width="170" height="60" rx="6" class="v-success"/><text x="68" y="150" text-anchor="start" font-size="20" font-weight="700">4</text><text x="148" y="139" text-anchor="middle" font-size="14" font-weight="700">一般</text><text x="148" y="159" text-anchor="middle" font-size="12" font-weight="400">預設，一定有</text><rect x="52" y="194" width="170" height="60" rx="6" class="v-decision"/><text x="68" y="232" text-anchor="start" font-size="20" font-weight="700">15</text><text x="148" y="221" text-anchor="middle" font-size="14" font-weight="700">快點放棄</text><text x="148" y="241" text-anchor="middle" font-size="12" font-weight="400">一定有</text><rect x="272" y="30" width="142" height="60" rx="6" class="v-command"/><text x="343" y="55" text-anchor="middle" font-size="14" font-weight="700">唯一一份的資料</text><text x="343" y="76" text-anchor="middle" font-size="12" font-weight="400">等久一點沒關係</text><path d="M272,60 L222,60" class="v-line" stroke-dasharray="5 4"/><path d="M229,55 L222,60 L229,65" class="v-line"/><rect x="272" y="194" width="142" height="60" rx="6" class="v-command"/><text x="343" y="219" text-anchor="middle" font-size="14" font-weight="700">還有另一份備份</text><text x="343" y="240" text-anchor="middle" font-size="12" font-weight="400">改讀那一份比較快</text><path d="M272,224 L222,224" class="v-line" stroke-dasharray="5 4"/><path d="M229,219 L222,224 L229,229" class="v-line"/></svg></div><figcaption>圖 1　等級越大，花在復原的力氣越少。4 和 15 一定要支援，0 可以沒有。右邊是兩個服務各自適合的位置；規格沒有規定每一級要花多久。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-rrl-levels"><h2 id="heading-rrl-levels"><span class="section-number">01</span> 等級代表多少力氣</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">一共 16 級，0 到 15。數字越大，救得越少。規格只規定順序，沒有規定時間，也不保證救得回來。</span></p>
<!-- claim:RRL-LEVELS -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">Read Recovery Level（RRL）在讀取花的時間和復原的力氣之間取捨。支援的話，等級 4 一定要有，也是預設；等級 15 一定要有，叫 Fast Fail；等級 0 如果有，復原最多。數字越大，復原越少。和讀寫命令的 LR 一起用會怎樣，由實作決定。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>LR</dt><dd>Limited Retry。讀寫命令裡的 bit，請裝置少試幾次就好。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.23</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.23, 文件頁 689-690, PDF 頁 715-716</p></details>
<div class="table-wrap"><table><caption>三個要記住的等級</caption><thead><tr><th scope="col">等級</th><th scope="col">意思</th><th scope="col">一定要支援嗎</th></tr></thead><tbody><tr><td>0</td><td>盡力救</td><td>可以沒有</td></tr><tr><td>4</td><td>一般，也是預設</td><td>要</td></tr><tr><td>15</td><td>快點放棄（Fast Fail）</td><td>要</td></tr><tr><td>其他</td><td>介於兩者之間</td><td>可以沒有</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">一個服務把每份資料存在三台機器上。某一台讀得慢，它寧可馬上收到失敗，改讀另一台，所以設成 15。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>復原等級</td><td>Read Recovery Level（RRL）</td><td>0 到 15</td></tr><tr><td>快點放棄</td><td>Fast Fail</td><td>等級 15</td></tr><tr><td>單次少試幾次</td><td>Limited Retry（LR）</td><td>在讀寫命令裡</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-rrl-scope"><h2 id="heading-rrl-scope"><span class="section-number">02</span> 一個設定影響到誰</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">裝置有分組（NVM Set）的話，一組一個等級；沒有分組，整顆裝置共用一個。同一組裡的 namespace 不能各設各的。</span></p>
<!-- claim:RRL-SCOPE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">支援 NVM Set 時，FID 12h 的範圍是一個 NVM Set；不支援時是整個 NVM subsystem。改變等級不會影響 namespace 裡已有的資料。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVM subsystem</dt><dd>NVMe 儲存子系統，可包含多個控制器及 namespace。</dd></div><div><dt>FID</dt><dd>Feature Identifier。設定項目的編號。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.12</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.12, 文件頁 473, PDF 頁 499</p></details>
<div class="table-wrap"><table><caption>設定的範圍</caption><thead><tr><th scope="col">裝置</th><th scope="col">等級設在哪</th><th scope="col">誰會一起變</th></tr></thead><tbody><tr><td>有 NVM Set</td><td>每一組各一個</td><td>那一組裡的所有 namespace</td></tr><tr><td>沒有 NVM Set</td><td>整顆一個</td><td>所有 namespace</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">A 和 B 在第 7 組，C 在第 9 組。把第 7 組改成 15，A 和 B 都會變；想只改 A，做不到。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>一組</td><td>NVM Set，NVMSETID（NVM Set Identifier）</td><td>支援分組時，編號 0 保留</td></tr><tr><td>設定的範圍</td><td>scope</td><td>NVM Set，或整個 NVM subsystem</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-rrl-discover"><h2 id="heading-rrl-discover"><span class="section-number">03</span> 先問支援哪幾級</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">除了 4 和 15，其他等級可能沒有。控制器的自我介紹（Identify Controller）裡有一份清單，一個 bit 代表一級。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Identify Controller</dt><dd>控制器的自我介紹，主機用 Identify 命令讀，上面寫著支援哪些功能。</dd></div></dl>
<!-- claim:RRL-DISCOVER -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">Identify Controller 的 CTRATT 有 RRLVLS，說支不支援；RRLS 的 16 個 bit 說支援哪幾級；CTRATT 的 NSETS 決定範圍是 NVM Set 還是整個 subsystem；ONCS 的 SSFS 說能不能用非 0 的 SEL 和 SV。四個回答不同的問題。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CTRATT</dt><dd>Controller Attributes。Identify Controller 裡的一個欄位，列出控制器有哪些選用能力。</dd></div><div><dt>RRLVLS</dt><dd>Read Recovery Levels。CTRATT 裡的一個 bit，說支不支援這個功能。</dd></div><div><dt>NSETS</dt><dd>NVM Sets。支不支援把裝置分成幾組。</dd></div><div><dt>ONCS</dt><dd>Optional NVM Command Support。Identify Controller 裡的一個欄位，列出支援哪些選用的功能。</dd></div><div><dt>RRLS</dt><dd>Read Recovery Levels Supported。一共 16 個 bit，每個等級一個，說支援哪幾級。</dd></div><div><dt>SSFS</dt><dd>Save and Select Feature Support。支不支援存設定，以及讀預設值、保存值、能力。</dd></div><div><dt>SEL</dt><dd>Select。用 Get Features 時，選擇要讀目前的值、預設值、存起來的值，還是支援的能力。</dd></div><div><dt>SV</dt><dd>Save。改設定時，要求連斷電後都保留。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.14.2.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.14.2.1, 文件頁 344-347,371-372, PDF 頁 370-373,397-398</p></details>
<div class="table-wrap"><table><caption>三個問題，三個地方</caption><thead><tr><th scope="col">想知道</th><th scope="col">看哪裡</th><th scope="col">回答的不是</th></tr></thead><tbody><tr><td>有沒有這個功能</td><td>RRLVLS</td><td>有哪幾級</td></tr><tr><td>有哪幾級</td><td>RRLS</td><td>現在是哪一級</td></tr><tr><td>有沒有分組</td><td>NSETS</td><td>有幾組</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">清單裡只有第 0、4、15 個 bit 是 1，就只能選這三級。想要 8，沒有，只能挑 4 或 15。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>有沒有這個功能</td><td>RRLVLS（Read Recovery Levels）</td><td>在 CTRATT 裡</td></tr><tr><td>支援哪幾級</td><td>RRLS（Read Recovery Levels Supported）</td><td>16 個 bit</td></tr><tr><td>只支援 0、4、15（自己算的例子）</td><td>RRLS=8011h</td><td>bit 15、4、0 是 1；其中 8000h 只是 bit 15</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-rrl-set"><h2 id="heading-rrl-set"><span class="section-number">04</span> 改成另一個等級</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">用 Set Features，說清楚三件事：改哪一項設定、哪一組、改成第幾級。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Set Features</dt><dd>改控制器設定的命令。</dd></div></dl>
<!-- claim:RRL-SET -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">Set Features 的 FID 填 12h，CDW11 的低 16 bits 是 NVMSETID，CDW12 的低 4 bits 是 RRL。沒有支援 NVM Set 時，NVMSETID 會被忽略，套用到所有 namespace。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVMSETID</dt><dd>NVM Set Identifier。組號，在 namespace 的說明和建立佇列的命令裡這樣寫。</dd></div><div><dt>CDW11</dt><dd>Command Dword 11。命令的第 11 個欄位，內容依命令而不同。</dd></div><div><dt>CDW12</dt><dd>Command Dword 12。命令的第 12 個欄位，內容依命令而不同。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.12</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.12, 文件頁 473, PDF 頁 499</p></details>
<div class="table-wrap"><table><caption>設定命令要說的三件事</caption><thead><tr><th scope="col">要說的事</th><th scope="col">填什麼</th><th scope="col">容易填錯</th></tr></thead><tbody><tr><td>改哪一項</td><td>這個功能的編號（FID）</td><td>忘了選</td></tr><tr><td>哪一組</td><td>NVM Set 的編號</td><td>填成 namespace 的編號</td></tr><tr><td>第幾級</td><td>0 到 15</td><td>填成支援清單的數字</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">要把第 7 組改成 15：選「復原等級」這一項，組號填 7，等級填 15。命令裡的 namespace 編號留 0。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>這一項設定</td><td>Read Recovery Level Config，FID（Feature Identifier）12h</td><td>用 Set Features</td></tr><tr><td>組號、等級</td><td>NVMSETID（NVM Set Identifier）在 CDW11（Command Dword 11），RRL（Read Recovery Level）在 CDW12（Command Dword 12）</td><td>分別是低 16 bits、低 4 bits</td></tr><tr><td>第 7 組改成 15（自己算的例子）</td><td>CDW10=00000012h、CDW11=00000007h、CDW12=0000000Fh</td><td>依序是哪一項、哪一組、第幾級</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-rrl-get"><h2 id="heading-rrl-get"><span class="section-number">05</span> 讀回來，先看問的是什麼</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">同一個讀取命令可以問四種問題，回答都放在同一個位置。先確認問的是哪一種，才能解釋數字。</span></p>
<!-- claim:RRL-GET -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">Get Features 成功、而且 SEL 不是 3 時，完成項目的 DW0 是等級。SEL＝3 時是能力：CHANG、NSSPEC、SVBL。支援哪幾級，要從 Identify Controller 的 RRLS 讀。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Get Features</dt><dd>把設定讀回來的命令。</dd></div><div><dt>NSSPEC</dt><dd>NS Specific。這個設定項目以 namespace 為單位。</dd></div><div><dt>CHANG</dt><dd>Changeable。這個設定項目可以改。</dd></div><div><dt>SVBL</dt><dd>Saveable。這個設定項目可以存起來。</dd></div><div><dt>DW0</dt><dd>Dword 0。完成項目的第一個欄位，有些命令用它帶回少量結果。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.12</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.12, 文件頁 473, PDF 頁 499</p></details>
<div class="table-wrap"><table><caption>同樣回答 4，意思不同</caption><thead><tr><th scope="col">問什麼</th><th scope="col">回答 4 的意思</th><th scope="col">補充</th></tr></thead><tbody><tr><td>目前是第幾級</td><td>現在是等級 4</td><td>最常用</td></tr><tr><td>預設是第幾級</td><td>預設是等級 4</td><td>規格規定的</td></tr><tr><td>存起來的是第幾級</td><td>重設後會用等級 4</td><td>沒存過就回答預設值</td></tr><tr><td>有什麼能力</td><td>可以改，不能存</td><td>這不是等級</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">程式讀回 4，就回報「目前是等級 4」。其實它問的是能力，4 的意思是「可以改」。查了半天，才發現問錯問題。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>問什麼</td><td>SEL（Select）</td><td>0 目前、1 預設、2 保存、3 能力</td></tr><tr><td>三個能力</td><td>CHANG（Changeable）、NSSPEC（NS Specific）、SVBL（Saveable）</td><td>可改、以 namespace 為單位、可存</td></tr><tr><td>回答的位置</td><td>CQE（Completion Queue Entry）的 DW0（Dword 0）</td><td>四種問題都在這裡</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-rrl-activation"><h2 id="heading-rrl-activation"><span class="section-number">06</span> 什麼時候開始算</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">以「設定成功」為界。之後才送的讀取一定用新的；更早送的，可能用舊的，也可能用新的。</span></p>
<!-- claim:RRL-ACTIVATION -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">設定成功之後才送出的命令，必須用新的設定。更早送出的，可能用新的，也可能用舊的。想分開兩批，主機應該先等舊的完成，再改設定。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1, 文件頁 459, PDF 頁 485</p></details>
<div class="table-wrap"><table><caption>新舊等級的界線</caption><thead><tr><th scope="col">讀取命令什麼時候送的</th><th scope="col">用哪個等級</th><th scope="col">怎麼辦</th></tr></thead><tbody><tr><td>設定成功之後</td><td>一定是新的</td><td>不用處理</td></tr><tr><td>設定成功之前</td><td>不一定</td><td>想分清楚，先等它完成</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="06.03">06.03.</span><span class="paragraph-text">要比較兩個等級的速度，先讓舊的讀取全部做完，再改設定，成功後才開始量。不然量到的是兩種混在一起。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>還沒完成的命令</td><td>outstanding commands</td><td>設定期間可能用新的或舊的</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-rrl-lifetime"><h2 id="heading-rrl-lifetime"><span class="section-number">07</span> 重設之後還在不在</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">要看兩件事：這項設定在你的裝置上能不能存，以及這次重設的是整顆還是只有一部分。</span></p>
<!-- claim:RRL-LIFETIME -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">這項設定不能存時，目前的值會跨斷電和重設保留。能存時，要看重設的範圍：整顆的重設照 Figure 126，回到保存的值，沒有就用預設值；只有一部分的重設照 Figure 127，共用的目前值不變。</span></p><details class="source-note"><summary>來源：Base 2.4 §4.4</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §4.4, 文件頁 167-169, PDF 頁 193-195</p></details>
<div class="table-wrap"><table><caption>重設之後的等級</caption><thead><tr><th scope="col">裝置能不能存</th><th scope="col">重設了什麼</th><th scope="col">之後的等級</th></tr></thead><tbody><tr><td>不能存</td><td>斷電或重設</td><td>維持目前的</td></tr><tr><td>能存</td><td>整顆</td><td>回到存起來的；沒存過就是預設的 4</td></tr><tr><td>能存</td><td>只有一部分，例如一個控制器</td><td>維持目前的，因為是共用的</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">目前是 15，存起來的是 4。整顆重設之後變成 4。如果只重設兩個控制器裡的一個，還是 15，因為另一個還在用同一份設定。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>斷電和重設後會不會留著</td><td>Current Setting Persists Across Power Cycle and Reset</td><td>這一欄只適用於不能存的設定</td></tr><tr><td>整顆重設、部分重設</td><td>Figure 126、Figure 127</td><td>規格裡兩張表分開列</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><section id="spec-route"><h2>想看規格原文，照這個順序翻（第一次讀可以跳過）</h2>
<p class="reader-paragraph"><span class="paragraph-number figure-paragraph-number" aria-label="R-1">R-1</span><span class="paragraph-text">先用本文建立全貌，再開 Base PDF：499 → 715～716，只往後翻一次。以下採 PDF 檢視器頁碼；共用頁從指定標題開始，在下一節標題前停止。必要引用的欄位已在中文教學整理，不必為每一個引用反覆跳頁。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">翻頁順序</th><th scope="col">主範圍</th><th scope="col">講解重點與停止位置</th></tr></thead><tbody><tr><td>R1 · Base PDF 499</td><td>§5.2.30.1.12</td><td>從 Read Recovery Level Config 標題起，先解釋 Set／subsystem 範圍，再用 Set 7、Level 15 連看 Figures 484／485，最後指出 Get 回覆位置與 SEL=3 例外。 在 §5.2.30.1.13 前停下。</td></tr><tr><td>R2 · Base PDF 715–716</td><td>§8.1.23</td><td>從 Read Recovery Level 標題起，把設定連回復原取捨、namespace 繼承與 LR 限制；Figure 755 收束方向、必備與選用等級。 在 §8.1.24 前停下。</td></tr></tbody></table></div>
</section></section>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-read-recovery-level/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:rrl-bitmap -->
<details class="review-question" id="qa-rrl-bitmap"><summary>1. 支援清單裡只有第 0、4、15 個 bit 是 1。可以選等級 8 嗎？選 15 時要填什麼？</summary>
<div data-qa-answer="rrl-bitmap"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="09.01">09.01.</span><span class="paragraph-text">不能選 8，它的 bit 是 0。選 15 就填 15，不是填清單裡那個 bit 的數值。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.14.2.1, 文件頁 344-347,371-372, PDF 頁 370-373,397-398</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.12, 文件頁 473, PDF 頁 499</p>
</details></details>
<!-- qa:rrl-scope -->
<details class="review-question" id="qa-rrl-scope"><summary>2. A 和 B 在同一組。可以只讓 A 快點放棄嗎？</summary>
<div data-qa-answer="rrl-scope"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="09.02">09.02.</span><span class="paragraph-text">不行，等級是整組共用的。需要不同等級，就得放在不同的 NVM Set。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.12, 文件頁 473, PDF 頁 499</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.4, 文件頁 169, PDF 頁 195</p>
</details></details>
<!-- qa:rrl-result -->
<details class="review-question" id="qa-rrl-result"><summary>3. 讀設定得到 4，就能說目前是等級 4 嗎？</summary>
<div data-qa-answer="rrl-result"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="09.03">09.03.</span><span class="paragraph-text">還不行，要看問的是什麼。問目前的值，4 才是等級；問能力，4 的意思是「可以改」。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.12, 文件頁 473, PDF 頁 499</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.12, 文件頁 209-212, PDF 頁 235-238</p>
</details></details>
<!-- qa:rrl-timing -->
<details class="review-question" id="qa-rrl-timing"><summary>4. 改成 15 成功了。先前送出、還沒完成的讀取也會快點放棄嗎？</summary>
<div data-qa-answer="rrl-timing"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="09.04">09.04.</span><span class="paragraph-text">不一定，可能用舊的等級。之後才送的才保證用新的。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1, 文件頁 459, PDF 頁 485</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.23, 文件頁 689-690, PDF 頁 715-716</p>
</details></details>
<!-- qa:rrl-reset -->
<details class="review-question" id="qa-rrl-reset"><summary>5. 沒有存起來，直接改成 15。重設之後一定回到 4 嗎？</summary>
<div data-qa-answer="rrl-reset"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="09.05">09.05.</span><span class="paragraph-text">不一定。裝置不能存這項設定時，15 會留著。能存的話，整顆重設會回到存起來的值或預設的 4；只重設一部分則不變。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §4.4, 文件頁 167-169, PDF 頁 193-195</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30, 文件頁 458-459, PDF 頁 484-485</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
