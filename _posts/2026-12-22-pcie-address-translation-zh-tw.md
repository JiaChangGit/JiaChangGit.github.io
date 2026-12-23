---
layout: post
title: "PCIe 第 19 章：虛擬機的位址，怎麼變成真正的位址"
date: 2026-12-22 00:23:00 +0800
permalink: /pcie/address-translation/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "虛擬機給裝置的位址，不是主機真正的位址。主機的轉換硬體（IOMMU）用要求裡的編號選表，轉換位址，也檢查權限。沒有虛擬機時，它也能限制壞掉的裝置。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/address-translation.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/address-translation.html">詳細版（圖解和規格出處）</a><a href="/pcie/address-translation/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>虛擬機給裝置的位址，不是主機真正的位址。主機的轉換硬體（IOMMU）用要求裡的編號選表，轉換位址，也檢查權限。沒有虛擬機時，它也能限制壞掉的裝置。</p>
<ul><li>ATS：裝置先問好位址，記在自己的 ATC，之後送出標明「已經轉換」的要求。主機可能直接使用這個位址，會不會再檢查要看平台，所以建議只替信得過的裝置打開。</li><li>作廢：主機改表之後，要通知裝置刪掉舊答案，等它回覆完成，才能把記憶體給別人。做 FLR 之前，先等通知都有回覆，關掉 ATS。</li><li>PRI：記憶體不在時，裝置請主機搬回來，再用 ATS 問一次位址。它要靠 ATS。</li><li>PASID：同一個 Function 由好幾個程式使用時，多一個標籤說明是哪個程式的位址。要在打開 ATS 之前設好。</li></ul>
<p>沒有 ATS 的裝置也能分給虛擬機，每次都由主機轉換。</p></section></main>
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
