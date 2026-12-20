---
layout: post
title: "NVMe Self-Study Bank · Controller initialization and disable"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/initialization/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/initialization.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/initialization/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A controller cannot process commands right after power-on. The host first learns what it can do, tells it where the management queue is, asks it to start, and waits until it reports ready. This volume begins there, then covers disabling, serious errors, and how the resets differ.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-001"><span class="qv-number">Q1</span>What do CAP and VS tell the host about a controller?</a></li>
<li><a href="#q-002"><span class="qv-number">Q2</span>Why is the Admin Queue set up through registers, and why does the order matter?</a></li>
<li><a href="#q-003"><span class="qv-number">Q3</span>How long after setting EN is the controller ready, and how do the two ready modes differ?</a></li>
<li><a href="#q-004"><span class="qv-number">Q4</span>After clearing CC.EN, when may the host enable the controller again?</a></li>
<li><a href="#q-005"><span class="qv-number">Q5</span>May the host send commands or write doorbells while RDY=0?</a></li>
<li><a href="#q-006"><span class="qv-number">Q6</span>What does CSTS.CFS=1 mean, and how does the host recover?</a></li>
<li><a href="#q-008"><span class="qv-number">Q8</span>How do disable, the resets and shutdown differ?</a></li>
<li><a href="#q-009"><span class="qv-number">Q9</span>What survives a Controller Reset, and what is gone?</a></li>
<li><a href="#q-334"><span class="qv-number">Q334</span>Initialization fails halfway. Where should one start looking?</a></li>
</ol></nav>
<article class="qv-question" id="q-001" data-question="1" data-merged=""><h2><span class="qv-number">Q1</span>What do CAP and VS tell the host about a controller?</h2>
<h3>Answer</h3><p>VS says which version of the specification the controller follows. CAP says what its interface supports, such as the longest queue, the page sizes and the command sets.</p>
<h3>Why</h3><p>The host has to know what is possible before it can choose legal settings in CC, so these two registers are read first.</p>
<h3>Easily confused</h3><p>CAP is what the controller can do; CC is what the host picks. Fields with the same name in both may still be encoded differently.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 55–58), Figure 37–38 (p. 58–59), <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 60–63), §3.5.1 (p. 105–106)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-001">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-002" data-question="2" data-merged="10"><h2><span class="qv-number">Q2 · Q10</span>Why is the Admin Queue set up through registers, and why does the order matter?</h2>
<h3>Answer</h3><p>Creating an ordinary queue takes a command, but before the first queue exists there is nowhere to send one. The controller learns the place and size of the Admin Queue from three registers instead: AQA, ASQ and ACQ.</p>
<h3>Why</h3><p>These values and the main choices in CC are written while the controller is disabled, and enabling comes last. The controller works from them as soon as it starts, and changing them midway has no guaranteed result.</p>
<h3>Easily confused</h3><p>Writing a register produces no CQE, so a wrong setting usually brings no error report.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b44">Figure 44</a> (p. 66), <a href="/nvme/figure-reference/init/en/#figure-b45">Figure 45–46</a> (p. 66–67), <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 59–63), §3.5.1 (p. 105–106), §3.7.4 (p. 124)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-002">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-003" data-question="3" data-merged="7"><span class="qv-anchor" id="q-007"></span><h2><span class="qv-number">Q3 · Q7</span>How long after setting EN is the controller ready, and how do the two ready modes differ?</h2>
<h3>Answer</h3><p>Count from the moment EN becomes 1 and wait for CSTS.RDY to become 1. The longest wait depends on the ready mode.</p>
<h3>Why</h3><p>In With Media mode the controller reports ready only when the storage media is ready too, within CRWMT. In Independent of Media mode it may report ready earlier, within the shorter CRIMT, and the media follows no later than CRWMT.</p>
<h3>Easily confused</h3><p>Both limits count from the moment EN becomes 1. CRWMT does not start over when RDY becomes 1.</p>
<p class="qv-source">Read from: Base 2.4 §3.5.3 (p. 109–110), <a href="/nvme/figure-reference/init/en/#figure-b57">Figure 57</a> (p. 73), <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 57), Figure 84 (p. 110–111), §3.5.4 (p. 111–112)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-003">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-004" data-question="4" data-merged="177"><h2><span class="qv-number">Q4 · Q177</span>After clearing CC.EN, when may the host enable the controller again?</h2>
<h3>Answer</h3><p>Wait until CSTS.RDY changes from 1 to 0, then EN may be set to 1 again. CAP.TO gives the longest wait.</p>
<h3>Why</h3><p>EN is the host&#x27;s request and RDY is the controller&#x27;s report. The controller needs time to wind down after a request to disable, and RDY=0 means it has finished.</p>
<h3>Easily confused</h3><p>Both directions have to wait for RDY to catch up. Reversing EN before RDY has changed is undefined.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 63), <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 65), <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 57), §3.7.2 (p. 122–123), §3.4.5 (p. 105)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-004">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-005" data-question="5" data-merged=""><h2><span class="qv-number">Q5</span>May the host send commands or write doorbells while RDY=0?</h2>
<h3>Answer</h3><p>It should not. The specification says to wait for RDY=1 before submitting commands, and sending them earlier has undefined results.</p>
<h3>Why</h3><p>On PCIe, placing a command in memory does not submit it; writing the SQ Tail Doorbell does. The host may therefore prepare commands first and write the doorbell once the controller is ready.</p>
<h3>Easily confused</h3><p>No response to a command sent too early does not mean the controller lacks that command.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 65), <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 63), §1.5.19 (p. 7); PCIe Transport 1.4 <a href="/nvme/figure-reference/init/en/#figure-p5">Figure 5</a> (p. 10)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-005">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-006" data-question="6" data-merged="105 181 311"><h2><span class="qv-number">Q6 · Q105 · Q181 · Q311</span>What does CSTS.CFS=1 mean, and how does the host recover?</h2>
<h3>Answer</h3><p>CFS=1 means a serious error that the controller could not report through an ordinary completion. The host tries a Controller Reset first; if CFS is still 1, it considers an NVM Subsystem Reset.</p>
<h3>Why</h3><p>Ordinary errors are written in a CQE, but a serious one may keep the controller from writing any CQE. The specification therefore keeps this status bit, which the host can read directly.</p>
<h3>Easily confused</h3><p>CFS raises no interrupt. The host has to read it when commands time out or errors keep coming back.</p>
<p class="qv-source">Read from: Base 2.4 §9.5 (p. 825–826), <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 65), §3.9.5 (p. 134), Figure 153 (p. 185), §8.2.7 (p. 757), Figure 243 (p. 255–256)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-006">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-008" data-question="8" data-merged="174 250 318"><h2><span class="qv-number">Q8 · Q174 · Q250 · Q318</span>How do disable, the resets and shutdown differ?</h2>
<h3>Answer</h3><p>Disabling is a Controller Reset and affects one controller. An NVM Subsystem Reset affects the whole subsystem or a domain, and a Queue Level Reset affects a single queue. Shutdown is not a reset; it prepares for power removal.</p>
<h3>Why</h3><p>A reset clears the current state to start again, while a shutdown brings data safely to rest. The purposes differ, so one cannot replace the other.</p>
<h3>Easily confused</h3><p>After a shutdown the controller does not become usable by itself. It takes a reset and a new enable.</p>
<p class="qv-source">Read from: Base 2.4 §3.7.3 (p. 124), §3.7.2 (p. 122–123), §3.7.1 (p. 120–122), §3.6.1 (p. 114–115), <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 64–65); PCIe Transport 1.4 §3.3 (p. 11)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-008">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-009" data-question="9" data-merged="21 178 314"><h2><span class="qv-number">Q9 · Q21 · Q178 · Q314</span>What survives a Controller Reset, and what is gone?</h2>
<h3>Answer</h3><p>The place and size of the Admin Queue survive, but its contents are void. All I/O queues are deleted and the settings in CC are reset, so they have to be set up again.</p>
<h3>Why</h3><p>A Controller Reset returns the controller to a clean state while keeping the little that lets the host reach it, so only a few registers and the PCIe configuration survive.</p>
<h3>Easily confused</h3><p>A surviving address does not make old completions valid. The host clears the Admin CQ first so that it does not take an old result for a new one.</p>
<p class="qv-source">Read from: Base 2.4 §3.7.2 (p. 122–123), §3.7.4 (p. 124), §4.2.4 (p. 156–157), Figure 126–127 (p. 167–168), <a href="/nvme/figure-reference/features/en/#figure-b466">Figure 466</a> (p. 458–459); PCIe Transport 1.4 §3.3 (p. 11)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-009">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-334" data-question="334" data-merged=""><h2><span class="qv-number">Q334</span>Initialization fails halfway. Where should one start looking?</h2>
<h3>Answer</h3><p>Start from the earliest step that did not finish: did RDY become 1, did the first Admin command complete, were the queues created.</p>
<h3>Why</h3><p>Before the second step there is no CQE to look at, so only the registers can tell. Once Admin commands complete, errors are written in a CQE.</p>
<h3>Easily confused</h3><p>RDY may still become 1 after a failure, so RDY=1 does not mean that initialization succeeded.</p>
<p class="qv-source">Read from: Base 2.4 §3.5.1 (p. 105–106), §3.5.4 (p. 111–112), <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 65), Figure 243 (p. 255–256)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-334">Detailed explanation with figures (Chinese)</a></p>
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
