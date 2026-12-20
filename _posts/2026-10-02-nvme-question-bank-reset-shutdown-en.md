---
layout: post
title: "NVMe Self-Study Bank · Shutdown, power loss and after a reset"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/reset-shutdown/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/reset-shutdown.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/reset-shutdown/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Question 8 in the initialization volume explains how a reset and a shutdown differ. This volume starts from situations met at work: what to wait for before removing power, what to read after a sudden power loss, and whether half-finished work survives a reset.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-182"><span class="qv-number">Q182</span>Shutdown is coming and commands are still unfinished. What should the host do?</a></li>
<li><a href="#q-183"><span class="qv-number">Q183</span>After a shutdown is requested, when may power really be removed?</a></li>
<li><a href="#q-184"><span class="qv-number">Q184</span>How do a normal shutdown, an abrupt shutdown and a sudden power loss differ?</a></li>
<li><a href="#q-186"><span class="qv-number">Q186</span>The host shut down normally, so why did Unexpected Power Losses go up?</a></li>
<li><a href="#q-187"><span class="qv-number">Q187</span>After a sudden power loss, which records come first?</a></li>
<li><a href="#q-175"><span class="qv-number">Q175</span>The firmware version stayed the same after a reset. Does the kind of reset matter?</a></li>
<li><a href="#q-176"><span class="qv-number">Q176</span>A reset came halfway through some work. How do you tell what is still there?</a></li>
</ol></nav>
<article class="qv-question" id="q-182" data-question="182" data-merged="185"><span class="qv-anchor" id="q-185"></span><h2><span class="qv-number">Q182 · Q185</span>Shutdown is coming and commands are still unfinished. What should the host do?</h2>
<h3>Answer</h3><p>Stop sending new I/O, let the submitted commands finish, delete the I/O queues, request a normal shutdown through CC.SHN, and wait until CSTS.SHST reports completion.</p>
<h3>Why</h3><p>One way to see it: the controller settles best when no new work keeps arriving. So I/O is drained before the notification.</p>
<h3>Easily confused</h3><p>Not every command has to disappear. An AER waits for an event and does not end by itself, so finding some left when the shutdown completes is normal.</p>
<p class="qv-source">Read from: Base 2.4 §3.6.1 (p. 114), <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 61), <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 64–65), §3.6.1 (p. 115), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-182">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-183" data-question="183" data-merged=""><h2><span class="qv-number">Q183</span>After a shutdown is requested, when may power really be removed?</h2>
<h3>Answer</h3><p>When CSTS.SHST reports completion. If CAP.CPS says that the power scope covers several controllers, all of them must be ready.</p>
<h3>Why</h3><p>RTD3E is only a typical time, not a promise. The work may not be done when the time is up, so watch the status rather than the clock.</p>
<h3>Easily confused</h3><p>Being ready can also end. If the controller is enabled or reset after the shutdown, it has to be shut down again.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 64), Figure 85 (p. 113), <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 56), §3.6.1 (p. 115), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 342)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-183">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-184" data-question="184" data-merged=""><h2><span class="qv-number">Q184</span>How do a normal shutdown, an abrupt shutdown and a sudden power loss differ?</h2>
<h3>Answer</h3><p>A normal shutdown finishes the I/O first and then notifies. An abrupt one only stops new I/O and notifies at once. A sudden power loss gives no notice.</p>
<h3>Why</h3><p>What differs is the time the controller gets to prepare. In a normal shutdown the host waits for it; in an abrupt one the host may or may not wait.</p>
<h3>Easily confused</h3><p>An abrupt shutdown is not a failed one. If power is removed only after CSTS.SHST reports completion, the controller is just as ready.</p>
<p class="qv-source">Read from: Base 2.4 §3.6.1 (p. 114), <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 61), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 223)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-184">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-186" data-question="186" data-merged="308"><h2><span class="qv-number">Q186 · Q308</span>The host shut down normally, so why did Unexpected Power Losses go up?</h2>
<h3>Answer</h3><p>Because it looks at the moment power is lost. If CSTS.SHST is not &quot;complete&quot; at that point, UPL goes up by one, whichever shutdown was requested earlier.</p>
<h3>Why</h3><p>Two causes are common: power went while the shutdown was still in progress, or the controller was reset or enabled again after completion and before the power went.</p>
<h3>Easily confused</h3><p>A reset without a power loss does not raise UPL. The field used to be called Unsafe Shutdowns, and older documents may still use that name.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 223), <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 65), Figure 244 (p. 256)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-186">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-187" data-question="187" data-merged=""><h2><span class="qv-number">Q187</span>After a sudden power loss, which records come first?</h2>
<h3>Answer</h3><p>Read SMART and Persistent Event before running anything else. UPL tells whether this counted as an unexpected loss, and Persistent Event tells what happened around it.</p>
<h3>Why</h3><p>Unfinished commands get no CQE when power is lost, so the story has to come from records that survive. New tests add new records, so save these first.</p>
<h3>Easily confused</h3><p>An empty Error Information log does not mean that nothing went wrong. The specification recommends clearing it at a power cycle.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 223), Figure 241 (p. 253–254), Figure 243 (p. 255), §5.2.13.1.2 (p. 218)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-187">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-175" data-question="175" data-merged=""><h2><span class="qv-number">Q175</span>The firmware version stayed the same after a reset. Does the kind of reset matter?</h2>
<h3>Answer</h3><p>Yes. Some firmware is activated only by a Conventional Reset. A Controller Reset or an FLR then leaves the version as it was.</p>
<h3>Why</h3><p>All three stop commands and delete the I/O queues. They differ in depth. A Controller Reset comes from CC.EN alone and leaves the PCI registers; the other two are defined by PCIe and reset those registers as well.</p>
<h3>Easily confused</h3><p>Missing queues after a reset do not prove that the deepest kind was used.</p>
<p class="qv-source">Read from: Base 2.4 §3.11 (p. 136), §3.7.2 (p. 122–123), §3.7.2 (p. 123); PCIe Transport 1.4 §3.3 (p. 11)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-175">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-176" data-question="176" data-merged="180"><span class="qv-anchor" id="q-180"></span><h2><span class="qv-number">Q176 · Q180</span>A reset came halfway through some work. How do you tell what is still there?</h2>
<h3>Answer</h3><p>It depends on the kind of work. Ordinary commands and queues are gone. A sanitize and an extended self-test continue, a short self-test is aborted, and a half-downloaded firmware image is discarded.</p>
<h3>Why</h3><p>Commands belong to the session before the reset and vanish with it. For background work such as a sanitize, the specification requires it to carry on.</p>
<h3>Easily confused</h3><p>CSTS.RDY of 1 says only that commands can be processed, not that background work is done.</p>
<p class="qv-source">Read from: Base 2.4 §3.7.2 (p. 122), §8.1.27 (p. 712), §8.1.8 (p. 615), §8.1.8 (p. 616), §5.2.10 (p. 205)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reset-shutdown.html#q-176">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-174">Q174 → <a href="/nvme/question-bank/initialization/en/#q-008">Q8</a></li><li id="q-177">Q177 → <a href="/nvme/question-bank/initialization/en/#q-004">Q4</a></li><li id="q-178">Q178 → <a href="/nvme/question-bank/initialization/en/#q-009">Q9</a></li><li id="q-179">Q179 → <a href="/nvme/question-bank/recovery/en/#q-115">Q115</a></li><li id="q-181">Q181 → <a href="/nvme/question-bank/initialization/en/#q-006">Q6</a></li></ul></section>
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
