---
layout: post
title: "PCIe chapter 20: Security and alternate protocols: whom to trust on this link"
date: 2026-12-22 00:00:00 +0800
permalink: /pcie/security-and-other-protocols/en/
categories: ["PCIe"]
tags: ["PCIe"]
lang: en
description: "When someone may interfere on purpose, ask three questions apart: is the device genuine, is anyone listening on the way, and what happens inside."
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="Course and editions"><a href="/DOCS/pcie-course/index.html">Course overview (Chinese)</a><a href="/DOCS/pcie-course/security-and-other-protocols.html">Detailed edition with drawings (Chinese)</a><a href="/pcie/security-and-other-protocols/zh-tw/">中文重點版</a></nav>
<main id="content"><section class="qv-question"><p>When someone may interfere on purpose, ask three questions apart: is the device genuine, is anyone listening on the way, and what happens inside.</p>
<ul><li>Identity: the host sets a challenge and the device signs it with its private key (CMA/SPDM). Measure the firmware as well, because a genuine device may run firmware it should not.</li><li>DOE is the mailbox for these questions and answers. A delivered message is not yet a trusted one.</li><li>IDE protects packets on the way. Link IDE encrypts each link on its own, and packets are open inside a switch. Selective IDE stays closed from one end to the other.</li><li>Check that the state is Secure. The enable bit alone says nothing.</li><li>Not covered: the inside of the device, debug interfaces, and who talks to whom. Error messages may be blocked too.</li></ul>
<p>The same wires can carry other protocols, such as CXL. That is agreed before the link comes up; without an agreement the link runs as ordinary PCIe.</p></section></main>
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
