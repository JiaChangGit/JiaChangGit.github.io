---
layout: post
title: "PCIe 第 10 章：線上的樣子：編碼、Flit、CRC 與 FEC"
date: 2026-12-22 00:41:00 +0800
permalink: /pcie/on-the-wire/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "封包送上線之前，要先打散和編碼，讓收的人算得出每一格在哪裡。速度越快，編碼多送的位元越少。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/on-the-wire.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/on-the-wire.html">詳細版（圖解和規格出處）</a><a href="/pcie/on-the-wire/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>封包送上線之前，要先打散和編碼，讓收的人算得出每一格在哪裡。速度越快，編碼多送的位元越少。</p>
<ul><li>64 GT/s 每秒的格數和 32 GT/s 一樣，但是用四種電壓，一格放兩個位元。間隔變小，錯誤變多。</li><li>所以要用固定大小的 Flit，裡面放封包、連線的訊息、CRC 和 FEC。</li><li>收到之後先用 FEC 修，再用 CRC 檢查，還是不對才重送。FEC 只能修小錯誤，也可能修錯，所以兩個都需要。</li><li>每個 byte 輪流分到各條 Lane。一條 Lane 不好，每個封包都可能受影響。</li><li>要不要用 Flit，在連線接通之前決定。降低速度不會改變它。</li></ul>
<p>看錯誤紀錄之前，先查 Link Status 2 的 Flit Mode Status。用 Flit 時，修好的小錯誤不會變成重送。</p></section></main>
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
