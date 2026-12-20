---
layout: post
title: "NVMe Self-Study Bank · Asynchronous events: how the controller notifies the host"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/asynchronous-events/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/asynchronous-events.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/asynchronous-events/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A controller normally only answers the host&#x27;s commands and cannot speak first. Asynchronous events work around this. The host leaves a command waiting, and the controller answers it when something happens. This volume starts with that method, then covers reading an event, what to do after receiving one, and what it means when an event does not arrive or does not match the data.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-082"><span class="qv-number">Q82</span>Why send a command in advance to wait for events, and how many are allowed?</a></li>
<li><a href="#q-083"><span class="qv-number">Q83</span>How does the host tell what happened from an event?</a></li>
<li><a href="#q-084"><span class="qv-number">Q84</span>What two things must the host do after receiving an event?</a></li>
<li><a href="#q-345"><span class="qv-number">Q345</span>If the same kind of event keeps happening, does the host keep being told?</a></li>
<li><a href="#q-088"><span class="qv-number">Q88</span>Something changed but no event arrived. What should be checked first?</a></li>
<li><a href="#q-089"><span class="qv-number">Q89</span>Does every operation send an event when it finishes?</a></li>
<li><a href="#q-086"><span class="qv-number">Q86</span>Is an event lost if no AER is waiting when it happens?</a></li>
<li><a href="#q-091"><span class="qv-number">Q91</span>How are waiting AERs withdrawn?</a></li>
<li><a href="#q-092"><span class="qv-number">Q92</span>An event arrived but the log shows nothing to match. Why?</a></li>
</ol></nav>
<article class="qv-question" id="q-082" data-question="82" data-merged="85"><span class="qv-anchor" id="q-085"></span><h2><span class="qv-number">Q82 · Q85</span>Why send a command in advance to wait for events, and how many are allowed?</h2>
<h3>Answer</h3><p>A controller can only answer commands with a CQE and cannot send a message by itself. The host leaves an Asynchronous Event Request (AER) waiting, and the controller uses its CQE to report an event.</p>
<h3>Why</h3><p>With no event, the AER simply stays unfinished. That is normal, so the host should not put a timeout on it.</p>
<h3>Easily confused</h3><p>The number waiting at once is limited by the AERL field in Identify. An extra request gets Asynchronous Event Request Limit Exceeded.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.2 (p. 183), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 353), Figure 150 (p. 184), §3.5.1 (p. 106)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-082">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-083" data-question="83" data-merged=""><h2><span class="qv-number">Q83</span>How does the host tell what happened from an event?</h2>
<h3>Answer</h3><p>Dword 0 of the CQE has three fields. AET gives the category, AEI the specific event within it, and LID the log to read next.</p>
<h3>Why</h3><p>The event itself is short and only says that something happened. The details are in the log.</p>
<h3>Easily confused</h3><p>AEI must be read together with AET, since the same number means different things in different categories. Also, a successful status means only that the AER completed normally, not that the news is good.</p>
<p class="qv-source">Read from: Base 2.4 Figure 151 (p. 184–185), Figure 152 (p. 185), Figure 153–158 (p. 185–190), §5.2.2 (p. 183–184)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-083">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-084" data-question="84" data-merged="90"><span class="qv-anchor" id="q-090"></span><h2><span class="qv-number">Q84 · Q90</span>What two things must the host do after receiving an event?</h2>
<h3>Answer</h3><p>Read the log and submit another AER. Reading explains the event and clears it, and the new AER makes the next notice possible.</p>
<h3>Why</h3><p>After reporting, the controller holds back further events of that type until the host clears this one. If either step is missed, later notices may not arrive.</p>
<h3>Easily confused</h3><p>When reading, RAE of 0 clears the event and RAE of 1 keeps it for now. If the read fails, the event is always kept.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.2 (p. 183), <a href="/nvme/figure-reference/logs/en/#figure-b204">Figure 204</a> (p. 213), §B.4 (p. 837), §5.2.2 (p. 184)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-084">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-345" data-question="345" data-merged=""><h2><span class="qv-number">Q345</span>If the same kind of event keeps happening, does the host keep being told?</h2>
<h3>Answer</h3><p>No. After reporting one, the controller holds back further events of that type until the host clears it by reading the matching log page.</p>
<h3>Why</h3><p>This keeps an unstable condition from using up every waiting AER with one notice after another.</p>
<h3>Easily confused</h3><p>The whole type is held back. While a temperature event is not cleared, a notice about low spare capacity is blocked as well.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.2 (p. 183), §5.2.2 (p. 184), Figure 154 (p. 185)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-345">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-088" data-question="88" data-merged="61 309"><h2><span class="qv-number">Q88 · Q61 · Q309</span>Something changed but no event arrived. What should be checked first?</h2>
<h3>Answer</h3><p>First, whether this kind of event is enabled. Asynchronous Event Configuration has a bit for each notice, including one for each SMART warning.</p>
<h3>Why</h3><p>Next, whether an AER is waiting, and whether the previous event of the same type was cleared. Suspect the controller only when all three are in order.</p>
<h3>Easily confused</h3><p>Turning a notice off does not change the condition. The warning is still in SMART, but the host has to look for itself.</p>
<p class="qv-source">Read from: Base 2.4 Figure 474 (p. 466–468), §5.2.30.1.6 (p. 466), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 342–344), §5.2.2 (p. 183)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-088">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-089" data-question="89" data-merged="154 211"><h2><span class="qv-number">Q89 · Q154 · Q211</span>Does every operation send an event when it finishes?</h2>
<h3>Answer</h3><p>No. Events exist only where the specification defines them. A completed sanitize has one. A completed self-test and a new Persistent Event record have none of their own.</p>
<h3>Why</h3><p>Events mainly tell the host things it does not know about or would wait long for. For everything else, the host reads the log itself.</p>
<h3>Easily confused</h3><p>The names deserve care too. The firmware event says that activation is starting, not that it succeeded.</p>
<p class="qv-source">Read from: Base 2.4 Figure 153 (p. 185), Figure 155 (p. 186), Figure 156 (p. 189–190), <a href="/nvme/figure-reference/maintenance/en/#figure-b218">Figure 218</a> (p. 230)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-089">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-086" data-question="86" data-merged="87"><span class="qv-anchor" id="q-087"></span><h2><span class="qv-number">Q86 · Q87</span>Is an event lost if no AER is waiting when it happens?</h2>
<h3>Answer</h3><p>Usually not. For ordinary events that are enabled, the controller should remember the event and report it with the next AER. Immediate events are reported only at that moment and are never sent later.</p>
<h3>Why</h3><p>A remembered event can also lapse before it is sent, if the host reads the log first or the controller is reset.</p>
<h3>Easily confused</h3><p>When many things happen together, identical events may be combined into one notice. Receiving one notice does not mean that it happened once.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.2 (p. 184), §5.2.2 (p. 183), Figure 157 (p. 190)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-086">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-091" data-question="91" data-merged=""><h2><span class="qv-number">Q91</span>How are waiting AERs withdrawn?</h2>
<h3>Answer</h3><p>With the Abort command, or by resetting the controller.</p>
<h3>Why</h3><p>The two differ in what follows. An AER stopped by Abort gets a CQE with the status Command Abort Requested. A reset cancels every waiting AER without any CQE.</p>
<h3>Easily confused</h3><p>After a reset, therefore, the host must not wait for the old AERs. It treats them as finished and submits new ones.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.2 (p. 183), §5.2.1 (p. 181–182), Figure 148 (p. 182)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-091">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-092" data-question="92" data-merged="300"><h2><span class="qv-number">Q92 · Q300</span>An event arrived but the log shows nothing to match. Why?</h2>
<h3>Answer</h3><p>Most often the condition has already passed. An event tells what happened at that time, while a SMART warning shows the state at the moment of reading. Once the temperature drops, it is gone.</p>
<h3>Why</h3><p>Someone else may also have read the log first, or a reset in between may have emptied it.</p>
<h3>Easily confused</h3><p>Check that the log is the one named by the event and concerns the same target before suspecting the controller.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221), §5.2.2 (p. 184), §5.2.13.1.5 (p. 226), §5.2.13.1.2 (p. 218)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-092">Detailed explanation with figures (Chinese)</a></p>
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
