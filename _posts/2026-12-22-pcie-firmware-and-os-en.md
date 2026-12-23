---
layout: post
title: "PCIe chapter 15: How firmware and the operating system share the work"
date: 2026-12-22 00:30:00 +0800
permalink: /pcie/firmware-and-os/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "Firmware clears the way so that the machine can boot. The operating system then takes over and looks for the devices again on its own."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/firmware-and-os.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/firmware-and-os/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>Firmware clears the way so that the machine can boot. The operating system then takes over and looks for the devices again on its own.</p>
<ul><li>At the hand-over, firmware provides a map: where configuration space is, and which addresses may be given to devices. When a whole group of devices is missing, check the map first.</li><li>Hot-plug, error records, DPC and power saving need an agreement on who is in charge. The operating system asks first and changes only what was granted.</li><li>A refusal does not mean that the hardware lacks the feature. A grant does not mean that every device has it. What was granted cannot be taken back during the same boot.</li><li>When the computer offers no _OSC at all, treat everything as refused.</li><li>On some servers firmware handles errors first. An empty record in the operating system does not mean that there was no error; look at the management console too.</li><li>A card can bring its own boot program in an Expansion ROM. Switch the ROM off after reading it. Complete content is not the same as trusted content.</li></ul>
<p>When behaviour changes after a firmware update, compare the results of the two agreements first.</p></section></main>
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
