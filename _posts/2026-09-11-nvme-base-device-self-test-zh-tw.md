---
permalink: /nvme/device-self-test-zh-tw/
detail: /DOCS/nvme-spec-report/base-device-self-test/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4：Device Self-test：執行、進度與結果"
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
[English]({% post_url 2026-09-11-nvme-base-device-self-test-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">一台伺服器的 SSD 最近偶爾會卡一下，管理員想知道是不是快壞了，但機器還在服務，不能停下來拆。Device Self-test 就是請 SSD 自己檢查自己：檢查記憶體、檢查媒體讀不讀得到，最後留下一份結果，過程中裝置還能繼續工作。</span></p>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>先決定要測什麼</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">可以只測控制器，也可以連某一個 namespace（一塊格式化好的儲存空間）一起測。檢測分簡短和完整兩種。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div></dl></article>
<article><span class="axis-number">02</span><h3>命令成功只代表開始了</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">檢測在背景進行。做到哪裡、有沒有做完，要另外去讀檢測紀錄。</span></p></article>
<article><span class="axis-number">03</span><h3>結果要照順序讀</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">先看有沒有失敗，再看是哪一段，最後才看位置。沒有標示有效的欄位不能用。</span></p></article>
</div>
<div class="overview-connections"><h3>一次檢測的經過</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">圖 1 是整個過程。主機①送出命令，裝置②馬上回報「開始了」，然後在背景一段一段檢查。主機③隔一陣子去看做到百分之幾，做完之後④讀結果。常見的錯誤是把②當成檢測通過，其實那時候什麼都還沒檢查。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">檢測每一段測什麼，由廠商決定，規格只舉例，例如寫入記憶體再讀回來比對、隨機讀取媒體。所以結果可以拿來和同一顆的過去比，不適合拿來比較兩家的產品。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 318" role="img"><title>一次自我檢測的經過</title><desc>圖 1　一次自我檢測的經過。命令在②就完成了，測試本身還在背景進行；要一直看③，直到出現④的結果。</desc><text x="104" y="22" text-anchor="middle" font-size="16" font-weight="700">主機</text><text x="316" y="22" text-anchor="middle" font-size="16" font-weight="700">SSD</text><rect x="6" y="36" width="170" height="48" rx="6" class="v-command"/><text x="91" y="65" text-anchor="middle" font-size="14" font-weight="700">① 請裝置開始檢測</text><rect x="236" y="36" width="178" height="48" rx="6" class="v-object"/><text x="325" y="65" text-anchor="middle" font-size="14" font-weight="400">② 回報：開始了</text><path d="M325,84 L325,110" class="v-line"/><path d="M320,103 L325,110 L330,103" class="v-line"/><rect x="236" y="110" width="178" height="48" rx="6" class="v-object"/><text x="325" y="139" text-anchor="middle" font-size="14" font-weight="400">在背景一段一段檢查</text><path d="M325,158 L325,184" class="v-line"/><path d="M320,177 L325,184 L330,177" class="v-line"/><rect x="6" y="184" width="170" height="48" rx="6" class="v-command"/><text x="91" y="213" text-anchor="middle" font-size="14" font-weight="700">③ 隔一陣子看進度</text><rect x="236" y="184" width="178" height="48" rx="6" class="v-object"/><text x="325" y="213" text-anchor="middle" font-size="14" font-weight="400">寫著做到百分之幾</text><path d="M325,232 L325,258" class="v-line"/><path d="M320,251 L325,258 L330,251" class="v-line"/><rect x="6" y="258" width="170" height="48" rx="6" class="v-command"/><text x="91" y="287" text-anchor="middle" font-size="14" font-weight="700">④ 讀結果</text><rect x="236" y="258" width="178" height="48" rx="6" class="v-success"/><text x="325" y="287" text-anchor="middle" font-size="14" font-weight="400">留著最近 20 次結果</text><path d="M176,60 L236,60" class="v-line"/><path d="M229,55 L236,60 L229,65" class="v-line"/><path d="M236,208 L176,208" class="v-line"/><path d="M183,203 L176,208 L183,213" class="v-line"/><path d="M236,282 L176,282" class="v-line"/><path d="M183,277 L176,282 L183,287" class="v-line"/></svg></div><figcaption>圖 1　一次自我檢測的經過。命令在②就完成了，測試本身還在背景進行；要一直看③，直到出現④的結果。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-selftest-command-state-machine"><h2 id="heading-selftest-command-state-machine"><span class="section-number">01</span> 開始一次檢測</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">開始之前先想好兩件事：要不要把 namespace 一起測，要簡短的還是完整的。開始之後，同時間通常只能有一個檢測在進行。</span></p>
<!-- claim:BASESELFTEST-SELFTEST-GATE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">開始之前，先讀控制器的自我介紹（Identify Controller）。OACS 的 DSTS 說支不支援；EDSTT 是完整檢測在最高功率狀態（power state 0）下大約幾分鐘；DSTO 的 SDSO 說同時間是整顆裝置只能有一個檢測，還是每個控制器各一個。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Identify Controller</dt><dd>控制器的自我介紹，主機用 Identify 命令讀，上面寫著支援哪些功能。</dd></div><div><dt>EDSTT</dt><dd>Extended Device Self-test Time。完整檢測大約要幾分鐘。</dd></div><div><dt>DSTO</dt><dd>Device Self-test Options。說明自我檢測有哪些選項。</dd></div><div><dt>DSTS</dt><dd>Device Self-test Supported。OACS 裡的一個 bit，說支不支援自我檢測；檢測結果裡同名的欄位則是 Device Self-test Status。</dd></div><div><dt>OACS</dt><dd>Optional Admin Command Support。Identify Controller 裡的一個欄位，列出支援哪些選用的管理命令。</dd></div><div><dt>SDSO</dt><dd>Single Device Self-test Operation。同時間是整顆裝置只能有一個檢測，還是每個控制器各一個。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.14.2.1, 8.1.8</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.14.2.1, 8.1.8, 文件頁 352-358, 614, PDF 頁 378-384, 640</p></details>
<div class="table-wrap"><table><caption>簡短和完整的差別</caption><thead><tr><th scope="col">比較</th><th scope="col">簡短</th><th scope="col">完整</th></tr></thead><tbody><tr><td>要多久</td><td>應該在兩分鐘內</td><td>裝置自己會說大約幾分鐘</td></tr><tr><td>中途被重設</td><td>取消</td><td>重設後接著做，斷電也一樣</td></tr><tr><td>格式化或整顆清除</td><td>受影響就取消</td><td>受影響就取消</td></tr><tr><td>適合什麼時候</td><td>想快速確認一下</td><td>懷疑裝置有問題，要仔細查</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">簡短檢測跑到一半，管理員又送出完整檢測。第二個命令會被拒絕，裝置回報「已經在檢測了」；不會排隊，也不會取代第一個。想換，要先取消目前這一次。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>請裝置檢測的命令</td><td>Device Self-test</td><td>用 STC 選動作</td></tr><tr><td>簡短、完整、取消</td><td>short、extended、abort</td><td>還有廠商自訂的一種</td></tr><tr><td>主機要求的整理</td><td>Host-Initiated Refresh</td><td>也算一種檢測，不看 namespace 編號</td></tr><tr><td>要測哪個 namespace</td><td>NSID（Namespace Identifier）</td><td>0 是只測控制器</td></tr><tr><td>支不支援</td><td>OACS（Optional Admin Command Support）的 DSTS（Device Self-test Supported）</td><td>在 Identify Controller 裡</td></tr><tr><td>完整檢測大約多久</td><td>EDSTT（Extended Device Self-test Time）</td><td>以分鐘計</td></tr><tr><td>同時間能有幾個</td><td>DSTO（Device Self-test Options）的 SDSO（Single Device Self-test Operation）</td><td>整顆一個，或每個控制器一個</td></tr><tr><td>已經在檢測了</td><td>Device Self-test in Progress</td><td>新命令被拒絕的狀態碼</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-selftest-observe-results"><h2 id="heading-selftest-observe-results"><span class="section-number">02</span> 看進度，讀結果</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">檢測紀錄分兩部分：開頭說「現在做到哪裡」，後面留著最近 20 次的結果，最新的在最前面。</span></p>
<!-- claim:BASESELFTEST-SELFTEST-LOG-COMMAND -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">讀整份檢測紀錄，用 Get Log Page：LID＝06h，從頭讀 564 bytes，其他選項填 0；RAE 依通知的需要決定。長度欄位 NUMD 以 4 bytes 為單位、而且從 0 算起，所以 564 bytes 要填 140（8Ch）；RAE＝0 時，CDW10＝008C0006h。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Get Log Page</dt><dd>讀紀錄的命令，用編號說明要哪一份。</dd></div><div><dt>CDW10</dt><dd>Command Dword 10。命令的第 10 個欄位，每個欄位 4 bytes；從這裡開始，內容依命令而不同。</dd></div><div><dt>NUMD</dt><dd>Number of Dwords。要讀多長，以 4 bytes 為單位，從 0 算起。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div><div><dt>LID</dt><dd>Log Page Identifier。紀錄的編號，讀紀錄時用它指定要哪一份。</dd></div><div><dt>RAE</dt><dd>Retain Asynchronous Event。讀紀錄時要不要保留通知：1 保留，0 表示已經看過了。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.13</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13, 文件頁 213-216, PDF 頁 239-242</p></details>
<div class="table-wrap"><table><caption>檢測紀錄怎麼查</caption><thead><tr><th scope="col">想知道什麼</th><th scope="col">看哪裡</th><th scope="col">什麼時候不能用</th></tr></thead><tbody><tr><td>現在有沒有在檢測，做了多少</td><td>紀錄開頭的狀態和百分比</td><td>沒有在檢測時，百分比沒有意義</td></tr><tr><td>上次有沒有通過</td><td>最新一筆的結果</td><td>空的那幾筆不算</td></tr><tr><td>哪一段失敗</td><td>那一筆的段落編號</td><td>只有「知道是哪一段失敗」時才有效</td></tr><tr><td>壞在哪個位置</td><td>那一筆的位置欄位</td><td>旁邊的「有效」記號沒亮就不能用</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">最新一筆說「有一段失敗，是第 7 段」，而「位置有效」也亮著。這時可以記下段落和位置，但位置只是其中一個壞掉的地方，不代表別處都好。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>檢測紀錄</td><td>Device Self-test log page，06h</td><td>用 Get Log Page 讀，共 564 bytes</td></tr><tr><td>現在的狀態、百分比</td><td>DSTOS（Device Self-test Operation Status）、DSTCS（Device Self-test Completion Status）</td><td>在紀錄最前面</td></tr><tr><td>第 1 到 20 筆結果</td><td>RDS1（Result Data Structure 1）到 RDS20</td><td>每筆 28 bytes，RDS1 最新</td></tr><tr><td>怎麼結束的</td><td>DSTR（Device Self-test Result）</td><td>空的那筆是 Fh</td></tr><tr><td>哪一段失敗</td><td>SEGN（Segment Number）</td><td>只在 DSTR＝7h 時有效</td></tr><tr><td>有效記號</td><td>NSIDVLD（NSID Valid）、FVLD（FLBA Valid）、SCTVLD（SCT Valid）、SCVLD（SC Valid）</td><td>各管一個欄位</td></tr><tr><td>壞掉的位置</td><td>Failing LBA（Logical Block Address）（FLBA）</td><td>多處壞掉也只寫一個</td></tr><tr><td>當時的通電時數</td><td>POH（Power On Hours）</td><td>不含低耗電的時間</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>開始一次檢測</td><td>Base 2.4 §5.2.14.2.1, 8.1.8 · Base 2.4 §5.2.6</td></tr><tr><td>看進度，讀結果</td><td>Base 2.4 §5.2.13 · Base 2.4 §5.2.13.1.7 · NVM 1.3 §4.1.4.3</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-device-self-test/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-device-self-test-1 -->
<details class="review-question" id="qa-base-device-self-test-1"><summary>1. 要求檢測的命令回報成功了，是不是代表 SSD 沒問題？</summary>
<div data-qa-answer="base-device-self-test-1"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">不是，那只代表檢測開始了。要去讀檢測紀錄：開頭會說還有沒有在測、做到百分之幾；做完之後，再看第一筆結果。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.6, 文件頁 201, PDF 頁 227</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.7, 文件頁 229-230, PDF 頁 255-256</p>
</details></details>
<!-- qa:base-device-self-test-2 -->
<details class="review-question" id="qa-base-device-self-test-2"><summary>2. 失敗的結果裡有一個看起來很合理的位置，可以直接拿去查嗎？</summary>
<div data-qa-answer="base-device-self-test-2"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">先看「位置有效」的記號有沒有亮，沒亮就不能用。就算有效，它也只是其中一個壞掉的地方，別處可能還有。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.7, 文件頁 231-232, PDF 頁 257-258</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §4.1.4.3, 文件頁 76, PDF 頁 76</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p><p>NVM Express NVM Command Set Specification, Revision 1.3</p></details></footer>
</div>
