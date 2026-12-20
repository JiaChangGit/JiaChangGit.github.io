---
layout: post
title: "NVMe Self-Study Bank · Doorbells, the Phase Tag and a full CQ"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/doorbells/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/doorbells.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/doorbells/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Queues live in host memory. The host and the controller each move along them, and neither can see where the other is. This volume covers how they tell each other, the host through doorbells and the controller through fields in the CQE. It then covers telling new entries from old after a wrap, what a full CQ does, and what a wrong doorbell write leads to.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-022"><span class="qv-number">Q22</span>When does the host write the SQ doorbell and the CQ doorbell?</a></li>
<li><a href="#q-024"><span class="qv-number">Q24</span>Where is each queue&#x27;s doorbell?</a></li>
<li><a href="#q-026"><span class="qv-number">Q26</span>After a queue wraps, how does the host tell new results from old?</a></li>
<li><a href="#q-028"><span class="qv-number">Q28</span>What happens when a CQ is full, and how does it recover?</a></li>
<li><a href="#q-023"><span class="qv-number">Q23</span>What happens when a doorbell gets a wrong value or the wrong queue?</a></li>
<li><a href="#q-336"><span class="qv-number">Q336</span>Doorbells are slow in a virtual machine. How does a shadow doorbell help?</a></li>
</ol></nav>
<article class="qv-question" id="q-022" data-question="22" data-merged=""><h2><span class="qv-number">Q22</span>When does the host write the SQ doorbell and the CQ doorbell?</h2>
<h3>Answer</h3><p>After placing new commands, the host writes the SQ Tail Doorbell. After handling results, it writes the CQ Head Doorbell.</p>
<h3>Why</h3><p>The controller cannot see how far the host has got. SQ Tail tells it that new commands exist, and CQ Head tells it which slots are free again.</p>
<h3>Easily confused</h3><p>A doorbell takes the new position, not the number added. One write can cover several commands or results.</p>
<p class="qv-source">Read from: Base 2.4 §3.3.1 (p. 89–90), <a href="/nvme/figure-reference/command/en/#figure-b98">Figure 98</a> (p. 144); PCIe Transport 1.4 <a href="/nvme/figure-reference/init/en/#figure-p5">Figure 5</a> (p. 10), <a href="/nvme/figure-reference/init/en/#figure-p6">Figure 6</a> (p. 10–11)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-022">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-024" data-question="24" data-merged=""><h2><span class="qv-number">Q24</span>Where is each queue&#x27;s doorbell?</h2>
<h3>Answer</h3><p>Doorbells start at a fixed point. For each number the SQ&#x27;s comes first and the CQ&#x27;s second, followed by the next number. CAP.DSTRD sets the spacing between neighbours.</p>
<h3>Why</h3><p>Every queue has its own doorbell, so the place written already says which queue is meant and the value only carries the new position.</p>
<h3>Easily confused</h3><p>DSTRD changes the spacing, not the size of a doorbell.</p>
<p class="qv-source">Read from: PCIe Transport 1.4 Figure 4 (p. 9–10); Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 57), §8.2.3 (p. 744)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-024">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-026" data-question="26" data-merged="27"><span class="qv-anchor" id="q-027"></span><h2><span class="qv-number">Q26 · Q27</span>After a queue wraps, how does the host tell new results from old?</h2>
<h3>Answer</h3><p>It looks at the Phase Tag in the CQE. The controller flips it on every lap, 1 on the first and 0 on the second, and the host only needs to know which value this lap uses.</p>
<h3>Why</h3><p>CQ slots are reused and old results stay in memory. Without the mark, the host could not tell a fresh result from one left by the previous lap. If a CQE is built in several writes, the Phase Tag is updated in the final write, so a new value means the whole result is there.</p>
<h3>Easily confused</h3><p>A new result is not always marked 1. It depends on the lap.</p>
<p class="qv-source">Read from: Base 2.4 §4.2.4 (p. 155–156), Figure 109 (p. 156–157), §3.3.1 (p. 89), <a href="/nvme/figure-reference/command/en/#figure-b99">Figure 99</a> (p. 145), §4.2.1 (p. 144)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-026">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-028" data-question="28" data-merged="29 40"><span class="qv-anchor" id="q-029"></span><h2><span class="qv-number">Q28 · Q29 · Q40</span>What happens when a CQ is full, and how does it recover?</h2>
<h3>Answer</h3><p>The controller may not post further results and may pause the SQs that use this CQ. It can continue once the host has handled some results and written the CQ Head Doorbell.</p>
<h3>Why</h3><p>Every result needs a place. Writing before a slot is free would overwrite results the host has not read.</p>
<h3>Easily confused</h3><p>A full CQ is not an error. Results appear later but are not lost. SQs that use other CQs are unaffected.</p>
<p class="qv-source">Read from: Base 2.4 §3.3.1 (p. 90), Figure 74 (p. 91), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 370); PCIe Transport 1.4 <a href="/nvme/figure-reference/init/en/#figure-p6">Figure 6</a> (p. 10–11)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-028">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-023" data-question="23" data-merged="25"><span class="qv-anchor" id="q-025"></span><h2><span class="qv-number">Q23 · Q25</span>What happens when a doorbell gets a wrong value or the wrong queue?</h2>
<h3>Answer</h3><p>The specification separates two cases. An unreasonable value for an existing queue is Invalid Doorbell Write Value. A write for a queue that was never created is Write to Invalid Doorbell Register.</p>
<h3>Why</h3><p>A doorbell write has no CQE of its own, so the controller can only report it as an asynchronous event, and only if the host has an Asynchronous Event Request waiting.</p>
<h3>Easily confused</h3><p>Receiving no event does not prove the write was right. The PCIe specification calls writing a doorbell that does not exist undefined.</p>
<p class="qv-source">Read from: Base 2.4 Figure 153 (p. 185), §3.3.1 (p. 89); PCIe Transport 1.4 §3.1.2 (p. 10)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-023">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-336" data-question="336" data-merged=""><h2><span class="qv-number">Q336</span>Doorbells are slow in a virtual machine. How does a shadow doorbell help?</h2>
<h3>Answer</h3><p>The host writes the new position to ordinary memory and the controller looks there by itself, so most writes to the real doorbell are no longer needed.</p>
<h3>Why</h3><p>In a virtual machine a doorbell write often has to stop and be handled by software outside, while a write to memory does not. A second piece of memory lets the controller say when it still needs a notice.</p>
<h3>Easily confused</h3><p>It is meant for controllers emulated in software. A physical SSD usually does not support it.</p>
<p class="qv-source">Read from: Base 2.4 §5.3.5 (p. 532–533), Figure 584 (p. 532), §B.5.1 (p. 838)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/doorbells.html#q-336">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-030">Q30 → <a href="/nvme/question-bank/queues/en/#q-013">Q13</a></li></ul></section>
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
