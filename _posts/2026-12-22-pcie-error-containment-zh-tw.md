---
layout: post
title: "PCIe 第 12 章：出錯時誰來回報，怎麼隔開"
date: 2026-12-22 00:37:00 +0800
permalink: /pcie/error-containment/zh-tw/
categories: ["PCIe"]
tags: ["PCIe"]
lang: zh-TW
description: "硬體修不了的錯誤，要有人回報、找出原因，必要時先隔開。"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
spec_series: "pcie"
detail: /DOCS/pcie-course/error-containment.html
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">
<nav class="qv-top" aria-label="課程與版本"><a href="/DOCS/pcie-course/index.html">課程總覽</a><a href="/DOCS/pcie-course/error-containment.html">詳細版（圖解和規格出處）</a><a href="/pcie/error-containment/en/">English</a></nav>
<main id="content"><section class="qv-question"><p>硬體修不了的錯誤，要有人回報、找出原因，必要時先隔開。</p>
<ol><li>分級看的是還能信任什麼：不致命的錯誤只影響一次傳輸，致命的錯誤連那段連線都不可靠。</li><li>回報有三種方法：回覆裡說失敗、送錯誤訊息給 Root Port、把資料標記成壞的。快閃記憶體讀不出來，要寫在 NVMe 命令的完成狀態裡。</li><li>發現錯誤的一方不是最適合判斷的人時，只送 ERR_COR 提醒。所以 ERR_COR 不一定是連線品質不好。</li><li>查原因的順序：Root Port 說是誰，裝置說哪一個錯誤最早，Header Log 說是哪一個封包。存好才清掉。</li><li>DPC 讓埠自己切斷下面的連線，擋住後面的封包。它預設是關的，觸發它的訊息不會送到 Root Port。</li></ol>
<p>接回來時，先確認連線真的斷了，再解除 DPC，照重設的規則等待，然後重新設定 SSD。沒完成的寫入，要先確定原本的那次不會再執行，才能重送。</p></section></main>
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
