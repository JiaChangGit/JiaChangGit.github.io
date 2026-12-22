---
layout: post
title: "PCIe chapter 16: Saving power: what may sleep, and how deeply"
date: 2026-12-22 00:28:00 +0800
permalink: /pcie/power/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "An idle SSD can sleep in three places, and a different party decides for each."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/power.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/power/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>An idle SSD can sleep in three places, and a different party decides for each.</p>
<ol><li>Inside the SSD: software sets the idle time in advance, and the SSD moves by itself to a power state that handles no I/O. It wakes by itself when an I/O command arrives.</li><li>The link: software enables ASPM, and the hardware decides when to enter L1. L1.2 is deeper; it needs the CLKREQ# signal, and the SSD has to say through LTR that it can wait.</li><li>The whole function: the operating system decides. In D3hot there is still power, but only configuration space answers. In D3cold main power is gone, and everything has to be set up again.</li></ol>
<p>Deeper sleep saves more power and takes longer to leave. When the first read after a pause is slow, look at the SSD&#x27;s own list of power states first, then at the link.</p>
<p>When the link never sleeps, check in this order: both ends support and enable it; software did not leave it off because waking takes too long; no link below a switch is still awake; CLKREQ# and LTR work.</p>
<p>Before power is removed, stop the commands, tell the SSD to shut down, wait until it says it is finished, let the link get ready, and only then switch the power off.</p>
<p>The slot tells the card how much power it may use. The host must not choose an NVMe power state above that limit.</p></section></main>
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
