---
layout: post
title: "NVMe Self-Study Bank · Interrupts: how the controller calls the host to look"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/interrupts/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/interrupts.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/interrupts/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">After writing a CQE, the controller uses an interrupt to call the host. The interrupt is only a reminder; the result is always in the CQ. Each question here has one figure, showing how the reminder is sent, how it is held back, and where to look when reminder and result do not match.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-286"><span class="qv-number">Q286</span>Must every CQ have its own interrupt, or can one be shared?</a></li>
<li><a href="#q-291"><span class="qv-number">Q291</span>While an interrupt is masked, can new results be missed?</a></li>
<li><a href="#q-290"><span class="qv-number">Q290</span>Can Interrupt Vector Configuration switch an interrupt off?</a></li>
<li><a href="#q-364"><span class="qv-number">Q364</span>When is polling better than interrupts?</a></li>
<li><a href="#q-293"><span class="qv-number">Q293</span>What happens to interrupts when a vector is changed, a CQ deleted or the controller reset?</a></li>
<li><a href="#q-296"><span class="qv-number">Q296</span>A result without an interrupt, or an interrupt without a result: where is the fault?</a></li>
</ol></nav>
<article class="qv-question" id="q-286" data-question="286" data-merged="287"><span class="qv-anchor" id="q-287"></span><h2><span class="qv-number">Q286 · Q287</span>Must every CQ have its own interrupt, or can one be shared?</h2>
<h3>Answer</h3><p>It can be shared. When a CQ is created, IV names its vector, and several CQs may name the same one. With MSI-X the specification recommends one vector per CQ.</p>
<h3>Why</h3><p>When shared, an interrupt says only that one of these CQs may have something new, so the host looks at all of them.</p>
<h3>Easily confused</h3><p>IV says which vector, and IEN says whether to use it. With IEN at 0, new results in this CQ raise no interrupt.</p>
<p class="qv-source">Read from: Base 2.4 Figure 573 (p. 528); PCIe Transport 1.4 Figure 7 (p. 11), §3.5 (p. 13), §3.8.4 (p. 24)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-286">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-291" data-question="291" data-merged="292"><span class="qv-anchor" id="q-292"></span><h2><span class="qv-number">Q291 · Q292</span>While an interrupt is masked, can new results be missed?</h2>
<h3>Answer</h3><p>No. Masking holds back only the reminder. The controller still writes each CQE to the CQ. With MSI-X it records the owed reminder in a pending bit and sends it once the mask is removed.</p>
<h3>Why</h3><p>Masking lets the host work without being interrupted again and again.</p>
<h3>Easily confused</h3><p>What is owed is one bit, not a count. Ten completions while masked may bring a single interrupt afterwards, so the host reads the CQ until nothing new is left.</p>
<p class="qv-source">Read from: PCIe Transport 1.4 §3.5.2 (p. 15), §3.5.2 (p. 16), <a href="/nvme/figure-reference/init/en/#figure-p44">Figure 44</a> (p. 24–25); Base 2.4 §4.2.4 (p. 156)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-291">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-290" data-question="290" data-merged=""><h2><span class="qv-number">Q290</span>Can Interrupt Vector Configuration switch an interrupt off?</h2>
<h3>Answer</h3><p>No. Its CD bit decides only whether this vector takes part in coalescing. Setting it to 1 may even bring more and earlier interrupts.</p>
<h3>Why</h3><p>There are two places to keep an interrupt away. To hold it back for a while, use the MSI-X mask. To do without it, set IEN to 0 when the CQ is created.</p>
<h3>Easily confused</h3><p>The name Vector Configuration suggests more than it offers. Coalescing is the only thing it sets.</p>
<p class="qv-source">Read from: Base 2.4 Figure 544 (p. 515), <a href="/nvme/figure-reference/features/en/#figure-b543">Figure 543</a> (p. 514–515), Figure 573 (p. 528); PCIe Transport 1.4 §3.5.2 (p. 15–16)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-290">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-364" data-question="364" data-merged=""><h2><span class="qv-number">Q364</span>When is polling better than interrupts?</h2>
<h3>Answer</h3><p>When commands finish very quickly and keep coming. The host looks at the CQ itself and saves the time of waiting for an interrupt and switching tasks.</p>
<h3>Why</h3><p>The price is a CPU that is always busy, even when nothing is new. With few commands, interrupts are the better deal.</p>
<h3>Easily confused</h3><p>To do it, create the CQ with IEN set to 0. The controller writes each CQE as usual but sends no reminder.</p>
<p class="qv-source">Read from: Base 2.4 Figure 573 (p. 528), §4.2.4 (p. 155–156); PCIe Transport 1.4 §3.5 (p. 13)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-364">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-293" data-question="293" data-merged="294 295"><span class="qv-anchor" id="q-294"></span><span class="qv-anchor" id="q-295"></span><h2><span class="qv-number">Q293 · Q294 · Q295</span>What happens to interrupts when a vector is changed, a CQ deleted or the controller reset?</h2>
<h3>Answer</h3><p>The vector of a CQ is fixed at creation. To change it, delete the CQ and create it again. A vector may be taken back once no other CQ uses it.</p>
<h3>Why</h3><p>A Controller Reset deletes every I/O CQ, but the MSI-X table belongs to the PCI registers and stays. After an FLR or a Conventional Reset both sides have to be set up again.</p>
<h3>Easily confused</h3><p>Do not forget coalescing. It is off by default and, unless saved, has to be set again after a reset.</p>
<p class="qv-source">Read from: Base 2.4 Figure 573 (p. 528), §3.7.2 (p. 122–123), §5.2.30.2.1 (p. 515), <a href="/nvme/figure-reference/features/en/#figure-b543">Figure 543</a> (p. 515); PCIe Transport 1.4 §3.3 (p. 11)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-293">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-296" data-question="296" data-merged=""><h2><span class="qv-number">Q296</span>A result without an interrupt, or an interrupt without a result: where is the fault?</h2>
<h3>Answer</h3><p>Either can be normal. For a result without an interrupt, check IEN, masking and coalescing first. An interrupt without a result usually means that the host already read it the time before.</p>
<h3>Why</h3><p>Interrupts and CQEs do not pair up one to one. An interrupt says that something may be new, and the Phase Tag tells whether it is.</p>
<h3>Easily confused</h3><p>Before calling it a controller fault, make sure that all three switches are open, that an unread CQE is in the CQ, and that no reminder came after a long enough wait.</p>
<p class="qv-source">Read from: PCIe Transport 1.4 §3.5.1 (p. 14), §3.5.2 (p. 15–16); Base 2.4 §5.2.30.2.1 (p. 514), §4.2.4 (p. 156–157)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/interrupts.html#q-296">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-288">Q288 → <a href="/nvme/question-bank/features/en/#q-059">Q59</a></li><li id="q-289">Q289 → <a href="/nvme/question-bank/features/en/#q-059">Q59</a></li></ul></section>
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
