---
layout: post
title: "PCIe chapter 3: How a computer finds an SSD and gives it an address"
date: 2026-12-22 00:54:00 +0800
permalink: /pcie/find-and-map/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "At power-on, software does not know whether there is an SSD, and the SSD's registers have no address yet. PCIe solves this in order: find the device by number, give it an address, and only then read and write it by address."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/find-and-map.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/find-and-map/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>At power-on, software does not know whether there is an SSD, and the SSD&#x27;s registers have no address yet. PCIe solves this in order: find the device by number, give it an address, and only then read and write it by address.</p>
<ol><li>Read the Vendor ID to see whether a number has a device. All ones means no device; a device that is not ready yet can be asked again later.</li><li>At a bridge, assign a range of bus numbers. This opens the path to the next level, where step 1 starts again.</li><li>Write all ones to a BAR and read it back. The bits that stay zero tell how much space the device needs.</li><li>Write the address into the BAR, and make the window of every bridge on the path cover it.</li><li>Set Memory Space Enable so that the device answers reads and writes, and Bus Master Enable so that it can move data and send interrupts by itself.</li><li>The NVMe driver finds the controller registers and the doorbells through BAR0 and starts to initialize the controller.</li></ol>
<p>Two points are easily confused. Reading all ones usually means that the request got no normal answer, not that the device is broken. When registers work but commands never complete, check Bus Master Enable first.</p></section></main>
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
