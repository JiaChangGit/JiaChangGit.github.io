---
layout: post
title: "NVMe 自問自答題庫 · Doorbell、Phase Tag 與 CQ 滿載"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/doorbells/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/doorbells.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/doorbells.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/doorbells/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">queue 放在 Host 的記憶體裡，Host 和 controller 各自往前走，誰也看不到對方走到哪裡。這一冊講雙方怎麼互相通知：Host 用 Doorbell，controller 用 CQE 裡的欄位。接著看 queue 繞回開頭時怎麼分辨新舊，CQ 滿了會怎樣，以及寫錯 Doorbell 的後果。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-022"><span class="qv-number">Q22</span>SQ 和 CQ 的 Doorbell 各在什麼時候寫？</a></li>
<li><a href="#q-024"><span class="qv-number">Q24</span>每個 queue 的 Doorbell 放在哪裡？</a></li>
<li><a href="#q-026"><span class="qv-number">Q26</span>queue 繞回開頭之後，Host 怎麼分辨新舊結果？</a></li>
<li><a href="#q-028"><span class="qv-number">Q28</span>CQ 滿了會怎樣？之後怎麼恢復？</a></li>
<li><a href="#q-023"><span class="qv-number">Q23</span>Doorbell 寫錯值或寫錯 queue，會怎樣？</a></li>
<li><a href="#q-336"><span class="qv-number">Q336</span>虛擬機裡的 Doorbell 很慢，shadow doorbell 怎麼幫忙？</a></li>
</ol></nav>
<article class="qv-question" id="q-022" data-question="22" data-merged=""><h2><span class="qv-number">Q22</span>SQ 和 CQ 的 Doorbell 各在什麼時候寫？</h2>
<h3>答案</h3><p>放好新命令之後，寫 SQ Tail Doorbell；處理完結果之後，寫 CQ Head Doorbell。</p>
<h3>原因</h3><p>controller 看不到 Host 走到哪裡。SQ Tail 告訴它有新命令，CQ Head 告訴它哪些格子可以再用。</p>
<h3>容易搞混</h3><p>Doorbell 寫的是新的位置，不是增加了幾筆。寫一次可以涵蓋好幾筆命令或結果。</p>
<p class="qv-source">答案來自：Base 2.4 §3.3.1（89–90 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b98">Figure 98</a>（144 頁）；PCIe Transport 1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-p5">Figure 5</a>（10 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-p6">Figure 6</a>（10–11 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-022">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-024" data-question="24" data-merged=""><h2><span class="qv-number">Q24</span>每個 queue 的 Doorbell 放在哪裡？</h2>
<h3>答案</h3><p>Doorbell 從固定的起點開始排列，同一個編號的 SQ 在前、CQ 在後，再接下一個編號。相鄰兩個的間隔由 CAP.DSTRD 決定。</p>
<h3>原因</h3><p>每個 queue 有自己的 Doorbell，所以寫入的位置就已經說明是哪個 queue，內容只需要放新的位置。</p>
<h3>容易搞混</h3><p>DSTRD 只改變間隔，不改變每個 Doorbell 的大小。</p>
<p class="qv-source">答案來自：PCIe Transport 1.4 Figure 4（9–10 頁）；Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（57 頁）、§8.2.3（744 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-024">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-026" data-question="26" data-merged="27"><span class="qv-anchor" id="q-027"></span><h2><span class="qv-number">Q26 · Q27</span>queue 繞回開頭之後，Host 怎麼分辨新舊結果？</h2>
<h3>答案</h3><p>看 CQE 的 Phase Tag。controller 每繞一圈就把它反過來，第一圈放 1、第二圈放 0，Host 只要知道這一圈該看到哪個值。</p>
<h3>原因</h3><p>CQ 的格子會重複使用，舊結果還留在記憶體裡。沒有這個標記，Host 分不出那是剛放進來的，還是上一圈留下的。CQE 如果分幾次寫，Phase Tag 一定在最後一次寫入才更新，所以看到新的值，整筆結果就已經寫好。</p>
<h3>容易搞混</h3><p>「新的結果」不是固定等於 1，要看目前是第幾圈。</p>
<p class="qv-source">答案來自：Base 2.4 §4.2.4（155–156 頁）、Figure 109（156–157 頁）、§3.3.1（89 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b99">Figure 99</a>（145 頁）、§4.2.1（144 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-026">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-028" data-question="28" data-merged="29 40"><span class="qv-anchor" id="q-029"></span><h2><span class="qv-number">Q28 · Q29 · Q40</span>CQ 滿了會怎樣？之後怎麼恢復？</h2>
<h3>答案</h3><p>controller 不能再放結果，也可以暫停處理用到這個 CQ 的 SQ。Host 處理掉一些結果並寫 CQ Head Doorbell 之後，它就能繼續。</p>
<h3>原因</h3><p>結果一定要有地方放。格子還沒空出來就寫進去，會蓋掉 Host 還沒讀的結果。</p>
<h3>容易搞混</h3><p>CQ 滿了不是錯誤，結果只是晚一點才出現，不會因此消失。用其他 CQ 的 SQ 不受影響。</p>
<p class="qv-source">答案來自：Base 2.4 §3.3.1（90 頁）、Figure 74（91 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（370 頁）；PCIe Transport 1.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-p6">Figure 6</a>（10–11 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-028">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-023" data-question="23" data-merged="25"><span class="qv-anchor" id="q-025"></span><h2><span class="qv-number">Q23 · Q25</span>Doorbell 寫錯值或寫錯 queue，會怎樣？</h2>
<h3>答案</h3><p>規格分成兩種：queue 存在但值不合理，是 Invalid Doorbell Write Value；寫到沒有建立的 queue，是 Write to Invalid Doorbell Register。</p>
<h3>原因</h3><p>寫 Doorbell 沒有自己的 CQE，controller 只能用非同步事件回報，前提是當時有 Asynchronous Event Request 在等。</p>
<h3>容易搞混</h3><p>沒收到事件，不代表寫對了。PCIe 規格說，寫不存在的 Doorbell，結果是 undefined。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 153（185 頁）、§3.3.1（89 頁）；PCIe Transport 1.4 §3.1.2（10 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-023">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-336" data-question="336" data-merged=""><h2><span class="qv-number">Q336</span>虛擬機裡的 Doorbell 很慢，shadow doorbell 怎麼幫忙？</h2>
<h3>答案</h3><p>Host 改把新位置寫在一塊普通的記憶體裡，controller 自己來看，大部分時候就不必寫原本的 Doorbell。</p>
<h3>原因</h3><p>在虛擬機裡寫 Doorbell，常常要先停下來交給外面的軟體處理，寫記憶體則沒有這個代價。controller 用另一塊記憶體告訴 Host，什麼時候還是需要通知。</p>
<h3>容易搞混</h3><p>這是給軟體模擬的 controller 用的，實體的 SSD 通常不支援。</p>
<p class="qv-source">答案來自：Base 2.4 §5.3.5（532–533 頁）、Figure 584（532 頁）、§B.5.1（838 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-336">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-030">Q30 → <a href="/nvme/question-bank/queues/zh-tw/#q-013">Q13</a></li></ul></section>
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
