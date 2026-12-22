---
layout: post
title: "PCIe chapter 2: Configuration space: how software gets to know a device"
date: 2026-12-22 00:00:00 +0800
permalink: /pcie/config-space/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "Every function has its own configuration space. It says who the function is and what it can do. The first 256 bytes keep the layout of the older PCI; the rest was added by PCIe."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/config-space.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/config-space/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>Every function has its own configuration space. It says who the function is and what it can do. The first 256 bytes keep the layout of the older PCI; the rest was added by PCIe.</p>
<ul><li>In the header, Vendor ID and Device ID name the chip, the Subsystem pair names the card, and Class Code names the standard way to operate it. A general NVMe driver finds an SSD through the Class Code.</li><li>Other features sit in two linked lists. Each entry says what it is and where the next one starts. Positions differ between devices, so always walk the list from its start. Places that are not implemented read as 0, without an error.</li><li>Some records are cleared by writing 1. Writing back exactly what was read erases them.</li><li>To tell two devices of the same model apart, use the serial number. It is optional in configuration space, so note it down while everything still works.</li></ul></section></main>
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
