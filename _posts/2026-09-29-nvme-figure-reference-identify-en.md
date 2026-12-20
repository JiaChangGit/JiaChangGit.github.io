---
layout: post
title: "NVMe Figures and Situations · Identify, Namespaces and Data Formats"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/identify/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Series and editions"><a href="/nvme/figure-reference/en/">Figure index</a><a href="/DOCS/nvme-quick-reference/identify.html">Detailed edition (Chinese)</a><a href="/nvme/figure-reference/identify/zh-tw/">中文重點版</a><a href="/nvme/question-bank/en/">Question bank</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe figures and situations · Key points</p><p class="qv-intro">Identify answers many questions, and its numbers look alike. This volume practises choosing the right structure first, and then telling a limit, a present count and an identifier apart.</p><p class="qv-note">Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="exercises" aria-label="Situations in this volume"><ol>
<li><a href="#exercise-identify-01"><span class="qv-number">Situation 1</span>How many more namespaces can be created, and which numbers tell?</a></li>
<li><a href="#exercise-identify-02"><span class="qv-number">Situation 2</span>The namespace exists. Why can this controller not see it?</a></li>
<li><a href="#exercise-identify-03"><span class="qv-number">Situation 3</span>The NSID changed after a restart. How can one tell it is the same data?</a></li>
<li><a href="#exercise-identify-04"><span class="qv-number">Situation 4</span>What do NSZE, NCAP and NUSE each describe?</a></li>
<li><a href="#exercise-identify-05"><span class="qv-number">Situation 5</span>The data is not too long. Why is MDTS still exceeded?</a></li>
<li><a href="#exercise-identify-06"><span class="qv-number">Situation 6</span>A limit field is 0. Does it mean no limit or no support?</a></li>
<li><a href="#exercise-identify-07"><span class="qv-number">Situation 7</span>The software knows a log page. Does the controller have it?</a></li>
<li><a href="#figure-index"><span class="qv-number">Lookup</span>Other figures of this volume</a></li>
</ol></nav>
<article class="qv-question" id="exercise-identify-01" data-situation="identify-01"><span class="qv-anchor" id="figure-b338"></span><span class="qv-anchor" id="figure-b336"></span><h2><span class="qv-number">Situation 1</span>How many more namespaces can be created, and which numbers tell?</h2>
<h3>Answer</h3><p>Take the limit on the count and subtract the namespaces that exist. The limit is MNAN and the existing ones are in the Allocated list. NN is the largest identifier, not a count.</p>
<h3>Where to look</h3><p>MNAN, MAXCNA and NN are in Figure 338. The two lists are selected with a CNS value from Figure 336.</p>
<h3>Easily misread</h3><p>A free place does not promise success. The remaining capacity counts too.</p>
<p class="qv-source">Figures: Base 2.4 Figure 338 (p. 370), Figure 338 (p. 378), Figure 336 (p. 338–339), <a href="/nvme/figure-reference/maintenance/en/#figure-b446">Figure 446</a> (p. 447); NVM Command Set 1.3 <a href="/nvme/figure-reference/maintenance/en/#figure-n134">Figure 134</a> (p. 112–113)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-01">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-identify-02" data-situation="identify-02"><h2><span class="qv-number">Situation 2</span>The namespace exists. Why can this controller not see it?</h2>
<h3>Answer</h3><p>It exists but is not attached to this controller. The Allocated list holds every created namespace, and the Active list only those attached here.</p>
<h3>Where to look</h3><p>Read both lists with the CNS values in Figure 336. The list of controllers attached to that namespace shows where it is.</p>
<h3>Easily misread</h3><p>With the Active list alone, a detached namespace looks like lost data.</p>
<p class="qv-source">Figures: Base 2.4 <a href="#figure-b336">Figure 336</a> (p. 338–339), <a href="#figure-b336">Figure 336</a> (p. 338–339), <a href="#figure-b336">Figure 336</a> (p. 338–339), <a href="/nvme/figure-reference/maintenance/en/#figure-b443">Figure 443</a> (p. 445)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-02">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-identify-03" data-situation="identify-03"><span class="qv-anchor" id="figure-b342"></span><span class="qv-anchor" id="figure-b346"></span><h2><span class="qv-number">Situation 3</span>The NSID changed after a restart. How can one tell it is the same data?</h2>
<h3>Answer</h3><p>Compare an identifier of the namespace, such as its UUID, not the NSID or the size. An NSID is a number for commands and may change.</p>
<h3>Where to look</h3><p>Read the Namespace Identification Descriptor list. Figure 342 gives the type and length of each entry before the identifier itself.</p>
<h3>Easily misread</h3><p>Equal identifiers mean the same namespace. They do not mean that its data is unchanged.</p>
<p class="qv-source">Figures: Base 2.4 <a href="#figure-b336">Figure 336</a> (p. 338–339), Figure 342 (p. 388), Figure 342 (p. 388), Figure 346 (p. 391)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-03">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-identify-04" data-situation="identify-04"><span class="qv-anchor" id="figure-n123"></span><span class="qv-anchor" id="figure-n125"></span><h2><span class="qv-number">Situation 4</span>What do NSZE, NCAP and NUSE each describe?</h2>
<h3>Answer</h3><p>NSZE is the range of addresses, NCAP the most that can be allocated and NUSE what is allocated now. They are three views of one namespace and must not be added.</p>
<h3>Where to look</h3><p>All three are in Figure 123 and count LBAs. The size of an LBA comes from the format chosen in FLBAS, read in LBADS of Figure 125.</p>
<h3>Easily misread</h3><p>NUSE is not the space used by a file system.</p>
<p class="qv-source">Figures: NVM Command Set 1.3 Figure 123 (p. 85), Figure 123 (p. 86), Figure 125 (p. 94)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-04">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-identify-05" data-situation="identify-05"><h2><span class="qv-number">Situation 5</span>The data is not too long. Why is MDTS still exceeded?</h2>
<h3>Answer</h3><p>Metadata may be counted as well. When it travels with the data, MEM in CTRATT says whether MDTS includes it.</p>
<h3>Where to look</h3><p>The limit is MDTS in Figure 338, in units of the CAP.MPSMIN page size of Figure 36. The metadata per LBA is MS in Figure 125.</p>
<h3>Easily misread</h3><p>MDTS is based on MPSMIN, not on the page size the host chose in CC.</p>
<p class="qv-source">Figures: Base 2.4 <a href="#figure-b338">Figure 338</a> (p. 342), <a href="#figure-b338">Figure 338</a> (p. 344–345), <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 56); NVM Command Set 1.3 <a href="#figure-n123">Figure 123</a> (p. 86), <a href="#figure-n125">Figure 125</a> (p. 94)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-05">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-identify-06" data-situation="identify-06"><span class="qv-anchor" id="figure-n129"></span><h2><span class="qv-number">Situation 6</span>A limit field is 0. Does it mean no limit or no support?</h2>
<h3>Answer</h3><p>Check support first and limits second. For Dataset Management, a limit of 0 means that no limit is reported only once ONCS shows support.</p>
<h3>Where to look</h3><p>Support is in ONCS of Figure 338. The limits are DMRL, DMRSL and DMSL in Figure 129.</p>
<h3>Easily misread</h3><p>The meaning of 0 differs from field to field, so read the text of that row.</p>
<p class="qv-source">Figures: Base 2.4 <a href="#figure-b338">Figure 338</a> (p. 371–372); NVM Command Set 1.3 Figure 129 (p. 104–105), <a href="/nvme/figure-reference/io/en/#figure-n47">Figure 47</a> (p. 45)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-06">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-identify-07" data-situation="identify-07"><h2><span class="qv-number">Situation 7</span>The software knows a log page. Does the controller have it?</h2>
<h3>Answer</h3><p>Not necessarily. The software knows names from the specification. Whether this controller implements one is shown in Supported Log Pages.</p>
<h3>Where to look</h3><p>Read that log and look at LSUPP of the wanted entry in Figure 211. Only then see which fields the log itself needs.</p>
<h3>Easily misread</h3><p>Support does not mean content. No event, not yet created and not supported are three different things.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b211">Figure 211</a> (p. 218), <a href="/nvme/figure-reference/logs/en/#figure-b211">Figure 211</a> (p. 218), <a href="/nvme/figure-reference/logs/en/#figure-b204">Figure 204</a> (p. 213), <a href="/nvme/figure-reference/logs/en/#figure-b205">Figure 205</a> (p. 214), <a href="/nvme/figure-reference/logs/en/#figure-b208">Figure 208</a> (p. 214–215)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/identify.html#exercise-identify-07">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>Other figures of this volume</h2><p>The situations above do not open these, but they are often looked up.</p><ul class="qv-figures"><li id="figure-b333"><span class="qv-number">Base 2.4 Figure 333</span> Identify – Command Dword 10<br>Dword 10 of Identify. CNS chooses the structure, and CNTID is used by some CNS values only. (p. 337)</li><li id="figure-n127"><span class="qv-number">NVM Command Set 1.3 Figure 127</span> NVM Command Set I/O Command Set Specific Identify Namespace Data Structure<br>Namespace data of the NVM Command Set: protection information capabilities, the Storage Tag and the extended LBA formats. (p. 97–101)</li><li id="figure-n128"><span class="qv-number">NVM Command Set 1.3 Figure 128</span> Extended LBA Format Data Structure, NVM Command Set Specific<br>The details of one extended LBA format: the width of the Guard and the size of the Storage Tag. (p. 101–102)</li></ul></section>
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
