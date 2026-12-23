---
layout: post
title: "PCIe 第 17 章：效能、優先順序與時間同步"
date: 2026-12-22 00:27:00 +0800
permalink: /pcie/performance/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "讀取有多快，看三件事：每次要多少、同時問幾個、一次來回多久。速度是前兩個相乘再除以第三個，最多到連線的上限。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/performance.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/performance.html">詳細版（圖解和規格出處）</a><a href="/pcie/performance/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>讀取有多快，看三件事：每次要多少、同時問幾個、一次來回多久。速度是前兩個相乘再除以第三個，最多到連線的上限。</p>
<ul><li>測出來太慢，先增加同時問的數量。每次只改一個設定，看數字怎麼變。</li><li>線上的速度要扣掉編碼、標頭、通知和重送。兩個方向分開算，共用的那段連線大家分。</li><li>TC 是封包的標籤，VC 是分開的隊伍。兩端的分法要一樣；急的要限制用量，不然一般的走不了。沒有特別設定時，只有一條隊伍。</li><li>PTM 量出路上花多久，算出兩個時鐘差多少。它假設去和回一樣久，而且至少要問兩次。</li><li>TPH 是裝置給主機的建議，只影響快慢。</li></ul>
<p>遠低於上限，而且怎麼改都不動，再去看省電、錯誤紀錄和溫度。</p></section></main>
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
