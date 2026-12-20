---
layout: post
title: "NVMe Self-Study Bank · HMB, CMB and PMR: memory lent in both directions"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/memory/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/memory.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/memory/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Commands, data and queues usually live in host memory. NVMe adds three optional arrangements. One lets the controller borrow host memory, and the others let the host use memory on the controller. Each question here is told by one main figure, and the text follows its numbers.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-223"><span class="qv-number">Q223</span>HMB, CMB and PMR: whose memory is it, and who uses it?</a></li>
<li><a href="#q-224"><span class="qv-number">Q224</span>How does the host lend memory, and what if it does not match the request?</a></li>
<li><a href="#q-226"><span class="qv-number">Q226</span>When may the host take HMB back, and what about after a reset?</a></li>
<li><a href="#q-228"><span class="qv-number">Q228</span>Why place a queue or data in CMB, and what if it is placed wrongly?</a></li>
<li><a href="#q-231"><span class="qv-number">Q231</span>After a reset, are the settings and contents of CMB still there?</a></li>
<li><a href="#q-232"><span class="qv-number">Q232</span>When may PMR be read and written, and what if it is written too early?</a></li>
<li><a href="#q-235"><span class="qv-number">Q235</span>After a power loss, how do you know the data in PMR is really intact?</a></li>
</ol></nav>
<article class="qv-question" id="q-223" data-question="223" data-merged="236"><span class="qv-anchor" id="q-236"></span><h2><span class="qv-number">Q223 · Q236</span>HMB, CMB and PMR: whose memory is it, and who uses it?</h2>
<h3>Answer</h3><p>HMB is host memory lent to the controller for its own use. CMB and PMR are on the controller side and open to the host and its commands. The difference is that PMR keeps its contents without power.</p>
<h3>Why</h3><p>There are three because the problems differ. HMB helps a controller with little memory, CMB saves trips back and forth, and PMR offers memory that survives a power loss.</p>
<h3>Easily confused</h3><p>The first letter is the clue. H belongs to the host, C to the controller, and P means persistent.</p>
<p class="qv-source">Read from: Base 2.4 §8.2.4 (p. 744), §8.2.1 (p. 742), §8.2.5 (p. 745), <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 55–56), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 357)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-223">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-224" data-question="224" data-merged="225"><span class="qv-anchor" id="q-225"></span><h2><span class="qv-number">Q224 · Q225</span>How does the host lend memory, and what if it does not match the request?</h2>
<h3>Answer</h3><p>The host writes scattered pieces of memory into a list, an address and a length per entry, and hands over the place of that list with Set Features.</p>
<h3>Why</h3><p>HMPRE tells how much is wanted and HMMIN the least that is asked for. A list is used because the host may not find one unbroken area.</p>
<h3>Easily confused</h3><p>Pieces that are too small, or too many of them, need not cause a failure; the controller may simply leave them unused. A list with zero entries is what gets refused.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 357), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 362), Figure 546–551 (p. 517–518), §8.2.4 (p. 744), §5.2.30.2.3 (p. 515)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-224">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-226" data-question="226" data-merged="227"><span class="qv-anchor" id="q-227"></span><h2><span class="qv-number">Q226 · Q227</span>When may the host take HMB back, and what about after a reset?</h2>
<h3>Answer</h3><p>Send the Set Features that disables HMB and touch the memory only after its CQE arrives. Until then the controller may still be using it.</p>
<h3>Why</h3><p>The controller may keep data it needs there, so it fetches that data back before it answers.</p>
<h3>Easily confused</h3><p>After a reset HMB is no longer in effect and has to be provided again. If nothing in it was changed, setting MR to 1 tells the controller that it is the same memory.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.30.2.3 (p. 515), <a href="/nvme/figure-reference/features/en/#figure-b545">Figure 545</a> (p. 516), §8.2.4 (p. 744–745)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-226">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-228" data-question="228" data-merged="229 230"><span class="qv-anchor" id="q-229"></span><span class="qv-anchor" id="q-230"></span><h2><span class="qv-number">Q228 · Q229 · Q230</span>Why place a queue or data in CMB, and what if it is placed wrongly?</h2>
<h3>Answer</h3><p>It saves one trip across PCIe. With the SQ in CMB, the host writes commands right next to the controller, which no longer has to read them from host memory.</p>
<h3>Why</h3><p>CMBSZ tells what may go in, with separate bits for queues, for PRP Lists or SGLs, for read data and for write data. CMBLOC gives the place. Both show values only after CRE in CMBMSC is set.</p>
<h3>Easily confused</h3><p>When the rules are broken, the command concerned gets Invalid Use of Controller Memory Buffer.</p>
<p class="qv-source">Read from: Base 2.4 §8.2.1 (p. 742–743), Figure 48 (p. 68–69), Figure 47 (p. 67–68), Figure 52 (p. 70–71), §8.2.1 (p. 744)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-228">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-231" data-question="231" data-merged=""><h2><span class="qv-number">Q231</span>After a reset, are the settings and contents of CMB still there?</h2>
<h3>Answer</h3><p>Settings and contents have to be told apart. After a Controller Reset or an FLR the settings in CMBMSC remain, but the contents of CMB are undefined.</p>
<h3>Why</h3><p>The settings are kept for the sake of virtual machines. An older driver inside does not know this register, so a reset must not wipe it.</p>
<h3>Easily confused</h3><p>Old contents cannot be used after a reset. A queue placed there has to be initialized again, above all the Phase Tag of a CQ.</p>
<p class="qv-source">Read from: Base 2.4 §8.2.1 (p. 742), §8.2.1 (p. 743), Figure 52 (p. 70–71), §3.7.2 (p. 122–123)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-231">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-232" data-question="232" data-merged="233 234"><span class="qv-anchor" id="q-233"></span><span class="qv-anchor" id="q-234"></span><h2><span class="qv-number">Q232 · Q233 · Q234</span>When may PMR be read and written, and what if it is written too early?</h2>
<h3>Answer</h3><p>Set EN in PMRCTL to 1 and wait until NRDY in PMRSTS becomes 0 before reading or writing. Disabling goes the other way: clear EN, then wait for NRDY to become 1.</p>
<h3>Why</h3><p>The wait is there because the device needs time to bring back what it saved, or to save it when disabling.</p>
<h3>Easily confused</h3><p>Writing too early is the worst case. The PCIe write appears to succeed, yet nothing changes and no error is reported.</p>
<p class="qv-source">Read from: Base 2.4 Figure 59 (p. 74), Figure 60 (p. 75), Figure 58 (p. 73–74), §8.2.5 (p. 746)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-232">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-235" data-question="235" data-merged=""><h2><span class="qv-number">Q235</span>After a power loss, how do you know the data in PMR is really intact?</h2>
<h3>Answer</h3><p>Enable PMR again, wait until it is ready, then read HSTS in PMRSTS. It tells whether all is normal, the restore may be faulty, the region is read-only, or it has become unreliable.</p>
<h3>Why</h3><p>What the specification promises to keep is data written while PMR was ready. The last writes before the power loss, if not confirmed as saved, cannot be assumed to be there.</p>
<h3>Easily confused</h3><p>HSTS is always 0 while PMR is not ready, which looks like normal, so wait for readiness first.</p>
<p class="qv-source">Read from: Base 2.4 §8.2.5 (p. 745–746), Figure 60 (p. 75), Figure 58 (p. 74), §8.2.5 (p. 746)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-235">Detailed explanation with figures (Chinese)</a></p>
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
