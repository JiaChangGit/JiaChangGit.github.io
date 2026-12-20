---
layout: post
title: "NVMe Self-Study Bank · Reservations: several hosts sharing one namespace"
date: 2026-12-20 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/reservations/en/
lang: en
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="Bank and editions"><a href="/nvme/question-bank/en/">Question index</a><a href="/DOCS/nvme-question-bank/reservations.html">Detailed edition (Chinese)</a><a href="/nvme/question-bank/reservations/zh-tw/">中文重點版</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe self-study bank · Key points</p><p class="qv-intro">Several hosts in a cluster may reach the same namespace, but the SSD does not make them take turns by itself. Reservations offer a way to register and to hold a namespace, and the controller turns away commands without the right. This volume covers how that works, compares the six kinds of holding, and then deals with a refused command, a holder that has failed, and what remains after a power loss.</p><p class="qv-note">Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.</p></header>
<nav class="qv-list" id="question-index" aria-label="Questions in this volume"><ol>
<li><a href="#q-329"><span class="qv-number">Q329</span>Two hosts share a namespace. How do they avoid overwriting each other?</a></li>
<li><a href="#q-330"><span class="qv-number">Q330</span>How do the six reservation types differ, and whom does each keep out?</a></li>
<li><a href="#q-331"><span class="qv-number">Q331</span>A command gets Reservation Conflict. Who refused it?</a></li>
<li><a href="#q-332"><span class="qv-number">Q332</span>The holder has crashed. How can another host take over?</a></li>
<li><a href="#q-333"><span class="qv-number">Q333</span>Does a reservation survive a power loss, and how does a host learn of changes?</a></li>
</ol></nav>
<article class="qv-question" id="q-329" data-question="329" data-merged=""><h2><span class="qv-number">Q329</span>Two hosts share a namespace. How do they avoid overwriting each other?</h2>
<h3>Answer</h3><p>With reservations. Each host first registers a key of its own, and one of them then holds the namespace. When a host without the right tries to write, the controller refuses the command.</p>
<h3>Why</h3><p>An agreement between hosts is not enough. A host that has gone wrong and no longer follows it can still damage the data. With a reservation the controller checks each command, whether or not the host behaves.</p>
<h3>Easily confused</h3><p>A reservation only refuses commands. Who should hold it and when it changes hands is still decided by the hosts&#x27; software.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.25 (p. 701), Figure 767 (p. 702), §8.1.25.3 (p. 706), §8.1.25.5 (p. 707), <a href="/nvme/figure-reference/identify/en/#figure-b346">Figure 346</a> (p. 392)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-329">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-330" data-question="330" data-merged=""><h2><span class="qv-number">Q330</span>How do the six reservation types differ, and whom does each keep out?</h2>
<h3>Answer</h3><p>Two things differ: whether only writes are refused or reads as well, and who is exempt.</p>
<h3>Why</h3><p>Write Exclusive refuses writes only, while Exclusive Access refuses reads too. Without a suffix, only the holder is exempt. With Registrants Only, every registered host is.</p>
<h3>Easily confused</h3><p>All Registrants gives the same access as Registrants Only, but every registered host counts as a holder, so the reservation stays when one of them leaves.</p>
<p class="qv-source">Read from: Base 2.4 Figure 768 (p. 703–704), Figure 769 (p. 704–705), §8.1.25.4 (p. 707)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-330">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-331" data-question="331" data-merged=""><h2><span class="qv-number">Q331</span>A command gets Reservation Conflict. Who refused it?</h2>
<h3>Answer</h3><p>The controller did, according to the current reservation. Another host holds the namespace; the device is not faulty.</p>
<h3>Why</h3><p>Reservation Report shows the kind of reservation, who has registered and who holds it. Compared with the rights of the six types, that gives the reason.</p>
<h3>Easily confused</h3><p>The reservation commands can get this status too. Then the key is usually wrong, or this host has not registered yet.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.25 (p. 701), Figure 769 (p. 704–705), §8.1.25.5 (p. 707), Figure 673 (p. 577)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-331">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-332" data-question="332" data-merged=""><h2><span class="qv-number">Q332</span>The holder has crashed. How can another host take over?</h2>
<h3>Answer</h3><p>With the Preempt action of Reservation Acquire. After making sure it has registered itself, the new host names the key of the current holder. The controller removes that registration, ends the old reservation and installs the new holder.</p>
<h3>Why</h3><p>All of this happens as one step, leaving no gap for a third host.</p>
<h3>Easily confused</h3><p>Commands from the old host may still be running. Preempt and Abort also asks for them to be aborted, and completes only when they have all ended.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.25.7 (p. 708–709), §8.1.25.8 (p. 709), Figure 659 (p. 571–572)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-332">Detailed explanation with figures (Chinese)</a></p>
</article>
<article class="qv-question" id="q-333" data-question="333" data-merged=""><h2><span class="qv-number">Q333</span>Does a reservation survive a power loss, and how does a host learn of changes?</h2>
<h3>Answer</h3><p>Resets leave reservations and registrations alone. A power loss depends on PTPL: with 1 they are kept, with 0 they are all gone.</p>
<h3>Why</h3><p>Each namespace has its own PTPL, so nothing can be assumed after power returns. Reservation Report shows the actual state.</p>
<h3>Easily confused</h3><p>When a reservation is taken or released, or a registration is removed, the controller leaves a notification and can alert the affected hosts with an asynchronous event.</p>
<p class="qv-source">Read from: Base 2.4 §8.1.25.1 (p. 704), Figure 540 (p. 512), §8.1.25.2 (p. 705–706), Figure 311 (p. 312–313)</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-333">Detailed explanation with figures (Chinese)</a></p>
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
