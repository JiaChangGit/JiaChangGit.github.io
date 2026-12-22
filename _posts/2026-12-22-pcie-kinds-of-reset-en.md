---
layout: post
title: "PCIe chapter 13: What each kind of reset clears and keeps"
date: 2026-12-22 00:34:00 +0800
permalink: /pcie/kinds-of-reset/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "There are five kinds of reset, from the smallest range to the largest. Start with the smallest and go up only when it does not help."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/kinds-of-reset.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/kinds-of-reset/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>There are five kinds of reset, from the smallest range to the largest. Start with the smallest and go up only when it does not help.</p>
<ol><li>Controller Reset is NVMe&#x27;s own. It deletes the I/O queues and leaves the PCIe settings and the link alone.</li><li>Function Level Reset restores one function, keeps the link up, and must finish within 100 ms. Wait for old requests to end first, or a late reply may be taken for new data.</li><li>Hot Reset is started by the port above and resets everything below it; the link comes up again. A link that goes down, or DPC, has the same effect.</li><li>Warm Reset is done by the platform&#x27;s hardware without removing power.</li><li>Cold Reset follows new power.</li></ol>
<p>FLR and Hot Reset do not clear the error records. That lets you look for the cause afterwards, but the errors you see may be old.</p>
<p>After a conventional reset, wait at least 100 ms before reading configuration space: from the moment the link is up when the port above supports more than 5 GT/s, otherwise from the end of the reset. Call the device broken only when it has not answered within 1 second. Then set up addresses and interrupts, enable the controller, and create the queues before any I/O.</p></section></main>
</div>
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
