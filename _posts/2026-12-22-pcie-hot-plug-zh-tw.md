---
layout: post
title: "PCIe 第 14 章：熱插拔與裝置就緒：不關機換一顆 SSD"
date: 2026-12-22 00:33:00 +0800
permalink: /pcie/hot-plug/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "不關機換 SSD，有兩種做法。管插槽的是上面的那個埠，不是 SSD。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/hot-plug.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/hot-plug.html">詳細版（圖解和規格出處）</a><a href="/pcie/hot-plug/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>不關機換 SSD，有兩種做法。管插槽的是上面的那個埠，不是 SSD。</p>
<ul><li>先問再拔：按按鈕，5 秒內可以反悔；作業系統停止使用 SSD，關電，至少再等 1 秒，把電源燈關掉。燈熄了才能拔。</li><li>直接拔：紀錄裡通常會有錯誤，這是正常的。建議用 DPC 擋住後面的往來，軟體才知道從哪裡開始不算數。還沒寫進去的資料救不回來。</li><li>插進去：有卡、通電、連線通了、裝置就緒、有位址、可以用，是六件事。連線通了之後至少等 100 毫秒才能問，過了 1 秒還不能回答才算壞。</li><li>DRS 表示整個裝置可以問了，FRS 表示某個 Function 可以問了。都不表示 NVMe 已經可以用。</li><li>事件的記號沒清掉，同一種事件不會再記。先清掉，再看現在的狀態。</li></ul>
<p>拔掉又插回去，要當成新的裝置，不能沿用舊的設定。</p></section></main>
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
