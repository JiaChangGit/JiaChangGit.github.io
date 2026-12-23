---
layout: post
title: "NVMe 自問自答題庫 · 非同步事件：controller 怎麼主動通知 Host"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/asynchronous-events/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/asynchronous-events.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/asynchronous-events.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/asynchronous-events/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">controller 平常只能回答 Host 送來的命令，不能自己開口。非同步事件的做法是：Host 先送一筆命令放在那裡等，有事情發生時，controller 再用它回答。這一冊從這個方法講起，接著看怎麼讀懂事件、收到後要做什麼，最後談收不到事件或對不上資料的情況。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-082"><span class="qv-number">Q82</span>為什麼要先送一筆命令，等事件發生？可以送幾筆？</a></li>
<li><a href="#q-083"><span class="qv-number">Q83</span>收到事件之後，怎麼知道發生了什麼？</a></li>
<li><a href="#q-084"><span class="qv-number">Q84</span>收到事件之後，Host 要做哪兩件事？</a></li>
<li><a href="#q-345"><span class="qv-number">Q345</span>同一種事件一直發生，會一直收到通知嗎？</a></li>
<li><a href="#q-088"><span class="qv-number">Q88</span>狀況改變了，卻沒有收到事件，先看什麼？</a></li>
<li><a href="#q-089"><span class="qv-number">Q89</span>每一種操作完成時，都會有事件通知嗎？</a></li>
<li><a href="#q-086"><span class="qv-number">Q86</span>沒有 AER 在等時發生事件，會不會漏掉？</a></li>
<li><a href="#q-091"><span class="qv-number">Q91</span>不想再等事件時，AER 怎麼收回？</a></li>
<li><a href="#q-092"><span class="qv-number">Q92</span>收到事件，但 Log 裡看不到對應的內容，是怎麼回事？</a></li>
</ol></nav>
<article class="qv-question" id="q-082" data-question="82" data-merged="85"><span class="qv-anchor" id="q-085"></span><h2><span class="qv-number">Q82 · Q85</span>為什麼要先送一筆命令，等事件發生？可以送幾筆？</h2>
<h3>答案</h3><p>因為 controller 只能用 CQE 回答命令，不能主動傳訊息。Host 先送 Asynchronous Event Request（AER）放著，有事件時，controller 才能用它的 CQE 通知。</p>
<h3>原因</h3><p>沒有事件時，AER 會一直不完成，這是正常的，所以 Host 不應該替它設逾時。</p>
<h3>容易搞混</h3><p>同時等待的數量有上限，寫在 Identify 的 AERL 欄位。送太多，多出來的會得到 Asynchronous Event Request Limit Exceeded。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.2（183 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（353 頁）、Figure 150（184 頁）、§3.5.1（106 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-082">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-083" data-question="83" data-merged=""><h2><span class="qv-number">Q83</span>收到事件之後，怎麼知道發生了什麼？</h2>
<h3>答案</h3><p>看 CQE 的 Dword 0，裡面有三個欄位：AET 是哪一類，AEI 是那一類裡的哪一種，LID 是接著要讀哪一份 Log。</p>
<h3>原因</h3><p>事件本身很短，只說「發生了什麼事」，詳細內容放在 Log 裡。</p>
<h3>容易搞混</h3><p>AEI 要和 AET 一起看，同樣的數字在不同類別裡意思不同。還有，Status 成功只表示 AER 正常完成，不表示發生的是好事。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 151（184–185 頁）、Figure 152（185 頁）、Figure 153–158（185–190 頁）、§5.2.2（183–184 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-083">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-084" data-question="84" data-merged="90"><span class="qv-anchor" id="q-090"></span><h2><span class="qv-number">Q84 · Q90</span>收到事件之後，Host 要做哪兩件事？</h2>
<h3>答案</h3><p>讀對應的 Log，再補送一筆 AER。讀 Log 是為了了解並清除這個事件，補送 AER 是為了能收到下一個。</p>
<h3>原因</h3><p>回報之後，controller 會先擋住同一類的事件，直到 Host 清除為止，所以少做任何一件，之後都可能收不到通知。</p>
<h3>容易搞混</h3><p>讀 Log 時，RAE 設為 0 才會清除，設為 1 則先保留。讀取失敗的話，事件一律保留。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.2（183 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b204">Figure 204</a>（213 頁）、§B.4（837 頁）、§5.2.2（184 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-084">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-345" data-question="345" data-merged=""><h2><span class="qv-number">Q345</span>同一種事件一直發生，會一直收到通知嗎？</h2>
<h3>答案</h3><p>不會。回報一次之後，controller 會擋住同一類的事件，直到 Host 讀了對應的 Log 並清除它。</p>
<h3>原因</h3><p>這樣可以避免狀況不穩定時，通知一個接一個，把所有的 AER 用完。</p>
<h3>容易搞混</h3><p>擋住的是整個類別。例如過熱的事件還沒清除，備用空間不足的通知也會一起被擋住。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.2（183 頁）、§5.2.2（184 頁）、Figure 154（185 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-345">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-088" data-question="88" data-merged="61 309"><h2><span class="qv-number">Q88 · Q61 · Q309</span>狀況改變了，卻沒有收到事件，先看什麼？</h2>
<h3>答案</h3><p>先看這種事件有沒有開啟。Asynchronous Event Configuration 用一個位元控制一種通知，SMART 的每一種警告也各有一個位元。</p>
<h3>原因</h3><p>再看有沒有 AER 在等，以及前一個同類的事件清除了沒有。三個都沒問題，才懷疑 controller。</p>
<h3>容易搞混</h3><p>關掉通知不會改變裝置的狀況。警告仍然在 SMART 裡，只是 Host 要自己去看。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 474（466–468 頁）、§5.2.30.1.6（466 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（342–344 頁）、§5.2.2（183 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-088">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-089" data-question="89" data-merged="154 211"><h2><span class="qv-number">Q89 · Q154 · Q211</span>每一種操作完成時，都會有事件通知嗎？</h2>
<h3>答案</h3><p>不會。只有規格定義的情況才有事件。Sanitize 完成有；自我測試完成、Persistent Event 多了一筆記錄，都沒有專用的事件。</p>
<h3>原因</h3><p>事件主要用來通知 Host 不知道、或要等很久的事。沒有事件的，Host 要自己查 Log。</p>
<h3>容易搞混</h3><p>名稱也要看清楚。韌體的事件說的是「開始啟用」，不是「啟用成功」。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 153（185 頁）、Figure 155（186 頁）、Figure 156（189–190 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b218">Figure 218</a>（230 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-089">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-086" data-question="86" data-merged="87"><span class="qv-anchor" id="q-087"></span><h2><span class="qv-number">Q86 · Q87</span>沒有 AER 在等時發生事件，會不會漏掉？</h2>
<h3>答案</h3><p>多半不會。有啟用的一般事件，controller 應該先記下來，等下一筆 AER 再回報。但 Immediate 類的事件只在當下通知，沒有人等就不會補報。</p>
<h3>原因</h3><p>記下來的事件也可能在送出之前失效：Host 先讀了 Log，或 controller 重設。</p>
<h3>容易搞混</h3><p>很多件事同時發生時，內容完全相同的可以合併成一次，所以收到一次通知，不代表只發生一次。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.2（184 頁）、§5.2.2（183 頁）、Figure 157（190 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-086">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-091" data-question="91" data-merged=""><h2><span class="qv-number">Q91</span>不想再等事件時，AER 怎麼收回？</h2>
<h3>答案</h3><p>用 Abort 命令，或重設 controller。</p>
<h3>原因</h3><p>兩種方法的結果不同。用 Abort 成功中止的，會有一筆 CQE，Status 是 Command Abort Requested。重設時，等待中的 AER 會被取消，而且不會有 CQE。</p>
<h3>容易搞混</h3><p>所以重設之後，Host 不能再等舊的 AER，要把它們當成已經結束，重新送新的。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.2（183 頁）、§5.2.1（181–182 頁）、Figure 148（182 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-091">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-092" data-question="92" data-merged="300"><h2><span class="qv-number">Q92 · Q300</span>收到事件，但 Log 裡看不到對應的內容，是怎麼回事？</h2>
<h3>答案</h3><p>最常見的原因是狀況已經過去了。事件說的是當時發生的事，SMART 的警告則是讀取那一刻的狀態，溫度降下來就看不到了。</p>
<h3>原因</h3><p>也可能是別人先讀過，或中間發生重設，把內容清掉了。</p>
<h3>容易搞混</h3><p>先確認讀的是事件指定的那一份 Log、同一個對象，再考慮是不是 controller 的問題。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221 頁）、§5.2.2（184 頁）、§5.2.13.1.5（226 頁）、§5.2.13.1.2（218 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/asynchronous-events.html#q-092">看詳細版的圖表和解說</a></p>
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
