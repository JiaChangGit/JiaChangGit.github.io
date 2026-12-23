---
layout: post
title: "PCIe 第 4 章：一次讀寫的完整路程：要求、回覆與配對"
date: 2026-12-22 00:53:00 +0800
permalink: /pcie/read-write-trip/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "一次讀取是兩個封包的事：要求照位址送過去，回覆照編號送回來。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/read-write-trip.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/read-write-trip.html">詳細版（圖解和規格出處）</a><a href="/pcie/read-write-trip/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>一次讀取是兩個封包的事：要求照位址送過去，回覆照編號送回來。</p>
<ul><li>配對靠「誰問的」加上 Tag。還在等的號碼不能重複；號碼的數量決定同時能問幾個問題。</li><li>一個讀取可以分成好幾個回覆，同一個要求的幾段照位址順序到，不同的要求沒有順序。Max_Read_Request_Size 管一次能要多少，Max_Payload_Size 管一個封包能帶多少。</li><li>寫入記憶體沒有回覆，所以快，但是送的人不知道結果，也不知道什麼時候到。</li><li>失敗時先分清楚：沒有人認領、裝置做不到，還是一直沒有回覆。</li></ul>
<p>要把讀、改、寫當成一件事做完，用 AtomicOp，但是整條路都要支援。</p></section></main>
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
