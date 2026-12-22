---
layout: post
title: "PCIe chapter 9: How nothing gets lost: flow control and replay"
date: 2026-12-22 00:00:00 +0800
permalink: /pcie/flow-control-and-replay/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "Every link makes sure on its own that no packet is lost. It uses two separate methods."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/flow-control-and-replay.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/flow-control-and-replay/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>Every link makes sure on its own that no packet is lost. It uses two separate methods.</p>
<ul><li>Flow control: the receiver says how much room it has, and the sender stops when that room is used up. Room is counted in six kinds: three classes of packets, with headers and data apart. That way other packets cannot block the completions.</li><li>Replay: every packet carries a number and a check code, and the sender keeps a copy. When a packet is damaged or missing, the receiver answers with a Nak. When no answer comes for too long, the sender sends again on its own. The number shows which packets are duplicates, so none is handed up twice.</li><li>An Ack means that the other end of this link has the packet. A credit means that room is free again. Neither means that the write is complete.</li><li>With Flits, the number, the check and the replay belong to a whole Flit. Small errors are repaired first; only what cannot be repaired is sent again.</li></ul>
<p>Replays leave correctable errors behind. Waiting for room is not an error and leaves no record. Data damaged inside a switch is not seen by the checks of the link; the optional ECRC is there for that.</p></section></main>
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
