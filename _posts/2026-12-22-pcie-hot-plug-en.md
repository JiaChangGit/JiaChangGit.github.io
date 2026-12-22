---
layout: post
title: "PCIe chapter 14: Hot-plug and readiness: replacing an SSD without a shutdown"
date: 2026-12-22 00:32:00 +0800
permalink: /pcie/hot-plug/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "There are two ways to replace an SSD while the machine runs. The port above the slot is in charge, not the SSD."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/hot-plug.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/hot-plug/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>There are two ways to replace an SSD while the machine runs. The port above the slot is in charge, not the SSD.</p>
<ul><li>Ask first: press the button, and press it again within 5 seconds to cancel. The operating system stops using the SSD, turns the power off, waits at least 1 more second and switches the power light off. Pull the drive only when that light is off.</li><li>Pull it out at once: some errors in the records are normal. DPC is the recommended way to stop later traffic, so that software knows from which point nothing counts. Data that was not written yet is lost.</li><li>Put a new one in: present, powered, link up, ready, has addresses, usable: these are six different things. Wait at least 100 ms after the link is up before you ask; call the device broken only if it still cannot answer after 1 second.</li><li>DRS says that the whole device can be asked, FRS says so for one function. Neither says that NVMe is ready for commands.</li><li>While the mark of an event is not cleared, the same kind of event is not recorded again. Clear it first, then read the present state.</li></ul>
<p>If a drive was pulled and put back, treat it as a new device and do not reuse the old settings.</p></section></main>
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
