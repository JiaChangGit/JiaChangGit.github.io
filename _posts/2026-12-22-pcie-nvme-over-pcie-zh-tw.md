---
layout: post
title: "PCIe 第 7 章：NVMe over PCIe：一個命令從頭到尾"
date: 2026-12-22 00:47:00 +0800
permalink: /pcie/nvme-over-pcie/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "NVMe over PCIe 的分工是：主機把命令放在自己的記憶體，按一下門鈴；拿命令、搬資料、回報結果都由 SSD 動手。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/nvme-over-pcie.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/nvme-over-pcie.html">詳細版（圖解和規格出處）</a><a href="/pcie/nvme-over-pcie/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>NVMe over PCIe 的分工是：主機把命令放在自己的記憶體，按一下門鈴；拿命令、搬資料、回報結果都由 SSD 動手。</p>
<ol><li>主機先把命令寫進提交佇列，再寫 Doorbell。Doorbell 裡只有佇列的位置，沒有命令。</li><li>SSD 用記憶體讀取把命令拿走，執行的順序可以和送出的順序不同。</li><li>讀取時，SSD 把資料寫進主機；寫入時，SSD 向主機要資料，要等回覆。</li><li>SSD 寫入完成項目，再送出通知。主機用 Phase Tag 分辨新的項目。</li><li>主機處理完，要寫完成佇列的 Doorbell，那些格子才能再用。</li></ol>
<p>命令出問題時分三層看：完成項目的 Status 說命令的結果，PCIe 的錯誤紀錄說封包有沒有出事，Controller Fatal Status 說控制器是不是已經無法正常回報。</p></section></main>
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
