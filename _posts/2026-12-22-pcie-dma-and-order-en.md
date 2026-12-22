---
layout: post
title: "PCIe chapter 5: The SSD moves the data itself: DMA and ordering"
date: 2026-12-22 00:00:00 +0800
permalink: /pcie/dma-and-order/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "For large amounts of data the SSD does the moving. The processor gives it an address, the SSD reads or writes host memory, and then leaves a mark that it is done. Bus Master Enable must be on, the address must be one the device can use, and the memory must stay in place."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/dma-and-order.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/dma-and-order/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>For large amounts of data the SSD does the moving. The processor gives it an address, the SSD reads or writes host memory, and then leaves a mark that it is done. Bus Master Enable must be on, the address must be one the device can use, and the memory must stay in place.</p>
<ul><li>The rule: within one traffic class, a later write, read or completion must not pass an earlier memory write. So when you see the mark, the data has arrived; and a read after a write confirms that the write has arrived.</li><li>There is no such promise the other way: a later write may pass an earlier read.</li><li>Relaxed Ordering loosens the order. Use it for the data, not for the mark. No Snoop is about caches, not about order.</li><li>One large read may return some new and some old content. If a mark tells you that the data is ready, read the mark first and the data afterwards.</li></ul>
<p>Before you take the memory back: stop the SSD, turn off Bus Master Enable, and wait until Transactions Pending is 0.</p></section></main>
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
