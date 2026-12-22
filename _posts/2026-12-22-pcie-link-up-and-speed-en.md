---
layout: post
title: "PCIe chapter 8: How a link comes up, and why it runs slower than expected"
date: 2026-12-22 00:44:00 +0800
permalink: /pcie/link-up-and-speed/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "A PCIe link does not start at its highest speed. It comes up at 2.5 GT/s and then tries to move up. When a higher speed does not work, the link stays at a lower one and keeps working."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/link-up-and-speed.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/link-up-and-speed/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>A PCIe link does not start at its highest speed. It comes up at 2.5 GT/s and then tries to move up. When a higher speed does not work, the link stays at a lower one and keeps working.</p>
<ol><li>Detect looks for something at the other end, Polling aligns the signals, Configuration decides which lanes form the link, and only in L0 can data move.</li><li>While the link comes up, both ends exchange the speeds they support. If both support more, they enter Recovery and change.</li><li>The smallest of three limits decides the speed: what the device advertises, what the port above it advertises, and what software sets in Target Link Speed.</li><li>From 8 GT/s on, the first change to a speed includes equalization, in which the receiving end asks the other end to adjust its signal. It can be left out when both ends agree.</li><li>If a change fails, the link goes back to the speed it had before. If a speed that worked stops working, the link falls back to 2.5 GT/s, or first to 32 GT/s when it was running at 64 GT/s.</li></ol>
<p>When a link is slow, compare the Link Capabilities of both ends and the software limit first, and look at the signal only when these are fine. Link Training reading 0 does not mean that the link is up; it is also 0 in Detect and Polling.</p></section></main>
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
