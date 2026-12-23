---
layout: post
title: "PCIe 第 8 章：連線怎麼建立，為什麼會降速"
date: 2026-12-22 00:45:00 +0800
permalink: /pcie/link-up-and-speed/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "PCIe 的連線不是一插上就用最快的速度。它先用 2.5 GT/s 建立起來，再試著往上換。換不上去，就留在比較慢的速度繼續工作。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/link-up-and-speed.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/link-up-and-speed.html">詳細版（圖解和規格出處）</a><a href="/pcie/link-up-and-speed/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>PCIe 的連線不是一插上就用最快的速度。它先用 2.5 GT/s 建立起來，再試著往上換。換不上去，就留在比較慢的速度繼續工作。</p>
<ol><li>Detect 看對面有沒有東西，Polling 對準訊號，Configuration 決定用幾條 Lane，到了 L0 才能傳資料。</li><li>兩端在建立連線時交換各自支援的速度。都支援更快，就進入 Recovery 換過去。</li><li>能換到多快，看三個上限裡最小的：裝置宣告的、上面的埠宣告的、軟體設在 Target Link Speed 的。</li><li>從 8 GT/s 開始，第一次換到某個速度要先做 Equalization，由接收的一方要求對方調整訊號。兩端都同意時可以省略。</li><li>換速度失敗，回到換之前的速度。原本能用的速度變得不能用，就退到 2.5 GT/s；原本是 64 GT/s 時，先退到 32 GT/s。</li></ol>
<p>降速時先比較兩端的 Link Capabilities 和軟體的上限，都沒有問題，再往訊號的方向查。Link Training 讀到 0 不代表連線建立好了，停在 Detect 或 Polling 時也是 0。</p></section></main>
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
