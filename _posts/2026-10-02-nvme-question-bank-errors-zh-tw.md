---
layout: post
title: "NVMe 自問自答題庫 · 錯誤：看懂命令為什麼失敗"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/errors/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/errors.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/errors.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/errors/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">命令失敗時，controller 會在 CQE 的 Status 裡說明原因，有時還會在 Log 裡留下更多資料。這一冊先講幾組容易看錯的 Status，再講一筆錯誤會影響多大的範圍，最後是怎麼用 Log 找出原因，以及幾種紀錄對不起來時該怎麼判斷。Status 各個欄位的讀法，在「命令」那一冊。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-094"><span class="qv-number">Q94</span>Status 的名稱很像時，怎麼知道該改哪裡？</a></li>
<li><a href="#q-096"><span class="qv-number">Q96</span>Data Transfer Error、Internal Error、Namespace Not Ready，問題各在哪裡？</a></li>
<li><a href="#q-346"><span class="qv-number">Q346</span>命令讀到有錯的資料，哪些 Status 表示資料不能用？</a></li>
<li><a href="#q-097"><span class="qv-number">Q97</span>命令被中止時，怎麼從 Status 看出是誰造成的？</a></li>
<li><a href="#q-104"><span class="qv-number">Q104</span>一筆命令失敗，會不會影響其他命令？</a></li>
<li><a href="#q-099"><span class="qv-number">Q99</span>命令失敗了，Error Information log 一定會多一筆紀錄嗎？</a></li>
<li><a href="#q-100"><span class="qv-number">Q100</span>怎麼把一筆錯誤紀錄，對回出錯的命令和欄位？</a></li>
<li><a href="#q-106"><span class="qv-number">Q106</span>幾種紀錄對不起來時，怎麼判斷是不是韌體有問題？</a></li>
</ol></nav>
<article class="qv-question" id="q-094" data-question="94" data-merged="95"><span class="qv-anchor" id="q-095"></span><h2><span class="qv-number">Q94 · Q95</span>Status 的名稱很像時，怎麼知道該改哪裡？</h2>
<h3>答案</h3><p>看兩件事：它說的是哪個東西，以及是哪個命令回的。同樣是「容量不夠」，不同命令指的是不同層的容量。</p>
<h3>原因</h3><p>Command Specific 類的 Status 要和命令一起解讀，所以只看名稱會改錯地方。</p>
<h3>容易搞混</h3><p>像失敗的不一定是失敗。Firmware Commit 回 Firmware Activation Requires Controller Level Reset，表示韌體已經存好，只差重設。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b104">Figure 104</a>（151–152 頁）、Figure 449（448 頁）、Figure 165（195 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（150 頁）、Figure 189（204 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-094">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-096" data-question="96" data-merged=""><h2><span class="qv-number">Q96</span>Data Transfer Error、Internal Error、Namespace Not Ready，問題各在哪裡？</h2>
<h3>答案</h3><p>Data Transfer Error 是資料在 Host 和 controller 之間沒有傳好。Internal Error 是 controller 自己內部出錯。Namespace Not Ready 是 namespace 現在還不能存取。</p>
<h3>原因</h3><p>前兩種表示這次沒有做成，收到的資料不能用。最後一種可能只要等，DNR 會說明重送有沒有機會成功。</p>
<h3>容易搞混</h3><p>CSTS.RDY 為 1，只表示 controller 準備好了，不保證 namespace 也好了。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（150 頁）、§9.3（825 頁）、§9.4（825 頁）、§3.5.3（110 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-096">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-346" data-question="346" data-merged=""><h2><span class="qv-number">Q346</span>命令讀到有錯的資料，哪些 Status 表示資料不能用？</h2>
<h3>答案</h3><p>看 Media and Data Integrity Errors 這一類。Unrecovered Read Error 是媒體上的資料救不回來；名稱裡有 Check Error 的，是資料讀得出來，但和保護資訊對不上。</p>
<h3>原因</h3><p>兩種都不能使用讀到的資料。前者要從別的備份找，後者還要查資料在哪一段被改壞。</p>
<h3>容易搞混</h3><p>同一類裡的 Compare Failure 和 Deallocated or Unwritten Logical Block 不是資料壞掉。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b107">Figure 107</a>（154–155 頁）、§9.4（825 頁）；NVM Command Set 1.3 §5.9（165 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-346">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-097" data-question="97" data-merged=""><h2><span class="qv-number">Q97</span>命令被中止時，怎麼從 Status 看出是誰造成的？</h2>
<h3>答案</h3><p>被中止的命令，Status 會直接說明原因：Host 要求中止、SQ 被刪除、同組的另一筆命令失敗，或即將斷電。</p>
<h3>原因</h3><p>這些不是命令本身填錯，原樣檢查命令是找不到問題的，要回頭看當時發生了什麼事。</p>
<h3>容易搞混</h3><p>不是每一筆被中止的命令都有 CQE。重設或刪除 SQ 時，可能完全沒有回覆。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147–148 頁）、§3.4.2（102 頁）、§3.7.3（124 頁）、§3.7.2（123 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-097">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-104" data-question="104" data-merged=""><h2><span class="qv-number">Q104</span>一筆命令失敗，會不會影響其他命令？</h2>
<h3>答案</h3><p>通常不會。多數錯誤只和那一筆命令有關，queue 還是好的，其他命令應該繼續處理。</p>
<h3>原因</h3><p>錯誤影響多大，要看壞掉的是什麼：只有命令、整個 queue，還是連 Admin Queue 都不能用。範圍不同，恢復的方法也不同。</p>
<h3>容易搞混</h3><p>命令失敗後要不要重送，由 Host 決定。controller 回報失敗之後，不會再自己重做。</p>
<p class="qv-source">答案來自：Base 2.4 §9.1（825 頁）、§3.3.1.2（89 頁）、§9.5（825–826 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-104">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-099" data-question="99" data-merged="103 301"><span class="qv-anchor" id="q-103"></span><h2><span class="qv-number">Q99 · Q103 · Q301</span>命令失敗了，Error Information log 一定會多一筆紀錄嗎？</h2>
<h3>答案</h3><p>不一定，要看 CQE 的 More。1 表示這筆命令還有更多說明，可以到 Error Information log 找；0 表示沒有額外的說明，找不到紀錄是正常的。</p>
<h3>原因</h3><p>這份 log 是用來補充 CQE 寫不下的內容，不是所有失敗命令的清單。</p>
<h3>容易搞混</h3><p>More 是 1 卻找不到，也不能馬上說是韌體的錯。先排除重設後清空、被新的紀錄擠掉，以及問錯 controller。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b101">Figure 101</a>（145 頁）、§5.2.13.1.2（218 頁）、§5.2.13.1.2（218 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-099">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-100" data-question="100" data-merged="101 102"><span class="qv-anchor" id="q-101"></span><span class="qv-anchor" id="q-102"></span><h2><span class="qv-number">Q100 · Q101 · Q102</span>怎麼把一筆錯誤紀錄，對回出錯的命令和欄位？</h2>
<h3>答案</h3><p>用 SQID 和 CID 找到是哪一筆命令，用 Parameter Error Location 找到是命令裡的哪個位置。Error Count 是每筆錯誤自己的編號，用來分辨新舊。</p>
<h3>原因</h3><p>CQE 只說錯誤的種類，這裡會指出位置，少了很多猜測。</p>
<h3>容易搞混</h3><p>CID 用完會再分配給別的命令，所以只比對編號可能認錯，還要看 Error Count 和時間。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b212">Figure 212</a>（218 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b212">Figure 212</a>（219 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b212">Figure 212</a>（219 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b92">Figure 92</a>（139 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-100">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-106" data-question="106" data-merged="204 302 320"><h2><span class="qv-number">Q106 · Q204 · Q302 · Q320</span>幾種紀錄對不起來時，怎麼判斷是不是韌體有問題？</h2>
<h3>答案</h3><p>先確認它們說的是同一件事。CQE 是一筆命令的結果，Error Information 補充某些錯誤，Persistent Event Log 記的是整個 subsystem 的重大事件，本來就不會一一對應。</p>
<h3>原因</h3><p>真正的矛盾，是兩邊都應該有紀錄，卻說得不一樣。</p>
<h3>容易搞混</h3><p>規格的用字也要看：shall 沒做到才是不符合規格，should 只是建議。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/command/zh-tw/#figure-b101">Figure 101</a>（145–146 頁）、§5.2.13.1.2（218 頁）、§5.2.13.1.14（244 頁）、§1.4.1（3 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/errors.html#q-106">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-093">Q93 → <a href="/nvme/question-bank/commands/zh-tw/#q-032">Q32</a></li><li id="q-098">Q98 → <a href="/nvme/question-bank/commands/zh-tw/#q-035">Q35</a></li><li id="q-105">Q105 → <a href="/nvme/question-bank/initialization/zh-tw/#q-006">Q6</a></li></ul></section>
</main></div>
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
