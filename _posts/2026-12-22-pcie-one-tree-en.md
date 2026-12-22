---
layout: post
title: "PCIe chapter 1: PCIe at a glance: one tree, three layers"
date: 2026-12-22 00:58:00 +0800
permalink: /pcie/one-tree/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "PCIe is a tree. The Root Complex is at the top, next to the processor and the memory. Switches split one path into several. Endpoints are at the ends; each is a function that does the real work."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/one-tree.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/one-tree/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>PCIe is a tree. The Root Complex is at the top, next to the processor and the memory. Switches split one path into several. Endpoints are at the ends; each is a function that does the real work.</p>
<ul><li>Each link joins exactly two ends. It has one or more lanes, and both directions work at the same time. The hardware at the two ends agrees on width and speed; links can differ, and the slowest one limits the whole path.</li><li>Everything travels in packets: requests and completions. Reads get a completion; ordinary memory writes do not.</li><li>The transaction layer says what to do, from sender to destination. The data link layer checks one link and resends after an error. The physical layer handles signals, width and speed.</li></ul>
<p>When something goes wrong, ask which link first, then which layer.</p></section></main>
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
