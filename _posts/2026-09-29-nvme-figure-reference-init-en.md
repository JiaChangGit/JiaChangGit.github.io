---
layout: post
title: "NVMe Figures and Situations · Initialization, Queues and PCIe"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/init/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Series and editions"><a href="/nvme/figure-reference/en/">Figure index</a><a href="/DOCS/nvme-quick-reference/init.html">Detailed edition (Chinese)</a><a href="/nvme/figure-reference/init/zh-tw/">中文重點版</a><a href="/nvme/question-bank/en/">Question bank</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe figures and situations · Key points</p><p class="qv-intro">A drive that does not come up, a doorbell written to the wrong place, an interrupt that never arrives: the clues are spread over register figures in two specifications. This volume practises telling which interface a figure belongs to before reading its fields.</p><p class="qv-note">Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="exercises" aria-label="Situations in this volume"><ol>
<li><a href="#exercise-init-01"><span class="qv-number">Situation 1</span>The PCIe device is visible, so why can I/O not start yet?</a></li>
<li><a href="#exercise-init-02"><span class="qv-number">Situation 2</span>Which figures are needed to find one queue&#x27;s doorbell?</a></li>
<li><a href="#exercise-init-03"><span class="qv-number">Situation 3</span>CSTS.RDY is 1, so why is the media not necessarily ready?</a></li>
<li><a href="#exercise-init-04"><span class="qv-number">Situation 4</span>The device supports four lanes. Why is it running on two?</a></li>
<li><a href="#exercise-init-05"><span class="qv-number">Situation 5</span>The command has completed, so why is there no interrupt?</a></li>
<li><a href="#exercise-init-06"><span class="qv-number">Situation 6</span>The trace says AER. Is it a PCIe error or an NVMe event?</a></li>
<li><a href="#figure-index"><span class="qv-number">Lookup</span>Other figures of this volume</a></li>
</ol></nav>
<article class="qv-question" id="exercise-init-01" data-situation="init-01"><span class="qv-anchor" id="figure-p12"></span><span class="qv-anchor" id="figure-p20"></span><span class="qv-anchor" id="figure-b36"></span><span class="qv-anchor" id="figure-b41"></span><span class="qv-anchor" id="figure-b42"></span><h2><span class="qv-number">Situation 1</span>The PCIe device is visible, so why can I/O not start yet?</h2>
<h3>Answer</h3><p>Seeing the device proves only that its configuration space can be read. Memory access, the controller and the queues still have to be set up.</p>
<h3>Where to look</h3><p>Go through three layers in order: PCIe CMD and the BARs, then NVMe CAP, CC and CSTS, then an Identify reply. Until one layer is right, the next cannot be trusted.</p>
<h3>Easily misread</h3><p>PCIe CMD and NVMe CC both enable something, but they are different switches.</p>
<p class="qv-source">Figures: PCIe Transport 1.4 Figure 12 (p. 17), Figure 20 (p. 19); Base 2.4 Figure 36 (p. 55–58), Figure 41 (p. 63), Figure 42 (p. 65)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-01">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-init-02" data-situation="init-02"><span class="qv-anchor" id="figure-p21"></span><span class="qv-anchor" id="figure-p5"></span><span class="qv-anchor" id="figure-p6"></span><h2><span class="qv-number">Situation 2</span>Which figures are needed to find one queue&#x27;s doorbell?</h2>
<h3>Answer</h3><p>Three things are needed: the start from the BARs, the spacing from CAP.DSTRD and the queue&#x27;s number. Without one of them the address is a guess.</p>
<h3>Where to look</h3><p>The BARs are in Figures 20 and 21 of the PCIe Transport, the spacing in Base Figure 36, and the arrangement in Figures 5 and 6 of the PCIe Transport.</p>
<h3>Easily misread</h3><p>The y in the titles of Figures 5 and 6 is the queue&#x27;s number, not an entry inside the queue.</p>
<p class="qv-source">Figures: PCIe Transport 1.4 <a href="#figure-p20">Figure 20</a> (p. 19), Figure 21 (p. 19), Figure 5 (p. 10), Figure 6 (p. 11); Base 2.4 <a href="#figure-b36">Figure 36</a> (p. 57)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-02">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-init-03" data-situation="init-03"><span class="qv-anchor" id="figure-b57"></span><h2><span class="qv-number">Situation 3</span>CSTS.RDY is 1, so why is the media not necessarily ready?</h2>
<h3>Answer</h3><p>It depends on the mode chosen in CC.CRIME. In the mode that does not wait for media, RDY=1 means only that commands without media access can run.</p>
<h3>Where to look</h3><p>Read CRIME in CC first, then RDY in CSTS, and the two waiting times in CRTO. Whether one namespace is ready is in NRDY of Identify.</p>
<h3>Easily misread</h3><p>CFS=0 says only that there is no fatal error. It does not prove that the media is ready.</p>
<p class="qv-source">Figures: Base 2.4 <a href="#figure-b41">Figure 41</a> (p. 60–63), <a href="#figure-b42">Figure 42</a> (p. 65), Figure 57 (p. 73), <a href="/nvme/figure-reference/identify/en/#figure-b346">Figure 346</a> (p. 394)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-03">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-init-04" data-situation="init-04"><span class="qv-anchor" id="figure-p55"></span><h2><span class="qv-number">Situation 4</span>The device supports four lanes. Why is it running on two?</h2>
<h3>Answer</h3><p>What is supported and what is in use are two different tables. The present width and speed are in PCI Express Link Status.</p>
<h3>Where to look</h3><p>In Figure 55 of the PCIe Transport, NLW is the present width and CLS the present speed. The limits are in Link Capabilities.</p>
<h3>Easily misread</h3><p>These fields describe the state, not its cause. The slot, the board or the upstream port may be the limit.</p>
<p class="qv-source">Figures: PCIe Transport 1.4 §3.8.5.6 (p. 28–29), Figure 55 (p. 29), Figure 55 (p. 29)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-04">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-init-05" data-situation="init-05"><span class="qv-anchor" id="figure-p44"></span><span class="qv-anchor" id="figure-p45"></span><span class="qv-anchor" id="figure-p46"></span><h2><span class="qv-number">Situation 5</span>The command has completed, so why is there no interrupt?</h2>
<h3>Answer</h3><p>Completion and notification are two things. A CQE in memory means that the command is done. A missing interrupt is a matter of the MSI-X settings.</p>
<h3>Where to look</h3><p>The order is: which vector the CQ uses, the function-wide switches in Figure 44, the mask of that vector in the table, and then the pending bits in the PBA.</p>
<h3>Easily misread</h3><p>Clearing the function mask does not clear the masks of the single vectors.</p>
<p class="qv-source">Figures: PCIe Transport 1.4 Figure 44 (p. 24–25), Figure 45 (p. 25), Figure 46 (p. 25); Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b543">Figure 543</a> (p. 515)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-05">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-init-06" data-situation="init-06"><span class="qv-anchor" id="figure-p60"></span><span class="qv-anchor" id="figure-p63"></span><h2><span class="qv-number">Situation 6</span>The trace says AER. Is it a PCIe error or an NVMe event?</h2>
<h3>Answer</h3><p>It may be either, since the abbreviation is the same. In PCIe, AER is a set of error registers. In NVMe, it is a command that waits for an event.</p>
<h3>Where to look</h3><p>See where the data comes from. Figures 60 and 63 of the PCIe Transport hold status bits, while a CQE in the Base specification carries a command identifier.</p>
<h3>Easily misread</h3><p>A PCIe status bit stays at 1 until it is cleared. Reading 1 twice does not mean that it happened twice.</p>
<p class="qv-source">Figures: PCIe Transport 1.4 Figure 60 (p. 31–32), Figure 63 (p. 33); Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b99">Figure 99</a> (p. 145), §5.2.2 (p. 183–190)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/init.html#exercise-init-06">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>Other figures of this volume</h2><p>The situations above do not open these, but they are often looked up.</p><ul class="qv-figures"><li id="figure-b34"><span class="qv-number">Base 2.4 Figure 34</span> Memory-Based Property Definition<br>The overview of the memory map: where each property is, how large it is and where the doorbells begin. Start here when lost. (p. 54)</li><li id="figure-b43"><span class="qv-number">Base 2.4 Figure 43</span> Offset 20h: NSSR – NVM Subsystem Reset<br>Shows which value triggers an NVM subsystem reset. It always reads as 0, so it cannot confirm an earlier write. (p. 66)</li><li id="figure-b44"><span class="qv-number">Base 2.4 Figure 44</span> Offset 24h: AQA – Admin Queue Attributes<br>The two sizes of the Admin queue. Both have to be set. Enabling with 0 in either has an undefined result. (p. 66)</li><li id="figure-b45"><span class="qv-number">Base 2.4 Figure 45</span> Offset 28h: ASQ – Admin Submission Queue Base Address<br>Where the Admin SQ lies in host memory. Check the alignment, which depends on the page size chosen in CC. (p. 66)</li><li id="figure-b46"><span class="qv-number">Base 2.4 Figure 46</span> Offset 30h: ACQ – Admin Completion Queue Base Address<br>Where the Admin CQ lies. The text also says that it always uses the first interrupt vector. (p. 67)</li></ul></section>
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
