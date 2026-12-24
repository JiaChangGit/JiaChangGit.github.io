---
layout: post
title: "NVMe Self-Study Bank · Media and ownership: which part holds the data"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/media/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/media.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/media/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">One device can be divided from several points of view, such as failure, wear or where data is written. Each question here covers one thing and keeps the names apart.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-268"><span class="qv-number">Q268</span>Are domain, Set, Group and Media Unit nested layers?</a></li>
<li><a href="#q-269"><span class="qv-number">Q269</span>What is a domain, and when does it matter?</a></li>
<li><a href="#q-270"><span class="qv-number">Q270</span>What is a Reclaim Unit, and why should the host know about it?</a></li>
<li><a href="#q-271"><span class="qv-number">Q271</span>How does a write say which pile it belongs to?</a></li>
<li><a href="#q-272"><span class="qv-number">Q272</span>A Media Unit is nearly worn out. Is the namespace on it lost?</a></li>
<li><a href="#q-274"><span class="qv-number">Q274</span>How does the host learn that the media is getting worse?</a></li>
<li><a href="#q-355"><span class="qv-number">Q355</span>Can one ask in advance which LBAs may become unreadable?</a></li>
<li><a href="#q-275"><span class="qv-number">Q275</span>Does the same number always mean the same thing?</a></li>
</ol></nav>
<article class="qv-question" id="q-268" data-question="268" data-merged=""><h2><span class="qv-number">Q268</span>Are domain, Set, Group and Media Unit nested layers?</h2>
<h3>Answer</h3><p>The first three are. A domain contains Endurance Groups, a Group contains NVM Sets, and namespaces are innermost.</p>
<h3>Why</h3><p>A Media Unit is another point of view. It is a physical part, such as a die, and answers which parts the logical groups really use.</p>
<h3>Easily confused</h3><p>A namespace is therefore not made of one Media Unit. It belongs to a Set, and that Set uses several Media Units.</p>
<p class="qv-source">Read from: Base 2.4 §3.8.1 (p. 125), Figure 87 (p. 127), §8.1.4.2 (p. 596)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-268">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-269" data-question="269" data-merged=""><h2><span class="qv-number">Q269</span>What is a domain, and when does it matter?</h2>
<h3>Answer</h3><p>A domain is the smallest unit that fails together. Its controllers and capacity share states such as power. An ordinary drive has one domain, and there is nothing to mind.</p>
<h3>Why</h3><p>With several domains, one may fail while the others go on working without seeing what is on its side.</p>
<h3>Easily confused</h3><p>Whether it matters is shown by the MDS bit in CTRATT, which is 1 only when there are several.</p>
<p class="qv-source">Read from: Base 2.4 §3.2.5.1 (p. 85–86), §3.2.5.4 (p. 88), Figure 351 (p. 397)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-269">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-270" data-question="270" data-merged=""><h2><span class="qv-number">Q270</span>What is a Reclaim Unit, and why should the host know about it?</h2>
<h3>Answer</h3><p>A Reclaim Unit is the piece the controller frees in one go. When the host writes data of similar lifetime into the same piece, the whole piece expires together and nothing useful has to be moved first.</p>
<h3>Why</h3><p>The feature is called Flexible Data Placement (FDP), and its purpose is to cut internal extra writes.</p>
<h3>Easily confused</h3><p>The host does not name the piece. It names a Reclaim Unit Handle, a pointer whose present target the controller chooses, and which moves on by itself when the piece is full.</p>
<p class="qv-source">Read from: Base 2.4 Figure 70 (p. 84–85), §8.1.12.1 (p. 647)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-270">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-271" data-question="271" data-merged=""><h2><span class="qv-number">Q271</span>How does a write say which pile it belongs to?</h2>
<h3>Answer</h3><p>Enable the Data Placement Directive first. Then attach a Placement Identifier to the write; it holds a Reclaim Group and a Placement Handle. Without one, Placement Handle 0 is used and the controller picks the Reclaim Group.</p>
<h3>Why</h3><p>A Placement Handle is a number private to the namespace. It is tied to a real Reclaim Unit Handle when the namespace is created.</p>
<h3>Easily confused</h3><p>A wrong number does not make the write fail. The controller picks a place itself and may leave an FDP event.</p>
<p class="qv-source">Read from: Base 2.4 Figure 730 (p. 649), §8.1.12.1 (p. 648); NVM Command Set 1.3 §4.1.6 (p. 110–111)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-271">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-272" data-question="272" data-merged="273"><span class="qv-anchor" id="q-273"></span><h2><span class="qv-number">Q272 · Q273</span>A Media Unit is nearly worn out. Is the namespace on it lost?</h2>
<h3>Answer</h3><p>That does not follow. Media Unit Status tells where each part belongs and how worn it is, not which namespace is affected.</p>
<h3>Why</h3><p>The data of a namespace is spread over many parts, and the controller replaces worn areas with spare ones, so the number of one part does not carry over to a namespace.</p>
<h3>Easily confused</h3><p>Whether a namespace is usable is shown by its own state or by the warnings of its Endurance Group.</p>
<p class="qv-source">Read from: Base 2.4 Figure 264 (p. 272–273), Figure 264 (p. 272–273)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-272">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-274" data-question="274" data-merged=""><h2><span class="qv-number">Q274</span>How does the host learn that the media is getting worse?</h2>
<h3>Answer</h3><p>Work from the wide view down. Problems of the whole controller appear in the Critical Warning of SMART, and those of one Group in the Endurance Group warnings. Both can trigger an event.</p>
<h3>Why</h3><p>A single Media Unit has no notice of its own. Its wear has to be read from time to time.</p>
<h3>Easily confused</h3><p>For what happened in the past, look at the Persistent Event Log, provided that the device supports and records such events.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221–222), <a href="/nvme/figure-reference/logs/en/#figure-b225">Figure 225</a> (p. 238), Figure 243 (p. 255)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-274">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-355" data-question="355" data-merged=""><h2><span class="qv-number">Q355</span>Can one ask in advance which LBAs may become unreadable?</h2>
<h3>Answer</h3><p>Yes, on a device that supports Get LBA Status. The controller lists ranges of LBAs that may be unrecoverable, and the host can rewrite them from another copy early.</p>
<h3>Why</h3><p>There are two ways to ask. One returns what the controller already knows and is quick. The other has it scan a range now, which is more complete but slow.</p>
<h3>Easily confused</h3><p>A listed LBA only may be unreadable, and one that is not listed is not guaranteed to be fine.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §5.2.1 (p. 119–120), Figure 138 (p. 114), §4.2.1.1.2 (p. 115–116)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-355">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-275" data-question="275" data-merged=""><h2><span class="qv-number">Q275</span>Does the same number always mean the same thing?</h2>
<h3>Answer</h3><p>First see over what range the number holds. NVMSETID and ENDGID are unique in the whole subsystem. Media Unit and Channel numbers are unique only within a domain.</p>
<h3>Why</h3><p>The range decides how to compare. With several domains, record the domain number as well.</p>
<h3>Easily confused</h3><p>NSID is special. Some devices let two controllers use one NSID for different private namespaces, so confirm with an identifier such as a UUID.</p>
<p class="qv-source">Read from: Base 2.4 §3.2.2 (p. 80), §3.2.3 (p. 82), §5.2.13.1.16 (p. 270–271), §3.2.1.6 (p. 79)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-275">Detailed explanation with figures (Chinese)</a></p>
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
