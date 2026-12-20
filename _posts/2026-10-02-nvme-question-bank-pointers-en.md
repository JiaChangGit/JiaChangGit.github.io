---
layout: post
title: "NVMe Self-Study Bank · PRP and SGL: telling the controller where the data is"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/pointers/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/pointers.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/pointers/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A command has no room for data, so it says where in memory the data is. There are two ways to write that. PRP works in memory pages and SGL in blocks of any length. This volume shows in figures how each one reaches the data, and what happens when it is written wrongly.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-276"><span class="qv-number">Q276</span>PRP2 is sometimes data and sometimes a list. How do you tell?</a></li>
<li><a href="#q-278"><span class="qv-number">Q278</span>How does a PRP List go on for large data, and which addresses must be aligned?</a></li>
<li><a href="#q-281"><span class="qv-number">Q281</span>How does an SGL string together data that is spread around?</a></li>
<li><a href="#q-283"><span class="qv-number">Q283</span>When is PRP used, and when may SGL be used?</a></li>
<li><a href="#q-354"><span class="qv-number">Q354</span>Where is metadata kept, and what changes when it is interleaved or separate?</a></li>
<li><a href="#q-280"><span class="qv-number">Q280</span>What error appears when the data address is wrong?</a></li>
</ol></nav>
<article class="qv-question" id="q-276" data-question="276" data-merged="277"><span class="qv-anchor" id="q-277"></span><h2><span class="qv-number">Q276 · Q277</span>PRP2 is sometimes data and sometimes a list. How do you tell?</h2>
<h3>Answer</h3><p>Count how often the data crosses a memory page boundary. With no crossing only PRP1 is used, with one crossing PRP2 is the second page, and with two or more it is the place of a PRP List.</p>
<h3>Why</h3><p>A command has room for two addresses, so short data is written directly and longer data through a list.</p>
<h3>Easily confused</h3><p>Crossings count, not length. The same length may cross one more page when it does not start at the top of a page.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b93">Figure 93</a> (p. 141–142), <a href="/nvme/figure-reference/command/en/#figure-b110">Figure 110–111</a> (p. 158), §4.3.1 (p. 159)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-276">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-278" data-question="278" data-merged="279"><span class="qv-anchor" id="q-279"></span><h2><span class="qv-number">Q278 · Q279</span>How does a PRP List go on for large data, and which addresses must be aligned?</h2>
<h3>Answer</h3><p>When one memory page of list is not enough, its last entry holds no data address but the place of the next list page, and so on page by page.</p>
<h3>Why</h3><p>Every entry has the same size, so the controller can jump to the one it needs without reading from the start, and may move later data first.</p>
<h3>Easily confused</h3><p>Only the first piece of data and the first list may start inside a page. All other PRPs point to the top of a page.</p>
<p class="qv-source">Read from: Base 2.4 §4.3.1 (p. 158), Figure 112–113 (p. 159), §4.3.1 (p. 159), <a href="/nvme/figure-reference/command/en/#figure-b111">Figure 111</a> (p. 158)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-278">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-281" data-question="281" data-merged=""><h2><span class="qv-number">Q281</span>How does an SGL string together data that is spread around?</h2>
<h3>Answer</h3><p>An SGL consists of descriptors, each with an address and a length. When one segment is not enough, its last descriptor points to the next segment.</p>
<h3>Why</h3><p>Two kinds point onward. Segment means that more follow, and Last Segment means that the next segment is the final one.</p>
<h3>Easily confused</h3><p>Last Segment speaks about the next segment, not about itself. The final segment may contain neither kind.</p>
<p class="qv-source">Read from: Base 2.4 Figure 125 (p. 166), Figure 117 (p. 161–162), <a href="/nvme/figure-reference/command/en/#figure-b121">Figure 121–122</a> (p. 163–164), Figure 120 (p. 163)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-281">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-283" data-question="283" data-merged=""><h2><span class="qv-number">Q283</span>When is PRP used, and when may SGL be used?</h2>
<h3>Answer</h3><p>Over PCIe, Admin commands always use PRP. I/O commands may choose, provided that the controller reports SGL support in SGLS, and each command then says in PSDT which one it uses.</p>
<h3>Why</h3><p>Each has its strength. PRP entries all have one size, which makes it easy to skip ahead. One SGL descriptor covers any length, which is shorter when the pieces are large and few.</p>
<h3>Easily confused</h3><p>Support for SGL does not mean support for every kind. Alignment, Bit Bucket and others have their own bits in SGLS.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b92">Figure 92</a> (p. 139–140), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 377–379), §4.3.2 (p. 160), §4.3.1 (p. 158)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-283">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-354" data-question="354" data-merged=""><h2><span class="qv-number">Q354</span>Where is metadata kept, and what changes when it is interleaved or separate?</h2>
<h3>Answer</h3><p>It depends on how the namespace was formatted. Metadata either follows the data of each LBA and travels with it, or sits in a separate buffer that MPTR in the command points to.</p>
<h3>Why</h3><p>What reaches the media is the same; the difference is the layout in host memory. Together needs one pointer, while separate keeps the data neatly aligned.</p>
<h3>Easily confused</h3><p>A command cannot choose for itself. Changing it takes a Format.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §2.1.6 (p. 22), <a href="/nvme/figure-reference/maintenance/en/#figure-n91">Figure 91</a> (p. 63), <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 86); Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b93">Figure 93</a> (p. 140–141)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-354">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-280" data-question="280" data-merged="282 284 285"><span class="qv-anchor" id="q-282"></span><span class="qv-anchor" id="q-284"></span><span class="qv-anchor" id="q-285"></span><h2><span class="qv-number">Q280 · Q282 · Q284 · Q285</span>What error appears when the data address is wrong?</h2>
<h3>Answer</h3><p>It depends on what is wrong. A bad format gives PRP Offset Invalid or one of the SGL status values. An address that cannot be accessed gives Data Transfer Error.</p>
<h3>Why</h3><p>The controller sees only whether the rules were followed and whether the address can be reached. It does not know where you meant the data to go.</p>
<h3>Easily confused</h3><p>The dangerous case is a legal address that is not the one you wanted. The command succeeds and the data lands elsewhere.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147–149), <a href="/nvme/figure-reference/command/en/#figure-b114">Figure 114</a> (p. 161), §4.3.2 (p. 160), <a href="/nvme/figure-reference/command/en/#figure-b111">Figure 111</a> (p. 158), <a href="/nvme/figure-reference/logs/en/#figure-b212">Figure 212</a> (p. 219)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/pointers.html#q-280">Detailed explanation with figures (Chinese)</a></p>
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
