---
layout: post
title: "NVMe Self-Study Bank · Reading and writing data: what success guarantees"
date: 2026-10-03 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/data-io/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/data-io.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/data-io/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A successful read or write promises less than one may think. The data may still sit in a cache, may be mixed with another write, or may never have been checked. This volume starts from doubts met in practice and shows what each command guarantees and what it does not.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-321"><span class="qv-number">Q321</span>Which limits apply to the length of a read or write, and what if it is exceeded?</a></li>
<li><a href="#q-322"><span class="qv-number">Q322</span>The write succeeded. Will the data survive a power loss?</a></li>
<li><a href="#q-323"><span class="qv-number">Q323</span>Two programs write the same place at once. Can half of each remain?</a></li>
<li><a href="#q-324"><span class="qv-number">Q324</span>Read, Compare and Verify all succeed. What does each prove?</a></li>
<li><a href="#q-325"><span class="qv-number">Q325</span>Does deleted data always read back as zeros?</a></li>
<li><a href="#q-326"><span class="qv-number">Q326</span>The data was corrupt, so why did the PI check miss it?</a></li>
<li><a href="#q-327"><span class="qv-number">Q327</span>A Copy failed partway. How do you know what was copied?</a></li>
<li><a href="#q-328"><span class="qv-number">Q328</span>Does Unrecovered Read Error always mean bad media?</a></li>
</ol></nav>
<article class="qv-question" id="q-321" data-question="321" data-merged=""><h2><span class="qv-number">Q321</span>Which limits apply to the length of a read or write, and what if it is exceeded?</h2>
<h3>Answer</h3><p>Two limits apply together. The data moved by one command may not exceed MDTS, and the range may not go past the end of the namespace.</p>
<h3>Why</h3><p>Their status values differ. Beyond MDTS it is Invalid Field in Command, and beyond the end it is LBA Out of Range.</p>
<h3>Easily confused</h3><p>MDTS of 0 means no limit. Commands that move no data, such as Verify and Write Zeroes, are not covered by MDTS and have limits of their own.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 342); NVM Command Set 1.3 §3.1.2 (p. 25), <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 85)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-321">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-322" data-question="322" data-merged=""><h2><span class="qv-number">Q322</span>The write succeeded. Will the data survive a power loss?</h2>
<h3>Answer</h3><p>Not necessarily. When the controller uses a cache that loses its contents without power, it may report success while the data is still there.</p>
<h3>Why</h3><p>Three ways make sure. With FUA on the write, the data reaches the media before success is reported. A later Flush saves every write completed before it. Or the host completes a shutdown before power goes.</p>
<h3>Easily confused</h3><p>Flush covers only commands that had completed before it was submitted. Those still on the way are not included.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §2.1.4.3.2 (p. 18), <a href="/nvme/figure-reference/io/en/#figure-n71">Figure 71</a> (p. 54); Base 2.4 §7.2 (p. 567), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 374)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-322">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-323" data-question="323" data-merged=""><h2><span class="qv-number">Q323</span>Two programs write the same place at once. Can half of each remain?</h2>
<h3>Answer</h3><p>It depends on the size. Up to AWUN or NAWUN, and without crossing an atomic boundary, the result is always one write in full. Beyond that the write as a whole has no guarantee.</p>
<h3>Why</h3><p>Power loss has another number. A write within AWUPF or NAWUPF is afterwards either all old or all new.</p>
<h3>Easily confused</h3><p>A write that is small enough but crosses a boundary loses the guarantee as well. This is the condition most often missed.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 Figure 5 (p. 17), §2.1.4.3 (p. 17–18), <a href="/nvme/figure-reference/io/en/#figure-n8">Figure 8</a> (p. 19), <a href="/nvme/figure-reference/io/en/#figure-n4">Figure 4</a> (p. 15–16)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-323">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-324" data-question="324" data-merged=""><h2><span class="qv-number">Q324</span>Read, Compare and Verify all succeed. What does each prove?</h2>
<h3>Answer</h3><p>Read proves that the data can be read; whether it is right is for the host to judge. Verify proves that the controller can read it and that its checks pass, with nothing sent to the host. Compare proves that the contents equal what the host supplied.</p>
<h3>Why</h3><p>For a regular check without using bandwidth choose Verify. To confirm that exactly this copy was written choose Compare.</p>
<h3>Easily confused</h3><p>Compare does not always look at the copy on the media. FUA makes it commit the data there first.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §3.3.5 (p. 51), §3.3.1 (p. 27–28), Figure 27 (p. 28)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-324">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-325" data-question="325" data-merged=""><h2><span class="qv-number">Q325</span>Does deleted data always read back as zeros?</h2>
<h3>Answer</h3><p>It depends on the command. After a successful Write Zeroes, a successful read is always zeros. Deallocate only suggests that the controller take the space back, which it may decline, so there is no such promise.</p>
<h3>Why</h3><p>What a deallocated block reads as is described by DLFEAT: all zeros, all ones, or not stated which of the two.</p>
<h3>Easily confused</h3><p>The host may also ask for such reads to fail. They then end with Deallocated or Unwritten Logical Block.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §3.3.8 (p. 57), Figure 46 (p. 44–45), §3.3.3.2.1 (p. 47–48)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-325">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-326" data-question="326" data-merged=""><h2><span class="qv-number">Q326</span>The data was corrupt, so why did the PI check miss it?</h2>
<h3>Answer</h3><p>See first whether anything was checked. Three bits in PRCHK choose what to compare, and what is off is not compared. Also, a stored Application Tag of all ones switches off every check for Type 1 and Type 2.</p>
<h3>Why</h3><p>PI is a small label on each block, holding a check code of the contents and the place where the block belongs.</p>
<h3>Easily confused</h3><p>One more case slips through. If the host lets the controller generate PI on a write, corrupt contents receive a correct check code too.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §5.3.3 (p. 151–152), Figure 11 (p. 21–22), §5.3.2.1 (p. 141–142), <a href="/nvme/figure-reference/io/en/#figure-n155">Figure 155</a> (p. 131)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-326">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-327" data-question="327" data-merged=""><h2><span class="qv-number">Q327</span>A Copy failed partway. How do you know what was copied?</h2>
<h3>Answer</h3><p>Read Dword 0 of the CQE. It is the lowest numbered range that did not succeed. Everything before it was copied, and from it onward nothing is certain.</p>
<h3>Why</h3><p>One Copy may name several source ranges, and the controller need not process them in order, so later ones may be complete or only partly done.</p>
<h3>Easily confused</h3><p>Dword 0 of 0 leaves two possibilities: nothing was written, or the first range already failed.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §3.3.2.5 (p. 43), Figure 43 (p. 43–44)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-327">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-328" data-question="328" data-merged=""><h2><span class="qv-number">Q328</span>Does Unrecovered Read Error always mean bad media?</h2>
<h3>Answer</h3><p>No. If someone used Write Uncorrectable on that place, later reads give the same error. The mark was made on purpose.</p>
<h3>Why</h3><p>Software such as RAID uses it to state openly that a piece of data is lost, so that wrong contents are not read as if they were right.</p>
<h3>Easily confused</h3><p>Clearing it is simple: write that place again. If the media is really bad, whether a rewrite helps depends on the controller.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 §3.3.7 (p. 56); Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 223)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/data-io.html#q-328">Detailed explanation with figures (Chinese)</a></p>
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
