---
layout: post
title: "NVMe 自問自答題庫 · 容量：從整個裝置分到每個 namespace"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/capacity/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/capacity.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/capacity.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/capacity/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">容量可以先分成幾大塊，再從裡面切出 namespace。這一冊每題只講一件事，先認識各層，再看怎麼查、怎麼分、分完會改變什麼。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-256"><span class="qv-number">Q256</span>NVM Set、Endurance Group 和 namespace，誰包含誰？</a></li>
<li><a href="#q-257"><span class="qv-number">Q257</span>想知道有哪些 Set 和 Group，要去哪裡查？</a></li>
<li><a href="#q-258"><span class="qv-number">Q258</span>建立 namespace 時，怎麼指定要放在哪裡？</a></li>
<li><a href="#q-260"><span class="qv-number">Q260</span>Endurance Group 的健康資料，和 SMART 有什麼不同？</a></li>
<li><a href="#q-261"><span class="qv-number">Q261</span>某一組快用完了，怎麼收到通知？</a></li>
<li><a href="#q-262"><span class="qv-number">Q262</span>還剩多少容量可以用，該看哪個數字？</a></li>
<li><a href="#q-263"><span class="qv-number">Q263</span>刪除 namespace 之後，容量回到哪裡？</a></li>
<li><a href="#q-264"><span class="qv-number">Q264</span>Endurance Group 和 NVM Set 可以自己建立或刪除嗎？</a></li>
<li><a href="#q-265"><span class="qv-number">Q265</span>建立失敗，是容量不夠還是編號用完了？</a></li>
</ol></nav>
<article class="qv-question" id="q-256" data-question="256" data-merged=""><h2><span class="qv-number">Q256</span>NVM Set、Endurance Group 和 namespace，誰包含誰？</h2>
<h3>答案</h3><p>Endurance Group 裡有 NVM Set，NVM Set 裡有 namespace。一個 namespace 完整地放在一個 Set 裡，一個 Set 只屬於一個 Group。</p>
<h3>原因</h3><p>兩層各管一件事。Endurance Group 是一起計算磨損的範圍，NVM Set 是把資料分開放，減少互相干擾。</p>
<h3>容易搞混</h3><p>兩層都是選配的。沒有 NVM Set 時，namespace 直接從 Endurance Group 或整個裝置取得容量。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 69（83 頁）、§3.2.2（80 頁）、§3.2.3（82 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-256">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-257" data-question="257" data-merged=""><h2><span class="qv-number">Q257</span>想知道有哪些 Set 和 Group，要去哪裡查？</h2>
<h3>答案</h3><p>用 Identify 讀兩份清單。NVM Set List 直接附上每個 Set 的容量。Endurance Group List 只有編號，容量和健康要再讀 Endurance Group Information log。</p>
<h3>原因</h3><p>CTRATT 先說明支不支援這兩種功能，不支援時，相關的欄位一律是 0。</p>
<h3>容易搞混</h3><p>編號不一定連續，所以要照清單走，不要從 1 數到最大值。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 344（389 頁）、Figure 353（397 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b225">Figure 225</a>（238–239 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-257">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-258" data-question="258" data-merged="259"><span class="qv-anchor" id="q-259"></span><h2><span class="qv-number">Q258 · Q259</span>建立 namespace 時，怎麼指定要放在哪裡？</h2>
<h3>答案</h3><p>在建立的資料裡填 ENDGID 和 NVMSETID。兩個都填，就放在那個 Group 裡的那個 Set；只填 Group，由 controller 選 Set。</p>
<h3>原因</h3><p>只填 Set 沒填 Group，或 Set 不在那個 Group 裡，會得到 Invalid Field in Command。</p>
<h3>容易搞混</h3><p>建立之後就不能搬家。要換位置，只能刪掉重建。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.17（661 頁）、§3.2.2（80 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-258">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-260" data-question="260" data-merged=""><h2><span class="qv-number">Q260</span>Endurance Group 的健康資料，和 SMART 有什麼不同？</h2>
<h3>答案</h3><p>範圍不同。SMART 看整個 controller，Endurance Group Information 只看一個 Group。某一組快用完時，SMART 可能還看不出來。</p>
<h3>原因</h3><p>裝置分成好幾組之後，每一組的寫入量不同，磨損也不同，所以要分開記。</p>
<h3>容易搞混</h3><p>它還多了一個 SMART 沒有的數字。MUW 包含 controller 自己搬移資料的寫入，和 DUW 比較，就知道內部多寫了多少。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b225">Figure 225</a>（238–239 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（222 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-260">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-261" data-question="261" data-merged=""><h2><span class="qv-number">Q261</span>某一組快用完了，怎麼收到通知？</h2>
<h3>答案</h3><p>要設定兩個地方。先指定這一組的哪些警告要通知，再開啟 Asynchronous Event Configuration 裡的 Endurance Group 那一項。</p>
<h3>原因</h3><p>事件只說「有幾組出事了」。要再讀 Endurance Group Event Aggregate，才知道是哪幾組。</p>
<h3>容易搞混</h3><p>最後讀那一組的 Endurance Group Information，才算確認。只讀彙整的清單，項目不會消失。</p>
<p class="qv-source">答案來自：Base 2.4 §3.2.3.1（84 頁）、Figure 493（478 頁）、§5.2.13.1.15（270 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-261">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-262" data-question="262" data-merged=""><h2><span class="qv-number">Q262</span>還剩多少容量可以用，該看哪個數字？</h2>
<h3>答案</h3><p>看你要建立的東西放在哪一層。要在 NVM Set 裡建 namespace，看那個 Set 的剩餘容量；只有 Endurance Group 時，看 UEGCAP；兩者都沒有，看 UNVMCAP。</p>
<h3>原因</h3><p>每一層都有自己的剩餘容量，已經分給下一層的，就不再算在上一層的剩餘裡。</p>
<h3>容易搞混</h3><p>所以 UNVMCAP 是 0，不代表不能再建 namespace。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 89（129 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（358 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b225">Figure 225</a>（239 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-262">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-263" data-question="263" data-merged="266"><span class="qv-anchor" id="q-266"></span><h2><span class="qv-number">Q263 · Q266</span>刪除 namespace 之後，容量回到哪裡？</h2>
<h3>答案</h3><p>回到它原本所在的那一層。從 NVM Set 切出來的，就回到那個 Set 的剩餘容量，不會直接回到整個裝置。</p>
<h3>原因</h3><p>建立時從哪一層扣，刪除時就加回哪一層，所以上面幾層的數字不會變。</p>
<h3>容易搞混</h3><p>實際增加的量可能比 namespace 的大小多一點，因為 controller 會用自己的單位分配。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 89（129 頁）、Figure 345（389 頁）、§8.1.4（595 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-263">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-264" data-question="264" data-merged="267"><span class="qv-anchor" id="q-267"></span><h2><span class="qv-number">Q264 · Q267</span>Endurance Group 和 NVM Set 可以自己建立或刪除嗎？</h2>
<h3>答案</h3><p>支援 Capacity Management 才可以，而且有兩種形式。一種是從廠商準備好的配置裡選一種，另一種是自己指定容量，一個一個建立。</p>
<h3>原因</h3><p>規格列出的典型順序是由外往內建立，由內往外刪除。</p>
<h3>容易搞混</h3><p>支援刪除的裝置，刪除外層會連裡面的一起刪掉。刪一個 Endurance Group，裡面的 NVM Set 和 namespace 全部消失，不會先問你。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 162（191–192 頁）、§8.1.4.2（596 頁）、§8.1.4.3（596–597 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-264">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-265" data-question="265" data-merged=""><h2><span class="qv-number">Q265</span>建立失敗，是容量不夠還是編號用完了？</h2>
<h3>答案</h3><p>看 Status。Insufficient Capacity 是空間不夠；Identifier Unavailable 是數量到了上限，空間可能還很多。</p>
<h3>原因</h3><p>兩種情況的處理方式不同。空間不夠就減少容量或刪除別的，編號用完只能刪掉既有的。</p>
<h3>容易搞混</h3><p>空間不夠時，支援 Error Information 的裝置會記下最大可以建立多少，不用自己一直試。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 165（195 頁）、§5.2.3.2（193–194 頁）、§5.2.3.3（194 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/capacity.html#q-265">看詳細版的圖表和解說</a></p>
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
