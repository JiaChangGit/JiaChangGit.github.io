---
layout: post
title: "PCIe chapter 11: Finding out what is wrong with a link"
date: 2026-12-22 00:38:00 +0800
permalink: /pcie/link-debug/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "When a link has the right speed and width but keeps reporting correctable errors, the hardware is sending again or repairing. The data is right; time is lost. Narrow it down in four steps:"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/link-debug.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/link-debug/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>When a link has the right speed and width but keeps reporting correctable errors, the hardware is sending again or repairing. The data is right; time is lost. Narrow it down in four steps:</p>
<ol><li>Which direction: Receiver Error, Bad TLP and Bad DLLP are recorded by the receiving end, so look at the direction towards it. Read the records at both ends.</li><li>Which kind of error: Replay Timer Timeout and REPLAY_NUM Rollover are recorded by the sending end. Either the packet did not arrive or its acknowledgement was lost on the way back.</li><li>Which lane: read Lane Error Status at 8 GT/s, and also Local Data Parity Mismatch Status from 16 GT/s on. The numbers are the default lane numbers.</li><li>How much margin is left: Lane Margining works from 16 GT/s on while the link is running, without external equipment. On some products it can cause errors in the data while it measures.</li></ol>
<p>A status bit only says that something happened, so clear it and watch. With Flits, small errors are repaired on the spot; read Flit Logging, whose counter must be switched on and goes down over time.</p>
<p>Only when this is not enough, use Loopback, Compliance and electrical tests.</p></section></main>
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
