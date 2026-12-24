---
layout: post
title: "NVMe Self-Study Bank · Multiple controllers and virtualization"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/virtualization/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/virtualization.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/virtualization/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">An NVM subsystem can hold several controllers, either to give a host several paths or to hand parts of the device to separate virtual machines. This volume first covers how primary and secondary controllers relate, how resources are divided, when a secondary controller is usable, and whether the resources survive a reset. The second half covers multiple paths: whether other paths are affected when one controller is reset, and how ANA tells which path to use.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-246"><span class="qv-number">Q246</span>How do primary and secondary controllers relate?</a></li>
<li><a href="#q-254"><span class="qv-number">Q254</span>How are queues and interrupts divided among secondary controllers?</a></li>
<li><a href="#q-253"><span class="qv-number">Q253</span>When can a secondary controller be used, and how do Online and Offline differ?</a></li>
<li><a href="#q-255"><span class="qv-number">Q255</span>After a reset or power cycle, are the assigned resources still there?</a></li>
<li><a href="#q-249"><span class="qv-number">Q249</span>When one controller is reset, can other paths still reach the same namespace?</a></li>
<li><a href="#q-252"><span class="qv-number">Q252</span>With several paths available, how do you know which one to use?</a></li>
</ol></nav>
<article class="qv-question" id="q-246" data-question="246" data-merged=""><h2><span class="qv-number">Q246</span>How do primary and secondary controllers relate?</h2>
<h3>Answer</h3><p>A primary controller is one that supports the Virtualization Management command, and a subsystem may have several. A secondary controller depends on a primary for its resources. Reading the Secondary Controller List from a primary shows which secondaries belong to it.</p>
<h3>Why</h3><p>Each secondary must be in the same domain as its primary. With SR-IOV, every PF is a primary and every VF is a secondary.</p>
<h3>Easily confused</h3><p>The specification recommends that only primaries support privileged actions. That is a recommendation, not a requirement.</p>
<p class="qv-source">Read from: Base 2.4 §1.5.85 (p. 13), §1.5.95 (p. 13), §8.2.7 (p. 754), §8.2.7 (p. 755), Figure 361–362 (p. 403–404), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 352), §8.2.7 (p. 756)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-246">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-254" data-question="254" data-merged=""><h2><span class="qv-number">Q254</span>How are queues and interrupts divided among secondary controllers?</h2>
<h3>Answer</h3><p>There are two types: VQ is one SQ and CQ pair, and VI is one interrupt vector. The assignable ones are Flexible, and the primary hands them to secondaries with Virtualization Management. Those fixed to one controller are Private and cannot be moved.</p>
<h3>Why</h3><p>The secondary must be Offline while this is done. The total and the per-secondary limit are in Primary Controller Capabilities.</p>
<h3>Easily confused</h3><p>When these resources are supported, going Online needs at least two VQs and the VI for vector 0.</p>
<p class="qv-source">Read from: Base 2.4 §8.2.7 (p. 754–755), §8.2.7 (p. 755), §8.2.7 (p. 756–757), Figure 360 (p. 402–403), Figure 587–588 (p. 533–534), Figure 589 (p. 535), Figure 590 (p. 535)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-254">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-253" data-question="253" data-merged=""><h2><span class="qv-number">Q253</span>When can a secondary controller be used, and how do Online and Offline differ?</h2>
<h3>Answer</h3><p>When Online, the host can use the secondary controller and enable it. When Offline, it cannot be used, CSTS.CFS must be 1, and every controller property other than CSTS is undefined. Virtualization Management switches between them.</p>
<h3>Why</h3><p>One way to see it: resources can be assigned only while Offline, so the flow is Offline, assign, reset, Online.</p>
<h3>Easily confused</h3><p>When the primary is disabled, reset or shut down, the secondary becomes Offline on its own.</p>
<p class="qv-source">Read from: Base 2.4 §8.2.7 (p. 757), §8.2.7 (p. 757), §8.2.7 (p. 758), Figure 587 (p. 534), Figure 362 (p. 404)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-253">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-255" data-question="255" data-merged=""><h2><span class="qv-number">Q255</span>After a reset or power cycle, are the assigned resources still there?</h2>
<h3>Answer</h3><p>For the primary&#x27;s own Flexible resources, the specification says they persist across power cycles and resets. A new allocation, though, takes effect only at the next Controller Level Reset, and a Controller Reset (clearing CC.EN) does not count.</p>
<h3>Why</h3><p>For a secondary, it depends on its state. Read literally, when it goes from Online to Offline, all its Flexible resources are removed.</p>
<h3>Easily confused</h3><p>Whether a secondary&#x27;s resources survive a power cycle is not stated in these sections.</p>
<p class="qv-source">Read from: Base 2.4 Figure 587 (p. 534), §8.2.7 (p. 757), §8.2.7 (p. 757–758), Figure 360 (p. 402–403), §5.2.24 (p. 444)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-255">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-249" data-question="249" data-merged=""><h2><span class="qv-number">Q249</span>When one controller is reset, can other paths still reach the same namespace?</h2>
<h3>Answer</h3><p>It depends on the kind of reset. The specification&#x27;s example has two controllers on independent PCIe ports. Resetting one port affects only that controller, and neither the other controller nor the shared namespace is affected.</p>
<h3>Why</h3><p>An NVM Subsystem Reset is different: it starts a Controller Level Reset on every controller in its scope. With several domains, the scope may be one domain or all of them.</p>
<h3>Easily confused</h3><p>NVMe over Fabrics also has a Cross-Controller Reset command that resets another controller, so it cannot be said that a reset always affects only itself.</p>
<p class="qv-source">Read from: Base 2.4 Figure 21 (p. 36), §3.7.1 (p. 120–121), §3.7.2 (p. 122), §5.4.1 (p. 535), §2.4.1 (p. 36), §8.2.7 (p. 757–758)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-249">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-252" data-question="252" data-merged=""><h2><span class="qv-number">Q252</span>With several paths available, how do you know which one to use?</h2>
<h3>Answer</h3><p>Look at ANA. Each controller has one state per ANA Group, which the host reads from the Asymmetric Namespace Access log. Optimized is best, Non-Optimized works but may be slower, and Inaccessible and Persistent Loss cannot reach the data.</p>
<h3>Why</h3><p>One way to see it: the same namespace can look different through different controllers, so the specification advises the host to take that into account when picking a path.</p>
<h3>Easily confused</h3><p>Change means a transition is under way. Persistent Loss never moves to another state.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.1 (p. 578), §8.1.1 (p. 581), §8.1.1 (p. 582), §8.1.1 (p. 582–583), Figure 230–231 (p. 242–244), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 363), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 341)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/virtualization.html#q-252">Detailed explanation with figures (Chinese)</a></p>
</article>
<section class="qv-moved"><h2>Questions merged into other volumes</h2><ul><li id="q-247">Q247 → <a href="/nvme/question-bank/namespace-management/en/#q-170">Q170</a></li><li id="q-248">Q248 → <a href="/nvme/question-bank/namespace-management/en/#q-160">Q160</a></li><li id="q-250">Q250 → <a href="/nvme/question-bank/initialization/en/#q-008">Q8</a></li><li id="q-251">Q251 → <a href="/nvme/question-bank/namespace-management/en/#q-167">Q167</a></li></ul></section>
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
