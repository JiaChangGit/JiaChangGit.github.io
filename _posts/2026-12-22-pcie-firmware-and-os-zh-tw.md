---
layout: post
title: "PCIe 第 15 章：韌體和作業系統怎麼分工"
date: 2026-12-22 00:31:00 +0800
permalink: /pcie/firmware-and-os/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "韌體先把路走通，讓機器能開機；作業系統接手之後，自己再找一遍裝置。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/firmware-and-os.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/firmware-and-os.html">詳細版（圖解和規格出處）</a><a href="/pcie/firmware-and-os/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>韌體先把路走通，讓機器能開機；作業系統接手之後，自己再找一遍裝置。</p>
<ul><li>交接時，韌體給一張地圖：設定空間在哪裡、哪些位址可以分給裝置。一整群裝置不見，先查地圖。</li><li>熱插拔、錯誤記錄、DPC、省電，要先談好誰管。作業系統先問，只改答應的部分。</li><li>沒有答應，不表示硬體沒有；答應了，也不表示每個裝置都有。答應過的，這次開機內不能收回。</li><li>電腦完全沒有提供 _OSC，就當作全部都不行。</li><li>有些伺服器由韌體先處理錯誤。作業系統的記錄是空的，不等於沒有錯，管理畫面也要看。</li><li>卡片可以在 Expansion ROM 裡帶開機用的程式。讀完要關掉。內容完整不等於可以信任。</li></ul>
<p>更新韌體之後行為變了，先比較前後兩次談的結果。</p></section></main>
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
