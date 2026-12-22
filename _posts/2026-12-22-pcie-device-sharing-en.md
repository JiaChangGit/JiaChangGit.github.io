---
layout: post
title: "PCIe chapter 18: Sharing one device between virtual machines"
date: 2026-12-22 00:00:00 +0800
permalink: /pcie/device-sharing/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "SR-IOV lets one device be divided, so that each virtual machine uses its own part directly. Normal reads and writes no longer pass through the software that manages the virtual machines."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/device-sharing.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/device-sharing/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>SR-IOV lets one device be divided, so that each virtual machine uses its own part directly. Normal reads and writes no longer pass through the software that manages the virtual machines.</p>
<ul><li>The PF is a full function. The managing software uses it to hand out resources.</li><li>A VF is a light version that comes from the PF, for the data traffic of a virtual machine. Its configuration stays with the managing software.</li></ul>
<p>Before enabling VFs, decide how many, and reserve enough bus numbers and addresses. After enabling them, usually wait 100 ms before the first request.</p>
<p>In an NVMe SSD that supports it, the controller of the PF gives queues and interrupts to each VF, and a VF then needs at least two pairs of queues. Which namespaces a VF can see is decided separately.</p>
<p>Divided does not mean isolated. The host has to translate and check addresses by the number of the sender, and the switches and root ports on the way need ACS enabled, so that no packet goes straight to a neighbouring device.</p>
<p>FLR on one VF affects only that VF. FLR on the PF, or a Hot Reset, removes all VFs. FLR does not erase the data stored in the SSD.</p></section></main>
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
