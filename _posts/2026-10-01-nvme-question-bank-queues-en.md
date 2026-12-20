---
layout: post
title: "NVMe Self-Study Bank · Creating and deleting I/O queues"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/queues/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/queues.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/queues/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Once the controller is ready, only the Admin Queue exists. The host creates the I/O queues that carry reads and writes by agreeing on how many, choosing their length and memory, and pairing each SQ with a CQ. This volume follows that order, then covers failed creation and what happens to commands when a queue is deleted.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-012"><span class="qv-number">Q12</span>How are I/O queues created, and why does the CQ come before the SQ?</a></li>
<li><a href="#q-016"><span class="qv-number">Q16</span>What does Number of Queues report?</a></li>
<li><a href="#q-011"><span class="qv-number">Q11</span>What limits apply to a queue&#x27;s length and memory?</a></li>
<li><a href="#q-013"><span class="qv-number">Q13</span>Can several SQs share a CQ, and how is each result matched to its command?</a></li>
<li><a href="#q-015"><span class="qv-number">Q15</span>What does the status say when creating a queue fails?</a></li>
<li><a href="#q-017"><span class="qv-number">Q17</span>Why must SQs be deleted before their CQ?</a></li>
<li><a href="#q-019"><span class="qv-number">Q19</span>What happens to unfinished commands when an SQ is deleted?</a></li>
<li><a href="#q-335"><span class="qv-number">Q335</span>Can an SQ be tied to one NVM Set, and what is gained?</a></li>
</ol></nav>
<article class="qv-question" id="q-012" data-question="12" data-merged=""><h2><span class="qv-number">Q12</span>How are I/O queues created, and why does the CQ come before the SQ?</h2>
<h3>Answer</h3><p>The host sends create commands through the Admin Queue, the CQ first and then the SQ.</p>
<h3>Why</h3><p>An SQ holds commands and a CQ holds results. Creating an SQ means naming the CQ that will receive its results, so that CQ must already exist.</p>
<h3>Easily confused</h3><p>SQs and CQs are numbered separately, and equal numbers do not make a pair. The CQID given when the SQ was created decides which CQ it uses.</p>
<p class="qv-source">Read from: Base 2.4 §3.3.1 (p. 88–89), Figure 572 (p. 528), Figure 573 (p. 528), Figure 577 (p. 529)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-012">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-016" data-question="16" data-merged=""><h2><span class="qv-number">Q16</span>What does Number of Queues report?</h2>
<h3>Answer</h3><p>It reports how many I/O SQs and I/O CQs the controller has allocated for use. No queue has been created at that point.</p>
<h3>Why</h3><p>The number is settled before the first I/O queue is created and stays the same until the next reset. A queue&#x27;s identifier may not exceed it either.</p>
<h3>Easily confused</h3><p>The allocation may be smaller or larger than the request, so the reported value is the one to use.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.30.1.5 (p. 465), <a href="/nvme/figure-reference/features/en/#figure-b472">Figure 472</a> (p. 465), <a href="/nvme/figure-reference/features/en/#figure-b473">Figure 473</a> (p. 466), Figure 572 (p. 528)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-016">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-011" data-question="11" data-merged="14"><span class="qv-anchor" id="q-014"></span><h2><span class="qv-number">Q11 · Q14</span>What limits apply to a queue&#x27;s length and memory?</h2>
<h3>Answer</h3><p>Every queue has at least two slots. CAP.MQES limits I/O queues, and an Admin Queue has at most 4,096 slots. The memory is page aligned, and CAP.CQR says whether it may be split into separate pieces.</p>
<h3>Why</h3><p>A queue is host memory that the controller reads and writes by itself, so both sides must agree on where it starts, how long it is and how it is laid out.</p>
<h3>Easily confused</h3><p>A queue holds one entry fewer than its slots. Empty and full are both judged from the head and tail positions, and one slot has to stay free to tell them apart.</p>
<p class="qv-source">Read from: Base 2.4 §3.3.3 (p. 101), <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 58), Figure 575 (p. 529), Figure 576 (p. 529), Figure 73–74 (p. 91)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-011">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-013" data-question="13" data-merged="30"><h2><span class="qv-number">Q13 · Q30</span>Can several SQs share a CQ, and how is each result matched to its command?</h2>
<h3>Answer</h3><p>Yes. Every CQE carries an SQID and a CID, and together they identify the command and the SQ it came from.</p>
<h3>Why</h3><p>A CID is unique only within its own SQ, and different SQs may use the same one, so a shared CQ needs both values.</p>
<h3>Easily confused</h3><p>Sharing leaves fewer CQs to manage but ties the SQs together: when the CQ is full, every SQ using it may stall.</p>
<p class="qv-source">Read from: Base 2.4 §3.3 (p. 88), <a href="/nvme/figure-reference/command/en/#figure-b98">Figure 98</a> (p. 144), <a href="/nvme/figure-reference/command/en/#figure-b99">Figure 99</a> (p. 145), <a href="/nvme/figure-reference/command/en/#figure-b92">Figure 92</a> (p. 139), §3.3.1 (p. 90)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-013">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-015" data-question="15" data-merged=""><h2><span class="qv-number">Q15</span>What does the status say when creating a queue fails?</h2>
<h3>Answer</h3><p>The status points to the kind of field at fault: Invalid Queue Identifier for a bad number, Invalid Queue Size for a bad length, Completion Queue Invalid for a CQ that has not been created, and Invalid Interrupt Vector for a bad vector.</p>
<h3>Why</h3><p>Each field of a create command covers one matter, so the status narrows the search. One status may come from two fields, such as QID and CQID, so compare it with the command.</p>
<h3>Easily confused</h3><p>A CQID can be wrong in two ways. Zero or out of range is an invalid identifier; a reasonable number that has not been created is Completion Queue Invalid.</p>
<p class="qv-source">Read from: Base 2.4 Figure 574 (p. 528), Figure 579 (p. 530–531), Figure 577 (p. 529–530), Figure 576 (p. 529)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-015">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-017" data-question="17" data-merged="18"><span class="qv-anchor" id="q-018"></span><h2><span class="qv-number">Q17 · Q18</span>Why must SQs be deleted before their CQ?</h2>
<h3>Answer</h3><p>An SQ&#x27;s results go into its CQ. While any SQ still points to a CQ, the controller refuses to delete it and reports Invalid Queue Deletion.</p>
<h3>Why</h3><p>Creation goes CQ first and then SQ, and deletion is the reverse. No SQ is ever left with commands and nowhere to put their results.</p>
<h3>Easily confused</h3><p>Deleting a queue that does not exist is a different error, Invalid Queue Identifier. The Admin Queue cannot be deleted either and gives the same status.</p>
<p class="qv-source">Read from: Base 2.4 §3.3.1 (p. 89), Figure 581 (p. 531), Figure 583 (p. 532), §3.7.3 (p. 124)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-017">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-019" data-question="19" data-merged="20 313"><span class="qv-anchor" id="q-020"></span><h2><span class="qv-number">Q19 · Q20 · Q313</span>What happens to unfinished commands when an SQ is deleted?</h2>
<h3>Answer</h3><p>Once deletion succeeds, every command has an outcome. Some received a CQE before that; the rest never will and count as Command Aborted due to SQ Deletion.</p>
<h3>Why</h3><p>The successful CQE of the delete command is the boundary. The controller posts it only after the old commands have completed or been aborted, and reports nothing more for them afterwards.</p>
<h3>Easily confused</h3><p>Aborted does not mean nothing happened. After an aborted write, the data cannot be assumed unchanged.</p>
<p class="qv-source">Read from: Base 2.4 §5.3.4 (p. 531–532), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147), §3.7.3 (p. 124), §3.3.1 (p. 90), §5.2.1 (p. 182)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-019">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-335" data-question="335" data-merged=""><h2><span class="qv-number">Q335</span>Can an SQ be tied to one NVM Set, and what is gained?</h2>
<h3>Answer</h3><p>Yes, when the controller supports SQ Associations. Putting an NVM Set&#x27;s identifier in NVMSETID when the SQ is created associates the two.</p>
<h3>Why</h3><p>It is a hint. The controller knows in advance which queue&#x27;s commands use which set, and can keep latency steadier while Predictable Latency Mode is enabled.</p>
<h3>Easily confused</h3><p>It is not access control. A command sent to the wrong queue is not refused for that reason; it may only disturb the steady latency.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.28 (p. 732–733), Figure 578 (p. 530), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 346)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/queues.html#q-335">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-010">Q10 → <a href="/nvme/question-bank/initialization/en/#q-002">Q2</a></li><li id="q-021">Q21 → <a href="/nvme/question-bank/initialization/en/#q-009">Q9</a></li></ul></section>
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
