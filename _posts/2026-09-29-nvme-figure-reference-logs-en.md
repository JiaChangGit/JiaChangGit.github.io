---
layout: post
title: "NVMe Figures and Situations · Health, Events and Diagnostic Logs"
date: 2026-09-29 09:00:00 +0800
categories: [nvme]
permalink: /nvme/figure-reference/logs/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Series and editions"><a href="/nvme/figure-reference/en/">Figure index</a><a href="/DOCS/nvme-quick-reference/logs.html">Detailed edition (Chinese)</a><a href="/nvme/figure-reference/logs/zh-tw/">中文重點版</a><a href="/nvme/question-bank/en/">Question bank</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe figures and situations · Key points</p><p class="qv-intro">A number in a log is one of three things: a present state, a count since manufacture, or a snapshot taken at some time. This volume practises telling them apart before drawing a conclusion.</p><p class="qv-note">Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="exercises" aria-label="Situations in this volume"><ol>
<li><a href="#exercise-logs-01"><span class="qv-number">Situation 1</span>Percentage Used is over 100. Is the drive finished?</a></li>
<li><a href="#exercise-logs-02"><span class="qv-number">Situation 2</span>Does the difference in Data Units Written give the exact amount written?</a></li>
<li><a href="#exercise-logs-03"><span class="qv-number">Situation 3</span>Does naming an NSID return the SMART data of that namespace?</a></li>
<li><a href="#exercise-logs-04"><span class="qv-number">Situation 4</span>Two namespaces raise a warning. Is it two problems or one?</a></li>
<li><a href="#exercise-logs-05"><span class="qv-number">Situation 5</span>No self-test is running. Why are a progress and a failing LBA still shown?</a></li>
<li><a href="#exercise-logs-06"><span class="qv-number">Situation 6</span>Telemetry was read in parts. How can one tell they belong together?</a></li>
<li><a href="#exercise-logs-07"><span class="qv-number">Situation 7</span>Why is the second entry of the Persistent Event Log always misplaced?</a></li>
<li><a href="#figure-index"><span class="qv-number">Lookup</span>Other figures of this volume</a></li>
</ol></nav>
<article class="qv-question" id="exercise-logs-01" data-situation="logs-01"><span class="qv-anchor" id="figure-b213"></span><h2><span class="qv-number">Situation 1</span>Percentage Used is over 100. Is the drive finished?</h2>
<h3>Answer</h3><p>No. It is an estimate of wear, and the specification lets it pass 100. Whether the drive works is told by other fields and by actual I/O.</p>
<h3>Where to look</h3><p>Keep three things in Figure 213 apart: Critical Warning is a present warning, Available Spare is the spare capacity left, and Percentage Used is the estimated wear.</p>
<h3>Easily misread</h3><p>Merged into one health score, the reason disappears.</p>
<p class="qv-source">Figures: Base 2.4 Figure 213 (p. 221), Figure 213 (p. 221), Figure 213 (p. 221), Figure 213 (p. 223)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-01">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-logs-02" data-situation="logs-02"><h2><span class="qv-number">Situation 2</span>Does the difference in Data Units Written give the exact amount written?</h2>
<h3>Answer</h3><p>No, only roughly. It counts in large units and rounds up, so each of the two readings carries a small error.</p>
<h3>Where to look</h3><p>Figure 213 gives the unit and the rounding. For one command, use its NLB and the LBA size instead.</p>
<h3>Easily misread</h3><p>It is what the host wrote, not what was written to the NAND.</p>
<p class="qv-source">Figures: Base 2.4 <a href="#figure-b213">Figure 213</a> (p. 222), <a href="#figure-b213">Figure 213</a> (p. 223); NVM Command Set 1.3 <a href="/nvme/figure-reference/io/en/#figure-n71">Figure 71</a> (p. 54), <a href="/nvme/figure-reference/identify/en/#figure-n125">Figure 125</a> (p. 94)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-02">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-logs-03" data-situation="logs-03"><span class="qv-anchor" id="figure-b225"></span><h2><span class="qv-number">Situation 3</span>Does naming an NSID return the SMART data of that namespace?</h2>
<h3>Answer</h3><p>No. This revision defines nothing in SMART that is specific to a namespace. Even a controller that accepts an NSID returns the same data as for the whole controller.</p>
<h3>Where to look</h3><p>Whether an NSID may be given is in LPA of Figure 338. Whose data is returned is explained in §5.2.13.1.3, before the table.</p>
<h3>Easily misread</h3><p>Copying it to every namespace and adding it up counts the same amount several times.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 355–356), §5.2.13.1.3 (p. 220), Figure 225 (p. 238–239)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-03">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-logs-04" data-situation="logs-04"><span class="qv-anchor" id="figure-b205"></span><h2><span class="qv-number">Situation 4</span>Two namespaces raise a warning. Is it two problems or one?</h2>
<h3>Answer</h3><p>See whether they belong to the same Endurance Group. If so, there is one source.</p>
<h3>Where to look</h3><p>Read ENDGID of each namespace from Identify, then the Endurance Group log with that number. The number goes into LSI, not NSID.</p>
<h3>Easily misread</h3><p>An NSID in LSI returns the data of another group.</p>
<p class="qv-source">Figures: NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 92); Base 2.4 Figure 205 (p. 214), <a href="#figure-b225">Figure 225</a> (p. 238)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-04">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-logs-05" data-situation="logs-05"><h2><span class="qv-number">Situation 5</span>No self-test is running. Why are a progress and a failing LBA still shown?</h2>
<h3>Answer</h3><p>Because those fields mean nothing at the moment and should not be shown. Other fields say whether a test is running and whether a result is valid.</p>
<h3>Where to look</h3><p>For the progress, read the current operation in Figure 218 first. For the failing LBA, read the valid bits and the result code in Figure 219.</p>
<h3>Easily misread</h3><p>A 0 may simply be unfilled. It does not mean that LBA 0 is bad.</p>
<p class="qv-source">Figures: Base 2.4 <a href="/nvme/figure-reference/maintenance/en/#figure-b218">Figure 218</a> (p. 230), <a href="/nvme/figure-reference/maintenance/en/#figure-b219">Figure 219</a> (p. 231), <a href="/nvme/figure-reference/maintenance/en/#figure-b219">Figure 219</a> (p. 231), <a href="/nvme/figure-reference/maintenance/en/#figure-b219">Figure 219</a> (p. 232)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-05">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-logs-06" data-situation="logs-06"><span class="qv-anchor" id="figure-b223"></span><span class="qv-anchor" id="figure-b204"></span><h2><span class="qv-number">Situation 6</span>Telemetry was read in parts. How can one tell they belong together?</h2>
<h3>Answer</h3><p>Compare the generation number in the header. Note it before reading and check it again afterwards. Only if it is unchanged do the parts belong together.</p>
<h3>Where to look</h3><p>The number and the extent of each area are in the header in Figure 223. While reading in parts, mind RAE, so that the controller does not think you are done.</p>
<h3>Easily misread</h3><p>If the number changed, read everything again and do not replace only the last parts.</p>
<p class="qv-source">Figures: Base 2.4 Figure 223 (p. 237), Figure 223 (p. 237), Figure 223 (p. 236–237), Figure 204 (p. 213)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-06">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<article class="qv-question" id="exercise-logs-07" data-situation="logs-07"><span class="qv-anchor" id="figure-b232"></span><span class="qv-anchor" id="figure-b233"></span><span class="qv-anchor" id="figure-b234"></span><h2><span class="qv-number">Situation 7</span>Why is the second entry of the Persistent Event Log always misplaced?</h2>
<h3>Answer</h3><p>The entries differ in length, so each header tells where the next entry starts. The length of the header and the length of the content are two fields.</p>
<h3>Where to look</h3><p>They are EHL and EL in Figure 234. EL already includes the vendor part, VSIL, which must not be added again. The log header and its total length are in Figure 233.</p>
<h3>Easily misread</h3><p>A context has to be established before reading, with the actions in Figure 232.</p>
<p class="qv-source">Figures: Base 2.4 Figure 232 (p. 246), Figure 233 (p. 247), Figure 234 (p. 249), Figure 234 (p. 250)</p>
<p class="qv-more"><a href="/DOCS/nvme-quick-reference/logs.html#exercise-logs-07">Detailed explanation with a drawing (Chinese)</a></p>
</article>
<section class="qv-question" id="figure-index"><h2>Other figures of this volume</h2><p>The situations above do not open these, but they are often looked up.</p><ul class="qv-figures"><li id="figure-b221"><span class="qv-number">Base 2.4 Figure 221</span> Telemetry Host-Initiated Log Page<br>The header of host-initiated telemetry: where each area ends and which generation it is. Compare it with the controller-initiated one. (p. 234–235)</li><li id="figure-b236"><span class="qv-number">Base 2.4 Figure 236</span> Persistent Event Log Event Types<br>The list of event types, each pointing to the format of its content. (p. 251)</li><li id="figure-p75"><span class="qv-number">PCIe Transport 1.4 Figure 75</span> EOM Header<br>The header of the eye opening measurement: whether it is finished and how many descriptors follow. (p. 42–43)</li><li id="figure-p76"><span class="qv-number">PCIe Transport 1.4 Figure 76</span> EOM Lane Descriptor<br>The result of one lane: whether the measurement succeeded and where the four edges of the eye are. (p. 43–45)</li><li id="figure-b208"><span class="qv-number">Base 2.4 Figure 208</span> Get Log Page – Command Dword 14<br>Whether the start of a log read is a byte position or an index, and which command set it belongs to. See <a href="/nvme/figure-reference/command/en/#exercise-command-05">Situation 5 of “Commands, Data Pointers and Completion Status”</a>. (p. 214–215)</li><li id="figure-b211"><span class="qv-number">Base 2.4 Figure 211</span> LID Supported and Effects Data Structure<br>Whether each log page is supported and whether its start may be an index. See <a href="/nvme/figure-reference/identify/en/#exercise-identify-07">Situation 7 of “Identify, Namespaces and Data Formats”</a>. (p. 217–218)</li><li id="figure-b212"><span class="qv-number">Base 2.4 Figure 212</span> Error Information Log Entry Data Structure<br>One error entry: which command, and which byte and bit were wrong. See <a href="/nvme/figure-reference/command/en/#exercise-command-02">Situation 2 of “Commands, Data Pointers and Completion Status”</a>. (p. 218–220)</li><li id="figure-b217"><span class="qv-number">Base 2.4 Figure 217</span> Commands Supported and Effects Data Structure<br>Whether each command is supported and what it may affect. See <a href="/nvme/figure-reference/command/en/#exercise-command-06">Situation 6 of “Commands, Data Pointers and Completion Status”</a>. (p. 228–229)</li></ul></section>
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
