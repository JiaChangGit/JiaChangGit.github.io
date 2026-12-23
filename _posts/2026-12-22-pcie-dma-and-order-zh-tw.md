---
layout: post
title: "PCIe 第 5 章：SSD 自己搬資料：DMA 與順序"
date: 2026-12-22 00:51:00 +0800
permalink: /pcie/dma-and-order/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "大量資料由 SSD 自己搬：處理器交代位址，SSD 讀寫主機的記憶體，搬完再留下記號。要先打開 Bus Master Enable，給它能用的位址，而且那塊記憶體不能被拿走。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/dma-and-order.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/dma-and-order.html">詳細版（圖解和規格出處）</a><a href="/pcie/dma-and-order/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>大量資料由 SSD 自己搬：處理器交代位址，SSD 讀寫主機的記憶體，搬完再留下記號。要先打開 Bus Master Enable，給它能用的位址，而且那塊記憶體不能被拿走。</p>
<ul><li>規則：在同一個優先等級裡，後來的寫入、讀取和回覆，都不能超過前面的寫入。所以看到完成記號，資料就到了；寫完再讀一次，可以確定寫入到了。</li><li>反過來沒有保證：後來的寫入可以超過前面的讀取。</li><li>Relaxed Ordering 放鬆順序，用在資料，不要用在記號。No Snoop 說的是快取，不是順序。</li><li>一次讀一大塊，可能一半新一半舊。要靠記號判斷，就先讀記號，再讀資料。</li></ul>
<p>收回記憶體之前：先讓 SSD 停下，關掉 Bus Master Enable，等 Transactions Pending 變成 0。</p></section></main>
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
