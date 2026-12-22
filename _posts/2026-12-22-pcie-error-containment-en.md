---
layout: post
title: "PCIe chapter 12: Who reports an error, and how it is contained"
date: 2026-12-22 00:36:00 +0800
permalink: /pcie/error-containment/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "Errors that the hardware cannot correct must be reported, traced, and, when needed, contained."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/error-containment.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/error-containment/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>Errors that the hardware cannot correct must be reported, traced, and, when needed, contained.</p>
<ol><li>The class says what can still be trusted: after a non-fatal error one transfer cannot be trusted; a fatal error makes the link itself unreliable.</li><li>There are three ways to report: a failed completion, an error message to the Root Port, and data marked as bad. A failed read from flash memory belongs in the status of the NVMe command.</li><li>When the one that detects an error is not the best one to judge it, it only sends ERR_COR as advice. So ERR_COR does not always mean a poor link.</li><li>Trace it in this order: the Root Port says who reported, the device says which error came first, the Header Log shows the packet. Save everything before clearing.</li><li>DPC lets a port cut the link below it at once and stop later packets. It is off by default, and the message that triggers it does not reach the Root Port.</li></ol>
<p>To bring the device back, make sure the link is really down, release DPC, wait as after a reset, and set up the SSD again. Before sending an unfinished write again, make sure that the first one can no longer run.</p></section></main>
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
