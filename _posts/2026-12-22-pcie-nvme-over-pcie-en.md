---
layout: post
title: "PCIe chapter 7: NVMe over PCIe: one command from start to finish"
date: 2026-12-22 00:00:00 +0800
permalink: /pcie/nvme-over-pcie/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "In NVMe over PCIe, the host puts commands into its own memory and rings a doorbell. Fetching the command, moving the data and reporting the result are all done by the SSD."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/nvme-over-pcie.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/nvme-over-pcie/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>In NVMe over PCIe, the host puts commands into its own memory and rings a doorbell. Fetching the command, moving the data and reporting the result are all done by the SSD.</p>
<ol><li>The host writes the command into the submission queue first and the doorbell second. The doorbell holds only a queue position, never the command.</li><li>The SSD fetches commands with memory reads and may finish them in a different order from the one in which they were sent.</li><li>For a read, the SSD writes the data into host memory. For a write, it asks the host for the data and has to wait for the reply.</li><li>The SSD writes a completion entry and then sends the notice. The host tells new entries from old ones by the Phase Tag.</li><li>After processing, the host writes the completion queue doorbell; only then can those slots be used again.</li></ol>
<p>When a command goes wrong, look at three layers: the status in the completion entry tells the result of the command, the PCIe error records tell whether packets had trouble, and Controller Fatal Status tells whether the controller can still report at all.</p></section></main>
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
