---
layout: post
title: "NVMe 自問自答題庫 · 中斷：controller 怎麼提醒 Host 來看結果"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/interrupts/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/interrupts.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/interrupts.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/interrupts/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">controller 寫好 CQE 之後，用中斷提醒 Host 來看。中斷只是提醒，結果永遠在 CQ 裡。這一冊每題用一張圖，說明提醒怎麼送、怎麼擋住，以及提醒和結果對不起來時要看哪裡。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-286"><span class="qv-number">Q286</span>每個 CQ 一定要有自己的中斷嗎？可以共用嗎？</a></li>
<li><a href="#q-291"><span class="qv-number">Q291</span>把中斷遮起來的時候，有新結果會漏掉嗎？</a></li>
<li><a href="#q-290"><span class="qv-number">Q290</span>Interrupt Vector Configuration 可以用來關掉中斷嗎？</a></li>
<li><a href="#q-364"><span class="qv-number">Q364</span>不用中斷、改用 polling，什麼時候比較好？</a></li>
<li><a href="#q-293"><span class="qv-number">Q293</span>想換 vector、刪除 CQ，或重設之後，中斷要怎麼處理？</a></li>
<li><a href="#q-296"><span class="qv-number">Q296</span>有結果卻沒有中斷，或有中斷卻沒有結果，問題在哪裡？</a></li>
</ol></nav>
<article class="qv-question" id="q-286" data-question="286" data-merged="287"><span class="qv-anchor" id="q-287"></span><h2><span class="qv-number">Q286 · Q287</span>每個 CQ 一定要有自己的中斷嗎？可以共用嗎？</h2>
<h3>答案</h3><p>可以共用。建立 CQ 時用 IV 指定它用哪一個 vector，好幾個 CQ 可以指定同一個。使用 MSI-X 時，規格建議每個 CQ 各用一個。</p>
<h3>原因</h3><p>共用時，中斷只說明「這幾個 CQ 裡可能有新結果」，Host 要每個都看一遍。</p>
<h3>容易搞混</h3><p>IV 說明用哪一個，IEN 說明要不要用。IEN 是 0 時，這個 CQ 有新結果也不會發中斷。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 573（528 頁）；PCIe Transport 1.4 Figure 7（11 頁）、§3.5（13 頁）、§3.8.4（24 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-286">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-291" data-question="291" data-merged="292"><span class="qv-anchor" id="q-292"></span><h2><span class="qv-number">Q291 · Q292</span>把中斷遮起來的時候，有新結果會漏掉嗎？</h2>
<h3>答案</h3><p>不會。遮蔽只擋住提醒，controller 照樣把 CQE 寫進 CQ。MSI-X 會把欠著的提醒記在 Pending 位元，解除遮蔽後再送出。</p>
<h3>原因</h3><p>遮蔽的用意是讓 Host 專心處理，不要一直被打斷。</p>
<h3>容易搞混</h3><p>欠著的只有一個位元，不是次數。遮蔽期間完成十筆，解除後也可能只有一次中斷，所以 Host 要把 CQ 看到沒有新結果為止。</p>
<p class="qv-source">答案來自：PCIe Transport 1.4 §3.5.2（15 頁）、§3.5.2（16 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-p44">Figure 44</a>（24–25 頁）；Base 2.4 §4.2.4（156 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-291">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-290" data-question="290" data-merged=""><h2><span class="qv-number">Q290</span>Interrupt Vector Configuration 可以用來關掉中斷嗎？</h2>
<h3>答案</h3><p>不行。它的 CD 位元只決定這個 vector 要不要參加合併。設成 1 之後，中斷反而可能來得更多、更快。</p>
<h3>原因</h3><p>想讓中斷不要來，有兩個地方。暫時擋住用 MSI-X 的遮蔽；完全不用中斷，在建立 CQ 時把 IEN 設成 0。</p>
<h3>容易搞混</h3><p>名稱裡有 Vector Configuration，容易以為什麼都能設，其實只有合併這一項。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 544（515 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b543">Figure 543</a>（514–515 頁）、Figure 573（528 頁）；PCIe Transport 1.4 §3.5.2（15–16 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-290">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-364" data-question="364" data-merged=""><h2><span class="qv-number">Q364</span>不用中斷、改用 polling，什麼時候比較好？</h2>
<h3>答案</h3><p>命令很快就完成、而且一直有新命令的時候。Host 自己不停地看 CQ，省掉等待中斷和切換工作的時間。</p>
<h3>原因</h3><p>代價是 CPU 一直在忙，就算沒有新結果也一樣。命令不多的時候，用中斷比較划算。</p>
<h3>容易搞混</h3><p>做法是建立 CQ 時把 IEN 設成 0。controller 照常寫 CQE，只是不會提醒。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 573（528 頁）、§4.2.4（155–156 頁）；PCIe Transport 1.4 §3.5（13 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-364">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-293" data-question="293" data-merged="294 295"><span class="qv-anchor" id="q-294"></span><span class="qv-anchor" id="q-295"></span><h2><span class="qv-number">Q293 · Q294 · Q295</span>想換 vector、刪除 CQ，或重設之後，中斷要怎麼處理？</h2>
<h3>答案</h3><p>CQ 用哪個 vector，建立之後就不能改，要換就得刪掉重建。沒有其他 CQ 使用這個 vector 了，才可以收回它。</p>
<h3>原因</h3><p>Controller Reset 會刪除所有 I/O CQ，但 MSI-X 的表屬於 PCI 暫存器，會保留。FLR 和 Conventional Reset 則兩邊都要重新設定。</p>
<h3>容易搞混</h3><p>合併的設定也不能忘。它的預設是不合併，沒有保存的話，重設後要再設一次。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 573（528 頁）、§3.7.2（122–123 頁）、§5.2.30.2.1（515 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b543">Figure 543</a>（515 頁）；PCIe Transport 1.4 §3.3（11 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-293">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-296" data-question="296" data-merged=""><h2><span class="qv-number">Q296</span>有結果卻沒有中斷，或有中斷卻沒有結果，問題在哪裡？</h2>
<h3>答案</h3><p>兩種都可能是正常的。有結果沒中斷，先查 IEN、遮蔽和合併。有中斷沒結果，多半是 Host 在前一次已經順手讀完了。</p>
<h3>原因</h3><p>中斷和 CQE 不是一對一。中斷說「可能有新的」，有沒有要看 Phase Tag。</p>
<h3>容易搞混</h3><p>要說是 controller 的問題，得先確認三個開關都打開，CQ 裡有還沒讀過的 CQE，而且等夠久了仍然沒有提醒。</p>
<p class="qv-source">答案來自：PCIe Transport 1.4 §3.5.1（14 頁）、§3.5.2（15–16 頁）；Base 2.4 §5.2.30.2.1（514 頁）、§4.2.4（156–157 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-296">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-288">Q288 → <a href="/nvme/question-bank/features/zh-tw/#q-059">Q59</a></li><li id="q-289">Q289 → <a href="/nvme/question-bank/features/zh-tw/#q-059">Q59</a></li></ul></section>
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
