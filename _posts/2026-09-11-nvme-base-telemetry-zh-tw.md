---
permalink: /nvme/telemetry-zh-tw/
detail: /DOCS/nvme-spec-report/base-telemetry/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4：Telemetry：資料收集與一致性讀取"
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
[English]({% post_url 2026-09-11-nvme-base-telemetry-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">一台伺服器突然當掉，重開之後又一切正常。管理員懷疑是 SSD，可是出事當下裝置裡面是什麼狀況，外面看不到，重開後也不見了。Telemetry 就是為這種時候準備的：把裝置內部的狀態存成一份快照，讓主機讀出來，交給廠商分析。</span></p>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>快照有兩種來源</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">主機可以要求裝置現在就存一份；控制器自己覺得不對勁時，也會主動存。兩種放在不同的紀錄裡，分開讀。</span></p></article>
<article><span class="axis-number">02</span><h3>資料分成小、中、大</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">小份用來分辨是哪一種問題，大份才有足夠的細節找原因。大份已經包含小份，不用兩份都讀。</span></p></article>
<article><span class="axis-number">03</span><h3>要確定讀到的是同一份</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">快照很大，要分很多次讀。讀到一半，它可能被換成新的一份，所以前後各看一次編號。</span></p></article>
</div>
<div class="overview-connections"><h3>從出事到交給廠商</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">圖 1 是整個過程。①快照產生後，主機②先讀開頭的表頭，知道有多少資料、編號是多少，再③一段一段讀出內容。讀完④回頭再看一次編號：一樣，手上的資料才是完整的一份；變了，就整份重讀。控制器自己存的那一份，最後還要⑤告訴它「我讀完了」。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">快照的內容只有廠商看得懂。規格規定的是怎麼產生、怎麼讀、怎麼確認完整，沒有規定裡面寫什麼。所以主機的工作是把它完整地帶出來⑥，不是自己解讀。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 540" role="img"><title>一份快照從產生到交給廠商</title><desc>圖 1　一份快照從產生到交給廠商。實線是每次都做的事，虛線是編號變了就整份重讀。第 ⑤ 步只有控制器自己存的那一份才需要。</desc><rect x="6" y="10" width="196" height="62" rx="6" class="v-command"/><text x="104" y="37" text-anchor="middle" font-size="15" font-weight="700">① 主機要求存一份</text><text x="104" y="58" text-anchor="middle" font-size="13" font-weight="400">例如系統剛當掉</text><rect x="218" y="10" width="196" height="62" rx="6" class="v-command"/><text x="316" y="37" text-anchor="middle" font-size="15" font-weight="700">① 控制器自己存</text><text x="316" y="58" text-anchor="middle" font-size="13" font-weight="400">它覺得不對勁時</text><path d="M104,72 L104,104" class="v-line"/><path d="M99,97 L104,104 L109,97" class="v-line"/><path d="M316,72 L316,104" class="v-line"/><path d="M311,97 L316,104 L321,97" class="v-line"/><rect x="6" y="104" width="408" height="50" rx="6" class="v-success"/><text x="210" y="135" text-anchor="middle" font-size="16" font-weight="700">裝置裡的快照，附一個編號</text><path d="M210,154 L210,186" class="v-line"/><path d="M205,179 L210,186 L215,179" class="v-line"/><rect x="60" y="186" width="300" height="46" rx="6" class="v-object"/><text x="210" y="215" text-anchor="middle" font-size="15" font-weight="400">② 讀表頭，記下編號</text><path d="M210,232 L210,260" class="v-line"/><path d="M205,253 L210,260 L215,253" class="v-line"/><rect x="60" y="260" width="300" height="46" rx="6" class="v-object"/><text x="210" y="289" text-anchor="middle" font-size="15" font-weight="400">③ 分段讀出內容</text><path d="M210,306 L210,334" class="v-line"/><path d="M205,327 L210,334 L215,327" class="v-line"/><rect x="60" y="334" width="300" height="46" rx="6" class="v-decision"/><text x="210" y="363" text-anchor="middle" font-size="15" font-weight="400">④ 再讀一次表頭，編號一樣嗎？</text><path d="M210,380 L210,408" class="v-line"/><path d="M205,401 L210,408 L215,401" class="v-line"/><rect x="60" y="408" width="300" height="46" rx="6" class="v-object"/><text x="210" y="437" text-anchor="middle" font-size="15" font-weight="400">⑤ 告訴控制器讀完了</text><path d="M210,454 L210,482" class="v-line"/><path d="M205,475 L210,482 L215,475" class="v-line"/><rect x="60" y="482" width="300" height="46" rx="6" class="v-object"/><text x="210" y="511" text-anchor="middle" font-size="15" font-weight="400">⑥ 交給廠商分析</text><text x="220" y="398" text-anchor="start" font-size="13" font-weight="400">一樣</text><path d="M60,357 L24,357 L24,209 L60,209" class="v-line" stroke-dasharray="5 4"/><path d="M53,204 L60,209 L53,214" class="v-line"/><text x="30" y="290" text-anchor="start" font-size="13" font-weight="400">變了</text></svg></div><figcaption>圖 1　一份快照從產生到交給廠商。實線是每次都做的事，虛線是編號變了就整份重讀。第 ⑤ 步只有控制器自己存的那一份才需要。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-telemetry-layout"><h2 id="heading-telemetry-layout"><span class="section-number">01</span> 小、中、大三份怎麼排</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">三份資料都從同一個起點開始，差別只在讀到哪裡為止。表頭寫著每一份的最後一塊是幾號，讀到那裡就好。</span></p>
<!-- claim:BASETELEMETRY-TEL-MODEL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">紀錄的 0 號區塊是表頭，每塊 512 bytes。每一份資料（Data Area）都從 1 號區塊開始，所以大份包含小份，不是接在小份後面。Last Block 是最後一塊的編號，那一塊也算在內。內容的格式和大小由廠商決定。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.30; 5.2.13.1.8-5.2.13.1.9</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.30; 5.2.13.1.8-5.2.13.1.9, 文件頁 232-237,733-737, PDF 頁 258-263,759-763</p></details>
<div class="table-wrap"><table><caption>四種份量各做什麼用</caption><thead><tr><th scope="col">讀哪一份</th><th scope="col">用來做什麼</th><th scope="col">從哪裡讀到哪裡</th></tr></thead><tbody><tr><td>小</td><td>分辨這次和以前是不是同一種問題</td><td>1 號區塊到小份的最後一塊</td></tr><tr><td>中</td><td>找出問題出在哪裡</td><td>1 號區塊到中份的最後一塊</td></tr><tr><td>大</td><td>中份還不夠時，補上更多細節</td><td>1 號區塊到大份的最後一塊</td></tr><tr><td>特大（不一定有）</td><td>最完整的一份</td><td>主機和控制器都支援才有</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">規格舉的例子：小份到 65 號，中份到 1,000 號，大份到 30,000 號。想要大份，就從 1 號讀到 30,000 號，讀一次就好；前 65 塊就是小份，不用另外再讀。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>主機要求存的那一份紀錄</td><td>Telemetry Host-Initiated log page，07h</td><td>用 Get Log Page 命令讀</td></tr><tr><td>控制器自己存的那一份紀錄</td><td>Telemetry Controller-Initiated log page，08h</td><td>用 Get Log Page 命令讀</td></tr><tr><td>小、中、大、特大</td><td>Telemetry Data Area 1、2、3、4</td><td>大小由廠商決定，每次可能不同</td></tr><tr><td>一塊</td><td>Telemetry Data Block</td><td>512 bytes；表頭是 0 號</td></tr><tr><td>這一份停在幾號</td><td>Data Area n Last Block</td><td>最後那一塊也算在內</td></tr><tr><td>控制器有沒有快照、有沒有第四份</td><td>LPA（Log Page Attributes）的 TS（Telemetry Support）、DA4S（Data Area 4 Support）</td><td>在 Identify Controller 裡</td></tr><tr><td>主機說「我認得第四份」</td><td>ETDAS（Extended Telemetry Data Area 4 Supported）</td><td>用 Set Features 設定 Host Behavior Support</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-telemetry-capture"><h2 id="heading-telemetry-capture"><span class="section-number">02</span> 存一份，讀出來，確認是同一份</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">主機要的那一份，由主機決定什麼時候存；控制器自己存的那一份，由控制器決定，主機等通知再去讀。讀的方法一樣：分段讀，前後核對編號。</span></p>
<!-- claim:BASETELEMETRY-TEL-CREATE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">讀主機那一份紀錄（07h）時，把 CTHID 設為 1，控制器就存一份新的；設為 0 就不更新。MCDA 限制最多存到哪一份，也可以交給控制器決定；它只在控制器支援（MCDAS＝1）而且 CTHID＝1 時有效，否則會被忽略。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CTHID</dt><dd>Create Telemetry Host-Initiated Data。要求控制器現在就存一份新的快照。</dd></div><div><dt>MCDAS</dt><dd>Maximum Created Data Area Support。控制器認不認得 MCDA 這個選擇。</dd></div><div><dt>MCDA</dt><dd>Maximum Created Data Area。最多存到第幾份。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13.1.8</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.8, 文件頁 232-235, PDF 頁 258-261</p></details>
<div class="table-wrap"><table><caption>讀一份快照時，主機做的四件事</caption><thead><tr><th scope="col">主機要做的事</th><th scope="col">作用</th><th scope="col">要小心什麼</th></tr></thead><tbody><tr><td>要求存一份新的</td><td>舊的那份被蓋掉</td><td>只在第一次讀的時候要求，後面分段讀不要再要求</td></tr><tr><td>限制存到哪一份</td><td>只要小份，就比較快</td><td>先看控制器支不支援這個選擇</td></tr><tr><td>讀的時候保留通知</td><td>控制器知道還沒讀完</td><td>這不會擋住別人來讀</td></tr><tr><td>最後告訴控制器讀完了</td><td>「有新資料」的記號清掉</td><td>快照本身還在，不是刪除</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">開始讀的時候編號是 42，讀完再看變成 43。中間已經換成新的一份，手上的資料一半舊、一半新，要整批丟掉重讀。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>要求存一份新的</td><td>CTHID（Create Telemetry Host-Initiated Data）</td><td>跟著 Get Log Page 一起送</td></tr><tr><td>最多存到哪一份</td><td>MCDA（Maximum Created Data Area）</td><td>控制器用 MCDAS 說它支不支援</td></tr><tr><td>快照的編號</td><td>THDGN（Telemetry Host-Initiated Data Generation Number）（主機要的）、TCDGN（Telemetry Controller-Initiated Data Generation Number）（控制器存的）</td><td>到最大值之後從 0 重新開始</td></tr><tr><td>「有新資料」的記號</td><td>TCDA（Telemetry Controller-Initiated Data Available）</td><td>斷電後仍然記得</td></tr><tr><td>保留通知、告訴控制器讀完了</td><td>RAE（Retain Asynchronous Event）</td><td>設為 1 是保留，設為 0 是讀完</td></tr><tr><td>控制器發的通知</td><td>Telemetry Log Changed</td><td>要先用 Asynchronous Event Configuration 打開</td></tr><tr><td>當時的狀況代號</td><td>Reason Identifier（RID）</td><td>由廠商定義，用來分辨問題</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>小、中、大三份怎麼排</td><td>Base 2.4 §8.1.30; 5.2.13.1.8-5.2.13.1.9 · Base 2.4 §8.1.30; 5.2.30.1.15 · Base 2.4 §5.2.13.1.8-5.2.13.1.9</td></tr><tr><td>存一份，讀出來，確認是同一份</td><td>Base 2.4 §5.2.13.1.8 · Base 2.4 §8.1.30 · Base 2.4 §5.2.13.1.9 · Base 2.4 §5.2.13.1.8-5.2.13.1.9 · Base 2.4 §8.1.30; 5.2.30.1.6</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-telemetry/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-telemetry-1 -->
<details class="review-question" id="qa-base-telemetry-1"><summary>1. 小份停在 3 號區塊，中份停在 7 號。讀中份的時候，小份要不要另外再讀一次？</summary>
<div data-qa-answer="base-telemetry-1"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">不用。兩份都從 1 號開始，中份是 1 到 7 號，前 3 塊就是小份。表頭是 0 號，要另外讀。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.30; 5.2.13.1.8-5.2.13.1.9, 文件頁 232-237,733-737, PDF 頁 258-263,759-763</p>
</details></details>
<!-- qa:base-telemetry-2 -->
<details class="review-question" id="qa-base-telemetry-2"><summary>2. 快照已經全部讀完了，為什麼還要再讀一次表頭？</summary>
<div data-qa-answer="base-telemetry-2"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">要確定中間沒有被換掉。編號一樣，前後讀到的才是同一份；變了就要重讀。控制器自己存的那一份，還要看「有新資料」的記號有沒有被別人清掉。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.30, 文件頁 734-735, PDF 頁 760-761</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.9, 文件頁 237, PDF 頁 263</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
