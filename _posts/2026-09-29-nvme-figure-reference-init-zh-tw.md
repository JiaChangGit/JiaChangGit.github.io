---
layout: post
title: "NVMe 圖表判讀與情境練習 · 初始化、佇列與 PCIe"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/init/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-quick-reference/init.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="系列與版本"><a href="/nvme/figure-reference/zh-tw/">圖表總索引</a><a href="/DOCS/nvme-quick-reference/init.html">詳細版（主圖和解說）</a><a href="/nvme/figure-reference/init/en/">English</a><a href="/nvme/question-bank/zh-tw/">題庫</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 圖表判讀與情境練習 · 重點版</p><p class="qv-intro">開機後找不到碟、Doorbell 寫錯地方、沒有中斷，線索散在兩份規格的好幾張暫存器圖裡。這一冊練習先認出「這張圖是哪個介面的」，再看該看的欄位。</p><p class="qv-note">頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="exercises" aria-label="本冊情境"><ol>
<li><a href="#exercise-init-01"><span class="qv-number">情境 1</span>已經看得到 PCIe 裝置，為什麼還不能開始讀寫？</a></li>
<li><a href="#exercise-init-02"><span class="qv-number">情境 2</span>要找某個 queue 的 Doorbell，得湊齊哪幾張圖？</a></li>
<li><a href="#exercise-init-03"><span class="qv-number">情境 3</span>CSTS.RDY 已經是 1，為什麼還是不能說媒體準備好了？</a></li>
<li><a href="#exercise-init-04"><span class="qv-number">情境 4</span>裝置支援四個 lane，現在為什麼只跑兩個？</a></li>
<li><a href="#exercise-init-05"><span class="qv-number">情境 5</span>命令已經完成了，為什麼沒有中斷？</a></li>
<li><a href="#exercise-init-06"><span class="qv-number">情境 6</span>紀錄寫著 AER，是 PCIe 的錯誤，還是 NVMe 的事件？</a></li>
<li><a href="#figure-index"><span class="qv-number">速查</span>本冊其他圖表</a></li>
</ol></nav>
<article class="qv-question" id="exercise-init-01" data-situation="init-01"><span class="qv-anchor" id="figure-p12"></span><span class="qv-anchor" id="figure-p20"></span><span class="qv-anchor" id="figure-b36"></span><span class="qv-anchor" id="figure-b41"></span><span class="qv-anchor" id="figure-b42"></span><h2><span class="qv-number">情境 1</span>已經看得到 PCIe 裝置，為什麼還不能開始讀寫？</h2>
<h3>答案</h3><p>看得到裝置，只證明設定空間讀得到。要開始讀寫，還要打開記憶體存取、啟用 controller，再建好 queue。</p>
<h3>看哪張圖</h3><p>照順序看三層：PCIe 的 CMD 和 BAR，NVMe 的 CAP、CC 和 CSTS，最後是 Identify 的回覆。前一層沒過，後一層的值就不能當真。</p>
<h3>容易讀錯</h3><p>PCIe 的 CMD 和 NVMe 的 CC 都有「啟用」的意思，但不是同一個開關。</p>
<p class="qv-source">圖表：PCIe Transport 1.4 Figure 12（17 頁）、Figure 20（19 頁）；Base 2.4 Figure 36（55–58 頁）、Figure 41（63 頁）、Figure 42（65 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-01">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-init-02" data-situation="init-02"><span class="qv-anchor" id="figure-p21"></span><span class="qv-anchor" id="figure-p5"></span><span class="qv-anchor" id="figure-p6"></span><h2><span class="qv-number">情境 2</span>要找某個 queue 的 Doorbell，得湊齊哪幾張圖？</h2>
<h3>答案</h3><p>要三個東西：BAR 給的起點、CAP.DSTRD 給的間隔，以及 queue 的編號。少一個，位址就是猜的。</p>
<h3>看哪張圖</h3><p>BAR 看 PCIe Transport 的 Figure 20 和 21，間隔看 Base 的 Figure 36，排法看 PCIe Transport 的 Figure 5 和 6。</p>
<h3>容易讀錯</h3><p>Figure 5 和 6 標題裡的 y 是 queue 的編號，不是 queue 裡第幾格。</p>
<p class="qv-source">圖表：PCIe Transport 1.4 <a href="#figure-p20">Figure 20</a>（19 頁）、Figure 21（19 頁）、Figure 5（10 頁）、Figure 6（11 頁）；Base 2.4 <a href="#figure-b36">Figure 36</a>（57 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-02">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-init-03" data-situation="init-03"><span class="qv-anchor" id="figure-b57"></span><h2><span class="qv-number">情境 3</span>CSTS.RDY 已經是 1，為什麼還是不能說媒體準備好了？</h2>
<h3>答案</h3><p>要看 CC.CRIME 選了哪一種模式。選了「不等媒體」的那一種，RDY=1 只代表可以處理不需要媒體的命令。</p>
<h3>看哪張圖</h3><p>先看 CC 的 CRIME，再看 CSTS 的 RDY，等待時間看 CRTO 的兩個欄位。某個 namespace 好了沒有，看 Identify 的 NRDY。</p>
<h3>容易讀錯</h3><p>CFS=0 只表示沒有嚴重錯誤，不能拿來證明媒體已經好了。</p>
<p class="qv-source">圖表：Base 2.4 <a href="#figure-b41">Figure 41</a>（60–63 頁）、<a href="#figure-b42">Figure 42</a>（65 頁）、Figure 57（73 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b346">Figure 346</a>（394 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-03">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-init-04" data-situation="init-04"><span class="qv-anchor" id="figure-p55"></span><h2><span class="qv-number">情境 4</span>裝置支援四個 lane，現在為什麼只跑兩個？</h2>
<h3>答案</h3><p>「支援幾個」和「現在用幾個」是兩張不同的表。目前的寬度和速度要看 PCI Express Link Status。</p>
<h3>看哪張圖</h3><p>打開 PCIe Transport 的 Figure 55：NLW 是目前的寬度，CLS 是目前的速度。能力的上限在 Link Capabilities。</p>
<h3>容易讀錯</h3><p>這兩個欄位能說明現況，不能說明原因。插槽、主機板或上游的連接埠都可能是限制。</p>
<p class="qv-source">圖表：PCIe Transport 1.4 §3.8.5.6（28–29 頁）、Figure 55（29 頁）、Figure 55（29 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-04">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-init-05" data-situation="init-05"><span class="qv-anchor" id="figure-p44"></span><span class="qv-anchor" id="figure-p45"></span><span class="qv-anchor" id="figure-p46"></span><h2><span class="qv-number">情境 5</span>命令已經完成了，為什麼沒有中斷？</h2>
<h3>答案</h3><p>完成和通知是兩件事。CQE 已經在記憶體裡，就表示命令做完了；中斷沒來，要查 MSI-X 的設定。</p>
<h3>看哪張圖</h3><p>順序是：CQ 用哪一個 vector，Figure 44 的整體開關，table 裡那個 vector 的遮罩，最後看 PBA 有沒有等著送的中斷。</p>
<h3>容易讀錯</h3><p>整體的遮罩解除，不代表每個 vector 的遮罩也解除。</p>
<p class="qv-source">圖表：PCIe Transport 1.4 Figure 44（24–25 頁）、Figure 45（25 頁）、Figure 46（25 頁）；Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b543">Figure 543</a>（515 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-05">看詳細版的主圖和解說</a></p>
</article>
<article class="qv-question" id="exercise-init-06" data-situation="init-06"><span class="qv-anchor" id="figure-p60"></span><span class="qv-anchor" id="figure-p63"></span><h2><span class="qv-number">情境 6</span>紀錄寫著 AER，是 PCIe 的錯誤，還是 NVMe 的事件？</h2>
<h3>答案</h3><p>兩個都有可能，縮寫剛好一樣。PCIe 的 AER 是錯誤回報的暫存器，NVMe 的 AER 是等待事件的命令。</p>
<h3>看哪張圖</h3><p>看資料來自哪裡：PCIe Transport 的 Figure 60 和 63 是狀態位元，Base 的 CQE 才會帶著命令編號。</p>
<h3>容易讀錯</h3><p>PCIe 的狀態位元沒有人清除，就會一直是 1。讀到兩次 1，不代表發生了兩次。</p>
<p class="qv-source">圖表：PCIe Transport 1.4 Figure 60（31–32 頁）、Figure 63（33 頁）；Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b99">Figure 99</a>（145 頁）、§5.2.2（183–190 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-06">看詳細版的主圖和解說</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>本冊其他圖表</h2><p>上面的情境沒有打開這幾張，但查詢時常會翻到。</p><ul class="qv-figures"><li id="figure-b34"><span class="qv-number">Base 2.4 Figure 34</span> 暫存器總覽：每個暫存器和 Doorbell 在哪裡<br>整塊記憶體映射的總覽：每個暫存器在哪裡、多大，Doorbell 從哪裡開始。迷路時先看這一張。 （54 頁）</li><li id="figure-b43"><span class="qv-number">Base 2.4 Figure 43</span> NSSR：觸發整個 subsystem 重設<br>看寫入什麼值才會觸發整個 NVM subsystem 的重設。讀回來固定是 0，不能用來確認有沒有寫過。 （66 頁）</li><li id="figure-b44"><span class="qv-number">Base 2.4 Figure 44</span> AQA：Admin queue 的長度<br>Admin queue 的兩個長度。兩個都要填，留著 0 去啟用，結果沒有定義。 （66 頁）</li><li id="figure-b45"><span class="qv-number">Base 2.4 Figure 45</span> ASQ：Admin SQ 的位址<br>Admin SQ 放在 Host 記憶體的哪裡。看對齊的要求，它跟 CC 選的頁大小有關。 （66 頁）</li><li id="figure-b46"><span class="qv-number">Base 2.4 Figure 46</span> ACQ：Admin CQ 的位址<br>Admin CQ 放在哪裡。旁邊的文字也說明它固定使用第一個中斷 vector。 （67 頁）</li></ul></section>
</main></div>
<script>
(function(){
 const id=location.hash.slice(1),old=/^(q-\d{3})-a-\d{2}$/.exec(id);
 if(old&&!document.getElementById(id))location.replace('#'+old[1]);
 const toggle=document.querySelector('[data-theme-toggle]'),root=document.documentElement;
 if(toggle)toggle.addEventListener('click',()=>{const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;root.dataset.theme=dark?'light':'dark';});
 const input=document.getElementById('qa-search');if(!input)return;
 const list=document.getElementById('qa-results'),browse=document.getElementById('qa-browse'),count=document.getElementById('qa-count');
 const items=[...list.children].map(el=>[el,el.textContent.toLowerCase()]);
 input.closest('.qa-controls').hidden=false;
 function search(){
  const words=input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let found=0;
  items.forEach(([el,text])=>{const hit=words.every(word=>text.includes(word));el.hidden=!hit;found+=hit;});
  list.hidden=!words.length;browse.hidden=!!words.length;count.textContent=words.length?found+' / '+items.length:'';
 }
 input.addEventListener('input',search);search();
})();
</script>
