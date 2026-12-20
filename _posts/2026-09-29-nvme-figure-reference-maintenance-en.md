---
layout: post
title: "NVMe Figures and Situations · Maintenance and Management"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/maintenance/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Series and editions"><a href="/nvme/figure-reference/en/">Figure index</a><a href="/DOCS/nvme-quick-reference/maintenance.html">Detailed edition (Chinese)</a><a href="/nvme/figure-reference/maintenance/zh-tw/">中文重點版</a><a href="/nvme/question-bank/en/">Question bank</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe figures and situations · Key points</p><p class="qv-intro">Firmware updates, Format, Sanitize and write protection are hard to undo. This volume practises checking, before a command is sent, which command is supported and whom it affects, and afterwards how far it has come.</p><p class="qv-note">Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="exercises" aria-label="Situations in this volume"><ol>
<li><a href="#exercise-maintenance-01"><span class="qv-number">Situation 1</span>Overwrite is supported. Can it be applied to a single namespace?</a></li>
<li><a href="#exercise-maintenance-02"><span class="qv-number">Situation 2</span>One namespace was sanitized. Is the whole drive clean?</a></li>
<li><a href="#exercise-maintenance-03"><span class="qv-number">Situation 3</span>The new firmware is in slot 2. Is it running now?</a></li>
<li><a href="#exercise-maintenance-04"><span class="qv-number">Situation 4</span>Format names one NSID. Does it affect only that namespace?</a></li>
<li><a href="#exercise-maintenance-05"><span class="qv-number">Situation 5</span>Write protection is not saveable. Does a reset remove it?</a></li>
<li><a href="#exercise-maintenance-06"><span class="qv-number">Situation 6</span>A Boot Partition protection value of 0: is it unprotected?</a></li>
<li><a href="#figure-index"><span class="qv-number">Lookup</span>Other figures of this volume</a></li>
</ol></nav>
<article class="qv-question" id="exercise-maintenance-01" data-situation="maintenance-01"><span class="qv-anchor" id="figure-b451"></span><span class="qv-anchor" id="figure-b454"></span><h2><span class="qv-number">Situation 1</span>Overwrite is supported. Can it be applied to a single namespace?</h2>
<h3>Answer</h3><p>No. That support refers to the Sanitize command, which covers the whole NVM subsystem. Clearing one namespace is another command, and it offers Crypto Erase only.</p>
<h3>Where to look</h3><p>Compare SANACT in two figures: Figure 451 belongs to Sanitize and Figure 454 to Sanitize Namespace. Their choices differ.</p>
<h3>Easily misread</h3><p>If the request cannot be met, say so. Do not silently clear the whole drive instead.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 361–362), Figure 451 (p. 451), Figure 454 (p. 453), <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 229)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-01">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-02" data-situation="maintenance-02"><span class="qv-anchor" id="figure-b312"></span><h2><span class="qv-number">Situation 2</span>One namespace was sanitized. Is the whole drive clean?</h2>
<h3>Answer</h3><p>No. The same Sanitize Status log describes different targets for different NSIDs. Success belongs only to the one you asked about.</p>
<h3>Where to look</h3><p>In Figure 312, see first whom the result belongs to and then the state in SSTAT. For the whole drive, read the entry of the NVM subsystem.</p>
<h3>Easily misread</h3><p>Some fields have a meaning for one kind of target only and hold a fixed value for the other.</p>
<p class="qv-source">Figures: Base 2.4 Figure 312 (p. 319), Figure 312 (p. 315–316), Figure 312 (p. 314), Figure 312 (p. 319)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-02">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-03" data-situation="maintenance-03"><span class="qv-anchor" id="figure-b215"></span><span class="qv-anchor" id="figure-b187"></span><h2><span class="qv-number">Situation 3</span>The new firmware is in slot 2. Is it running now?</h2>
<h3>Answer</h3><p>Not necessarily. Storing an image and running it are two things. AFI in Firmware Slot Information says which slot is running.</p>
<h3>Where to look</h3><p>In Figure 215, AFI has two parts: the slot running now and the slot to be used after the next reset. The revision strings beside it say only what each slot holds.</p>
<h3>Easily misread</h3><p>To confirm an update, read again after the reset instead of trusting the revision in the slot.</p>
<p class="qv-source">Figures: Base 2.4 Figure 215 (p. 226), Figure 215 (p. 226), Figure 215 (p. 226), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 353–354), Figure 187 (p. 203)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-03">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-04" data-situation="maintenance-04"><span class="qv-anchor" id="figure-b195"></span><span class="qv-anchor" id="figure-n91"></span><h2><span class="qv-number">Situation 4</span>Format names one NSID. Does it affect only that namespace?</h2>
<h3>Answer</h3><p>Not necessarily. On some controllers, formatting or secure erase covers every namespace even if one NSID is given.</p>
<h3>Where to look</h3><p>Before sending it, read FNA in Identify. FNS concerns the change of format and SENS the secure erase. Each has its own scope.</p>
<h3>Easily misread</h3><p>The NSID in the command looks precise but does not tell the real scope.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 373–374), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 373–374), Figure 195 (p. 208); NVM Command Set 1.3 Figure 91 (p. 63)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-04">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-05" data-situation="maintenance-05"><span class="qv-anchor" id="figure-b541"></span><h2><span class="qv-number">Situation 5</span>Write protection is not saveable. Does a reset remove it?</h2>
<h3>Answer</h3><p>That does not follow. Being saveable and how long a state lasts are two things. What removes the protection depends on the present state.</p>
<h3>Where to look</h3><p>See WPS in Figure 541. Some states end with a power cycle, and one is permanent. The capabilities are NWPC in Identify.</p>
<h3>Easily misread</h3><p>A reset without a power cycle leaves the until-power-cycle protection in place.</p>
<p class="qv-source">Figures: Base 2.4 Figure 541 (p. 512), §8.1.18 (p. 664–666), <a href="/nvme/figure-reference/features/en/#figure-b201">Figure 201</a> (p. 212), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 375)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-05">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-maintenance-06" data-situation="maintenance-06"><span class="qv-anchor" id="figure-b542"></span><h2><span class="qv-number">Situation 6</span>A Boot Partition protection value of 0: is it unprotected?</h2>
<h3>Answer</h3><p>No. In this feature, a 0 in Set Features means leave this partition as it is. It does not remove protection.</p>
<h3>Where to look</h3><p>See BP0WPS and BP1WPS in Figure 542, and settle first whether the value was set or read. Namespace protection is another feature, where 0 has another meaning, in Figure 541.</p>
<h3>Easily misread</h3><p>One shared decoder would show leave it as unprotected.</p>
<p class="qv-source">Figures: Base 2.4 Figure 542 (p. 513–514), <a href="#figure-b541">Figure 541</a> (p. 512)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/maintenance.html#exercise-maintenance-06">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>Other figures of this volume</h2><p>The situations above do not open these, but they are often looked up.</p><ul class="qv-figures"><li id="figure-b191"><span class="qv-number">Base 2.4 Figure 191</span> Firmware Image Download – Command Dword 10<br>The length of one part of a firmware download. It counts Dwords from 0 and has to fit the granularity reported in Identify. (p. 205)</li><li id="figure-b177"><span class="qv-number">Base 2.4 Figure 177</span> Device Self-test – Command Dword 10<br>Which self-test to run, or the request to abort the one in progress. (p. 199)</li><li id="figure-b218"><span class="qv-number">Base 2.4 Figure 218</span> Device Self-test Log Page<br>Whether a self-test is running and how far it is, followed by earlier results. See <a href="/nvme/figure-reference/logs/en/#exercise-logs-05">Situation 5 of “Health, Events and Diagnostic Logs”</a>. (p. 230)</li><li id="figure-b219"><span class="qv-number">Base 2.4 Figure 219</span> Self-test Result Data Structure<br>The result of one self-test and which of its fields are valid. See <a href="/nvme/figure-reference/logs/en/#exercise-logs-05">Situation 5 of “Health, Events and Diagnostic Logs”</a>. (p. 231–232)</li><li id="figure-b443"><span class="qv-number">Base 2.4 Figure 443</span> Namespace Attachment – Command Dword 10<br>Attaching and detaching a namespace are two actions of one command, chosen in SEL. See <a href="/nvme/figure-reference/identify/en/#exercise-identify-02">Situation 2 of “Identify, Namespaces and Data Formats”</a>. (p. 445)</li><li id="figure-b446"><span class="qv-number">Base 2.4 Figure 446</span> Namespace Management – Command Dword 10<br>Creating, deleting and restoring the default namespace configuration are three actions of one command. See <a href="/nvme/figure-reference/identify/en/#exercise-identify-01">Situation 1 of “Identify, Namespaces and Data Formats”</a> for how many fit. (p. 446–447)</li><li id="figure-n134"><span class="qv-number">NVM Command Set 1.3 Figure 134</span> Namespace Management – Host Specified Fields<br>The fields the host fills in when it creates a namespace: size, capacity, format and placement. (p. 112–113)</li></ul></section>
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
