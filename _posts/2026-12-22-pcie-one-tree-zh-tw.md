---
layout: post
title: "PCIe 第 1 章：PCIe 的全貌：一棵樹，三層分工"
date: 2026-12-22 00:59:00 +0800
permalink: /pcie/one-tree/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "PCIe 是一棵樹：Root Complex 在樹根，接著處理器和記憶體；Switch 把一條路分成好幾條；Endpoint 在末端，是真正做事的功能。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/one-tree.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/one-tree.html">詳細版（圖解和規格出處）</a><a href="/pcie/one-tree/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>PCIe 是一棵樹：Root Complex 在樹根，接著處理器和記憶體；Switch 把一條路分成好幾條；Endpoint 在末端，是真正做事的功能。</p>
<ul><li>每條連線只接兩端，由一條或多條 Lane 組成，兩個方向同時傳。寬度和速度由兩端的硬體自己談好，每一段可以不同，整條路受最慢的一段限制。</li><li>傳的是封包：要求和回覆。讀取有回覆，平常的記憶體寫入沒有。</li><li>交易層管要做什麼，從送的人到目的地；資料連結層管這一段有沒有送錯，錯了就重送；實體層管訊號、寬度和速度。</li></ul>
<p>碰到問題，先問是哪一段，再問是哪一層。</p></section></main>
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
