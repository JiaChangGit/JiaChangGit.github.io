---
layout: post
title: "PCIe 第 6 章：中斷：SSD 怎麼通知處理器"
date: 2026-12-22 00:49:00 +0800
permalink: /pcie/interrupts/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "PCIe 的中斷沒有專用的線。SSD 要通知處理器時，會往系統給的位址寫一小份資料，這就是 MSI 和 MSI-X。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/interrupts.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/interrupts.html">詳細版（圖解和規格出處）</a><a href="/pcie/interrupts/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>PCIe 的中斷沒有專用的線。SSD 要通知處理器時，會往系統給的位址寫一小份資料，這就是 MSI 和 MSI-X。</p>
<ol><li>MSI-X 把每一種通知的位址和資料放在一張表裡。表在 SSD 的記憶體區域，位置由 BAR 指出，內容由軟體填。</li><li>NVMe 的每個完成佇列指定用表的哪一列。建議各用一列，才能把工作分給不同的核心。</li><li>在同一個 Traffic Class 裡，通知不會超過前面送出的資料。驅動程式被叫醒時，資料已經到了。</li><li>遮住的列不送通知，只留下一個待送記號，打開後補送。記號不記次數，所以驅動程式每次都要收到沒有新項目為止。</li><li>合併通知可以少打斷處理器，代價是單一命令可能晚一點被知道。條件只是建議，SSD 可以不照做。</li></ol>
<p>中斷和搬資料都是 SSD 發出的記憶體寫入。Bus Master Enable 沒開，兩樣都不會動。</p></section></main>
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
