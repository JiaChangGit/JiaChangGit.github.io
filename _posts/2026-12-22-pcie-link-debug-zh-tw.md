---
layout: post
title: "PCIe 第 11 章：連線出問題，從哪裡查起"
date: 2026-12-22 00:39:00 +0800
permalink: /pcie/link-debug/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "連線的速度和寬度都對，卻一直有可修正的錯誤，表示硬體在重送或修正。資料沒有壞，時間花掉了。照四步縮小範圍："
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/link-debug.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/link-debug.html">詳細版（圖解和規格出處）</a><a href="/pcie/link-debug/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>連線的速度和寬度都對，卻一直有可修正的錯誤，表示硬體在重送或修正。資料沒有壞，時間花掉了。照四步縮小範圍：</p>
<ol><li>哪個方向：Receiver Error、Bad TLP、Bad DLLP 由接收的一端記下，要查往它送的那個方向。所以兩端的紀錄都要看。</li><li>哪一種錯誤：Replay Timer Timeout 和 REPLAY_NUM Rollover 由送出的一端記下，可能是封包沒到，也可能是確認在回程壞了。</li><li>哪一條 Lane：8 GT/s 看 Lane Error Status，16 GT/s 以上還要看 Local Data Parity Mismatch Status。編號是出廠的編號。</li><li>剩多少餘裕：Lane Margining 在 16 GT/s 以上、連線照常工作時就能量，不用外接儀器。有的產品在量的時候可能讓資料出錯。</li></ol>
<p>狀態位元只表示發生過，先清掉再觀察。用 Flit 傳輸時，小錯誤會被就地修好，要看 Flit Logging；它的計數器要先打開，而且會隨時間減少。</p>
<p>還分不出來，才用 Loopback、Compliance 和電氣測試。</p></section></main>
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
