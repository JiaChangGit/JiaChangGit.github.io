---
layout: post
title: "NVMe Self-Study Bank · Identify: getting to know controllers and namespaces"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/identify/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/identify.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/identify/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Registers describe only the basics, and the Identify command supplies the rest. This volume covers choosing the right data, reading the common fields, and why several namespace lists exist. The second half covers three practical matters: declared support that does not match behaviour, what to read again after namespaces change, and what a firmware update can alter.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-044"><span class="qv-number">Q44</span>How does one Identify command return so many kinds of data?</a></li>
<li><a href="#q-049"><span class="qv-number">Q49</span>How are the identity and capability fields of Identify Controller read?</a></li>
<li><a href="#q-339"><span class="qv-number">Q339</span>Which LBA formats does a namespace support, and which one is in use?</a></li>
<li><a href="#q-045"><span class="qv-number">Q45</span>How do the active and allocated namespace lists differ?</a></li>
<li><a href="#q-340"><span class="qv-number">Q340</span>UUID, NGUID, EUI64 or NSID: which one identifies a disk?</a></li>
<li><a href="#q-050"><span class="qv-number">Q50</span>Identify declares support but the command fails. What went wrong?</a></li>
<li><a href="#q-051"><span class="qv-number">Q51</span>Which data must be read again after namespaces change?</a></li>
<li><a href="#q-052"><span class="qv-number">Q52</span>Which Identify data changes after a firmware update or a reset?</a></li>
</ol></nav>
<article class="qv-question" id="q-044" data-question="44" data-merged="46 47 48"><span class="qv-anchor" id="q-046"></span><span class="qv-anchor" id="q-047"></span><span class="qv-anchor" id="q-048"></span><h2><span class="qv-number">Q44 · Q46 · Q47 · Q48</span>How does one Identify command return so many kinds of data?</h2>
<h3>Answer</h3><p>The CNS field selects it. Each CNS value returns different data, such as the controller&#x27;s capabilities, the attributes of one namespace, or a list of namespaces.</p>
<h3>Why</h3><p>The data describes different things, so some CNS values also need an NSID to name the namespace, and some need a CSI to name the command set.</p>
<h3>Easily confused</h3><p>An unsupported CNS gives Invalid Field in Command. If the namespace&#x27;s command set does not support that CNS, the status is Invalid I/O Command Set.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b336">Figure 336</a> (p. 338–339), <a href="/nvme/figure-reference/identify/en/#figure-b333">Figure 333–334</a> (p. 337), Figure 337 (p. 340), §5.2.14 (p. 337)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-044">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-049" data-question="49" data-merged=""><h2><span class="qv-number">Q49</span>How are the identity and capability fields of Identify Controller read?</h2>
<h3>Answer</h3><p>Identity fields say what this is: SN is the serial number, MN the model, and FR the firmware revision now running. Capability fields say what it can do: OACS and ONCS list optional commands, and MDTS limits the data one command may transfer.</p>
<h3>Why</h3><p>Many features are optional, so the host reads these fields before it knows which commands it can send.</p>
<h3>Easily confused</h3><p>MDTS of 0 means no limit, not that no data may be transferred.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 340), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 342), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 352–353), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 370–371), §4.7.1 (p. 174)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-049">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-339" data-question="339" data-merged=""><h2><span class="qv-number">Q339</span>Which LBA formats does a namespace support, and which one is in use?</h2>
<h3>Answer</h3><p>Read Identify Namespace. It holds a list of formats, each with the size of an LBA, the metadata that comes with it and its relative performance. FLBAS points to the one in use.</p>
<h3>Why</h3><p>The list only says what can be chosen. Changing to another format takes a Format command, and the existing data is lost.</p>
<h3>Easily confused</h3><p>An entry whose LBA size is 0 is supported but not available at the moment.</p>
<p class="qv-source">Read from: NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/en/#figure-n123">Figure 123</a> (p. 86), <a href="/nvme/figure-reference/identify/en/#figure-n125">Figure 125</a> (p. 94), Figure 192 (p. 161), Figure 193 (p. 162)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-339">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-045" data-question="45" data-merged=""><h2><span class="qv-number">Q45</span>How do the active and allocated namespace lists differ?</h2>
<h3>Answer</h3><p>The active list holds the namespaces attached to this controller and ready to use. The allocated list holds every namespace that exists in the NVM subsystem, including those not attached here.</p>
<h3>Why</h3><p>Existing and being attached are separate: a namespace is created first and attached to a controller afterwards. Managing space needs the full list, while reading and writing needs only the attached ones.</p>
<h3>Easily confused</h3><p>An NSID is a number, not an identity. To confirm that two are the same namespace, compare its identifier (EUI64, NGUID or UUID).</p>
<p class="qv-source">Read from: Base 2.4 §5.2.14.2.2 (p. 387), §5.2.14.2.9 (p. 395), Figure 65–66 (p. 79), §5.2.14.2.3 (p. 387), §4.7.1 (p. 174–175)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-045">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-340" data-question="340" data-merged=""><h2><span class="qv-number">Q340</span>UUID, NGUID, EUI64 or NSID: which one identifies a disk?</h2>
<h3>Answer</h3><p>Use the UUID, the NGUID or the EUI64, not the NSID. The first three are globally unique and stay fixed for as long as the namespace exists.</p>
<h3>Why</h3><p>An NSID is only a number. After a namespace is deleted, the same number may go to a new one that holds different data.</p>
<h3>Easily confused</h3><p>A controller has to offer at least one of the three but not necessarily all, so check which ones it reports.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b342">Figure 342</a> (p. 387–388), §5.2.14.2.3 (p. 387), §4.7.1 (p. 174–175)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-340">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-050" data-question="50" data-merged="53 297 298"><span class="qv-anchor" id="q-053"></span><h2><span class="qv-number">Q50 · Q53 · Q297 · Q298</span>Identify declares support but the command fails. What went wrong?</h2>
<h3>Answer</h3><p>Perhaps nothing. Support means only that the controller knows the command and can process it. Whether this attempt succeeds also depends on its fields, the state of the namespace and other conditions.</p>
<h3>Why</h3><p>Look at the status first. Only Invalid Command Opcode contradicts declared support. Any other status tells why this attempt failed, so follow its meaning.</p>
<h3>Easily confused</h3><p>For a single command, read the Commands Supported and Effects log. It lists for each Opcode whether it is supported and what it may change.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 228–229), §5.2.13.1.6 (p. 227), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 352–353), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-050">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-051" data-question="51" data-merged="304"><h2><span class="qv-number">Q51 · Q304</span>Which data must be read again after namespaces change?</h2>
<h3>Answer</h3><p>It depends on what changed. Attaching or detaching affects the active list, creating or deleting affects the allocated list, and formatting changes the namespace&#x27;s own attributes.</p>
<h3>Why</h3><p>What the host read earlier is a snapshot and does not update itself. The controller can send an asynchronous event and then name the namespaces in the Changed Attached Namespace List.</p>
<h3>Easily confused</h3><p>An event says only that something changed. Reading Identify again shows what it became.</p>
<p class="qv-source">Read from: Base 2.4 Figure 155 (p. 186), §5.2.13.1.5 (p. 226), §8.1.17 (p. 660), <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 229)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-051">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-052" data-question="52" data-merged=""><h2><span class="qv-number">Q52</span>Which Identify data changes after a firmware update or a reset?</h2>
<h3>Answer</h3><p>After new firmware is activated successfully, FR shows the new revision, and supported features and limits may change too. A plain reset or power cycle does not normally change these capabilities.</p>
<h3>Why</h3><p>Firmware implements the capabilities, so after it changes the host should read Identify, CAP and the support lists again.</p>
<h3>Easily confused</h3><p>A reset does not change a namespace&#x27;s identifier. It stays fixed from creation to deletion.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 340), <a href="/nvme/figure-reference/logs/en/#figure-b217">Figure 217</a> (p. 229), §3.11 (p. 135–137), §3.11.1 (p. 137–138), §5.2.14.2.3 (p. 387)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-052">Detailed explanation with figures (Chinese)</a></p>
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
