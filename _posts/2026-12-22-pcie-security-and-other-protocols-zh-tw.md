---
layout: post
title: "PCIe 第 20 章：安全與替代協定：這條線上可以相信誰"
date: 2026-12-22 00:21:00 +0800
permalink: /pcie/security-and-other-protocols/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "可能有人故意搗亂時，要分開問三件事：裝置是真的嗎、路上有人偷看嗎、進到裡面之後呢。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/security-and-other-protocols.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/security-and-other-protocols.html">詳細版（圖解和規格出處）</a><a href="/pcie/security-and-other-protocols/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>可能有人故意搗亂時，要分開問三件事：裝置是真的嗎、路上有人偷看嗎、進到裡面之後呢。</p>
<ul><li>身分：主機出題，裝置用私鑰簽名，叫 CMA/SPDM。還要量測韌體，因為真的裝置也可能裝了不該裝的韌體。</li><li>DOE 是送這些問答的信箱。送達不等於可信。</li><li>IDE 保護路上的封包。Link IDE 每一段各自加密，Switch 裡面是解開的；Selective IDE 一路加密到底。</li><li>看狀態是不是 Secure，不能只看開關。</li><li>管不到的：裝置裡面、除錯介面、誰和誰在講話。錯誤訊息也可能被擋掉。</li></ul>
<p>同一組線也能跑別的協定，例如 CXL。連線接通之前就談好，談不成就照一般的 PCIe 跑。</p></section></main>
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
