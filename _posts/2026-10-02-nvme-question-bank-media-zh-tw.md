---
layout: post
title: "NVMe 自問自答題庫 · 媒體與資源歸屬：資料放在哪一塊"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/media/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/media.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/media.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/media/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">同一顆裝置可以從好幾個角度切開，有的依故障範圍，有的依磨損，有的依寫入位置。這一冊每題只講一件事，把這些名稱分清楚。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-268"><span class="qv-number">Q268</span>Domain、Set、Group、Media Unit，是一層包一層嗎？</a></li>
<li><a href="#q-269"><span class="qv-number">Q269</span>Domain 是什麼？什麼時候要在意它？</a></li>
<li><a href="#q-270"><span class="qv-number">Q270</span>Reclaim Unit 是什麼？為什麼要讓 Host 知道它？</a></li>
<li><a href="#q-271"><span class="qv-number">Q271</span>寫入時，怎麼說「這筆放那一堆」？</a></li>
<li><a href="#q-272"><span class="qv-number">Q272</span>某個 Media Unit 快用完了，上面的 namespace 就不能用了嗎？</a></li>
<li><a href="#q-274"><span class="qv-number">Q274</span>媒體狀況變差時，會從哪裡知道？</a></li>
<li><a href="#q-355"><span class="qv-number">Q355</span>哪些 LBA 以後可能讀不出來，可以先問出來嗎？</a></li>
<li><a href="#q-275"><span class="qv-number">Q275</span>編號一樣，指的就是同一個東西嗎？</a></li>
</ol></nav>
<article class="qv-question" id="q-268" data-question="268" data-merged=""><h2><span class="qv-number">Q268</span>Domain、Set、Group、Media Unit，是一層包一層嗎？</h2>
<h3>答案</h3><p>前三個是。Domain 包含 Endurance Group，Group 包含 NVM Set，namespace 在最裡面。</p>
<h3>原因</h3><p>Media Unit 是另一種角度，說的是實體的零件，例如一顆晶粒。它回答「這些邏輯上的分組，實際用到哪些零件」。</p>
<h3>容易搞混</h3><p>所以 namespace 不是由某一個 Media Unit 組成。它屬於某個 Set，而這個 Set 用了好幾個 Media Unit。</p>
<p class="qv-source">答案來自：Base 2.4 §3.8.1（125 頁）、Figure 87（127 頁）、§8.1.4.2（596 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-268">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-269" data-question="269" data-merged=""><h2><span class="qv-number">Q269</span>Domain 是什麼？什麼時候要在意它？</h2>
<h3>答案</h3><p>Domain 是會一起故障的最小單位，裡面的 controller 和容量共用電源等狀態。一般的單顆碟只有一個 domain，不用在意。</p>
<h3>原因</h3><p>有好幾個 domain 時，其中一個故障，其他的還可以工作，只是看不到它那邊的東西。</p>
<h3>容易搞混</h3><p>要不要在意，看 CTRATT 的 MDS 位元。它是 1 才有多個 domain。</p>
<p class="qv-source">答案來自：Base 2.4 §3.2.5.1（85–86 頁）、§3.2.5.4（88 頁）、Figure 351（397 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-269">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-270" data-question="270" data-merged=""><h2><span class="qv-number">Q270</span>Reclaim Unit 是什麼？為什麼要讓 Host 知道它？</h2>
<h3>答案</h3><p>Reclaim Unit 是 controller 回收空間時一次處理的一塊。Host 把壽命相近的資料寫進同一塊，整塊一起作廢，就不用先搬走還有用的資料。</p>
<h3>原因</h3><p>這項功能叫 Flexible Data Placement（FDP），目的是減少內部多寫的量。</p>
<h3>容易搞混</h3><p>Host 不直接指定是哪一塊。它指定的是 RU Handle，也就是一個指標，目前指向哪一塊由 controller 決定，寫滿會自動換下一塊。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 70（84–85 頁）、§8.1.12.1（647 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-270">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-271" data-question="271" data-merged=""><h2><span class="qv-number">Q271</span>寫入時，怎麼說「這筆放那一堆」？</h2>
<h3>答案</h3><p>先打開 Data Placement 這種 Directive，再在寫入命令附上 Placement Identifier，裡面是 Reclaim Group 和 Placement Handle。沒有附的話，就用 Placement Handle 0，Reclaim Group 由 controller 選。</p>
<h3>原因</h3><p>Placement Handle 是這個 namespace 自己的編號，建立 namespace 時才對應到真正的 RU Handle。</p>
<h3>容易搞混</h3><p>填錯編號，寫入不會因此失敗。controller 會自己選一個地方，並且可以留下一筆 FDP 事件。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 730（649 頁）、§8.1.12.1（648 頁）；NVM Command Set 1.3 §4.1.6（110–111 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-271">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-272" data-question="272" data-merged="273"><span class="qv-anchor" id="q-273"></span><h2><span class="qv-number">Q272 · Q273</span>某個 Media Unit 快用完了，上面的 namespace 就不能用了嗎？</h2>
<h3>答案</h3><p>不能這樣判斷。Media Unit Status 說明每個零件的歸屬和磨損，沒有說哪個 namespace 受影響。</p>
<h3>原因</h3><p>一個 namespace 的資料分散在很多零件上，controller 也會用備用空間替換，所以單一零件的數字不會直接反映在 namespace 上。</p>
<h3>容易搞混</h3><p>namespace 能不能用，要看它自己的狀態，或整個 Endurance Group 的警告。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 264（272–273 頁）、Figure 264（272–273 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-272">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-274" data-question="274" data-merged=""><h2><span class="qv-number">Q274</span>媒體狀況變差時，會從哪裡知道？</h2>
<h3>答案</h3><p>從範圍大的開始看。整個 controller 的問題看 SMART 的 Critical Warning，某一組的問題看 Endurance Group 的警告，兩者都可以觸發事件。</p>
<h3>原因</h3><p>單一 Media Unit 沒有專用的通知。它的磨損只能自己定期去讀。</p>
<h3>容易搞混</h3><p>想知道過去發生過什麼，看 Persistent Event Log，前提是裝置有支援並記錄這類事件。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221–222 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b225">Figure 225</a>（238 頁）、Figure 243（255 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-274">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-355" data-question="355" data-merged=""><h2><span class="qv-number">Q355</span>哪些 LBA 以後可能讀不出來，可以先問出來嗎？</h2>
<h3>答案</h3><p>支援 Get LBA Status 的裝置可以。controller 會列出「可能救不回來」的 LBA 範圍，Host 就能趁早從備份重新寫一次。</p>
<h3>原因</h3><p>有兩種問法：只問 controller 已經知道的，很快；或要求它現在掃描指定的範圍，比較完整，但很花時間。</p>
<h3>容易搞混</h3><p>名單上的 LBA 只是「可能」讀不出來，沒有列出的也不保證沒有問題。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §5.2.1（119–120 頁）、Figure 138（114 頁）、§4.2.1.1.2（115–116 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-355">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-275" data-question="275" data-merged=""><h2><span class="qv-number">Q275</span>編號一樣，指的就是同一個東西嗎？</h2>
<h3>答案</h3><p>先看編號屬於哪個範圍。NVMSETID 和 ENDGID 在整個 subsystem 裡唯一，Media Unit 和 Channel 的編號只在一個 domain 裡唯一。</p>
<h3>原因</h3><p>範圍不同，比較的方法就不同。有多個 domain 時，要把 domain 編號一起記下來。</p>
<h3>容易搞混</h3><p>NSID 比較特別。有的裝置允許兩個 controller 用同一個 NSID 指不同的私有 namespace，所以要用 UUID 這類識別碼確認。</p>
<p class="qv-source">答案來自：Base 2.4 §3.2.2（80 頁）、§3.2.3（82 頁）、§5.2.13.1.16（270–271 頁）、§3.2.1.6（79 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/media.html#q-275">看詳細版的圖表和解說</a></p>
</article>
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
