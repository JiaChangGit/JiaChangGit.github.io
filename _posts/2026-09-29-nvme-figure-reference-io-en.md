---
layout: post
title: "NVMe Figures and Situations · I/O Commands and Data Integrity"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/io/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Series and editions"><a href="/nvme/figure-reference/en/">Figure index</a><a href="/DOCS/nvme-quick-reference/io.html">Detailed edition (Chinese)</a><a href="/nvme/figure-reference/io/zh-tw/">中文重點版</a><a href="/nvme/question-bank/en/">Question bank</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe figures and situations · Key points</p><p class="qv-intro">A successful write, one that survives a power loss, one that is never half done and one that is not corrupted are four different things, described in different figures. This volume practises matching each question to its figure.</p><p class="qv-note">Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="exercises" aria-label="Situations in this volume"><ol>
<li><a href="#exercise-io-01"><span class="qv-number">Situation 1</span>AWUN looks large enough. Is a write also safe from being torn by a power loss?</a></li>
<li><a href="#exercise-io-02"><span class="qv-number">Situation 2</span>NAWUPF is 0. Does it mean no promise at all for a power loss?</a></li>
<li><a href="#exercise-io-03"><span class="qv-number">Situation 3</span>Two writes have the same length. Why is only one promised to be atomic?</a></li>
<li><a href="#exercise-io-04"><span class="qv-number">Situation 4</span>A write succeeded. How can one confirm that it survives a power loss?</a></li>
<li><a href="#exercise-io-05"><span class="qv-number">Situation 5</span>Both writes use FUA. Why must the host still order them?</a></li>
<li><a href="#exercise-io-06"><span class="qv-number">Situation 6</span>With PRACT set, does the host still supply metadata?</a></li>
<li><a href="#exercise-io-07"><span class="qv-number">Situation 7</span>After a deallocate the data is not 0. Did it fail?</a></li>
<li><a href="#figure-index"><span class="qv-number">Lookup</span>Other figures of this volume</a></li>
</ol></nav>
<article class="qv-question" id="exercise-io-01" data-situation="io-01"><span class="qv-anchor" id="figure-n4"></span><span class="qv-anchor" id="figure-n71"></span><h2><span class="qv-number">Situation 1</span>AWUN looks large enough. Is a write also safe from being torn by a power loss?</h2>
<h3>Answer</h3><p>That does not follow. AWUN is the promise in normal operation. The promise for a power loss is another field, AWUPF, which is usually smaller.</p>
<h3>Where to look</h3><p>Figure 4 of the NVM Command Set explains both. Look for the namespace&#x27;s own values in Figure 123 first and use the controller&#x27;s only without them.</p>
<h3>Easily misread</h3><p>Exceeding AWUPF does not mean that the write will be torn. It means that nothing is promised.</p>
<p class="qv-source">Figures: NVM Command Set 1.3 Figure 4 (p. 15–16), <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 85), Figure 71 (p. 54); Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 374)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-01">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-io-02" data-situation="io-02"><h2><span class="qv-number">Situation 2</span>NAWUPF is 0. Does it mean no promise at all for a power loss?</h2>
<h3>Answer</h3><p>No. A 0 in this namespace field means that nothing special is set and the controller&#x27;s AWUPF applies.</p>
<h3>Where to look</h3><p>See NSABP in Figure 123 to learn whether the namespace fields are valid, then NAWUPF. If it is 0, go back to AWUPF of Identify Controller.</p>
<h3>Easily misread</h3><p>A 0 in the controller&#x27;s AWUPF means something else. It counts from 0, so 0 is one LBA.</p>
<p class="qv-source">Figures: NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 85), <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 88), <a href="#figure-n4">Figure 4</a> (p. 15–16); Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 374)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-02">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-io-03" data-situation="io-03"><span class="qv-anchor" id="figure-n8"></span><h2><span class="qv-number">Situation 3</span>Two writes have the same length. Why is only one promised to be atomic?</h2>
<h3>Answer</h3><p>The other one crosses a boundary. Some namespaces have a line at fixed distances, and a write that crosses it is not promised to be one unit.</p>
<h3>Where to look</h3><p>Its size and start are in NABSN, NABSPF and NABO of Figure 123, and Figure 8 shows which writes cross it.</p>
<h3>Easily misread</h3><p>Compare the start as well as the length.</p>
<p class="qv-source">Figures: NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 88–89), Figure 8 (p. 19), <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 85), <a href="#figure-n4">Figure 4</a> (p. 15–16)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-03">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-io-04" data-situation="io-04"><h2><span class="qv-number">Situation 4</span>A write succeeded. How can one confirm that it survives a power loss?</h2>
<h3>Answer</h3><p>See whether a volatile write cache is enabled. If so, look for FUA on the write itself or for a later Flush that succeeded.</p>
<h3>Where to look</h3><p>Capability is VWC in Identify, the present setting is WCE in Figure 471, and FUA is in Figure 71.</p>
<h3>Easily misread</h3><p>A successful CQE does not say whether the data is in the cache or on the media. Either is possible.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 374), <a href="/nvme/figure-reference/features/en/#figure-b471">Figure 471</a> (p. 465), <a href="/nvme/figure-reference/identify/en/#figure-b346">Figure 346</a> (p. 391), §7.2 (p. 567); NVM Command Set 1.3 <a href="#figure-n71">Figure 71</a> (p. 54)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-04">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-io-05" data-situation="io-05"><h2><span class="qv-number">Situation 5</span>Both writes use FUA. Why must the host still order them?</h2>
<h3>Answer</h3><p>FUA concerns one command only: it must reach the media before it completes. It sets no order between two commands, and neither does their place in the SQ.</p>
<h3>Where to look</h3><p>The meaning of FUA is in Figure 71, and the ordering rule in §2.1.2 of the NVM Command Set.</p>
<h3>Easily misread</h3><p>To have data saved before its index, submit the data, wait for success and then submit the index.</p>
<p class="qv-source">Figures: NVM Command Set 1.3 <a href="#figure-n71">Figure 71</a> (p. 54), §2.1.2 (p. 14), <a href="#figure-n4">Figure 4</a> (p. 15–16)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-05">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-io-06" data-situation="io-06"><span class="qv-anchor" id="figure-n174"></span><span class="qv-anchor" id="figure-n175"></span><span class="qv-anchor" id="figure-n154"></span><h2><span class="qv-number">Situation 6</span>With PRACT set, does the host still supply metadata?</h2>
<h3>Answer</h3><p>It depends on the size of the metadata. If it equals the protection information, the controller creates it and the host sends none. If it is larger, the host still sends all of it.</p>
<h3>Where to look</h3><p>The size is MS in Figure 125. Writing is drawn in Figure 174 and reading in Figure 175.</p>
<h3>Easily misread</h3><p>PRACT says who handles the protection information. It is not a switch for sending a little less metadata.</p>
<p class="qv-source">Figures: NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/en/#figure-n125">Figure 125</a> (p. 94), <a href="/nvme/figure-reference/identify/en/#figure-n128">Figure 128</a> (p. 102), Figure 174 (p. 143), Figure 175 (p. 145), Figure 154 (p. 130)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-06">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-io-07" data-situation="io-07"><span class="qv-anchor" id="figure-n47"></span><h2><span class="qv-number">Situation 7</span>After a deallocate the data is not 0. Did it fail?</h2>
<h3>Answer</h3><p>Not necessarily. The device reports what such a block returns. It may be all zeros, all ones or no fixed value.</p>
<h3>Where to look</h3><p>See DLFEAT in Figure 123. Also see DULBE in Error Recovery: when it is enabled, reading such a block gives an error instead of data.</p>
<h3>Easily misread</h3><p>Whatever is returned does not prove that the old data has been erased securely.</p>
<p class="qv-source">Figures: NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 88), Figure 47 (p. 45), §4.1.3.3 (p. 66); Base 2.4 <a href="/nvme/figure-reference/features/en/#figure-b198">Figure 198</a> (p. 210)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/io.html#exercise-io-07">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>Other figures of this volume</h2><p>The situations above do not open these, but they are often looked up.</p><ul class="qv-figures"><li id="figure-n22"><span class="qv-number">NVM Command Set 1.3 Figure 22</span> Opcodes for NVM Commands<br>The opcodes of the I/O commands. Settle the command set first, since the same number means something else in another one. (p. 27)</li><li id="figure-n53"><span class="qv-number">NVM Command Set 1.3 Figure 53</span> Read – Command Dword 10 and Command Dword 11<br>The starting LBA of Read, split over two Dwords. (p. 49)</li><li id="figure-n54"><span class="qv-number">NVM Command Set 1.3 Figure 54</span> Read – Command Dword 12<br>The options of Read: NLB is the number of LBAs, counted from 0, followed by FUA and the protection checks. (p. 49)</li><li id="figure-n70"><span class="qv-number">NVM Command Set 1.3 Figure 70</span> Write – Command Dword 10 and Command Dword 11<br>The starting LBA of Write. It is an LBA, not a memory address. (p. 54)</li><li id="figure-n39"><span class="qv-number">NVM Command Set 1.3 Figure 39</span> Copy – Copy Descriptor Formats<br>Copy has several source formats. They differ in whether another namespace can be named and in the protection format. (p. 32)</li><li id="figure-n83"><span class="qv-number">NVM Command Set 1.3 Figure 83</span> Write Zeroes – Command Dword 12<br>The options of Write Zeroes: the length, whether to deallocate as well, and whether to cover the whole namespace. (p. 59–60)</li><li id="figure-n153"><span class="qv-number">NVM Command Set 1.3 Figure 153</span> Metadata – Contiguous with LBA Data, Forming Extended LBA<br>How the buffer is laid out when metadata follows the data of each LBA. (p. 129)</li><li id="figure-n155"><span class="qv-number">NVM Command Set 1.3 Figure 155</span> 16b Guard Protection Information Format when STS field is cleared to 0h<br>The smallest protection information: where the Guard, Application Tag and Reference Tag lie. (p. 131)</li><li id="figure-n157"><span class="qv-number">NVM Command Set 1.3 Figure 157</span> 32b Guard Protection Information Format<br>A format with a longer Guard. The last part is shared by the Storage Tag and the Reference Tag. (p. 133)</li><li id="figure-n159"><span class="qv-number">NVM Command Set 1.3 Figure 159</span> 64b Guard Protection Information Format<br>The format with the longest Guard. The size of the Storage Tag again decides what is left for the Reference Tag. (p. 134)</li></ul></section>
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
