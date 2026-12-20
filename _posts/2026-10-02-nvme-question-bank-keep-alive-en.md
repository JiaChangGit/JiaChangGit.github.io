---
layout: post
title: "NVMe Self-Study Bank · Keep Alive: checking that the other side is still there"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/keep-alive/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/keep-alive.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/keep-alive/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Keep Alive is a countdown. As long as the host is heard from, it starts over; after too long a silence, the controller concludes that contact is lost and stops. This volume starts from setting it up and from timeouts that seem to make no sense.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-217"><span class="qv-number">Q217</span>Does a device attached through PCIe need Keep Alive?</a></li>
<li><a href="#q-218"><span class="qv-number">Q218</span>Why does the Keep Alive time read back differently, and does it survive a reset?</a></li>
<li><a href="#q-219"><span class="qv-number">Q219</span>I/O never stopped, so why did Keep Alive time out?</a></li>
<li><a href="#q-220"><span class="qv-number">Q220</span>What does the host see after a Keep Alive timeout?</a></li>
</ol></nav>
<article class="qv-question" id="q-217" data-question="217" data-merged=""><h2><span class="qv-number">Q217</span>Does a device attached through PCIe need Keep Alive?</h2>
<h3>Answer</h3><p>It can do without. The PCIe specification does not require it, and it is off by default. To see whether it is available, read KAS in Identify, where 0 means that the controller does not support it.</p>
<h3>Why</h3><p>Keep Alive finds out that the other side is gone. Some transports do not notice a lost connection in time by themselves, and only for those is it mandatory.</p>
<h3>Easily confused</h3><p>KAS says more than yes or no. When it is not 0, it also tells how finely the time can be set.</p>
<p class="qv-source">Read from: Base 2.4 §3.9 (p. 129), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 359), Figure 481 (p. 471)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/keep-alive.html#q-217">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-218" data-question="218" data-merged="221"><span class="qv-anchor" id="q-221"></span><h2><span class="qv-number">Q218 · Q221</span>Why does the Keep Alive time read back differently, and does it survive a reset?</h2>
<h3>Answer</h3><p>The controller rounds KATO up to its granularity and raises a value that is too short to the minimum it supports. After setting it, read the time really in use with Get Features.</p>
<h3>Why</h3><p>The effect is to wait longer, never to time out earlier than the host asked.</p>
<h3>Easily confused</h3><p>Set it again after a reset. On PCIe the default is 0, which means off, so forgetting it causes no timeout but removes the protection.</p>
<p class="qv-source">Read from: Base 2.4 §3.9.1 (p. 130), Figure 481 (p. 471), §3.9.2 (p. 130), <a href="/nvme/figure-reference/features/en/#figure-b466">Figure 466</a> (p. 458)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/keep-alive.html#q-218">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-219" data-question="219" data-merged="222"><span class="qv-anchor" id="q-222"></span><h2><span class="qv-number">Q219 · Q222</span>I/O never stopped, so why did Keep Alive time out?</h2>
<h3>Answer</h3><p>Because this controller accepts only the Keep Alive command. Look at TBKAS in Identify. At 0, ordinary I/O does not count, and the host still has to send Keep Alive regularly.</p>
<h3>Why</h3><p>At 1, the controller checks whether it fetched any command in the interval. If so, there is no timeout, and a busy host can send fewer.</p>
<h3>Easily confused</h3><p>Do not wait until the last moment. The host should send at half the timeout, or, when relying on traffic, check at every quarter of it.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 346), §3.9.3.1 (p. 131), §3.9.4.1 (p. 132), Figure 90 (p. 133), §3.9.3.2 (p. 131)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/keep-alive.html#q-219">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-220" data-question="220" data-merged=""><h2><span class="qv-number">Q220</span>What does the host see after a Keep Alive timeout?</h2>
<h3>Answer</h3><p>The controller stops processing commands, sets CSTS.CFS and records Keep Alive Timeout Expired in Error Information. To the host, commands simply stop answering.</p>
<h3>Why</h3><p>It believes that the host is gone. Going on with old commands could be dangerous, so it stops.</p>
<h3>Easily confused</h3><p>This does not prove that the controller is broken. Recovery is the same as for any other CFS: reset it, then initialize it again.</p>
<p class="qv-source">Read from: Base 2.4 §3.9.5 (p. 134–135), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 366), §9.5 (p. 825–826), §9.6.1 (p. 826–827)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/keep-alive.html#q-220">Detailed explanation with figures (Chinese)</a></p>
</article>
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
