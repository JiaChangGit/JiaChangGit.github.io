---
layout: post
title: "PCIe chapter 10: What it looks like on the wire: encoding, Flits, CRC and FEC"
date: 2026-12-22 00:40:00 +0800
permalink: /pcie/on-the-wire/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "Before a packet goes on the wire it is scrambled and encoded, so that the receiver can tell where each unit begins. The faster the link, the fewer extra bits the encoding may cost."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/on-the-wire.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/on-the-wire/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>Before a packet goes on the wire it is scrambled and encoded, so that the receiver can tell where each unit begins. The faster the link, the fewer extra bits the encoding may cost.</p>
<ul><li>64 GT/s sends as many units per second as 32 GT/s, but with four voltage levels, two bits in each unit. The levels are closer together, so errors are more frequent.</li><li>That is why it uses Flits, boxes of a fixed size that hold packets, link messages, a CRC and an FEC.</li><li>The receiver first repairs with the FEC, then checks with the CRC, and asks for a replay only when the result is still wrong. The FEC repairs small errors only and may repair them wrongly, so both are needed.</li><li>Bytes are dealt out to the lanes in turn. One bad lane can affect every packet.</li><li>Whether a link uses Flits is decided before it comes up. A lower speed does not change it.</li></ul>
<p>Before you read error records, look at Flit Mode Status in Link Status 2. With Flits, a small error that was repaired never becomes a replay.</p></section></main>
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
