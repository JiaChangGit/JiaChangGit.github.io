---
layout: post
title: "NVMe 自問自答題庫 · I/O Queue 的建立與刪除"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/queues/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/queues.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/queues.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/queues/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">controller 就緒之後，手上只有一組 Admin Queue。讀寫資料用的 I/O queue 要由 Host 自己建立：先談好數量，再決定長度和記憶體，最後把 SQ 和 CQ 配在一起。這一冊照這個順序講，後半談建立失敗時怎麼看原因，以及刪除 queue 時，裡面的命令會怎樣。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-012"><span class="qv-number">Q12</span>I/O queue 怎麼建立？為什麼 CQ 要比 SQ 先建？</a></li>
<li><a href="#q-016"><span class="qv-number">Q16</span>Number of Queues 回報的數量代表什麼？</a></li>
<li><a href="#q-011"><span class="qv-number">Q11</span>queue 的長度和記憶體有什麼限制？</a></li>
<li><a href="#q-013"><span class="qv-number">Q13</span>幾個 SQ 可以共用一個 CQ 嗎？怎麼知道結果是誰的？</a></li>
<li><a href="#q-015"><span class="qv-number">Q15</span>建立 queue 失敗時，Status 說明了什麼？</a></li>
<li><a href="#q-017"><span class="qv-number">Q17</span>為什麼要先刪 SQ，才能刪 CQ？</a></li>
<li><a href="#q-019"><span class="qv-number">Q19</span>刪除 SQ 時，還沒完成的命令會怎樣？</a></li>
<li><a href="#q-335"><span class="qv-number">Q335</span>SQ 可以綁定某個 NVM Set 嗎？有什麼好處？</a></li>
</ol></nav>
<article class="qv-question" id="q-012" data-question="12" data-merged=""><h2><span class="qv-number">Q12</span>I/O queue 怎麼建立？為什麼 CQ 要比 SQ 先建？</h2>
<h3>答案</h3><p>Host 從 Admin Queue 送出建立命令，先建 CQ，再建 SQ。</p>
<h3>原因</h3><p>SQ 放命令，CQ 放結果。建立 SQ 時要指定結果放到哪一個 CQ，所以那個 CQ 必須已經存在。</p>
<h3>容易搞混</h3><p>SQ 和 CQ 各自編號，號碼相同不代表是一組。誰配誰，要看建立 SQ 時填的 CQID。</p>
<p class="qv-source">答案來自：Base 2.4 §3.3.1（88–89 頁）、Figure 572（528 頁）、Figure 573（528 頁）、Figure 577（529 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-012">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-016" data-question="16" data-merged=""><h2><span class="qv-number">Q16</span>Number of Queues 回報的數量代表什麼？</h2>
<h3>答案</h3><p>它回報 controller 分配了幾個 I/O SQ、幾個 I/O CQ 可以使用。這時 queue 還沒有建立。</p>
<h3>原因</h3><p>數量要在建立第一個 I/O queue 之前談好，之後到下次重設都不會變。queue 的編號也不能超過這個數量。</p>
<h3>容易搞混</h3><p>分配到的數量可能比要求的少，也可能比較多，所以要看回報的值。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.30.1.5（465 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b472">Figure 472</a>（465 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b473">Figure 473</a>（466 頁）、Figure 572（528 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-016">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-011" data-question="11" data-merged="14"><span class="qv-anchor" id="q-014"></span><h2><span class="qv-number">Q11 · Q14</span>queue 的長度和記憶體有什麼限制？</h2>
<h3>答案</h3><p>每個 queue 最少兩格，I/O queue 的上限看 CAP.MQES，Admin Queue 最多 4,096 格。記憶體要對齊 page；可不可以拆成不連續的幾塊，看 CAP.CQR。</p>
<h3>原因</h3><p>queue 是 Host 的記憶體，controller 要自己去讀寫，所以雙方要先說好從哪裡開始、有多長、怎麼排列。</p>
<h3>容易搞混</h3><p>能放的命令比格數少一個。空和滿都靠頭尾位置判斷，必須留一格才分得出來。</p>
<p class="qv-source">答案來自：Base 2.4 §3.3.3（101 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（58 頁）、Figure 575（529 頁）、Figure 576（529 頁）、Figure 73–74（91 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-011">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-013" data-question="13" data-merged="30"><h2><span class="qv-number">Q13 · Q30</span>幾個 SQ 可以共用一個 CQ 嗎？怎麼知道結果是誰的？</h2>
<h3>答案</h3><p>可以共用。每個 CQE 都寫著 SQID 和 CID，合起來就知道是哪個 SQ 的哪一筆命令。</p>
<h3>原因</h3><p>CID 只在自己的 SQ 裡不重複，不同 SQ 可以用相同的 CID，所以共用時一定要連 SQID 一起看。</p>
<h3>容易搞混</h3><p>共用可以少管理幾個 CQ，但它們也會互相影響：CQ 滿了，用它的 SQ 都可能停下來。</p>
<p class="qv-source">答案來自：Base 2.4 §3.3（88 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b98">Figure 98</a>（144 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b99">Figure 99</a>（145 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b92">Figure 92</a>（139 頁）、§3.3.1（90 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-013">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-015" data-question="15" data-merged=""><h2><span class="qv-number">Q15</span>建立 queue 失敗時，Status 說明了什麼？</h2>
<h3>答案</h3><p>Status 會指出哪一類欄位有問題。編號錯是 Invalid Queue Identifier，長度錯是 Invalid Queue Size，CQ 還沒建立是 Completion Queue Invalid，中斷號碼錯是 Invalid Interrupt Vector。</p>
<h3>原因</h3><p>建立命令的每個欄位各管一件事，所以看 Status 就能縮小範圍。同一個 Status 可能來自兩個欄位，例如 QID 和 CQID，要回頭對照命令。</p>
<h3>容易搞混</h3><p>CQID 有兩種錯法：填 0 或超出範圍，是編號無效；編號合理但還沒建立，才是 Completion Queue Invalid。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 574（528 頁）、Figure 579（530–531 頁）、Figure 577（529–530 頁）、Figure 576（529 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-015">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-017" data-question="17" data-merged="18"><span class="qv-anchor" id="q-018"></span><h2><span class="qv-number">Q17 · Q18</span>為什麼要先刪 SQ，才能刪 CQ？</h2>
<h3>答案</h3><p>因為 SQ 的結果要放進 CQ。還有 SQ 指向某個 CQ 時，controller 會拒絕刪除它，回報 Invalid Queue Deletion。</p>
<h3>原因</h3><p>建立時先 CQ、後 SQ，刪除時剛好反過來。這樣就不會留下一個有命令、卻沒有地方放結果的 SQ。</p>
<h3>容易搞混</h3><p>刪除不存在的 queue 是另一種錯誤，回報的是 Invalid Queue Identifier。Admin Queue 也不能刪除，結果相同。</p>
<p class="qv-source">答案來自：Base 2.4 §3.3.1（89 頁）、Figure 581（531 頁）、Figure 583（532 頁）、§3.7.3（124 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-017">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-019" data-question="19" data-merged="20 313"><span class="qv-anchor" id="q-020"></span><h2><span class="qv-number">Q19 · Q20 · Q313</span>刪除 SQ 時，還沒完成的命令會怎樣？</h2>
<h3>答案</h3><p>刪除成功時，每一筆命令都算有了結論。有些在那之前 controller 已經寫好 CQE；沒有寫 CQE 的，之後也不會再有，一律視為 Command Aborted due to SQ Deletion。</p>
<h3>原因</h3><p>刪除命令成功的 CQE 是分界線。controller 要等舊命令都完成或中止才會放出它，之後不能再替舊命令回報結果。</p>
<h3>容易搞混</h3><p>中止不代表什麼都沒發生。寫入命令被中止時，不能假設資料一定沒變。</p>
<p class="qv-source">答案來自：Base 2.4 §5.3.4（531–532 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）、§3.7.3（124 頁）、§3.3.1（90 頁）、§5.2.1（182 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-019">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-335" data-question="335" data-merged=""><h2><span class="qv-number">Q335</span>SQ 可以綁定某個 NVM Set 嗎？有什麼好處？</h2>
<h3>答案</h3><p>支援 SQ Associations 的 controller 可以。建立 SQ 時在 NVMSETID 填入 NVM Set 的編號，就和那個 Set 建立關聯。</p>
<h3>原因</h3><p>這是給 controller 的提示：它事先知道哪個 queue 的命令會用到哪個 Set，啟用 Predictable Latency Mode 時，可以讓延遲更穩定。</p>
<h3>容易搞混</h3><p>它不是權限控制。命令送錯 queue 不會因此被拒絕，只是可能影響延遲的穩定。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.28（732–733 頁）、Figure 578（530 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（346 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-335">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-010">Q10 → <a href="/nvme/question-bank/initialization/zh-tw/#q-002">Q2</a></li><li id="q-021">Q21 → <a href="/nvme/question-bank/initialization/zh-tw/#q-009">Q9</a></li></ul></section>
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
