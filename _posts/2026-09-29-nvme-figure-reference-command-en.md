---
layout: post
title: "NVMe Figures and Situations · Commands, Data Pointers and Completion Status"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/command/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Series and editions"><a href="/nvme/figure-reference/en/">Figure index</a><a href="/DOCS/nvme-quick-reference/command.html">Detailed edition (Chinese)</a><a href="/nvme/figure-reference/command/zh-tw/">中文重點版</a><a href="/nvme/question-bank/en/">Question bank</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe figures and situations · Key points</p><p class="qv-intro">When a command goes wrong, what you have is usually one SQE and one CQE. This volume practises matching them to the right figures: first which command it is, then which status table applies, and only then the fields and addresses.</p><p class="qv-note">Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="exercises" aria-label="Situations in this volume"><ol>
<li><a href="#exercise-command-01"><span class="qv-number">Situation 1</span>The same CID appears twice. Did a command complete twice?</a></li>
<li><a href="#exercise-command-02"><span class="qv-number">Situation 2</span>Invalid Field in Command: which field was wrong?</a></li>
<li><a href="#exercise-command-03"><span class="qv-number">Situation 3</span>Does PRP2 point to data or to a list?</a></li>
<li><a href="#exercise-command-04"><span class="qv-number">Situation 4</span>The SGL addresses are right. Why is the length wrong?</a></li>
<li><a href="#exercise-command-05"><span class="qv-number">Situation 5</span>Reading a log in parts: where are the length and the start?</a></li>
<li><a href="#exercise-command-06"><span class="qv-number">Situation 6</span>The effects log says a command changes namespaces. Did it just do so?</a></li>
<li><a href="#figure-index"><span class="qv-number">Lookup</span>Other figures of this volume</a></li>
</ol></nav>
<article class="qv-question" id="exercise-command-01" data-situation="command-01"><span class="qv-anchor" id="figure-b99"></span><span class="qv-anchor" id="figure-b98"></span><span class="qv-anchor" id="figure-b92"></span><span class="qv-anchor" id="figure-b97"></span><h2><span class="qv-number">Situation 1</span>The same CID appears twice. Did a command complete twice?</h2>
<h3>Answer</h3><p>Not necessarily. A CID must be unique only within one SQ, so SQID and CID together identify a command.</p>
<h3>Where to look</h3><p>Check the Phase Tag in the CQE first to see that the entry is new. Then read SQID and CID from the same CQE and go back to the SQE.</p>
<h3>Easily misread</h3><p>An entry with the wrong Phase Tag is left over from the last round and is not a new completion.</p>
<p class="qv-source">Figures: Base 2.4 Figure 99 (p. 145), Figure 98 (p. 144), Figure 99 (p. 145), Figure 92 (p. 139–140), Figure 97 (p. 144)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-01">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-command-02" data-situation="command-02"><span class="qv-anchor" id="figure-b101"></span><span class="qv-anchor" id="figure-b102"></span><span class="qv-anchor" id="figure-b103"></span><span class="qv-anchor" id="figure-b93"></span><h2><span class="qv-number">Situation 2</span>Invalid Field in Command: which field was wrong?</h2>
<h3>Answer</h3><p>The CQE says only that some field is wrong. The place is in Parameter Error Location of the Error Information log.</p>
<h3>Where to look</h3><p>Use Figures 101 and 102 to settle the kind of error, find the entry with the same SQID and CID in Figure 212, read its byte and bit, and go back to the SQE.</p>
<h3>Easily misread</h3><p>What you find is a position, not an answer. Which field lies there depends on the format of that command.</p>
<p class="qv-source">Figures: Base 2.4 Figure 101 (p. 145–146), Figure 102 (p. 146), Figure 103 (p. 147), <a href="/nvme/figure-reference/logs/en/#figure-b212">Figure 212</a> (p. 218–219), Figure 93 (p. 140–142)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-02">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-command-03" data-situation="command-03"><span class="qv-anchor" id="figure-b111"></span><span class="qv-anchor" id="figure-b113"></span><h2><span class="qv-number">Situation 3</span>Does PRP2 point to data or to a list?</h2>
<h3>Answer</h3><p>Count the memory pages the transfer touches. Up to two pages, PRP2 points straight at the data in the second page. Beyond that it points at a list.</p>
<h3>Where to look</h3><p>The page size is MPS in Figure 41, the start inside the first page is the offset of PRP1 in Figure 111, and the list is drawn in Figure 113.</p>
<h3>Easily misread</h3><p>No field in the SQE says which kind PRP2 is. It follows from the number of pages.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 61), Figure 111 (p. 158), <a href="#figure-b93">Figure 93</a> (p. 141–142), Figure 113 (p. 159)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-03">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-command-04" data-situation="command-04"><span class="qv-anchor" id="figure-b116"></span><span class="qv-anchor" id="figure-b119"></span><span class="qv-anchor" id="figure-b121"></span><span class="qv-anchor" id="figure-b114"></span><h2><span class="qv-number">Situation 4</span>The SGL addresses are right. Why is the length wrong?</h2>
<h3>Answer</h3><p>An address says where the data goes, and a length says how much fits. The lengths of all Data Blocks together must suit the command.</p>
<h3>Where to look</h3><p>Read the kind of descriptor in Figure 116, then the length of each Data Block in Figure 119. The length of a Segment in Figure 121 is the size of the list itself and must not be added.</p>
<h3>Easily misread</h3><p>Adding the size of the list hides the missing data.</p>
<p class="qv-source">Figures: Base 2.4 Figure 116 (p. 161), Figure 119 (p. 162–163), Figure 121 (p. 163), Figure 114 (p. 161)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-04">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-command-05" data-situation="command-05"><h2><span class="qv-number">Situation 5</span>Reading a log in parts: where are the length and the start?</h2>
<h3>Answer</h3><p>The length is split over two Dwords, and the start uses two more, so three figures belong together.</p>
<h3>Where to look</h3><p>The low half of the length is in Figure 204 and the high half in Figure 205. The start is the Log Page Offset, and OT in Figure 208 says whether it is a position or an index.</p>
<h3>Easily misread</h3><p>The length counts Dwords and starts from 0. Some logs have rules of their own.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b204">Figure 204</a> (p. 213), <a href="/nvme/figure-reference/logs/en/#figure-b205">Figure 205</a> (p. 214), <a href="/nvme/figure-reference/logs/en/#figure-b208">Figure 208</a> (p. 214–215), <a href="/nvme/figure-reference/logs/en/#figure-b232">Figure 232</a> (p. 246)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-05">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-command-06" data-situation="command-06"><h2><span class="qv-number">Situation 6</span>The effects log says a command changes namespaces. Did it just do so?</h2>
<h3>Answer</h3><p>No. The log describes what a kind of command may affect, not what has just happened.</p>
<h3>Where to look</h3><p>Capability is in CSUPP and NIC of Figure 217. Whether anything changed is told by the status of that one command and by a fresh Identify list.</p>
<h3>Easily misread</h3><p>Adding one namespace whenever NIC is set goes wrong for deletions and for failed commands.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 229), <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 229), <a href="/nvme/figure-reference/identify/en/#figure-b336">Figure 336</a> (p. 338–339), <a href="#figure-b101">Figure 101</a> (p. 146)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/command.html#exercise-command-06">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>Other figures of this volume</h2><p>The situations above do not open these, but they are often looked up.</p><ul class="qv-figures"><li id="figure-b104"><span class="qv-number">Base 2.4 Figure 104</span> Status Code – Command Specific Status Values<br>Errors that belong to one command. The same code may mean something else for another command, so settle the command first. (p. 151–152)</li><li id="figure-b107"><span class="qv-number">Base 2.4 Figure 107</span> Status Code – Media and Data Integrity Error Values<br>Media and data integrity errors: data that cannot be read or written, and failed protection checks. (p. 154–155)</li><li id="figure-b110"><span class="qv-number">Base 2.4 Figure 110</span> PRP Entry Layout<br>How a PRP splits into a page address and an offset. The border depends on the page size chosen in CC.MPS. (p. 158)</li><li id="figure-b122"><span class="qv-number">Base 2.4 Figure 122</span> SGL Last Segment descriptor<br>The descriptor of the last segment. It still points at a list, not at data. (p. 164)</li><li id="figure-n18"><span class="qv-number">NVM Command Set 1.3 Figure 18</span> Status Code – Generic Command Status Values<br>Generic errors added by the NVM Command Set, such as an LBA out of range or exceeded capacity. (p. 25)</li><li id="figure-n19"><span class="qv-number">NVM Command Set 1.3 Figure 19</span> Status Code – Command Specific Status Values<br>Command-specific errors of the NVM Command Set. Most limits of Copy are here. (p. 25)</li><li id="figure-n20"><span class="qv-number">NVM Command Set 1.3 Figure 20</span> Status Code – Media and Data Integrity Error Values<br>Media errors added by the NVM Command Set: a failed Compare, and reading blocks that are deallocated or were never written. (p. 26)</li></ul></section>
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
