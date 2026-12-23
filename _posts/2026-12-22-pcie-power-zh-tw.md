---
layout: post
title: "PCIe 第 16 章：省電與供電：誰可以睡，睡多深"
date: 2026-12-22 00:29:00 +0800
permalink: /pcie/power/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "閒置的 SSD 有三個地方可以睡，決定的人不同："
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/power.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/power.html">詳細版（圖解和規格出處）</a><a href="/pcie/power/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>閒置的 SSD 有三個地方可以睡，決定的人不同：</p>
<ol><li>SSD 內部：軟體先訂好閒置多久，SSD 自己換到不能讀寫的電源狀態。讀寫命令一到就自己醒來。</li><li>連線：軟體打開 ASPM，硬體自己決定何時進 L1。L1.2 睡得更深，需要 CLKREQ# 訊號線，還要 SSD 用 LTR 說自己等得起。</li><li>整個 Function：由作業系統決定。D3hot 還有電，只回應設定空間；D3cold 切掉主電源，醒來要全部重新設定。</li></ol>
<p>睡得越深越省電，醒來也越久。閒置之後第一次讀取特別慢，先看 SSD 自己列出的電源狀態，再看連線。</p>
<p>連線一直不睡時，依序查：兩端是否都支援並打開、軟體是否因為醒來太久而不開、Switch 下面是否還有醒著的連線、CLKREQ# 和 LTR 是否正常。</p>
<p>切電之前，先停止命令，通知 SSD 關機，等它說收尾完成，才讓連線準備斷電，最後切掉電源。</p>
<p>插槽會告訴插卡用電的上限。主機不能選超過這個上限的 NVMe 電源狀態。</p></section></main>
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
