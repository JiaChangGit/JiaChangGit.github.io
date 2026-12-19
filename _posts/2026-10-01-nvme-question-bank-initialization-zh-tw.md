---
layout: post
title: "NVMe 自問自答題庫：Controller 初始化與停用"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/initialization/zh-tw/
lang: zh-TW
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-19
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/initialization.html">詳細版（含圖和算例）</a><a href="/nvme/question-bank/initialization/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">Host 要先把 controller 從停用帶到就緒，才能送命令；出錯或要重來時，再把它停用、重設。這一冊照這個順序走：讀能力、設定 Admin Queue、啟用並等就緒、停用、處理嚴重錯誤，最後比較各種重設，整理重設後要重建什麼。</p><p class="qv-note">數值例子都是教學用的假設值，不是量測結果；尾碼 h 是十六進位，b 是二進位。Status 寫成 SCT/SC，例如 1/02h。來源標的是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-001"><span class="qv-number">Q1</span>從 CAP 和 VS 可以知道 controller 的哪些能力？</a></li>
<li><a href="#q-002"><span class="qv-number">Q2</span>Admin Queue 和 CC 要怎麼設定？順序有什麼要求？</a></li>
<li><a href="#q-003"><span class="qv-number">Q3</span>EN 設為 1 之後要等多久，才算就緒？兩種 ready mode 差在哪？</a></li>
<li><a href="#q-004"><span class="qv-number">Q4</span>清除 CC.EN 之後，什麼時候才能重新啟用？</a></li>
<li><a href="#q-005"><span class="qv-number">Q5</span>RDY=0 時，可以送命令或寫 Doorbell 嗎？</a></li>
<li><a href="#q-006"><span class="qv-number">Q6</span>CSTS.CFS=1 表示什麼？Host 要怎麼恢復？</a></li>
<li><a href="#q-008"><span class="qv-number">Q8</span>停用、各種重設和關機，差在哪裡？</a></li>
<li><a href="#q-009"><span class="qv-number">Q9</span>Controller Reset 之後，什麼還在、什麼要重做？</a></li>
</ol></nav>
<article class="qv-question" id="q-001" data-question="1" data-merged=""><h2><span class="qv-number">Q1</span>從 CAP 和 VS 可以知道 controller 的哪些能力？</h2>
<p><strong>VS 說明照哪一版規格做，CAP 說明介面做得到什麼</strong>；CC 才是 Host 選定的設定，不能把 CAP 的位元直接抄過去。</p>
<p>常用換算：單一 I/O queue 最多 MQES+1 個 entry；TO 的單位是 500 ms；Doorbell 間距是 2^(2+DSTRD) bytes；page size 可選 2^(12+MPSMIN) 到 2^(12+MPSMAX) bytes。例如 MQES=03FFh 是 1024 個 entry。</p>
<p>版本相同，選配功能仍可能不同，要逐項查。</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-001">看完整推導、圖和算例</a></p>
<p class="qv-source">來源：Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（55–58 頁）、§3.1.4 Figure 37–38（58–59 頁）、§3.5.1（105–106 頁）</p>
</article>
<article class="qv-question" id="q-002" data-question="2" data-merged="10"><h2><span class="qv-number">Q2 · Q10</span>Admin Queue 和 CC 要怎麼設定？順序有什麼要求？</h2>
<p><strong>先等 RDY=0，在 EN=0 時寫好 AQA、ASQ、ACQ 和 CC，最後才把 EN 設為 1。</strong> Admin Queue 用暫存器設定，是因為這時還沒有任何 queue 能送命令。</p>
<p>AQA 的兩個長度都填「數量減 1」，最少 2、最多 4096 個 entry；ASQ、ACQ 要對齊 CC.MPS 選的 page size；Admin CQ 的 Phase Tag（辨認新完成用的位元）要先清成 0。例如兩個 queue 都是 32 個 entry，AQA=001F001Fh。</p>
<p>填錯多半是 undefined，不會收到錯誤 CQE。</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-002">看完整推導、圖和算例</a></p>
<p class="qv-source">來源：Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（59–63 頁）、§3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b44">Figure 44–46</a>（66–67 頁）、§3.5.1（105–106 頁）、§3.7.4（124 頁）、§4.2.3 <a href="/nvme/figure-reference/command/zh-tw/#figure-b104">Figure 104</a>（151 頁）、§5.2.14 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（370 頁）</p>
</article>
<article class="qv-question" id="q-003" data-question="3" data-merged="7"><span class="qv-anchor" id="q-007"></span><h2><span class="qv-number">Q3 · Q7</span>EN 設為 1 之後要等多久，才算就緒？兩種 ready mode 差在哪？</h2>
<p><strong>從 EN 由 0 變 1 起算，等 CSTS.RDY 變成 1；期限看選了哪種 ready mode。</strong></p>
<p>With Media（CC.CRIME=0）看 CRTO.CRWMT，RDY=1 時媒體也要就緒。Independent of Media（CC.CRIME=1）看 CRTO.CRIMT，RDY=1 時媒體可能還沒好，最晚到 CRWMT 才必須就緒。兩個期限的單位都是 500 ms，也都從 EN 變成 1 起算。</p>
<p>例如 CRIMT=4、CRWMT=20，就是 2 s 內介面就緒、10 s 內媒體就緒。只看 CAP.TO 可能太早放棄，因為它最多只能表示 127.5 s。</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-003">看完整推導、圖和算例</a></p>
<p class="qv-source">來源：Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（57 頁）、§3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（64–65 頁）、§3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b57">Figure 57</a>（73 頁）、§3.5.3 Figure 84（109–111 頁）、§3.5.4（111–112 頁）、§4.2.3 <a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（149–150 頁）、§5.2.13.1.14 Figure 243（256 頁）</p>
</article>
<article class="qv-question" id="q-004" data-question="4" data-merged="177"><h2><span class="qv-number">Q4 · Q177</span>清除 CC.EN 之後，什麼時候才能重新啟用？</h2>
<p><strong>等 CSTS.RDY 從 1 變成 0，才算停用完成，才能再把 EN 設為 1。</strong> 最多等 CAP.TO×500 ms。</p>
<figure class="qv-figure"><div class="qv-scroll" tabindex="0"><svg viewBox="0 0 760 300" role="img" aria-labelledby="q-004-zh-f1-t"><title id="q-004-zh-f1-t">四個狀態：停用、啟用中、就緒、停用中。Host 改 EN，controller 改 RDY。還沒就緒就清 EN，或還沒停用完就設 EN，結果都是 undefined。</title><defs><marker id="q-004-zh-f1-ink" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" class="qv-ink"/></marker><marker id="q-004-zh-f1-accent" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" class="qv-accent"/></marker><marker id="q-004-zh-f1-muted" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" class="qv-muted"/></marker></defs><rect x="10" y="20" width="190" height="70" rx="4" class="qv-box "/><text x="105" y="50" text-anchor="middle" class="qv-text"><tspan x="105" dy="0">停用</tspan><tspan x="105" dy="20">EN=0，RDY=0</tspan></text><rect x="560" y="20" width="190" height="70" rx="4" class="qv-box "/><text x="655" y="50" text-anchor="middle" class="qv-text"><tspan x="655" dy="0">啟用中</tspan><tspan x="655" dy="20">EN=1，RDY=0</tspan></text><rect x="560" y="210" width="190" height="70" rx="4" class="qv-box qv-soft"/><text x="655" y="240" text-anchor="middle" class="qv-text"><tspan x="655" dy="0">就緒</tspan><tspan x="655" dy="20">EN=1，RDY=1</tspan></text><rect x="10" y="210" width="190" height="70" rx="4" class="qv-box "/><text x="105" y="240" text-anchor="middle" class="qv-text"><tspan x="105" dy="0">停用中</tspan><tspan x="105" dy="20">EN=0，RDY=1</tspan></text><path d="M200 38 L556 38" class="qv-line qv-l-accent" marker-end="url(#q-004-zh-f1-accent)"/><text x="380" y="30" text-anchor="middle" class="qv-text"><tspan x="380" dy="0">Host 把 EN 設為 1</tspan></text><path d="M560 74 L204 74" class="qv-line qv-l-muted qv-dashed" marker-end="url(#q-004-zh-f1-muted)"/><text x="380" y="94" text-anchor="middle" class="qv-text qv-muted"><tspan x="380" dy="0">還沒就緒就清 EN：undefined</tspan></text><path d="M655 90 L655 206" class="qv-line qv-l-accent" marker-end="url(#q-004-zh-f1-accent)"/><text x="645" y="144" text-anchor="end" class="qv-text"><tspan x="645" dy="0">controller 把 RDY 設為 1</tspan><tspan x="645" dy="20">期限看 CRTO</tspan></text><path d="M560 228 L204 228" class="qv-line qv-l-accent" marker-end="url(#q-004-zh-f1-accent)"/><text x="380" y="220" text-anchor="middle" class="qv-text"><tspan x="380" dy="0">Host 把 EN 清成 0</tspan></text><path d="M200 264 L556 264" class="qv-line qv-l-muted qv-dashed" marker-end="url(#q-004-zh-f1-muted)"/><text x="380" y="284" text-anchor="middle" class="qv-text qv-muted"><tspan x="380" dy="0">還沒停用完就設 EN：undefined</tspan></text><path d="M105 210 L105 94" class="qv-line qv-l-accent" marker-end="url(#q-004-zh-f1-accent)"/><text x="115" y="144" text-anchor="start" class="qv-text"><tspan x="115" dy="0">controller 把 RDY 清成 0</tspan><tspan x="115" dy="20">期限看 CAP.TO</tspan></text></svg></div></figure>
<p>停用就是 Controller Reset：I/O queue 會全部刪除，沒完成的命令也不會再有 CQE，不必一筆一筆等。</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-004">看完整推導、圖和算例</a></p>
<p class="qv-source">來源：Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（57 頁）、§3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（63 頁）、§3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（63–65 頁）、§3.4.5（105 頁）、§3.7.2（122–123 頁）</p>
</article>
<article class="qv-question" id="q-005" data-question="5" data-merged=""><h2><span class="qv-number">Q5</span>RDY=0 時，可以送命令或寫 Doorbell 嗎？</h2>
<p><strong>不要。規格建議等 RDY=1 才提交命令，沒照做的結果是 undefined。</strong></p>
<p>可以先把命令寫進 SQ 的記憶體，因為在 PCIe 上，要寫了 SQ Tail Doorbell 才算提交。所以正確的做法是：記憶體先準備好，等 RDY=1，再寫 Doorbell。</p>
<p>太早送的命令可能完全沒有回應。這只表示送的時機不對，不能推論成 controller 不支援那個命令。</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-005">看完整推導、圖和算例</a></p>
<p class="qv-source">來源：Base 2.4 §1.5.19（7 頁）、§3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（63 頁）、§3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（65 頁）；PCIe Transport 1.4 §3.1.2 <a href="/nvme/figure-reference/init/zh-tw/#figure-p5">Figure 5–6</a>（10–11 頁）</p>
</article>
<article class="qv-question" id="q-006" data-question="6" data-merged="105 181 311"><h2><span class="qv-number">Q6 · Q105 · Q181 · Q311</span>CSTS.CFS=1 表示什麼？Host 要怎麼恢復？</h2>
<p><strong>CFS=1 表示 controller 發生嚴重錯誤，而且沒辦法用 CQE（完成項目）告訴 Host。</strong> 它不會觸發中斷，所以命令逾時或錯誤一再發生時，Host 要主動讀 CSTS。</p>
<p>恢復順序：先做 Controller Reset；CFS 還是 1，才考慮 NVM Subsystem Reset（要 CAP.NSSRS=1，而且平台承受得了 PCIe link 中斷）。清掉之後，要重新初始化。</p>
<p>例外：Offline 的 secondary controller 本來就會 CFS=1，不是故障。</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-006">看完整推導、圖和算例</a></p>
<p class="qv-source">來源：Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（65 頁）、§3.9.5（134 頁）、§5.2.2 Figure 153（185 頁）、§5.2.13.1.14 Figure 243（255–256 頁）、§8.2.7（757 頁）、§9.5（825–826 頁）</p>
</article>
<article class="qv-question" id="q-008" data-question="8" data-merged="174"><h2><span class="qv-number">Q8 · Q174</span>停用、各種重設和關機，差在哪裡？</h2>
<p><strong>停用和 Controller Reset 是同一個動作，都是把 CC.EN 從 1 清成 0。Shutdown 則不是重設，而是斷電前的準備。</strong></p>
<div class="qr-table qv-table" tabindex="0" role="region" aria-label="可橫向捲動的表格"><table><thead><tr><th scope="col">動作</th><th scope="col">怎麼觸發</th><th scope="col">影響範圍</th><th scope="col">完成看什麼</th></tr></thead><tbody><tr><th scope="row">Queue Level Reset</th><td>Delete 後再 Create</td><td>一個 I/O queue</td><td>命令的 CQE</td></tr><tr><th scope="row">Controller Reset</th><td>CC.EN 1→0</td><td>一個 controller 的所有 queue</td><td>RDY=0</td></tr><tr><th scope="row">NVM Subsystem Reset</th><td>NSSR 寫 4E564D65h</td><td>整個 subsystem 或 domain</td><td>恢復連線後看 NSSRO</td></tr><tr><th scope="row">Controller Shutdown</th><td>CC.SHN=01b 或 10b</td><td>一個 controller</td><td>SHST=10b</td></tr></tbody></table></div>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-008">看完整推導、圖和算例</a></p>
<p class="qv-source">來源：Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b43">Figure 43</a>（66 頁）、§3.6.1（114–115 頁）、§3.7.1（120–122 頁）、§3.7.2（122–123 頁）、§3.7.3（124 頁）、§9.1（825 頁）；PCIe Transport 1.4 §3.3（11 頁）</p>
</article>
<article class="qv-question" id="q-009" data-question="9" data-merged="21 178"><h2><span class="qv-number">Q9 · Q21 · Q178</span>Controller Reset 之後，什麼還在、什麼要重做？</h2>
<p><strong>AQA、ASQ、ACQ 的值還在，但 Admin Queue 已經清空，I/O queue 全部刪除，CC 也要重寫。</strong></p>
<p>重建順序：把 Admin CQ 的 Phase Tag 全部清成 0 → 重寫 CC → EN 設為 1、等 RDY=1 → 重設需要的 Feature → 先建 CQ，再建 SQ → 重新送出 AER（等待事件通知的命令）。</p>
<p>位址還在，不代表裡面的舊 CQE 有效。沒清 Phase Tag，Host 會把上一輪留下的 CQE 當成新命令的完成。</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-009">看完整推導、圖和算例</a></p>
<p class="qv-source">來源：Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b41">Figure 41</a>（63 頁）、§3.7.2（122–123 頁）、§3.7.4（124 頁）、§4.2.4（156–157 頁）、§4.4 Figure 126–127（167–168 頁）、§5.2.30 <a href="/nvme/figure-reference/features/zh-tw/#figure-b466">Figure 466</a>（458–459 頁）；PCIe Transport 1.4 §3.3（11 頁）</p>
</article>
</main></div>
<script>
(function(){
 const id=location.hash.slice(1),old=/^(q-\d{3})-a-\d{2}$/.exec(id);
 if(old&&!document.getElementById(id))location.replace('#'+old[1]);
 const toggle=document.querySelector('[data-theme-toggle]'),root=document.documentElement;
 if(toggle)toggle.addEventListener('click',()=>{const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;root.dataset.theme=dark?'light':'dark';});
})();
</script>
