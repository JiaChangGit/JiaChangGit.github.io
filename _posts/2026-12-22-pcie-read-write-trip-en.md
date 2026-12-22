---
layout: post
title: "PCIe chapter 4: The full trip of a read: request, completion and matching"
date: 2026-12-22 00:00:00 +0800
permalink: /pcie/read-write-trip/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "One read takes two kinds of packets: the request travels by address, and the completion travels back by the number of the one who asked."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/read-write-trip.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/read-write-trip/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>One read takes two kinds of packets: the request travels by address, and the completion travels back by the number of the one who asked.</p>
<ul><li>Matching uses the sender&#x27;s number plus a Tag. A Tag that is still waiting must not be used again, so the number of Tags limits how many questions can be open at once.</li><li>One read may come back in several completions. Pieces of the same request arrive in address order; different requests may finish in any order. Max_Read_Request_Size limits how much you may ask for, Max_Payload_Size how much one packet may carry.</li><li>A memory write has no completion. It is fast, but the sender does not learn whether or when it arrived.</li><li>When a read fails, find out which case it is: nobody claimed the request, the device could not do it, or no answer ever came.</li></ul>
<p>AtomicOps read, change and write in one step, but every part of the path must support them.</p></section></main>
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
