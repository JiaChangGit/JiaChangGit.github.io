---
layout: post
title: "NVMe Self-Study Bank · Persistent Event Log: reconstructing what happened"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/persistent-events/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/persistent-events.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/persistent-events/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">When a device comes back for analysis, the first question is what it went through. The Persistent Event Log keeps major events inside the device, and neither power loss nor reset removes them. This volume covers what it records, how to read it completely, and what to think when the times look wrong.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-205"><span class="qv-number">Q205</span>One drive recorded overheating and another did not. Is something broken?</a></li>
<li><a href="#q-206"><span class="qv-number">Q206</span>Command Sequence Error halfway through reading. What went wrong?</a></li>
<li><a href="#q-208"><span class="qv-number">Q208</span>Which event should you look for when tracing something in the past?</a></li>
<li><a href="#q-213"><span class="qv-number">Q213</span>How can you be sure the log was read completely?</a></li>
<li><a href="#q-214"><span class="qv-number">Q214</span>The time was set, so why does it read behind a while later?</a></li>
<li><a href="#q-216"><span class="qv-number">Q216</span>Two events show their times in the wrong order. Is the record wrong?</a></li>
</ol></nav>
<article class="qv-question" id="q-205" data-question="205" data-merged=""><h2><span class="qv-number">Q205</span>One drive recorded overheating and another did not. Is something broken?</h2>
<h3>Answer</h3><p>Not necessarily. See first what it is able to record. PES in Identify tells whether the log exists, and SEB in the log header lists the supported events one by one.</p>
<h3>Why</h3><p>Some events must be recorded, such as firmware commits, power-on and resets. Overheating and changes of settings are optional.</p>
<h3>Easily confused</h3><p>Even a supported event that really happened may be missing, because events that come too often may be left out.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 355–356), <a href="/nvme/figure-reference/logs/en/#figure-b233">Figure 233</a> (p. 249), <a href="/nvme/figure-reference/logs/en/#figure-b236">Figure 236</a> (p. 251), §5.2.13.1.14 (p. 244)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-205">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-206" data-question="206" data-merged="207 212"><span class="qv-anchor" id="q-207"></span><span class="qv-anchor" id="q-212"></span><h2><span class="qv-number">Q206 · Q207 · Q212</span>Command Sequence Error halfway through reading. What went wrong?</h2>
<h3>Answer</h3><p>The order is wrong. The controller has to create a fixed copy for reading, the reporting context, before the log can be read in parts. Reading without one, or creating one when it already exists, gives this error.</p>
<h3>Why</h3><p>New events may occur while the parts are read. Fixing a copy first keeps them consistent.</p>
<h3>Easily confused</h3><p>A reset removes this copy but not the events. Create it again and read from the start.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b232">Figure 232</a> (p. 246), §5.2.13.1.14 (p. 245), §5.2.13.1.14 (p. 245)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-206">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-208" data-question="208" data-merged="209"><span class="qv-anchor" id="q-209"></span><h2><span class="qv-number">Q208 · Q209</span>Which event should you look for when tracing something in the past?</h2>
<h3>Answer</h3><p>Ask first who caused it. For commands the host sent, look at Firmware Commit, Change Namespace, Format and Sanitize. For what befell the device itself, look at power-on, hardware errors and temperature.</p>
<h3>Why</h3><p>Format and Sanitize each have a start and a completion event. A start without a completion means that it is still running, or that something cut it short.</p>
<h3>Easily confused</h3><p>The firmware event is recorded for failures too, along with the status at the time.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b236">Figure 236</a> (p. 251), Figure 238 (p. 252), §5.2.13.1.14.2.6 (p. 258), §5.2.13.1.14.2.1 (p. 251–252)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-208">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-213" data-question="213" data-merged=""><h2><span class="qv-number">Q213</span>How can you be sure the log was read completely?</h2>
<h3>Answer</h3><p>Compare two things. The total length read must equal TLL, and the number of events must equal TNEV.</p>
<h3>Why</h3><p>Events differ in length, so the next one is found only from EHL and EL at the start of each. One mistake shifts everything after it.</p>
<h3>Easily confused</h3><p>When reading in parts, watch GNUM as well. If it differs before and after, the copy changed in between and what was read cannot be used.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b233">Figure 233</a> (p. 247), <a href="/nvme/figure-reference/logs/en/#figure-b234">Figure 234</a> (p. 249–250), §5.2.13.1.14 (p. 245)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-213">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-214" data-question="214" data-merged="215"><span class="qv-anchor" id="q-215"></span><h2><span class="qv-number">Q214 · Q215</span>The time was set, so why does it read behind a while later?</h2>
<h3>Answer</h3><p>The controller may stop counting while saving power. SYNC tells whether that is possible: 0 means it counted without a break, 1 that it may have stopped.</p>
<h3>Why</h3><p>Timestamp is a starting point given by the host plus the time the controller counted. It never corrects itself, so a pause or an inaccurate count leaves it behind.</p>
<h3>Easily confused</h3><p>TSTMPO tells where the start came from. If the host did not set it, the value is only the time since the reset, not a date.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.30.1.8 (p. 469–470), Figure 480 (p. 470–471)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-214">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-216" data-question="216" data-merged="310"><h2><span class="qv-number">Q216 · Q310</span>Two events show their times in the wrong order. Is the record wrong?</h2>
<h3>Answer</h3><p>Not necessarily. The time on an event comes from Timestamp at that moment. If someone changed it, or a reset brought back an old value, a later event may carry an earlier time.</p>
<h3>Why</h3><p>Look for the turning point. A changed time leaves a Timestamp Change event holding the old value, and power-on and resets leave events too.</p>
<h3>Easily confused</h3><p>The listing order is only a hint. The specification recommends newer events first, and the vendor decides how order is determined.</p>
<p class="qv-source">Read from: Base 2.4 Figure 239 (p. 253), <a href="/nvme/figure-reference/logs/en/#figure-b234">Figure 234</a> (p. 250), §5.2.30.1.8 (p. 469), §5.2.13.1.14 (p. 244)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-216">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-210">Q210 → <a href="/nvme/question-bank/logs/en/#q-078">Q78</a></li><li id="q-211">Q211 → <a href="/nvme/question-bank/asynchronous-events/en/#q-089">Q89</a></li></ul></section>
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
