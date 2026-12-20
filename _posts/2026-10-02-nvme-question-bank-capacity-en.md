---
layout: post
title: "NVMe Self-Study Bank · Capacity: from the whole device down to a namespace"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/capacity/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/capacity.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/capacity/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Capacity can first be divided into large parts, and namespaces are cut from those. Each question here covers one thing: what the layers are, how to look them up, how to divide them, and what changes afterwards.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-256"><span class="qv-number">Q256</span>NVM Set, Endurance Group and namespace: which contains which?</a></li>
<li><a href="#q-257"><span class="qv-number">Q257</span>Where do you find out which Sets and Groups exist?</a></li>
<li><a href="#q-258"><span class="qv-number">Q258</span>How do you choose the place of a new namespace?</a></li>
<li><a href="#q-260"><span class="qv-number">Q260</span>How does Endurance Group health differ from SMART?</a></li>
<li><a href="#q-261"><span class="qv-number">Q261</span>How do you get notified that one Group is wearing out?</a></li>
<li><a href="#q-262"><span class="qv-number">Q262</span>Which number shows the capacity still available?</a></li>
<li><a href="#q-263"><span class="qv-number">Q263</span>Where does the capacity go when a namespace is deleted?</a></li>
<li><a href="#q-264"><span class="qv-number">Q264</span>Can the host create and delete Endurance Groups and NVM Sets?</a></li>
<li><a href="#q-265"><span class="qv-number">Q265</span>Creation failed. Was it capacity or identifiers?</a></li>
</ol></nav>
<article class="qv-question" id="q-256" data-question="256" data-merged=""><h2><span class="qv-number">Q256</span>NVM Set, Endurance Group and namespace: which contains which?</h2>
<h3>Answer</h3><p>An Endurance Group contains NVM Sets, and an NVM Set contains namespaces. A namespace lies wholly in one Set, and a Set belongs to a single Group.</p>
<h3>Why</h3><p>Each layer has one job. An Endurance Group is the range over which wear is managed together. An NVM Set keeps data apart so that uses disturb each other less.</p>
<h3>Easily confused</h3><p>Both layers are optional. Without NVM Sets a namespace takes its capacity directly from an Endurance Group or from the whole device.</p>
<p class="qv-source">Read from: Base 2.4 Figure 69 (p. 83), §3.2.2 (p. 80), §3.2.3 (p. 82)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-256">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-257" data-question="257" data-merged=""><h2><span class="qv-number">Q257</span>Where do you find out which Sets and Groups exist?</h2>
<h3>Answer</h3><p>Read two lists with Identify. The NVM Set List already carries the capacity of each Set. The Endurance Group List has only numbers, and capacity and health come from the Endurance Group Information log.</p>
<h3>Why</h3><p>CTRATT first tells whether either feature is supported. If not, the fields concerned are always 0.</p>
<h3>Easily confused</h3><p>The numbers need not be consecutive, so follow the list instead of counting from 1 to the maximum.</p>
<p class="qv-source">Read from: Base 2.4 Figure 344 (p. 389), Figure 353 (p. 397), <a href="/nvme/figure-reference/logs/en/#figure-b225">Figure 225</a> (p. 238–239)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-257">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-258" data-question="258" data-merged="259"><span class="qv-anchor" id="q-259"></span><h2><span class="qv-number">Q258 · Q259</span>How do you choose the place of a new namespace?</h2>
<h3>Answer</h3><p>Fill in ENDGID and NVMSETID in the create data. With both, the namespace goes into that Set of that Group. With only the Group, the controller picks the Set.</p>
<h3>Why</h3><p>A Set without a Group, or a Set that is not in that Group, brings Invalid Field in Command.</p>
<h3>Easily confused</h3><p>A namespace cannot move afterwards. Another place means deleting it and creating it again.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.17 (p. 661), §3.2.2 (p. 80)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-258">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-260" data-question="260" data-merged=""><h2><span class="qv-number">Q260</span>How does Endurance Group health differ from SMART?</h2>
<h3>Answer</h3><p>The range differs. SMART covers the whole controller, and Endurance Group Information covers one Group. When one Group is nearly worn out, SMART may not show it.</p>
<h3>Why</h3><p>Once a device is divided, each Group is written differently and wears differently, so it is recorded separately.</p>
<h3>Easily confused</h3><p>It also has a number that SMART lacks. MUW includes the writes the controller makes to move data, and comparing it with DUW shows how much was written internally.</p>
<p class="qv-source">Read from: Base 2.4 <a href="/nvme/figure-reference/logs/en/#figure-b225">Figure 225</a> (p. 238–239), <a href="/nvme/figure-reference/logs/en/#figure-b213">Figure 213</a> (p. 222)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-260">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-261" data-question="261" data-merged=""><h2><span class="qv-number">Q261</span>How do you get notified that one Group is wearing out?</h2>
<h3>Answer</h3><p>Set it up in two places. Choose which warnings of this Group should notify, and switch on the Endurance Group item in Asynchronous Event Configuration.</p>
<h3>Why</h3><p>The event says only that something happened. Endurance Group Event Aggregate then names the Groups.</p>
<h3>Easily confused</h3><p>Reading Endurance Group Information of that Group is what confirms it. Reading only the aggregate list leaves the entry in place.</p>
<p class="qv-source">Read from: Base 2.4 §3.2.3.1 (p. 84), Figure 493 (p. 478), §5.2.13.1.15 (p. 270)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-261">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-262" data-question="262" data-merged=""><h2><span class="qv-number">Q262</span>Which number shows the capacity still available?</h2>
<h3>Answer</h3><p>It depends on the layer the new object goes into. For a namespace in an NVM Set, look at what that Set has left. With only Endurance Groups, look at UEGCAP, and without either, at UNVMCAP.</p>
<h3>Why</h3><p>Each layer has its own remainder. What was handed to the layer below no longer counts as free above.</p>
<h3>Easily confused</h3><p>So UNVMCAP of 0 does not mean that no namespace can be created.</p>
<p class="qv-source">Read from: Base 2.4 Figure 89 (p. 129), <a href="/nvme/figure-reference/identify/en/#figure-b338">Figure 338</a> (p. 358), <a href="/nvme/figure-reference/logs/en/#figure-b225">Figure 225</a> (p. 239)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-262">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-263" data-question="263" data-merged="266"><span class="qv-anchor" id="q-266"></span><h2><span class="qv-number">Q263 · Q266</span>Where does the capacity go when a namespace is deleted?</h2>
<h3>Answer</h3><p>Back to the layer it came from. What was cut from an NVM Set returns to the free capacity of that Set, not straight to the whole device.</p>
<h3>Why</h3><p>Creation subtracts from a layer and deletion adds to the same one, so the numbers above do not change.</p>
<h3>Easily confused</h3><p>The gain may be slightly more than the size of the namespace, because the controller allocates in units of its own.</p>
<p class="qv-source">Read from: Base 2.4 Figure 89 (p. 129), Figure 345 (p. 389), §8.1.4 (p. 595)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-263">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-264" data-question="264" data-merged="267"><span class="qv-anchor" id="q-267"></span><h2><span class="qv-number">Q264 · Q267</span>Can the host create and delete Endurance Groups and NVM Sets?</h2>
<h3>Answer</h3><p>Only with Capacity Management, which comes in two forms. One picks a configuration prepared by the vendor. The other creates Groups and Sets one at a time with a capacity you choose.</p>
<h3>Why</h3><p>The typical order is to build from the outside in and take apart from the inside out.</p>
<h3>Easily confused</h3><p>Where deletion is supported, deleting an outer layer deletes everything in it. Delete an Endurance Group and its NVM Sets and namespaces are gone, without any question asked.</p>
<p class="qv-source">Read from: Base 2.4 Figure 162 (p. 191–192), §8.1.4.2 (p. 596), §8.1.4.3 (p. 596–597)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-264">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-265" data-question="265" data-merged=""><h2><span class="qv-number">Q265</span>Creation failed. Was it capacity or identifiers?</h2>
<h3>Answer</h3><p>Look at the status. Insufficient Capacity means too little space. Identifier Unavailable means that the number of objects is at its limit, though plenty of space may remain.</p>
<h3>Why</h3><p>They call for different actions. For space, ask for less or delete something. For identifiers, the only way is to delete an existing one.</p>
<h3>Easily confused</h3><p>When space is short, a device that supports Error Information records there the largest size that could be created, so there is no need to keep trying.</p>
<p class="qv-source">Read from: Base 2.4 Figure 165 (p. 195), §5.2.3.2 (p. 193–194), §5.2.3.3 (p. 194)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-265">Detailed explanation with figures (Chinese)</a></p>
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
