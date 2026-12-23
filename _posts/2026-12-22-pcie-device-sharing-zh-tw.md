---
layout: post
title: "PCIe 第 18 章：一個裝置，怎麼給好幾台虛擬機用"
date: 2026-12-22 00:25:00 +0800
permalink: /pcie/device-sharing/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "SR-IOV 讓一個裝置分成好幾份，每台虛擬機直接使用自己的那一份，平常讀寫不用經過管理軟體。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/device-sharing.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/device-sharing.html">詳細版（圖解和規格出處）</a><a href="/pcie/device-sharing/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>SR-IOV 讓一個裝置分成好幾份，每台虛擬機直接使用自己的那一份，平常讀寫不用經過管理軟體。</p>
<ul><li>PF 是完整的 Function，由管理軟體拿來分配。</li><li>VF 是從 PF 分出來的精簡版，給虛擬機讀寫資料用。設定仍由管理軟體處理。</li></ul>
<p>打開 VF 之前，先決定數量，並留夠編號和位址。打開之後通常要等 100 毫秒才能開始問。</p>
<p>支援這項功能的 NVMe SSD，由 PF 的控制器把佇列和中斷分給各個 VF，這樣分配時，每個 VF 至少兩對佇列。資料區另外決定誰看得到。</p>
<p>分開不等於隔離。主機要依照編號轉換和檢查位址；路上的 Switch 和 Root Port 要打開 ACS，不讓封包直接轉到隔壁的裝置。</p>
<p>對一個 VF 做 FLR，只影響它自己。對 PF 做 FLR 或 Hot Reset，所有 VF 都會消失。FLR 不會清掉 SSD 裡存的資料。</p></section></main>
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
