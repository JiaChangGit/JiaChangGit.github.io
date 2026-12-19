---
layout: post
title: "NVMe Self-Study Bank: Controller initialization and disable"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/initialization/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-19
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/initialization.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/initialization/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A host brings a controller from disabled to ready before sending commands, and disables or resets it when something goes wrong. This volume follows that order: read the capabilities, set up the Admin Queue, enable and wait for ready, disable, handle fatal errors, then compare the resets and list what to rebuild.</p><p class="qv-note">Number examples are teaching values, not measurements. h marks hexadecimal and b binary; a status is written SCT/SC, such as 1/02h. Sources give printed page numbers; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-001"><span class="qv-number">Q1</span>What do CAP and VS tell the host about a controller?</a></li>
<li><a href="#q-002"><span class="qv-number">Q2</span>How are the Admin Queue and CC programmed, and in what order?</a></li>
<li><a href="#q-003"><span class="qv-number">Q3</span>How long does the host wait after setting EN, and how do the two ready modes differ?</a></li>
<li><a href="#q-004"><span class="qv-number">Q4</span>After clearing CC.EN, when may the host enable the controller again?</a></li>
<li><a href="#q-005"><span class="qv-number">Q5</span>May the host send commands or write doorbells while RDY=0?</a></li>
<li><a href="#q-006"><span class="qv-number">Q6</span>What does CSTS.CFS=1 mean, and how does the host recover?</a></li>
<li><a href="#q-008"><span class="qv-number">Q8</span>How do disable, the resets and shutdown differ?</a></li>
<li><a href="#q-009"><span class="qv-number">Q9</span>What survives a Controller Reset, and what must be rebuilt?</a></li>
</ol></nav>
<article class="qv-question" id="q-001" data-question="1" data-merged=""><h2><span class="qv-number">Q1</span>What do CAP and VS tell the host about a controller?</h2>
<p><strong>VS gives the specification version; CAP gives what the interface can do.</strong> CC holds the host&#x27;s choices, so CAP bits are never copied into it.</p>
<p>Common conversions: an I/O queue holds at most MQES+1 entries; TO counts 500 ms units; doorbells are 2^(2+DSTRD) bytes apart; page sizes run from 2^(12+MPSMIN) to 2^(12+MPSMAX) bytes. MQES=03FFh means 1024 entries.</p>
<p>Two controllers with the same version can still differ in optional features, so check each one.</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-001">Full explanation with figures (Chinese)</a></p>
<p class="qv-source">Sources: Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 55–58), §3.1.4 Figure 37–38 (p. 58–59), §3.5.1 (p. 105–106)</p>
</article>
<article class="qv-question" id="q-002" data-question="2" data-merged="10"><h2><span class="qv-number">Q2 · Q10</span>How are the Admin Queue and CC programmed, and in what order?</h2>
<p><strong>Wait for RDY=0, write AQA, ASQ, ACQ and CC while EN=0, and set EN=1 last.</strong> The Admin Queue is set up through registers because no queue exists yet to carry commands.</p>
<p>Both AQA sizes hold the number of entries minus one, from 2 to 4096 entries. ASQ and ACQ are aligned to the page size chosen in CC.MPS, and every Phase Tag in the Admin CQ starts at 0. With 32 entries in each queue, AQA=001F001Fh.</p>
<p>Most mistakes here are undefined behavior, not an error CQE.</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-002">Full explanation with figures (Chinese)</a></p>
<p class="qv-source">Sources: Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 59–63), §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b44">Figure 44–46</a> (p. 66–67), §3.5.1 (p. 105–106), §3.7.4 (p. 124), §4.2.3 <a href="/nvme/figure-reference/command/en/#figure-b104">Figure 104</a> (p. 151), §5.2.14 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 370)</p>
</article>
<article class="qv-question" id="q-003" data-question="3" data-merged="7"><span class="qv-anchor" id="q-007"></span><h2><span class="qv-number">Q3 · Q7</span>How long does the host wait after setting EN, and how do the two ready modes differ?</h2>
<p><strong>Count from the moment EN goes from 0 to 1 and wait for CSTS.RDY=1. The deadline depends on the ready mode.</strong></p>
<p>With Media (CC.CRIME=0) uses CRTO.CRWMT, and media must be ready when RDY=1. Independent of Media (CC.CRIME=1) uses CRTO.CRIMT; media may still be unready at RDY=1 but must be ready by CRWMT. Both fields count 500 ms units from the same starting point.</p>
<p>CRIMT=4 and CRWMT=20 mean the interface is ready within 2 s and media within 10 s. CAP.TO alone can make the host give up early, because it tops out at 127.5 s.</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-003">Full explanation with figures (Chinese)</a></p>
<p class="qv-source">Sources: Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 57), §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 64–65), §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b57">Figure 57</a> (p. 73), §3.5.3 Figure 84 (p. 109–111), §3.5.4 (p. 111–112), §4.2.3 <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 149–150), §5.2.13.1.14 Figure 243 (p. 256)</p>
</article>
<article class="qv-question" id="q-004" data-question="4" data-merged="177"><h2><span class="qv-number">Q4 · Q177</span>After clearing CC.EN, when may the host enable the controller again?</h2>
<p><strong>Wait until CSTS.RDY changes from 1 to 0; only then may EN be set to 1 again.</strong> The wait is at most CAP.TO × 500 ms.</p>
<figure class="qv-figure"><div class="qv-scroll" tabindex="0"><svg viewBox="0 0 760 300" role="img" aria-labelledby="q-004-en-f1-t"><title id="q-004-en-f1-t">Four states: disabled, enabling, ready, disabling. The host changes EN and the controller changes RDY. Clearing EN before ready, or setting EN before disable completes, is undefined.</title><defs><marker id="q-004-en-f1-ink" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" class="qv-ink"/></marker><marker id="q-004-en-f1-accent" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" class="qv-accent"/></marker><marker id="q-004-en-f1-muted" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0 L10 5 L0 10 z" class="qv-muted"/></marker></defs><rect x="10" y="20" width="190" height="70" rx="4" class="qv-box "/><text x="105" y="50" text-anchor="middle" class="qv-text"><tspan x="105" dy="0">Disabled</tspan><tspan x="105" dy="20">EN=0, RDY=0</tspan></text><rect x="560" y="20" width="190" height="70" rx="4" class="qv-box "/><text x="655" y="50" text-anchor="middle" class="qv-text"><tspan x="655" dy="0">Enabling</tspan><tspan x="655" dy="20">EN=1, RDY=0</tspan></text><rect x="560" y="210" width="190" height="70" rx="4" class="qv-box qv-soft"/><text x="655" y="240" text-anchor="middle" class="qv-text"><tspan x="655" dy="0">Ready</tspan><tspan x="655" dy="20">EN=1, RDY=1</tspan></text><rect x="10" y="210" width="190" height="70" rx="4" class="qv-box "/><text x="105" y="240" text-anchor="middle" class="qv-text"><tspan x="105" dy="0">Disabling</tspan><tspan x="105" dy="20">EN=0, RDY=1</tspan></text><path d="M200 38 L556 38" class="qv-line qv-l-accent" marker-end="url(#q-004-en-f1-accent)"/><text x="380" y="30" text-anchor="middle" class="qv-text"><tspan x="380" dy="0">Host sets EN to 1</tspan></text><path d="M560 74 L204 74" class="qv-line qv-l-muted qv-dashed" marker-end="url(#q-004-en-f1-muted)"/><text x="380" y="94" text-anchor="middle" class="qv-text qv-muted"><tspan x="380" dy="0">EN cleared before ready: undefined</tspan></text><path d="M655 90 L655 206" class="qv-line qv-l-accent" marker-end="url(#q-004-en-f1-accent)"/><text x="645" y="144" text-anchor="end" class="qv-text"><tspan x="645" dy="0">Controller sets RDY</tspan><tspan x="645" dy="20">deadline: CRTO</tspan></text><path d="M560 228 L204 228" class="qv-line qv-l-accent" marker-end="url(#q-004-en-f1-accent)"/><text x="380" y="220" text-anchor="middle" class="qv-text"><tspan x="380" dy="0">Host clears EN to 0</tspan></text><path d="M200 264 L556 264" class="qv-line qv-l-muted qv-dashed" marker-end="url(#q-004-en-f1-muted)"/><text x="380" y="284" text-anchor="middle" class="qv-text qv-muted"><tspan x="380" dy="0">EN set before disable completes: undefined</tspan></text><path d="M105 210 L105 94" class="qv-line qv-l-accent" marker-end="url(#q-004-en-f1-accent)"/><text x="115" y="144" text-anchor="start" class="qv-text"><tspan x="115" dy="0">Controller clears RDY</tspan><tspan x="115" dy="20">deadline: CAP.TO</tspan></text></svg></div></figure>
<p>Disabling is a Controller Reset: all I/O queues are deleted and unfinished commands get no CQE, so there is no need to wait for each one.</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-004">Full explanation with figures (Chinese)</a></p>
<p class="qv-source">Sources: Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 57), §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 63), §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 63–65), §3.4.5 (p. 105), §3.7.2 (p. 122–123)</p>
</article>
<article class="qv-question" id="q-005" data-question="5" data-merged=""><h2><span class="qv-number">Q5</span>May the host send commands or write doorbells while RDY=0?</h2>
<p><strong>No. The specification says commands should not be submitted until RDY=1; doing so anyway has undefined results.</strong></p>
<p>The host may fill the SQ slot in memory first, because on PCIe a command is submitted only when the SQ Tail Doorbell is written. Prepare memory, wait for RDY=1, then write the doorbell.</p>
<p>A command sent too early may get no response at all. That shows bad timing, not an unsupported command.</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-005">Full explanation with figures (Chinese)</a></p>
<p class="qv-source">Sources: Base 2.4 §1.5.19 (p. 7), §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 63), §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 65); PCIe Transport 1.4 §3.1.2 <a href="/nvme/figure-reference/init/en/#figure-p5">Figure 5–6</a> (p. 10–11)</p>
</article>
<article class="qv-question" id="q-006" data-question="6" data-merged="105 181 311"><h2><span class="qv-number">Q6 · Q105 · Q181 · Q311</span>What does CSTS.CFS=1 mean, and how does the host recover?</h2>
<p><strong>CFS=1 means a serious controller error that could not be reported through a CQE.</strong> It raises no interrupt, so the host reads CSTS when commands time out or errors keep repeating.</p>
<p>Recover with a Controller Reset first. If CFS stays 1, consider an NVM Subsystem Reset, provided CAP.NSSRS=1 and the platform can tolerate PCIe links going down. Then initialize the controller again.</p>
<p>One exception: an Offline secondary controller always reports CFS=1 and is not faulty.</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-006">Full explanation with figures (Chinese)</a></p>
<p class="qv-source">Sources: Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 65), §3.9.5 (p. 134), §5.2.2 Figure 153 (p. 185), §5.2.13.1.14 Figure 243 (p. 255–256), §8.2.7 (p. 757), §9.5 (p. 825–826)</p>
</article>
<article class="qv-question" id="q-008" data-question="8" data-merged="174"><h2><span class="qv-number">Q8 · Q174</span>How do disable, the resets and shutdown differ?</h2>
<p><strong>Disabling and Controller Reset are the same action: clearing CC.EN from 1 to 0. Shutdown is not a reset; it prepares for power removal.</strong></p>
<div class="qr-table qv-table" tabindex="0" role="region" aria-label="Scrollable table"><table><thead><tr><th scope="col">Action</th><th scope="col">Trigger</th><th scope="col">Scope</th><th scope="col">Done when</th></tr></thead><tbody><tr><th scope="row">Queue Level Reset</th><td>Delete, then Create</td><td>One I/O queue</td><td>The commands&#x27; CQEs</td></tr><tr><th scope="row">Controller Reset</th><td>CC.EN 1→0</td><td>All queues of one controller</td><td>RDY=0</td></tr><tr><th scope="row">NVM Subsystem Reset</th><td>Write 4E564D65h to NSSR</td><td>The whole subsystem or a domain</td><td>NSSRO after reconnecting</td></tr><tr><th scope="row">Controller Shutdown</th><td>CC.SHN=01b or 10b</td><td>One controller</td><td>SHST=10b</td></tr></tbody></table></div>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-008">Full explanation with figures (Chinese)</a></p>
<p class="qv-source">Sources: Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b43">Figure 43</a> (p. 66), §3.6.1 (p. 114–115), §3.7.1 (p. 120–122), §3.7.2 (p. 122–123), §3.7.3 (p. 124), §9.1 (p. 825); PCIe Transport 1.4 §3.3 (p. 11)</p>
</article>
<article class="qv-question" id="q-009" data-question="9" data-merged="21 178"><h2><span class="qv-number">Q9 · Q21 · Q178</span>What survives a Controller Reset, and what must be rebuilt?</h2>
<p><strong>AQA, ASQ and ACQ keep their values, but the Admin Queue is empty, every I/O queue is deleted and CC must be written again.</strong></p>
<p>Rebuild in this order: clear every Phase Tag in the Admin CQ → write CC → set EN=1 and wait for RDY=1 → set the features you need → create CQs, then SQs → submit the Asynchronous Event Requests again.</p>
<p>A preserved address does not make old CQEs valid. If the Phase Tags are not cleared, the host takes leftovers from before the reset for new completions.</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/initialization.html#q-009">Full explanation with figures (Chinese)</a></p>
<p class="qv-source">Sources: Base 2.4 §3.1.4 <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 63), §3.7.2 (p. 122–123), §3.7.4 (p. 124), §4.2.4 (p. 156–157), §4.4 Figure 126–127 (p. 167–168), §5.2.30 <a href="/nvme/figure-reference/features/en/#figure-b466">Figure 466</a> (p. 458–459); PCIe Transport 1.4 §3.3 (p. 11)</p>
</article>
</main></div>
<script>
(function(){
 const id=location.hash.slice(1),old=/^(q-\d{3})-a-\d{2}$/.exec(id);
 if(old&&!document.getElementById(id))location.replace('#'+old[1]);
 const toggle=document.querySelector('[data-theme-toggle]'),root=document.documentElement;
 if(toggle)toggle.addEventListener('click',()=>{const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;root.dataset.theme=dark?'light':'dark';});
})();
</script>
