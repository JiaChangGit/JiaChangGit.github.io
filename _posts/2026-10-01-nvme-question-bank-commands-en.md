---
layout: post
title: "NVMe Self-Study Bank · Commands, completions and ordering"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/commands/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/commands.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/commands/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Every NVMe command is sent in one format and reported in another. This volume looks at what a command and a CQE contain, how to read the status, and what wrong fields lead to. The last two questions cover many commands at once, which starts first and which finishes first.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-031"><span class="qv-number">Q31</span>What does one command contain?</a></li>
<li><a href="#q-034"><span class="qv-number">Q34</span>What does a CQE tell the host?</a></li>
<li><a href="#q-035"><span class="qv-number">Q35</span>How is the status read, and may a failed command simply be sent again?</a></li>
<li><a href="#q-032"><span class="qv-number">Q32</span>What status follows when a command is filled in wrongly?</a></li>
<li><a href="#q-338"><span class="qv-number">Q338</span>What happens when two commands use the same CID?</a></li>
<li><a href="#q-033"><span class="qv-number">Q33</span>Why does a wrong NSID give two different statuses?</a></li>
<li><a href="#q-038"><span class="qv-number">Q38</span>Do commands finish in the order they were sent?</a></li>
<li><a href="#q-337"><span class="qv-number">Q337</span>How does Compare and Write keep others out between the check and the write?</a></li>
<li><a href="#q-041"><span class="qv-number">Q41</span>When several SQs hold commands, which does the controller serve first?</a></li>
</ol></nav>
<article class="qv-question" id="q-031" data-question="31" data-merged=""><h2><span class="qv-number">Q31</span>What does one command contain?</h2>
<h3>Answer</h3><p>What to do (Opcode), which namespace it concerns (NSID), where the data is in memory (Data Pointer), the details of this request (Command Dwords 10 to 15), and an identifier for this command (CID).</p>
<h3>Why</h3><p>All commands share one format, so the controller reads the beginning the same way every time and then uses the Opcode to interpret the rest.</p>
<h3>Easily confused</h3><p>A command carries the location of the data, not the data itself.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b92">Figure 92</a> (p. 139–140), <a href="/nvme/figure-reference/command/en/#figure-b93">Figure 93</a> (p. 140–142)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-031">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-034" data-question="34" data-merged="37"><span class="qv-anchor" id="q-037"></span><h2><span class="qv-number">Q34 · Q37</span>What does a CQE tell the host?</h2>
<h3>Answer</h3><p>Which command ended (SQID plus CID), how it went (Status), how far the SQ has been consumed (SQHD), and whether this entry is new (Phase Tag).</p>
<h3>Why</h3><p>Commands do not necessarily finish in order, so every result has to say which command it belongs to.</p>
<h3>Easily confused</h3><p>A CQE placed in the CQ has not necessarily been seen by the host. An interrupt is only a reminder, and the CQE is there without it.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b97">Figure 97</a> (p. 144), <a href="/nvme/figure-reference/command/en/#figure-b98">Figure 98</a> (p. 144), <a href="/nvme/figure-reference/command/en/#figure-b99">Figure 99</a> (p. 145), §3.3.1 (p. 90)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-034">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-035" data-question="35" data-merged="36 98"><span class="qv-anchor" id="q-036"></span><h2><span class="qv-number">Q35 · Q36 · Q98</span>How is the status read, and may a failed command simply be sent again?</h2>
<h3>Answer</h3><p>Read SCT for the category and then SC for the specific code; only both being 0 means success. For a retry, look at DNR first. 1 means the same command is expected to fail again, and 0 only means it may succeed.</p>
<h3>Why</h3><p>The same SC means different things under different SCT values, so the code alone is not enough.</p>
<h3>Easily confused</h3><p>More=1 says that the Error Information log holds further details, not that the error is more serious.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b101">Figure 101</a> (p. 145–146), <a href="/nvme/figure-reference/command/en/#figure-b102">Figure 102</a> (p. 146), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-035">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-032" data-question="32" data-merged="93"><h2><span class="qv-number">Q32 · Q93</span>What status follows when a command is filled in wrongly?</h2>
<h3>Answer</h3><p>An unknown Opcode gives Invalid Command Opcode. An illegal value in another field usually gives Invalid Field in Command. A CID already used by an unfinished command gives Command ID Conflict.</p>
<h3>Why</h3><p>Different mistakes need different corrections. Invalid Field in Command is the general answer and gives way to a more specific status when one exists.</p>
<h3>Easily confused</h3><p>A reserved field differs from a reserved value. The controller need not check the first, while the second must be reported as an error.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147), §1.4.1 (p. 3), <a href="/nvme/figure-reference/command/en/#figure-b92">Figure 92</a> (p. 139–140)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-032">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-338" data-question="338" data-merged=""><h2><span class="qv-number">Q338</span>What happens when two commands use the same CID?</h2>
<h3>Answer</h3><p>Within one SQ, while the earlier command is unfinished, the controller may report Command ID Conflict or may not notice.</p>
<h3>Why</h3><p>A CID together with the SQ&#x27;s identifier identifies a command. With a duplicate, a CQE no longer tells the host which command ended, and it may free memory still in use.</p>
<h3>Easily confused</h3><p>Different SQs may use the same CID, and a CID may be used again in one SQ once the earlier command has completed.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/command/en/#figure-b92">Figure 92</a> (p. 139), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147), <a href="/nvme/figure-reference/command/en/#figure-b99">Figure 99</a> (p. 145)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-338">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-033" data-question="33" data-merged=""><h2><span class="qv-number">Q33</span>Why does a wrong NSID give two different statuses?</h2>
<h3>Answer</h3><p>An identifier outside the range gives Invalid Namespace or Format. One inside the range but not attached to this controller gives Invalid Field in Command.</p>
<h3>Why</h3><p>The specification calls these invalid and inactive. In the first case the number itself cannot be used; in the second it can, but nothing is attached under it here.</p>
<h3>Easily confused</h3><p>The broadcast value is separate. It stands for all namespaces and only some commands support it. The others also return Invalid Field in Command.</p>
<p class="qv-source">Read from: Base 2.4 §3.2.1 (p. 78), Figure 66 (p. 79), <a href="/nvme/figure-reference/command/en/#figure-b93">Figure 93</a> (p. 140)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-033">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-038" data-question="38" data-merged="39"><span class="qv-anchor" id="q-039"></span><h2><span class="qv-number">Q38 · Q39</span>Do commands finish in the order they were sent?</h2>
<h3>Answer</h3><p>Not necessarily. Ordinary commands are independent, and the controller may process and complete them in any order, even within one SQ.</p>
<h3>Why</h3><p>Handling many commands at once makes good use of the storage media. With a fixed order, quick commands would have to wait for slow ones.</p>
<h3>Easily confused</h3><p>When order matters, the host provides it by waiting for the first CQE before sending the next command.</p>
<p class="qv-source">Read from: Base 2.4 §3.4.1 (p. 101), §3.4.4 (p. 102–103), §3.4.2 (p. 102)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-038">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-337" data-question="337" data-merged=""><h2><span class="qv-number">Q337</span>How does Compare and Write keep others out between the check and the write?</h2>
<h3>Answer</h3><p>The Compare and the Write are marked as one pair (fused). The controller executes them in sequence with nothing in between.</p>
<h3>Why</h3><p>The write happens only when the comparison matches. Otherwise the Write is aborted and the data stays as it was, which tells the host that someone changed it first.</p>
<h3>Easily confused</h3><p>To keep out other hosts as well, the size may not exceed ACWU and the range may not cross an atomic boundary.</p>
<p class="qv-source">Read from: Base 2.4 §3.4.2 (p. 102), <a href="/nvme/figure-reference/command/en/#figure-b92">Figure 92</a> (p. 139–140), <a href="/nvme/figure-reference/command/en/#figure-b103">Figure 103</a> (p. 147); NVM Command Set 1.3 §2.1.3.1 (p. 14–15)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-337">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-041" data-question="41" data-merged="42 43"><span class="qv-anchor" id="q-042"></span><span class="qv-anchor" id="q-043"></span><h2><span class="qv-number">Q41 · Q42 · Q43</span>When several SQs hold commands, which does the controller serve first?</h2>
<h3>Answer</h3><p>It depends on the arbitration chosen in CC.AMS. Round Robin gives every SQ an equal turn. The weighted scheme serves Admin first, then Urgent, and then shares the rest among High, Medium and Low by weight.</p>
<h3>Why</h3><p>The weighted scheme lets the host put important work first. Every controller supports Round Robin, and the weighted scheme is optional.</p>
<h3>Easily confused</h3><p>An SQ&#x27;s priority only matters under the weighted scheme. With Round Robin it is ignored.</p>
<p class="qv-source">Read from: Base 2.4 Figure 80 (p. 103), Figure 81 (p. 104), <a href="/nvme/figure-reference/init/en/#figure-b41">Figure 41</a> (p. 61), Figure 577 (p. 530), <a href="/nvme/figure-reference/features/en/#figure-b467">Figure 467</a> (p. 460)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/commands.html#q-041">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-040">Q40 → <a href="/nvme/question-bank/doorbells/en/#q-028">Q28</a></li></ul></section>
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
