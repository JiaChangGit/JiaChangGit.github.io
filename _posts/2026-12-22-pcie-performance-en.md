---
layout: post
title: "PCIe chapter 17: Performance, priorities and a common time"
date: 2026-12-22 00:00:00 +0800
permalink: /pcie/performance/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "How fast reads can be depends on three things: how much each one asks for, how many are under way at once, and how long a round trip takes. Speed is the first two multiplied, divided by the third, up to the limit of the link."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/performance.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/performance/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>How fast reads can be depends on three things: how much each one asks for, how many are under way at once, and how long a round trip takes. Speed is the first two multiplied, divided by the third, up to the limit of the link.</p>
<ul><li>If a test is slow, first raise the number of requests under way. Change one setting at a time and watch the numbers.</li><li>From the speed of the wire, take away encoding, headers, link messages and replays. The two directions are separate, and devices share the link they have in common.</li><li>A TC is a label on a packet; a VC is a separate queue. Both ends must map them alike. Limit urgent traffic, or the rest may never get through. Unless software sets up more, there is a single queue.</li><li>PTM measures the time on the way and works out how far two clocks are apart. It assumes that both directions take equally long, and it needs at least two exchanges.</li><li>TPH is a hint from the device to the host. It affects speed only.</li></ul>
<p>If the result stays far below the limit whatever you change, look at power saving, error records and temperature.</p></section></main>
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
