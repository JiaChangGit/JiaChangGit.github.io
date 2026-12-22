---
layout: post
title: "PCIe chapter 19: Turning a virtual machine's address into the real one"
date: 2026-12-22 00:22:00 +0800
permalink: /pcie/address-translation/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "The address a virtual machine gives to a device is not the real address in the host. The host's translation hardware (IOMMU) picks a table by the number of the sender, translates the address, and checks the access rights. Even without virtual machines it limits what a broken device can damage."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/address-translation.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/address-translation/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>The address a virtual machine gives to a device is not the real address in the host. The host&#x27;s translation hardware (IOMMU) picks a table by the number of the sender, translates the address, and checks the access rights. Even without virtual machines it limits what a broken device can damage.</p>
<ul><li>ATS: the device asks for the address in advance, keeps the answer in its own cache (ATC), and then sends requests marked as translated. The host may use such an address as it is; whether it checks the access rights again depends on the platform, so our advice is to enable ATS only for devices you trust.</li><li>Invalidation: after changing a table, the host tells the device to drop the old answer and waits for the completion. Only then may the memory go to someone else. Before an FLR, wait for all these replies and turn ATS off.</li><li>PRI: when a page is not in memory, the device asks the host to bring it back, and then asks for the address again through ATS. It depends on ATS.</li><li>PASID: when several programs use the same function, a second label says whose address it is. Set it up before enabling ATS.</li></ul>
<p>A device without ATS can still be given to a virtual machine; the host then translates every request.</p></section></main>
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
