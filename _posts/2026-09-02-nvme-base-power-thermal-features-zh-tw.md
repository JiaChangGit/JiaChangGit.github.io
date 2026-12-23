---
detail: /DOCS/nvme-spec-report/base-power-features/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4：Power／Thermal Features 與 Power Management"
date: 2026-09-02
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
[English]({% post_url 2026-09-02-nvme-base-power-thermal-features-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">筆電蓋上之後，SSD 還醒著，電就一直流掉。可是睡得太深，下次要讀檔案又得等它醒來。NVMe 把這些取捨做成幾種電源狀態（Power State），讓主機選，也可以讓裝置閒置一段時間後自己換。溫度也是類似的做法：主機給界線，裝置照著通知或降速。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>省電要付時間</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">越省電的狀態，醒來越久。閒置時間太短，睡下去反而不划算。</span></p></article>
<article><span class="axis-number">02</span><h3>可以讓裝置自己換</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">主機先寫好規則：閒置多久、換到哪一種。之後就不用主機動手。</span></p></article>
<article><span class="axis-number">03</span><h3>太熱有兩種處理</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">一種只是通知主機，一種是裝置自己降速。兩種分開設定。</span></p></article>
</div>
<div class="overview-connections"><h3>越省電，醒來越久</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">看圖 1。最上面全速工作，最耗電；往下走，耗電變少，但離開那個狀態要的時間變長。最下面那種在休息，不處理讀寫命令，有命令來就得先醒過來。規格的例子裡，離開最省電的那種要 5 毫秒，是全速狀態的一千倍。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">所以問題不是「哪一種最省電」，而是「會閒多久」。閒得夠久，省下的電才抵得過醒來的等待。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 268" role="img"><title>越省電，醒來越久</title><desc>圖 1　電源狀態像樓梯，往下越省電，醒來也越久。實線是主機換過去；最下面那格，也可以讓裝置閒置久了自己換。虛線是有讀寫命令來，回到上次工作的狀態。數字取自規格 Figure 739 的例子，把最下面當成休息狀態是這裡的假設。</desc><rect x="6" y="10" width="210" height="62" rx="6" class="v-success"/><text x="111" y="37" text-anchor="middle" font-size="16" font-weight="700">全速工作</text><text x="111" y="59" text-anchor="middle" font-size="13" font-weight="400">25 W，離開要 5 微秒</text><path d="M156,72 L156,102" class="v-line"/><path d="M151,95 L156,102 L161,95" class="v-line"/><rect x="50" y="102" width="210" height="62" rx="6" class="v-object"/><text x="155" y="129" text-anchor="middle" font-size="16" font-weight="700">慢一點</text><text x="155" y="151" text-anchor="middle" font-size="13" font-weight="400">10 W，離開要 30 微秒</text><path d="M200,164 L200,194" class="v-line"/><path d="M195,187 L200,194 L205,187" class="v-line"/><rect x="94" y="194" width="210" height="62" rx="6" class="v-decision"/><text x="199" y="221" text-anchor="middle" font-size="16" font-weight="700">休息，不處理讀寫</text><text x="199" y="243" text-anchor="middle" font-size="13" font-weight="400">5 W，離開要 5 毫秒</text><path d="M304,225 L376,225 L376,133 L260,133" class="v-line" stroke-dasharray="5 4"/><path d="M267,128 L260,133 L267,138" class="v-line"/><text x="270" y="106" text-anchor="start" font-size="13" font-weight="400">有讀寫命令</text><text x="270" y="124" text-anchor="start" font-size="13" font-weight="400">就回到這裡</text></svg></div><figcaption>圖 1　電源狀態像樓梯，往下越省電，醒來也越久。實線是主機換過去；最下面那格，也可以讓裝置閒置久了自己換。虛線是有讀寫命令來，回到上次工作的狀態。數字取自規格 Figure 739 的例子，把最下面當成休息狀態是這裡的假設。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-feature-read-set-loop"><h2 id="heading-feature-read-set-loop"><span class="section-number">01</span> 設定怎麼讀、怎麼改</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">控制器的每一項設定叫一個 feature，各有編號（FID）。讀用 Get Features，改用 Set Features。控制器支援的話，同一項可以讀出四種東西，要先選；不支援的只讀得到目前值和預設值。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Get Features</dt><dd>把設定讀回來的命令。</dd></div><div><dt>Set Features</dt><dd>改控制器設定的命令。</dd></div><div><dt>FID</dt><dd>Feature Identifier。設定項目的編號。</dd></div></dl>
<!-- claim:BASEPOWER-READ-FIRST -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">Get Features 是用來讀設定的管理命令。順序是：找到 FID、讀能力，再讀目前、預設或保存的值。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.12</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.12, 文件頁 209, PDF 頁 235</p></details>
<div class="table-wrap"><table><caption>同一項設定，四種讀法</caption><thead><tr><th scope="col">要讀什麼</th><th scope="col">回答什麼</th><th scope="col">容易誤會</th></tr></thead><tbody><tr><td>目前的值（current）</td><td>現在用的設定</td><td>一定是主機設的</td></tr><tr><td>預設值（default）</td><td>沒人改過時是什麼</td><td>出廠到現在都沒變</td></tr><tr><td>存起來的值（saved）</td><td>重新開機後會用什麼</td><td>一定有人存過</td></tr><tr><td>支援的能力（supported capabilities）</td><td>能不能改、能不能存</td><td>設定的值</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">想改溫度的界線，而且希望重新開機後還在。先讀能力，看能不能改、能不能存；都可以，再改；改完讀一次目前的值，確認真的變了。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>讀設定、改設定</td><td>Get Features、Set Features</td><td>FID 選哪一項，SEL 選哪一種讀法</td></tr><tr><td>三個能力</td><td>CHANG（Changeable）、NSSPEC（NS Specific）、SVBL（Saveable）</td><td>可改、以 namespace 為單位、可存</td></tr><tr><td>讀目前的電源狀態、讀它的能力（自己算的例子）</td><td>CDW10=00000002h、CDW10=00000302h</td><td>差在 SEL</td></tr><tr><td>這篇的五個項目</td><td>FID（Feature Identifier）02h、04h、0Ch、10h、11h</td><td>電源狀態、溫度門檻、自動換狀態、主動降溫、休息時的背景工作</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-power-state-mental-model"><h2 id="heading-power-state-mental-model"><span class="section-number">02</span> 電源狀態：耗多少電，換來什麼</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">裝置最多可以有 32 種電源狀態，從 0 開始編號。編號越大，耗電上限越低或一樣。每一種都有一份說明（PSD），要整份看。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>PSD</dt><dd>Power State Descriptor。一種電源狀態的說明：耗多少電、進出要多久、快慢如何。</dd></div></dl>
<!-- claim:BASEPOWER-POWER-STATES -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">控制器必須至少有一種電源狀態，最多可以有 32 種，編號從 0 開始連續。0 號的耗電上限最高；後面每一種的上限，不會比前一種高。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.19</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.19, 文件頁 666-667, PDF 頁 692-693</p></details>
<div class="table-wrap"><table><caption>一種電源狀態的說明</caption><thead><tr><th scope="col">說明裡的項目</th><th scope="col">回答什麼</th><th scope="col">小心</th></tr></thead><tbody><tr><td>耗電上限（MP）</td><td>持續耗電最多多少</td><td>不是某一瞬間量到的</td></tr><tr><td>閒置、工作時的耗電（IDLP、ACTP）</td><td>平常大概耗多少</td><td>兩個量法不同，不能直接比</td></tr><tr><td>進入、離開的時間（ENLAT、EXLAT）</td><td>換狀態最多等多久</td><td>要把兩段加起來</td></tr><tr><td>相對的快慢</td><td>和其他狀態比，誰快</td><td>只有排名，沒有單位</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>ENLAT</dt><dd>Entry Latency。進入這個狀態最多要多久。</dd></div><div><dt>EXLAT</dt><dd>Exit Latency。離開這個狀態最多要多久。</dd></div><div><dt>ACTP</dt><dd>Active Power。照指定的工作量讀寫時，平均耗多少電。</dd></div><div><dt>IDLP</dt><dd>Idle Power。閒著的時候通常耗多少電。</dd></div><div><dt>MP</dt><dd>Maximum Power。這個狀態持續耗電的上限。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">自己算的例子：從甲狀態離開最多 0.1 毫秒，進入乙狀態最多 2.5 毫秒，換過去最多就是 2.6 毫秒。中間還經過別的狀態，每一段都要加。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>有幾種、每一種的說明</td><td>NPSS（Number of Power States Supported）、PSD（Power State Descriptor）</td><td>在 Identify Controller 裡</td></tr><tr><td>換電源狀態</td><td>Power Management，FID（Feature Identifier）02h</td><td>PS 選狀態，WH 給提示</td></tr><tr><td>不處理讀寫的狀態</td><td>non-operational power state，NOPS（Non-Operational State）</td><td>NOPS＝1</td></tr><tr><td>關掉主電源</td><td>Runtime D3（RTD3），RTD3E（RTD3 Entry Latency）、RTD3R（RTD3 Resume Latency）</td><td>只有 PCIe；指 D3cold，不是 D3hot</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-apst-state-machine"><h2 id="heading-apst-state-machine"><span class="section-number">03</span> 閒置久了，自己休息</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">主機寫好一張規則表：在每一種狀態閒置多久，就換到哪一種休息狀態。打開之後，控制器自己照表做，叫 Autonomous Power State Transition（APST）。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>APST</dt><dd>Autonomous Power State Transition。閒置一段時間後，控制器自己換到更省電的狀態。</dd></div></dl>
<!-- claim:BASEPOWER-FID0C -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">FID 0Ch 的 APSTE＝1 打開自己換狀態的功能（APST），預設是 0。打開只表示控制器可以照表自己換，不保證一定會進到某個狀態。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>APSTE</dt><dd>Autonomous Power State Transition Enable。打開 APST 的開關。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.7</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.7, 文件頁 468-469, PDF 頁 494-495</p></details>
<div class="table-wrap"><table><caption>自己換狀態的規則</caption><thead><tr><th scope="col">情況</th><th scope="col">控制器怎麼做</th><th scope="col">補充</th></tr></thead><tbody><tr><td>沒有打開</td><td>只有主機叫它換才換</td><td>預設就是沒有打開</td></tr><tr><td>打開，而且閒得夠久</td><td>換到規則寫的休息狀態</td><td>閒置要連續，中間有命令就重算</td></tr><tr><td>正在做的背景工作太耗電</td><td>不應該自己換過去</td><td>例如自我檢測</td></tr><tr><td>讀寫命令來了</td><td>回到上次工作的狀態</td><td>有沒有打開都一樣</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">規則寫「閒置 2 秒，換到 3 號狀態」。1.9 秒時來了一個讀取命令，計時重來。之後連續 2 秒多沒有命令，才會換過去。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>自己換狀態</td><td>Autonomous Power State Transition，FID（Feature Identifier）0Ch</td><td>APSTE 是開關</td></tr><tr><td>一條規則</td><td>ITPT（Idle Time Prior to Transition）、ITPS（Idle Transition Power State）</td><td>一條 8 bytes，32 條一共 256 bytes</td></tr><tr><td>閒置 2 秒換到 3 號（自己算的例子）</td><td>規則的低 4 bytes 是 0007D018h</td><td>2000 毫秒和狀態 3</td></tr><tr><td>休息時的背景工作</td><td>Non-Operational Power State Config，FID（Feature Identifier）11h</td><td>NOPPME＝1 准許</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-temperature-event-loop"><h2 id="heading-temperature-event-loop"><span class="section-number">04</span> 太熱或太冷，通知主機</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">主機可以設門檻，溫度碰到就在健康紀錄亮起警告，也可以通知主機。這裡只有通知，不會降速。</span></p>
<!-- claim:BASEPOWER-FID04 -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">FID 04h 可以替綜合溫度和最多八個感測器設「太熱」和「太冷」的門檻，單位是 Kelvin。溫度大於或等於高門檻，或小於或等於低門檻，健康紀錄的 TTC 就設為 1，並且可能觸發通知。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>TTC</dt><dd>Temperature Threshold Condition。健康紀錄裡的警告：溫度超過或低於門檻。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.3, 文件頁 462-463, PDF 頁 488-489</p></details>
<div class="table-wrap"><table><caption>設一個溫度門檻</caption><thead><tr><th scope="col">要決定的事</th><th scope="col">有什麼選擇</th><th scope="col">小心</th></tr></thead><tbody><tr><td>看哪個溫度（TMPSEL）</td><td>綜合溫度，或 8 個感測器中的一個</td><td>每個感測器的位置由廠商決定</td></tr><tr><td>太熱還是太冷（THSEL）</td><td>高的門檻、低的門檻</td><td>兩個分開設</td></tr><tr><td>門檻多少（TMPTH）</td><td>用絕對溫度 K 填</td><td>攝氏要加 273</td></tr><tr><td>緩衝多少（TMPTHH）</td><td>退回多少才算結束</td><td>裝置支援才能設</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>TMPSEL</dt><dd>Threshold Temperature Select。選哪一個溫度：綜合溫度或某個感測器。</dd></div><div><dt>TMPTHH</dt><dd>Temperature Threshold Hysteresis。緩衝值：溫度要再退回多少，才算事情結束。</dd></div><div><dt>THSEL</dt><dd>Threshold Type Select。選「太熱」還是「太冷」的門檻。</dd></div><div><dt>TMPTH</dt><dd>Temperature Threshold。溫度門檻。</dd></div></dl>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">門檻 70 °C，緩衝 5 °C。升到 70 °C 時開始警告；降到 66 °C 還在警告，要低於 65 °C 才結束。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>溫度門檻</td><td>Temperature Threshold，FID（Feature Identifier）04h</td><td>TMPSEL、THSEL、TMPTH、TMPTHH</td></tr><tr><td>溫度警告</td><td>TTC（Temperature Threshold Condition）</td><td>在 Critical Warning 裡</td></tr><tr><td>綜合溫度 70 °C、緩衝 5 °C（自己算的例子）</td><td>CDW11=01400157h</td><td>157h 是 343 K，大約 70 °C</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-hctm-control-loop"><h2 id="heading-hctm-control-loop"><span class="section-number">05</span> 太熱時，讓裝置自己降速</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">主機給兩個溫度。到第一個（TMT1），控制器開始降溫，盡量不影響速度；到第二個（TMT2），不管慢多少都要降溫。這叫 Host Controlled Thermal Management（HCTM）。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>HCTM</dt><dd>Host Controlled Thermal Management。主機給兩個溫度，控制器到了就自己降速降溫。</dd></div><div><dt>Host</dt><dd>主機，也就是電腦這一邊，負責送命令。</dd></div><div><dt>TMT1</dt><dd>Thermal Management Temperature 1。第一個溫度：開始輕微降速。</dd></div><div><dt>TMT2</dt><dd>Thermal Management Temperature 2。第二個溫度：不管慢多少，先降溫再說。</dd></div></dl>
<!-- claim:BASEPOWER-FID10 -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.02">05.02.</span><span class="paragraph-text">FID 10h 的 CDW11：bits 31:16（TMT1）是第一個溫度，bits 15:0（TMT2）是第二個，單位都是 Kelvin；填 0 表示不用那一段。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>CDW11</dt><dd>Command Dword 11。命令的第 11 個欄位，內容依命令而不同。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.30.1.10</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.10, 文件頁 471-472, PDF 頁 497-498</p></details>
<div class="table-wrap"><table><caption>兩個溫度，三種做法</caption><thead><tr><th scope="col">溫度</th><th scope="col">控制器怎麼做</th><th scope="col">速度</th></tr></thead><tbody><tr><td>低於第一個</td><td>照常</td><td>不受影響</td></tr><tr><td>在兩個之間</td><td>輕微降速</td><td>盡量少受影響</td></tr><tr><td>到了第二個</td><td>強力降溫</td><td>可能慢很多</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="05.03">05.03.</span><span class="paragraph-text">第一個設 70 °C，第二個設 80 °C。拷貝大檔時升到 72 °C，速度稍微慢一點；停在 72 °C 附近就好。如果散熱孔被擋住，衝到 80 °C，速度會掉很多。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>主動降溫</td><td>Host Controlled Thermal Management，FID（Feature Identifier）10h</td><td>可以存起來</td></tr><tr><td>兩個溫度和範圍</td><td>TMT1（Thermal Management Temperature 1）、TMT2（Thermal Management Temperature 2）；MNTMT（Minimum Thermal Management Temperature）、MXTMT（Maximum Thermal Management Temperature）</td><td>單位是 Kelvin</td></tr><tr><td>70 °C 和 80 °C，並且存起來（自己算的例子）</td><td>CDW10=80000010h、CDW11=01570161h</td><td>343 K 和 353 K</td></tr><tr><td>動過幾次、多久</td><td>Thermal Management Temperature 1／2 Transition Count、Total Time</td><td>在 SMART 紀錄裡</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>設定怎麼讀、怎麼改</td><td>Base 2.4 §5.2.12 · Base 2.4 §5.2.12.1 · Base 2.4 §5.2.30</td></tr><tr><td>電源狀態：耗多少電，換來什麼</td><td>Base 2.4 §8.1.19 · Base 2.4 §8.1.19.1 · Base 2.4 §8.1.19.2 · Base 2.4 §5.2.30.1.2 · Base 2.4 §8.1.19.3</td></tr><tr><td>閒置久了，自己休息</td><td>Base 2.4 §5.2.30.1.7 · Base 2.4 §8.1.19 · Base 2.4 §5.2.30</td></tr><tr><td>太熱或太冷，通知主機</td><td>Base 2.4 §5.2.30.1.3 · Base 2.4 §5.2.30.1.3.1 · Base 2.4 §5.2.13.1.3</td></tr><tr><td>太熱時，讓裝置自己降速</td><td>Base 2.4 §5.2.30.1.10 · Base 2.4 §5.2.30.1.10, 8.1.19.5 · Base 2.4 §5.2.13.1.3 · Base 2.4 §5.2.30.1.11 · Base 2.4 §8.1.19.4 · Base 2.4 §5.2.12.2</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-power-features/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-power-features-feature-values -->
<details class="review-question" id="qa-base-power-features-feature-values"><summary>1. 同一項設定，為什麼可以讀出四種東西？</summary>
<div data-qa-answer="base-power-features-feature-values"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.01">07.01.</span><span class="paragraph-text">它們回答不同的問題：現在用什麼、預設是什麼、重新開機後會用什麼，還有能不能改、能不能存。讀之前要先選。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.12, 文件頁 209-210, PDF 頁 235-236</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.12, 文件頁 210, PDF 頁 236</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.12.1, 文件頁 211-212, PDF 頁 237-238</p>
</details></details>
<!-- qa:base-power-features-power-latency -->
<details class="review-question" id="qa-base-power-features-power-latency"><summary>2. 最省電的狀態，為什麼不一定最適合？</summary>
<div data-qa-answer="base-power-features-power-latency"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.02">07.02.</span><span class="paragraph-text">因為醒來要時間。如果讀寫斷斷續續，一直睡又一直醒，省下的電不多，每次卻都要等。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.19, 文件頁 666-668, PDF 頁 692-694</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.19.1, 文件頁 668-669, PDF 頁 694-695</p>
</details></details>
<!-- qa:base-power-features-apst -->
<details class="review-question" id="qa-base-power-features-apst"><summary>3. 自己換狀態的規則裡，時間和目標各是什麼意思？</summary>
<div data-qa-answer="base-power-features-apst"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.03">07.03.</span><span class="paragraph-text">時間是「在現在這個狀態連續閒置多久」，目標是「換到哪個休息狀態」。中間有讀寫命令來，時間就重算。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.7, 文件頁 468-469, PDF 頁 494-495</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.7, 文件頁 469, PDF 頁 495</p>
</details></details>
<!-- qa:base-power-features-thermal-controls -->
<details class="review-question" id="qa-base-power-features-thermal-controls"><summary>4. 設了溫度門檻，裝置太熱時會自己降速嗎？</summary>
<div data-qa-answer="base-power-features-thermal-controls"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="07.04">07.04.</span><span class="paragraph-text">不會因為這個門檻降速，它只負責警告和通知。要裝置照你給的溫度降速，要另外設 Host Controlled Thermal Management。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.3, 文件頁 462-463, PDF 頁 488-489</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.10, 8.1.19.5, 文件頁 472, 670-671, PDF 頁 498, 696-697</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
