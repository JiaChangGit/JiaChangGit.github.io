---
layout: post
title: "NVMe Self-Study Bank · Recovery: what to do when a command does not answer"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/recovery/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/recovery.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/recovery/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">A command that does not finish may only be slow, or something may be broken. This volume first shows how to see where a command is stuck and how long to wait. It then covers what the Abort command can do and what it cannot promise, and ends with the ways to recover and which commands may be sent again after a reset.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-117"><span class="qv-number">Q117</span>A command does not finish. How do you see where it is stuck?</a></li>
<li><a href="#q-116"><span class="qv-number">Q116</span>How long is too long? Does the specification say?</a></li>
<li><a href="#q-107"><span class="qv-number">Q107</span>How does Abort name its target, and how many may be sent at once?</a></li>
<li><a href="#q-110"><span class="qv-number">Q110</span>Once Abort completes successfully, has the target really stopped?</a></li>
<li><a href="#q-112"><span class="qv-number">Q112</span>How many CQEs follow an Abort, and in what order?</a></li>
<li><a href="#q-113"><span class="qv-number">Q113</span>After a timeout, what can be done to recover, and is there a fixed order?</a></li>
<li><a href="#q-115"><span class="qv-number">Q115</span>After a reset, what becomes of unfinished commands, and may they be sent again?</a></li>
<li><a href="#q-347"><span class="qv-number">Q347</span>After losing contact, how long must the host wait before resending a write on another path?</a></li>
</ol></nav>
<article class="qv-question" id="q-117" data-question="117" data-merged=""><h2><span class="qv-number">Q117</span>A command does not finish. How do you see where it is stuck?</h2>
<h3>Answer</h3><p>Follow the path of the command and look for evidence at each step: was the doorbell written, has SQHD passed it, is there a new CQE for it in the CQ, and did the host process that entry?</p>
<h3>Why</h3><p>The host cannot see inside the controller. These handover points are all it has to judge by.</p>
<h3>Easily confused</h3><p>SQHD moving past a command says only that the controller has taken it, not that it is done. Likewise, a missing interrupt does not mean a missing CQE.</p>
<p class="qv-source">Read from: PCIe Transport 1.4 Figure 8 (p. 12–13); Base 2.4 §3.3.1.2 (p. 89–90), <a href="/nvme/figure-reference/command/en/#figure-b98">Figure 98</a> (p. 144), §3.3.1.2.1 (p. 90), <a href="/nvme/figure-reference/init/en/#figure-b42">Figure 42</a> (p. 64–65)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-117">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-116" data-question="116" data-merged=""><h2><span class="qv-number">Q116</span>How long is too long? Does the specification say?</h2>
<h3>Answer</h3><p>The specification sets no general limit for ordinary commands. How long to wait is the host&#x27;s decision.</p>
<h3>Why</h3><p>The times it does give each serve one purpose. CAP.TO and CRTO, for example, apply only to waiting until the controller is enabled or disabled, and are not limits for reads or writes.</p>
<h3>Easily confused</h3><p>The fields also differ in kind. Some are worst cases and some only estimates, and passing an estimate does not mean something is wrong.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/init/en/#figure-b36">Figure 36</a> (p. 57), §3.5.4 (p. 111–112), §3.6.1 (p. 114), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 357–358), <a href="/nvme/figure-reference/maintenance/en/#figure-b312">Figure 312</a> (p. 317), §5.2.2 (p. 183); NVM Command Set 1.3 Figure 97 (p. 66)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-116">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-107" data-question="107" data-merged="109"><span class="qv-anchor" id="q-109"></span><h2><span class="qv-number">Q107 · Q109</span>How does Abort name its target, and how many may be sent at once?</h2>
<h3>Answer</h3><p>By the SQID and CID of the target command. The number of Aborts waiting at once is limited by the ACL field in Identify, and an extra one may get Abort Command Limit Exceeded.</p>
<h3>Why</h3><p>Abort is a command too, with its own CID and CQE. Keep it apart from its target.</p>
<h3>Easily confused</h3><p>It requests an abort and does not promise one. To stop a large number of commands, the specification suggests Cancel, or deleting and recreating the SQ.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.1 (p. 181), Figure 147 (p. 182), Figure 149 (p. 182), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 353), Figure 647 (p. 566)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-107">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-110" data-question="110" data-merged="108 111"><span class="qv-anchor" id="q-108"></span><span class="qv-anchor" id="q-111"></span><h2><span class="qv-number">Q110 · Q108 · Q111</span>Once Abort completes successfully, has the target really stopped?</h2>
<h3>Answer</h3><p>Not necessarily. Look at IANP in the CQE of the Abort. 0 means the target has stopped and will have no further effect. 1 means it was not aborted at that moment: it may be aborted later, may finish normally, or may not have been found at all.</p>
<h3>Why</h3><p>When IANP is 1, the final result is in the target&#x27;s own CQE.</p>
<h3>Easily confused</h3><p>Stopped does not mean never started. Data written before the abort is not put back.</p>
<p class="qv-source">Read from: Base 2.4 Figure 148 (p. 182), §5.2.1.1 (p. 182), §5.2.1 (p. 181), §5.2.1.2 (p. 182)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-110">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-112" data-question="112" data-merged="312"><h2><span class="qv-number">Q112 · Q312</span>How many CQEs follow an Abort, and in what order?</h2>
<h3>Answer</h3><p>Normally two: one for the Abort and one for the target. The pair of SQID and CID differs, so they are not duplicates.</p>
<h3>Why</h3><p>No order is fixed between them. Even with an immediate abort the target&#x27;s CQE may arrive after that of the Abort.</p>
<h3>Easily confused</h3><p>A command completes only once. If two CQEs show the same CID, first check whether they belong to the same SQ and whether that CID has already gone to a newer command.</p>
<p class="qv-source">Read from: Base 2.4 §5.2.1 (p. 181), <a href="/nvme/figure-reference/command/en/#figure-b99">Figure 99</a> (p. 145), §3.4.5 (p. 105)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-112">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-113" data-question="113" data-merged="114"><span class="qv-anchor" id="q-114"></span><h2><span class="qv-number">Q113 · Q114</span>After a timeout, what can be done to recover, and is there a fixed order?</h2>
<h3>Answer</h3><p>From small to large: Abort one command, delete and recreate the queue, Controller Reset, and NVM Subsystem Reset. The specification does not require starting with the first.</p>
<h3>Why</h3><p>The principle is to use what still works on what is broken. For one slow command use Abort, and for a stuck queue recreate it. If the Admin Queue does not answer either, neither of those can be sent and a reset is needed.</p>
<h3>Easily confused</h3><p>If Abort itself times out, do not keep sending more. Move on to a reset.</p>
<p class="qv-source">Read from: Base 2.4 §9.1 (p. 825), §3.3.1.3 (p. 90), §3.7.3 (p. 124), §9.5 (p. 826), §3.7.2 (p. 122)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-113">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-115" data-question="115" data-merged="179"><h2><span class="qv-number">Q115 · Q179</span>After a reset, what becomes of unfinished commands, and may they be sent again?</h2>
<h3>Answer</h3><p>Once CSTS.RDY is 0, old commands are no longer processed, and no CQE for them need be awaited. The host does not know how far they got, though, and a reset does not undo what was done.</p>
<h3>Why</h3><p>Whether to resend depends on the command. A read may be repeated. A write may be repeated once the old one can have no further effect. A command such as creating a namespace may act twice, so check first.</p>
<h3>Easily confused</h3><p>A sanitize in the background is not affected. Look up its progress separately.</p>
<p class="qv-source">Read from: Base 2.4 §3.7.2 (p. 122–123), §3.4.5 (p. 105), §9.6.3 (p. 829–831), Figure 891 (p. 838–839)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-115">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-347" data-question="347" data-merged=""><h2><span class="qv-number">Q347</span>After losing contact, how long must the host wait before resending a write on another path?</h2>
<h3>Answer</h3><p>Two waits. First until it is certain that the controller has noticed the loss too, then until it has stopped the commands it was holding.</p>
<h3>Why</h3><p>The first depends on the Keep Alive time, twice or three times as long according to the kind in use. The second is given by the CQT field. Without it the host decides, and the specification mentions 10 seconds as an example.</p>
<h3>Easily confused</h3><p>Reads need no wait, because repeating them changes nothing.</p>
<p class="qv-source">Read from: Base 2.4 §9.6.2.1 (p. 827–828), §9.6.3 (p. 829–831), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 366)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-347">Detailed explanation with figures (Chinese)</a></p>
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
