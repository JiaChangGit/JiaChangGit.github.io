---
layout: post
title: "PCIe 第 2 章：設定空間：軟體怎麼認識一個裝置"
date: 2026-12-22 00:57:00 +0800
permalink: /pcie/config-space/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "每個 Function 都有自己的設定空間，寫著它是誰、有哪些功能。前面 256 bytes 沿用以前的 PCI，後面是 PCIe 加上去的。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/config-space.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/config-space.html">詳細版（圖解和規格出處）</a><a href="/pcie/config-space/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>每個 Function 都有自己的設定空間，寫著它是誰、有哪些功能。前面 256 bytes 沿用以前的 PCI，後面是 PCIe 加上去的。</p>
<ul><li>表頭的 Vendor ID 和 Device ID 說是哪一款晶片，Subsystem 那一組說是哪一張卡，Class Code 說用哪一種標準方式操作。通用的 NVMe 驅動程式就是靠 Class Code 找到 SSD。</li><li>其他功能放在兩條清單裡，每一塊寫著自己是什麼、下一塊在哪裡。位置不固定，每次都要從頭找。沒有實作的地方讀到 0，不會報錯。</li><li>有些記錄是寫 1 清除。讀出來原樣寫回去，記錄就不見了。</li><li>同型號的兩顆，要靠序號分。序號不一定在設定空間裡，最好平常就先記下來。</li></ul></section></main>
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
