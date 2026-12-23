---
layout: post
title: "NVMe 自問自答題庫 · 省電、溫度與 SMART 健康狀態"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/health/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/health.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/health.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/health/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">裝置變慢、變熱、快要用完壽命時，controller 都會留下線索。這一冊從這些狀況開始，說明線索在哪裡，以及哪些數字容易看錯。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-188"><span class="qv-number">Q188</span>想讓裝置省電，怎麼知道有哪些 power state 可以選？</a></li>
<li><a href="#q-190"><span class="qv-number">Q190</span>閒置一陣子之後，第一筆讀取特別慢，正常嗎？</a></li>
<li><a href="#q-191"><span class="qv-number">Q191</span>開了自動省電，裝置為什麼一直沒有進入省電狀態？</a></li>
<li><a href="#q-352"><span class="qv-number">Q352</span>想限制裝置最多用多少電，怎麼設定？</a></li>
<li><a href="#q-353"><span class="qv-number">Q353</span>怎麼知道裝置實際用了多少電？</a></li>
<li><a href="#q-193"><span class="qv-number">Q193</span>效能忽然掉下來，怎麼看是不是在降溫？</a></li>
<li><a href="#q-200"><span class="qv-number">Q200</span>感測器的溫度和 SMART 的溫度不一樣，該看哪一個？</a></li>
<li><a href="#q-196"><span class="qv-number">Q196</span>SMART 出現 Critical Warning，代表發生了什麼事？</a></li>
<li><a href="#q-197"><span class="qv-number">Q197</span>這顆碟還能用多久？要看哪個數字？</a></li>
<li><a href="#q-198"><span class="qv-number">Q198</span>想用 SMART 看裝置有多忙，哪些數字可以用？</a></li>
</ol></nav>
<article class="qv-question" id="q-188" data-question="188" data-merged="189"><span class="qv-anchor" id="q-189"></span><h2><span class="qv-number">Q188 · Q189</span>想讓裝置省電，怎麼知道有哪些 power state 可以選？</h2>
<h3>答案</h3><p>看 Identify Controller。NPSS 說明有幾個 power state，每個狀態各有一份說明，寫著最大耗電、切換時間和相對快慢。</p>
<h3>原因</h3><p>NOPS 把狀態分成兩類。0 表示還能處理 I/O，1 表示不處理 I/O，也就是真正的閒置狀態。</p>
<h3>容易搞混</h3><p>編號越大，最大耗電只會更低或一樣，速度卻沒有保證越慢。快慢要看另外四個相對值。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（356 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b340">Figure 340</a>（384–386 頁）、§8.1.19（666 頁）、Figure 739（667 頁）、§8.1.19.1（668 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-188">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-190" data-question="190" data-merged="192 317"><span class="qv-anchor" id="q-192"></span><h2><span class="qv-number">Q190 · Q192 · Q317</span>閒置一陣子之後，第一筆讀取特別慢，正常嗎？</h2>
<h3>答案</h3><p>很可能正常。controller 如果在不處理 I/O 的狀態，收到 I/O 會先回到工作狀態，再處理命令，所以第一筆會多等一段時間。</p>
<h3>原因</h3><p>離開舊狀態最多要 EXLAT，進入新狀態最多要 ENLAT，兩段要加起來看。</p>
<h3>容易搞混</h3><p>Host 量到的時間比 EXLAT 長，還不能說違反規格，因為裡面也包含進入新狀態和處理命令本身的時間。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b340">Figure 340</a>（386 頁）、§8.1.19（667 頁）、§8.1.19.1（668 頁）、§5.2.30.1.2（461–462 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-190">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-191" data-question="191" data-merged="195"><span class="qv-anchor" id="q-195"></span><h2><span class="qv-number">Q191 · Q195</span>開了自動省電，裝置為什麼一直沒有進入省電狀態？</h2>
<h3>答案</h3><p>先看三件事。APSTE 有沒有開；目前這個狀態的 ITPT 是不是 0，0 等於沒設定；I/O 是不是真的全部停了，而且停得夠久。</p>
<h3>原因</h3><p>APST 只在閒置超過 ITPT 時才動作，閒置的意思是所有 I/O SQ 都沒有未完成的命令。</p>
<h3>容易搞混</h3><p>重設之後也要再看一次。這個 Feature 的設定如果沒有保存，重設後會回到預設的關閉。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b475">Figure 475</a>（468 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b477">Figure 477</a>（468–469 頁）、§8.1.19.2（668–669 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b466">Figure 466</a>（457–459 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-191">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-352" data-question="352" data-merged=""><h2><span class="qv-number">Q352</span>想限制裝置最多用多少電，怎麼設定？</h2>
<h3>答案</h3><p>用 Power Limit 設定一個上限。最大耗電超過上限的 power state 會被禁用，controller 只能使用剩下的。</p>
<h3>原因</h3><p>直接指定 power state 也能省電，但 controller 或別的設定之後可能換到更耗電的狀態。設了上限，就換不過去。</p>
<h3>容易搞混</h3><p>禁用之後，清單會重新編號。以前記下的編號不能再用，要重新讀 Identify Controller。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.19.6（671–672 頁）、§5.2.30.1.26（495–496 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（344 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b340">Figure 340</a>（384 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-352">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-353" data-question="353" data-merged=""><h2><span class="qv-number">Q353</span>怎麼知道裝置實際用了多少電？</h2>
<h3>答案</h3><p>支援的裝置可以自己量。SMART 的 IPM 是最近一秒的平均功率，OLEC 是出廠以來用掉的總能量。</p>
<h3>原因</h3><p>想看一段時間的變化，用 Power Measurement 開始記錄，再從 log 讀平均值和最大值。</p>
<h3>容易搞混</h3><p>Power state 的說明只寫最多會用多少，不是實際用量，兩者不要混在一起。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.20（677–679 頁）、§8.1.20.1（679–680 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（224–225 頁）、§5.2.30.1.27（496–497 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-353">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-193" data-question="193" data-merged="194"><span class="qv-anchor" id="q-194"></span><h2><span class="qv-number">Q193 · Q194</span>效能忽然掉下來，怎麼看是不是在降溫？</h2>
<h3>答案</h3><p>看 SMART 的 TMT1TC 和 TMT2TC 有沒有增加。它們記錄 HCTM 讓 controller 開始降溫的次數，另外兩個欄位記錄持續了幾秒。</p>
<h3>原因</h3><p>Host 可以設兩個溫度門檻。在 TMT1 和 TMT2 之間，盡量不影響效能地降溫；到了 TMT2，不管效能，先降溫。</p>
<h3>容易搞混</h3><p>次數沒有增加，不代表沒有降溫。controller 也可能使用自己的溫度保護，不經過 HCTM。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（224 頁）、Figure 741（671 頁）、§8.1.19.5（670 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b482">Figure 482</a>（472 頁）、§8.1.19（666 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-193">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-200" data-question="200" data-merged="201"><span class="qv-anchor" id="q-201"></span><h2><span class="qv-number">Q200 · Q201</span>感測器的溫度和 SMART 的溫度不一樣，該看哪一個？</h2>
<h3>答案</h3><p>判斷過熱看 CTEMP，也就是 Composite Temperature。警告和嚴重兩個溫度門檻 WCTEMP、CCTEMP 都是用它來比。</p>
<h3>原因</h3><p>它是 controller 算出來的代表值，計算方法由廠商決定，可能不等於任何一個實際位置的溫度。</p>
<h3>容易搞混</h3><p>各個感測器的值用來找哪裡比較熱。感測器在什麼位置、準不準，規格沒有規定，所以不同產品不能直接互比。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（223 頁）、Figure 214（225 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（357 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-200">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-196" data-question="196" data-merged="202"><span class="qv-anchor" id="q-202"></span><h2><span class="qv-number">Q196 · Q202</span>SMART 出現 Critical Warning，代表發生了什麼事？</h2>
<h3>答案</h3><p>看 CW 裡是哪一個位元。備用空間不足、溫度超過門檻、可靠度下降、媒體變成唯讀，是四種不同的問題，可以同時出現。</p>
<h3>原因</h3><p>每個位元表示讀取當時的狀態，不是歷史。溫度降下來，溫度那個位元就會消失。</p>
<h3>容易搞混</h3><p>全部媒體唯讀的位元，不包括 Host 自己設定的 namespace 寫入保護。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221 頁）、Figure 154（185 頁）、Figure 243（255 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（222 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-196">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-197" data-question="197" data-merged=""><h2><span class="qv-number">Q197</span>這顆碟還能用多久？要看哪個數字？</h2>
<h3>答案</h3><p>看兩個數字。PUSED 估計壽命用了百分之幾，AVSP 說明備用空間還剩百分之幾，低於 AVSPT 就會警告。</p>
<h3>原因</h3><p>它們看的是不同的事。一個估計正常磨損，一個反映有多少壞掉的地方已經被替換，所以不會剛好加起來等於 100。</p>
<h3>容易搞混</h3><p>PUSED 到 100 不表示故障，只表示用到了廠商估計的耐用程度，之後還會繼續往上加。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221 頁）、Figure 700（615 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-197">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-198" data-question="198" data-merged="199"><span class="qv-anchor" id="q-199"></span><h2><span class="qv-number">Q198 · Q199</span>想用 SMART 看裝置有多忙，哪些數字可以用？</h2>
<h3>答案</h3><p>看 DUR、DUW 的資料量，HRC、HWC 的命令數，以及 CBT 的忙碌時間。取兩次讀數的差，就能算出這段時間的平均效能。</p>
<h3>原因</h3><p>它們都是從出廠開始累計的，所以單看一次的數字，只知道總量，不知道最近發生什麼。</p>
<h3>容易搞混</h3><p>DUW 是 Host 寫進來的量，不包含 controller 為了整理資料而多寫的部分。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.13.1.3（220 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（222–223 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（223 頁）；NVM Command Set 1.3 §1.4.2.7（11 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/health.html#q-198">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-203">Q203 → <a href="/nvme/question-bank/logs/zh-tw/#q-070">Q70</a></li><li id="q-204">Q204 → <a href="/nvme/question-bank/errors/zh-tw/#q-106">Q106</a></li></ul></section>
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
