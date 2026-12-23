---
layout: post
title: "PCIe 第 3 章：開機後，電腦怎麼找到 SSD、給它位址"
date: 2026-12-22 00:55:00 +0800
permalink: /pcie/find-and-map/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "電腦剛通電時，軟體不知道有沒有 SSD，SSD 的暫存器也還沒有位址。PCIe 的做法是先用編號找到裝置，再把位址發給它，之後才用位址讀寫。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/find-and-map.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/find-and-map.html">詳細版（圖解和規格出處）</a><a href="/pcie/find-and-map/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>電腦剛通電時，軟體不知道有沒有 SSD，SSD 的暫存器也還沒有位址。PCIe 的做法是先用編號找到裝置，再把位址發給它，之後才用位址讀寫。</p>
<ol><li>讀 Vendor ID，看這個編號有沒有裝置。讀到全 1 表示沒有；裝置還沒準備好時，可以晚一點再問。</li><li>遇到橋，就給它一段 Bus 編號，打開往下一層的路，再從第 1 步做起。</li><li>把 BAR 全部寫 1 再讀回來，從寫不進去的位元算出裝置需要多大的空間。</li><li>把位址寫進 BAR，路上每座橋的視窗也要包住這段位址。</li><li>打開 Memory Space Enable，裝置才會回應讀寫；打開 Bus Master Enable，裝置才能自己搬資料、送中斷。</li><li>NVMe 驅動程式從 BAR0 找到控制器暫存器和 Doorbell，開始初始化控制器。</li></ol>
<p>容易搞混的有兩個地方。讀到全 1 通常表示要求沒有得到正常的回答，不一定是裝置壞了。暫存器讀寫正常、命令卻沒有完成時，先查 Bus Master Enable。</p></section></main>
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
