---
layout: post
title: "NVMe Self-Study Bank · Errors: understanding why a command failed"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/errors/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/errors.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/errors/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">When a command fails, the controller gives the reason in the Status field of the CQE and sometimes leaves more in a log. This volume starts with status codes that are easily misread, then covers how far one error reaches, and ends with using the logs to find the cause and judging records that do not agree. How to read the parts of the Status field is covered in the commands volume.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-094"><span class="qv-number">Q94</span>When status names look alike, how do you know what to correct?</a></li>
<li><a href="#q-096"><span class="qv-number">Q96</span>Where is the problem with Data Transfer Error, Internal Error and Namespace Not Ready?</a></li>
<li><a href="#q-346"><span class="qv-number">Q346</span>Which statuses mean that the data read cannot be used?</a></li>
<li><a href="#q-097"><span class="qv-number">Q97</span>When a command is aborted, how does the status tell who caused it?</a></li>
<li><a href="#q-104"><span class="qv-number">Q104</span>Does one failed command affect the others?</a></li>
<li><a href="#q-099"><span class="qv-number">Q99</span>Does every failed command add an entry to the Error Information log?</a></li>
<li><a href="#q-100"><span class="qv-number">Q100</span>How is an error entry traced back to the command and the field?</a></li>
<li><a href="#q-106"><span class="qv-number">Q106</span>When different records disagree, how do you judge whether the firmware is wrong?</a></li>
</ol></nav>
<article class="qv-question" id="q-094" data-question="94" data-merged="95"><span class="qv-anchor" id="q-095"></span><h2><span class="qv-number">Q94 · Q95</span>When status names look alike, how do you know what to correct?</h2>
<h3>Answer</h3><p>Look at two things: what the status talks about and which command returned it. &quot;Not enough capacity&quot; from different commands means capacity at different levels.</p>
<h3>Why</h3><p>A Command Specific status is read together with its command, so going by the name alone leads to the wrong correction.</p>
<h3>Easily confused</h3><p>A name that sounds like a failure may not be one. For Firmware Commit, Firmware Activation Requires Controller Level Reset means the image is stored and only a reset is missing.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b104">Figure 104</a> (p. 151–152), Figure 449 (p. 448), Figure 165 (p. 195), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 150), Figure 189 (p. 204)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-094">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-096" data-question="96" data-merged=""><h2><span class="qv-number">Q96</span>Where is the problem with Data Transfer Error, Internal Error and Namespace Not Ready?</h2>
<h3>Answer</h3><p>Data Transfer Error means the data did not move properly between the host and the controller. Internal Error is a fault inside the controller. Namespace Not Ready means the namespace cannot be accessed for now.</p>
<h3>Why</h3><p>The first two say that the command did not succeed and that received data must not be used. The last may only need time, and DNR tells whether a later retry may succeed.</p>
<h3>Easily confused</h3><p>CSTS.RDY of 1 says that the controller is ready. It does not promise that the namespaces are.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 150), §9.3 (p. 825), §9.4 (p. 825), §3.5.3 (p. 110)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-096">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-346" data-question="346" data-merged=""><h2><span class="qv-number">Q346</span>Which statuses mean that the data read cannot be used?</h2>
<h3>Answer</h3><p>Look at the Media and Data Integrity Errors. Unrecovered Read Error means the data on the media could not be recovered. The ones named Check Error mean the data could be read but does not match its protection information.</p>
<h3>Why</h3><p>Neither kind of data may be used. The first needs another copy; the second also raises the question of where the data was altered.</p>
<h3>Easily confused</h3><p>Compare Failure and Deallocated or Unwritten Logical Block belong to the same type but do not mean damaged data.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b107">Figure 107</a> (p. 154–155), §9.4 (p. 825); NVM Command Set 1.3 §5.9 (p. 165)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-346">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-097" data-question="97" data-merged=""><h2><span class="qv-number">Q97</span>When a command is aborted, how does the status tell who caused it?</h2>
<h3>Answer</h3><p>The status of an aborted command names the cause: the host asked for it, its SQ was deleted, the other command of its pair failed, or power is about to be lost.</p>
<h3>Why</h3><p>The command itself was not filled in wrongly. Checking its fields finds nothing, so look at what else was happening.</p>
<h3>Easily confused</h3><p>Not every aborted command gets a CQE. After a reset or the deletion of its SQ there may be no answer at all.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147–148), §3.4.2 (p. 102), §3.7.3 (p. 124), §3.7.2 (p. 123)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-097">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-104" data-question="104" data-merged=""><h2><span class="qv-number">Q104</span>Does one failed command affect the others?</h2>
<h3>Answer</h3><p>Usually not. Most errors concern only that command. The queue is still sound and the other commands should go on.</p>
<h3>Why</h3><p>How far an error reaches depends on what broke: the command alone, a whole queue, or even the Admin Queue. Each case is recovered differently.</p>
<h3>Easily confused</h3><p>Whether to send the failed command again is the host&#x27;s decision. Once a failure is reported, the controller does not repeat the command on its own.</p>
<p class="qv-source">Read from: Base 2.4 §9.1 (p. 825), §3.3.1.2 (p. 89), §9.5 (p. 825–826)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-104">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-099" data-question="99" data-merged="103 301"><span class="qv-anchor" id="q-103"></span><h2><span class="qv-number">Q99 · Q103 · Q301</span>Does every failed command add an entry to the Error Information log?</h2>
<h3>Answer</h3><p>No. It depends on More in the CQE. A 1 says that this command has more information in the Error Information log. A 0 says there is none, so finding no entry is normal.</p>
<h3>Why</h3><p>The log adds what does not fit in a CQE. It is not a list of every failed command.</p>
<h3>Easily confused</h3><p>Even with More at 1 and nothing found, do not blame the firmware at once. First rule out a reset that emptied the log, newer entries that pushed it out, and asking the wrong controller.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b101">Figure 101</a> (p. 145), §5.2.13.1.2 (p. 218), §5.2.13.1.2 (p. 218)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-099">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-100" data-question="100" data-merged="101 102"><span class="qv-anchor" id="q-101"></span><span class="qv-anchor" id="q-102"></span><h2><span class="qv-number">Q100 · Q101 · Q102</span>How is an error entry traced back to the command and the field?</h2>
<h3>Answer</h3><p>SQID and CID identify the command. Parameter Error Location points to the place inside it. Error Count is the number of the error itself and tells new from old.</p>
<h3>Why</h3><p>A CQE only names the kind of error. The entry points to the place, which saves much guessing.</p>
<h3>Easily confused</h3><p>A CID is reused once its command is finished. Matching the number alone can pick the wrong command, so use Error Count and the time as well.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b212">Figure 212</a> (p. 218), <a href="/nvme/figure-reference/logs/en/#figure-b212">Figure 212</a> (p. 219), <a href="/nvme/figure-reference/logs/en/#figure-b212">Figure 212</a> (p. 219), <a href="/nvme/figure-reference/command/en/#figure-b92">Figure 92</a> (p. 139)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-100">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-106" data-question="106" data-merged="204 302 320"><h2><span class="qv-number">Q106 · Q204 · Q302 · Q320</span>When different records disagree, how do you judge whether the firmware is wrong?</h2>
<h3>Answer</h3><p>First make sure they describe the same thing. A CQE is the result of one command, Error Information adds to some errors, and the Persistent Event Log keeps major events of the whole subsystem. They were never meant to match one to one.</p>
<h3>Why</h3><p>A real contradiction is when both should hold a record and the records say different things.</p>
<h3>Easily confused</h3><p>The wording of the specification matters too. Only a missed shall fails the specification, while should is a recommendation.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b101">Figure 101</a> (p. 145–146), §5.2.13.1.2 (p. 218), §5.2.13.1.14 (p. 244), §1.4.1 (p. 3)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-106">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-093">Q93 → <a href="/nvme/question-bank/commands/en/#q-032">Q32</a></li><li id="q-098">Q98 → <a href="/nvme/question-bank/commands/en/#q-035">Q35</a></li><li id="q-105">Q105 → <a href="/nvme/question-bank/initialization/en/#q-006">Q6</a></li></ul></section>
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
