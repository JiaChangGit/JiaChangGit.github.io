---
layout: post
title: "NVMe Self-Study Bank · Log pages: status, history and support"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/logs/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/logs.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/logs/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A log page is data the controller keeps ready for the host, read with the Get Log Page command. This volume covers finding out which logs exist, choosing the right one, naming the target, and reading a large log completely in pieces. It ends with what remains once a log is full or the controller has been reset.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-069"><span class="qv-number">Q69</span>Which logs does the controller have, and does a failed read mean no support?</a></li>
<li><a href="#q-071"><span class="qv-number">Q71</span>Which log answers a given question?</a></li>
<li><a href="#q-070"><span class="qv-number">Q70</span>How do Error Information and SMART differ?</a></li>
<li><a href="#q-074"><span class="qv-number">Q74</span>How does the host say whose data it wants from a log?</a></li>
<li><a href="#q-075"><span class="qv-number">Q75</span>How is a large log read in pieces?</a></li>
<li><a href="#q-077"><span class="qv-number">Q77</span>What if a log changes while it is being read?</a></li>
<li><a href="#q-343"><span class="qv-number">Q343</span>How do the two kinds of telemetry differ?</a></li>
<li><a href="#q-344"><span class="qv-number">Q344</span>Telemetry has several data areas. Which one should be collected?</a></li>
<li><a href="#q-078"><span class="qv-number">Q78</span>Do old entries disappear when a log is full?</a></li>
<li><a href="#q-079"><span class="qv-number">Q79</span>Which logs remain after a reset or power loss?</a></li>
<li><a href="#q-081"><span class="qv-number">Q81</span>How can the host tell what a command will affect before sending it?</a></li>
</ol></nav>
<article class="qv-question" id="q-069" data-question="69" data-merged="80"><span class="qv-anchor" id="q-080"></span><h2><span class="qv-number">Q69 · Q80</span>Which logs does the controller have, and does a failed read mean no support?</h2>
<h3>Answer</h3><p>Read Supported Log Pages. It has one entry for every kind of log, and the LSUPP bit says whether it is supported.</p>
<h3>Why</h3><p>A failed read does not always mean no support, so check the status. Invalid Log Page means that there is no such log. Invalid Field in Command usually means that the log exists but was asked for wrongly, for example with the wrong NSID or starting position.</p>
<h3>Easily confused</h3><p>The list is not fixed. Another interface or another command set may give a different one.</p>
<p class="qv-source">Read from: Base 2.4 Figure 210 (p. 217), <a href="/nvme/figure-reference/logs/en/#figure-b211">Figure 211</a> (p. 217–218), §5.2.13 (p. 213), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 355–356)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-069">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-071" data-question="71" data-merged="72 73"><span class="qv-anchor" id="q-072"></span><span class="qv-anchor" id="q-073"></span><h2><span class="qv-number">Q71 · Q72 · Q73</span>Which log answers a given question?</h2>
<h3>Answer</h3><p>First decide what kind of question it is, whether about the present state, past records, recent changes or supported abilities. Each log answers one kind.</p>
<h3>Why</h3><p>For the progress of a sanitize, read Sanitize Status. For major events in the past, read Persistent Event. For which namespaces changed, read the Changed Attached Namespace List.</p>
<h3>Easily confused</h3><p>A successful read only means that the data arrived. Whether the operation succeeded is found in the contents.</p>
<p class="qv-source">Read from: Base 2.4 Figure 209 (p. 215–216), <a href="/nvme/figure-reference/maintenance/en/#figure-b215">Figure 215</a> (p. 226), <a href="/nvme/figure-reference/maintenance/en/#figure-b218">Figure 218</a> (p. 230), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 314–316), §5.2.13.1.5 (p. 226)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-071">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-070" data-question="70" data-merged="203"><h2><span class="qv-number">Q70 · Q203</span>How do Error Information and SMART differ?</h2>
<h3>Answer</h3><p>Error Information explains a single error, naming the command, the field and the status. SMART / Health describes the whole device, with any present warnings and how much it has been used.</p>
<h3>Why</h3><p>One serves to trace a cause and the other to judge health. A badly filled command leaves an error record on a healthy device, and a worn device may still complete every command.</p>
<h3>Easily confused</h3><p>SMART warnings show the state at the moment of reading, not what happened before.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b212">Figure 212</a> (p. 218–219), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 221–223), §5.2.13.1.3 (p. 220)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-070">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-074" data-question="74" data-merged="76"><span class="qv-anchor" id="q-076"></span><h2><span class="qv-number">Q74 · Q76</span>How does the host say whose data it wants from a log?</h2>
<h3>Answer</h3><p>It depends on what the log describes. For a controller or the whole subsystem, the NSID is 0 or the broadcast value. For a resource such as an Endurance Group, the LSI field holds its identifier.</p>
<h3>Why</h3><p>Every command has an NSID, but most logs have nothing to do with a namespace. Naming one for such a log gives Invalid Field in Command.</p>
<h3>Easily confused</h3><p>One vendor-specific log number may have several definitions, and the UUID Index then selects among them.</p>
<p class="qv-source">Read from: Base 2.4 Figure 209 (p. 215–216), §5.2.13.1 (p. 216–217), <a href="/nvme/figure-reference/logs/en/#figure-b205">Figure 205</a> (p. 214), <a href="/nvme/figure-reference/logs/en/#figure-b208">Figure 208</a> (p. 214–215), §8.1.31 (p. 737–738)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-074">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-075" data-question="75" data-merged=""><h2><span class="qv-number">Q75</span>How is a large log read in pieces?</h2>
<h3>Answer</h3><p>Each command gives a starting position and a length. The next piece starts where the last one ended, until the whole log has been read.</p>
<h3>Why</h3><p>A log may be larger than one command can transfer, or than the memory the host can spare, so it is read in pieces.</p>
<h3>Easily confused</h3><p>The controller does not check that the pieces join up. Every read can succeed and still leave a gap. Asking for more than the log holds returns undefined contents at the end, which must not be used as data.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b204">Figure 204</a> (p. 213), Figure 206 (p. 214), <a href="/nvme/figure-reference/logs/en/#figure-b208">Figure 208</a> (p. 215), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 355–356)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-075">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-077" data-question="77" data-merged=""><h2><span class="qv-number">Q77</span>What if a log changes while it is being read?</h2>
<h3>Answer</h3><p>Some logs carry a version number. Note it before reading and check it again afterwards. The pieces belong together only if it is the same, and otherwise the log must be read again.</p>
<h3>Why</h3><p>Reading in pieces takes several commands. The controller may update the contents in between, so the first and last parts can come from different moments.</p>
<h3>Easily confused</h3><p>The commands still succeed when this happens, so the status does not show it. For a log without a version number, do not assume that the pieces share one moment.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b223">Figure 223</a> (p. 237), §8.1.30 (p. 734), §5.2.13.1.14 (p. 245), <a href="/nvme/figure-reference/logs/en/#figure-b233">Figure 233</a> (p. 247), <a href="/nvme/figure-reference/logs/en/#figure-b232">Figure 232</a> (p. 246)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-077">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-343" data-question="343" data-merged=""><h2><span class="qv-number">Q343</span>How do the two kinds of telemetry differ?</h2>
<h3>Answer</h3><p>They differ in who decides to capture. Host-initiated telemetry is a snapshot the host asks for when it sees a problem. Controller-initiated telemetry is taken by the controller when it notices something itself, and it then tells the host.</p>
<h3>Why</h3><p>Both hold the controller&#x27;s internal state in a vendor format. The host only collects it completely and passes it on.</p>
<h3>Easily confused</h3><p>There is only one set of controller-initiated data and a newer one replaces it, so read it soon after the notice.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.30 (p. 733–735), Figure 220 (p. 232–233), <a href="/nvme/figure-reference/logs/en/#figure-b223">Figure 223</a> (p. 235–237), Figure 155 (p. 186)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-343">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-344" data-question="344" data-merged=""><h2><span class="qv-number">Q344</span>Telemetry has several data areas. Which one should be collected?</h2>
<h3>Answer</h3><p>Collect up to the largest one where possible. Every area starts at the same point, so a larger one contains the smaller ones and tells more.</p>
<h3>Why</h3><p>The split lets someone first judge from a small one whether the problem is already known, and look at a large one only when needed.</p>
<h3>Easily confused</h3><p>The fourth area is the largest, but the controller prepares it only after the host declares support through Host Behavior Support.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.30 (p. 733–734), Figure 220 (p. 232), Figure 491 (p. 475)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-344">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-078" data-question="78" data-merged="210"><h2><span class="qv-number">Q78 · Q210</span>Do old entries disappear when a log is full?</h2>
<h3>Answer</h3><p>Yes, though each log discards in its own way. For Error Information the recommendation is to drop the oldest entry. For Persistent Event the vendor decides, and an important event may stay while a newer one goes.</p>
<h3>Why</h3><p>A missing record therefore does not prove that nothing happened.</p>
<h3>Easily confused</h3><p>The running count is separate from the records. The error count keeps rising after entries are pushed out, so a jump in the numbers shows how many are missing.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.13.1.2 (p. 218), <a href="/nvme/figure-reference/logs/en/#figure-b212">Figure 212</a> (p. 218), §5.2.13.1.14 (p. 244), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 356), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 364)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-078">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-079" data-question="79" data-merged=""><h2><span class="qv-number">Q79</span>Which logs remain after a reset or power loss?</h2>
<h3>Answer</h3><p>Those about lifetime and history remain, such as the SMART totals and Persistent Event. The entries of Error Information should be cleared by a reset or power cycle, but its error count carries on.</p>
<h3>Why</h3><p>How long a log is kept follows from its purpose. Lifetime data cannot return to zero at every restart.</p>
<h3>Easily confused</h3><p>Fields that show a present state are neither kept nor lost. They describe only the moment of reading.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b212">Figure 212</a> (p. 218), §5.2.13.1.3 (p. 220), §5.2.13.1.14 (p. 244–245), <a href="/nvme/figure-reference/logs/en/#figure-b223">Figure 223</a> (p. 235–237)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-079">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-081" data-question="81" data-merged="319"><h2><span class="qv-number">Q81 · Q319</span>How can the host tell what a command will affect before sending it?</h2>
<h3>Answer</h3><p>Read Commands Supported and Effects. Each Opcode has an entry saying whether it is supported, whether it can change data, the abilities of a namespace or of the controller, and how wide its effects are.</p>
<h3>Why</h3><p>The host can pause the work that would be affected and afterwards query again whatever may have changed.</p>
<h3>Easily confused</h3><p>The entry lists possible effects, covering every option of the command. It does not say that each one happens every time.</p>
<p class="qv-source">Read from: Base 2.4 Figure 216 (p. 227), <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 228–229), <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 229), §5.2.13.1.6 (p. 227)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-081">Detailed explanation with figures (Chinese)</a></p>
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
