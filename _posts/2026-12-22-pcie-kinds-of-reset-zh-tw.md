---
layout: post
title: "PCIe 第 13 章：各種重設差在哪裡"
date: 2026-12-22 00:35:00 +0800
permalink: /pcie/kinds-of-reset/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "重設有五種，範圍由小到大。先用最小的，解決不了才用大一級的。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/kinds-of-reset.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/kinds-of-reset.html">詳細版（圖解和規格出處）</a><a href="/pcie/kinds-of-reset/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>重設有五種，範圍由小到大。先用最小的，解決不了才用大一級的。</p>
<ol><li>Controller Reset：NVMe 自己的重設。刪掉讀寫用的佇列，PCIe 的設定和連線都不動。</li><li>Function Level Reset：還原一個 Function，連線不斷，100 毫秒之內要完成。做之前先等舊的要求結束，不然晚到的回覆可能被當成新的資料。</li><li>Hot Reset：上面的埠發起，它下面的裝置全部重設，連線重新建立。連線斷掉、DPC 觸發，效果相同。</li><li>Warm Reset：平台的硬體不斷電就重設。</li><li>Cold Reset：重新供電。</li></ol>
<p>錯誤紀錄不會被 FLR 和 Hot Reset 清掉，所以可以在重設之後查原因，也可能看到很久以前的錯誤。</p>
<p>Conventional Reset 之後，要等至少 100 毫秒才能開始讀設定空間。上面的埠支援超過 5 GT/s 時，從連線建立好開始算，否則從重設結束開始算；1 秒之後還不回答，才能說它壞了。接著重新設定位址和中斷、啟用控制器、建立佇列，才能讀寫。</p></section></main>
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
