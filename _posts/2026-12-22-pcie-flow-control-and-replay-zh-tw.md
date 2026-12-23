---
layout: post
title: "PCIe 第 9 章：資料怎麼不掉：流量控制與重送"
date: 2026-12-22 00:43:00 +0800
permalink: /pcie/flow-control-and-replay/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "每一段連線自己保證封包不掉，靠兩個分開的辦法。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/flow-control-and-replay.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/flow-control-and-replay.html">詳細版（圖解和規格出處）</a><a href="/pcie/flow-control-and-replay/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>每一段連線自己保證封包不掉，靠兩個分開的辦法。</p>
<ul><li>流量控制：收的人先說有多少空位，送的人用完就停。空位分成六種：三類封包，標頭和資料分開算。這樣回覆才不會被別的封包卡住。</li><li>重送：封包帶著編號和檢查碼，送的人留著副本。壞了或漏了，收的人回 Nak；等太久沒有消息，送的人自己重送。重複的封包靠編號認出來，不會往上交兩次。</li><li>Ack 表示這段連線的另一端收到了，credit 表示空出了位置。兩個都不表示寫入已經完成。</li><li>用 Flit 傳輸時，編號、檢查和重送都以 Flit 為單位，小錯誤先修，修不好才重送。</li></ul>
<p>重送會留下可修正的錯誤；等空位不算錯誤，不會留下紀錄。Switch 裡面壞掉的資料，連線的檢查看不到，要靠選用的 ECRC。</p></section></main>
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
