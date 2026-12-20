---
layout: post
title: "NVMe Figures and Situations · Features, Power, Performance and Resources"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/features/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Series and editions"><a href="/nvme/figure-reference/en/">Figure index</a><a href="/DOCS/nvme-quick-reference/features.html">Detailed edition (Chinese)</a><a href="/nvme/figure-reference/features/zh-tw/">中文重點版</a><a href="/nvme/question-bank/en/">Question bank</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe figures and situations · Key points</p><p class="qv-intro">One feature can be read in four ways, and what was requested, what was granted and what really happened may differ. This volume practises telling a capability, a request, a present setting and an actual result apart.</p><p class="qv-note">Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="exercises" aria-label="Situations in this volume"><ol>
<li><a href="#exercise-features-01"><span class="qv-number">Situation 1</span>Get Features succeeded. Why is the number not the present setting?</a></li>
<li><a href="#exercise-features-02"><span class="qv-number">Situation 2</span>Why does the number of queues granted differ from the number requested?</a></li>
<li><a href="#exercise-features-03"><span class="qv-number">Situation 3</span>The autonomous power table has several rows. How is the order read?</a></li>
<li><a href="#exercise-features-04"><span class="qv-number">Situation 4</span>It is hotter and slower. Is thermal management the cause?</a></li>
<li><a href="#exercise-features-05"><span class="qv-number">Situation 5</span>The HMB address is unchanged. Is it the same memory being returned?</a></li>
<li><a href="#exercise-features-06"><span class="qv-number">Situation 6</span>The weights are set. Why does IOPS not follow the ratio?</a></li>
<li><a href="#figure-index"><span class="qv-number">Lookup</span>Other figures of this volume</a></li>
</ol></nav>
<article class="qv-question" id="exercise-features-01" data-situation="features-01"><span class="qv-anchor" id="figure-b198"></span><span class="qv-anchor" id="figure-b201"></span><span class="qv-anchor" id="figure-b466"></span><h2><span class="qv-number">Situation 1</span>Get Features succeeded. Why is the number not the present setting?</h2>
<h3>Answer</h3><p>Because the present setting was not what was asked for. SEL chooses the present, default or saved value, or how the feature may be changed.</p>
<h3>Where to look</h3><p>Look at SEL in Figure 198. When it asks for the capabilities, the result is read with Figure 201 and not with the field table of the feature.</p>
<h3>Easily misread</h3><p>A record that keeps the number but not SEL cannot be interpreted later.</p>
<p class="qv-source">Figures: Base 2.4 Figure 198 (p. 210), Figure 198 (p. 210), Figure 201 (p. 212), Figure 466 (p. 457–459)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-01">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-features-02" data-situation="features-02"><span class="qv-anchor" id="figure-b472"></span><span class="qv-anchor" id="figure-b473"></span><h2><span class="qv-number">Situation 2</span>Why does the number of queues granted differ from the number requested?</h2>
<h3>Answer</h3><p>The command carries a request, and the completion carries what was allocated. The controller may grant fewer or more.</p>
<h3>Where to look</h3><p>The request is Dword 11 in Figure 472, the result Dword 0 of the CQE in Figure 473. SQs and CQs are counted separately, and both count from 0.</p>
<h3>Easily misread</h3><p>An allocation does not mean that the queues already exist.</p>
<p class="qv-source">Figures: Base 2.4 Figure 472 (p. 465), Figure 473 (p. 466), <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 55–58)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-02">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-features-03" data-situation="features-03"><span class="qv-anchor" id="figure-b475"></span><span class="qv-anchor" id="figure-b477"></span><span class="qv-anchor" id="figure-b340"></span><span class="qv-anchor" id="figure-b468"></span><h2><span class="qv-number">Situation 3</span>The autonomous power table has several rows. How is the order read?</h2>
<h3>Answer</h3><p>The position of a row is the present state, and its content says how long to idle and which state comes next. Start at the row of the present state and follow the chain.</p>
<h3>Where to look</h3><p>The row format is ITPT and ITPS in Figure 477. Whether the function is on is APSTE in Figure 475.</p>
<h3>Easily misread</h3><p>The idle time starts again after each change of state. The rows do not all count down together.</p>
<p class="qv-source">Figures: Base 2.4 Figure 475 (p. 468), Figure 477 (p. 469), Figure 477 (p. 469), Figure 340 (p. 386), Figure 468 (p. 461)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-03">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-features-04" data-situation="features-04"><span class="qv-anchor" id="figure-b482"></span><h2><span class="qv-number">Situation 4</span>It is hotter and slower. Is thermal management the cause?</h2>
<h3>Answer</h3><p>Not yet. The question is whether thermal management really took effect, and the evidence is the transition counts and times in SMART, not the temperature.</p>
<h3>Where to look</h3><p>The thresholds are TMT1 and TMT2 in Figure 482, the present temperature and the counts are in Figure 213, and support is HCTMA in Identify.</p>
<h3>Easily misread</h3><p>A higher count proves that it acted in that period, not that it caused the whole slowdown.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 359–360), Figure 482 (p. 472), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221–225)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-04">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-features-05" data-situation="features-05"><span class="qv-anchor" id="figure-b545"></span><h2><span class="qv-number">Situation 5</span>The HMB address is unchanged. Is it the same memory being returned?</h2>
<h3>Answer</h3><p>No. MR says that it is the same memory as before and that its content has not been touched. Once the content has been cleared or changed, the claim is false.</p>
<h3>Where to look</h3><p>In Figure 545, EHM says whether to enable the buffer, and MR whether this is the memory used before.</p>
<h3>Easily misread</h3><p>If the content has changed, treat it as a new buffer and leave MR clear.</p>
<p class="qv-source">Figures: Base 2.4 Figure 545 (p. 517), Figure 545 (p. 517), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 357)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-05">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-features-06" data-situation="features-06"><span class="qv-anchor" id="figure-b467"></span><h2><span class="qv-number">Situation 6</span>The weights are set. Why does IOPS not follow the ratio?</h2>
<h3>Answer</h3><p>A weight shares out the chances to fetch commands, not the speed of finishing them. With different sizes and mixes, equal chances give different IOPS.</p>
<h3>Where to look</h3><p>See whether AMS in Figure 41 selects weighted arbitration, then HPW, MPW, LPW and AB in Figure 467, and finally the priority of each SQ.</p>
<h3>Easily misread</h3><p>A turn is wasted when the SQ has no command waiting.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 58), <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 61), Figure 467 (p. 460), Figure 467 (p. 460)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/features.html#exercise-features-06">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>Other figures of this volume</h2><p>The situations above do not open these, but they are often looked up.</p><ul class="qv-figures"><li id="figure-b464"><span class="qv-number">Base 2.4 Figure 464</span> Set Features – Command Dword 10<br>The common part of Set Features: FID names the feature, and SV asks for the value to be saved. (p. 457)</li><li id="figure-b294"><span class="qv-number">Base 2.4 Figure 294</span> FDP Configuration Descriptor<br>One FDP configuration: how many groups and handles it has and how large a Reclaim Unit is. (p. 293–295)</li><li id="figure-n21"><span class="qv-number">NVM Command Set 1.3 Figure 21</span> Reclaim Unit Handle Status Descriptor<br>How much can still be written through one Reclaim Unit Handle, and roughly for how long. (p. 26)</li><li id="figure-b471"><span class="qv-number">Base 2.4 Figure 471</span> Volatile Write Cache – Command Dword 11<br>Whether the volatile write cache is enabled now. <a href="/nvme/figure-reference/io/en/#exercise-io-04">Situation 4 of “I/O Commands and Data Integrity”</a> reads it together with FUA and Flush. (p. 464–465)</li><li id="figure-b543"><span class="qv-number">Base 2.4 Figure 543</span> Interrupt Coalescing – Command Dword 11<br>The two conditions for coalescing interrupts: how many entries and how long to wait. See <a href="/nvme/figure-reference/init/en/#exercise-init-05">Situation 5 of “Initialization, Queues and PCIe”</a> for a missing interrupt. (p. 515)</li></ul></section>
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
