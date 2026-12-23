---
layout: post
title: "NVMe 自問自答題庫 · Reservation：多台 Host 共用一個 namespace"
date: 2026-12-20 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/reservations/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/reservations.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/reservations.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/reservations/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">叢集裡的好幾台 Host 可以連到同一個 namespace，但 SSD 不會自動讓它們輪流。Reservation 提供一套登記和占用的方法，由 controller 負責擋下沒有權限的命令。這一冊先講它怎麼運作，再比較六種占用方式，接著處理被擋下來、持有者當機和斷電之後的情況。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-329"><span class="qv-number">Q329</span>兩台 Host 共用一個 namespace，怎麼避免互相蓋掉資料？</a></li>
<li><a href="#q-330"><span class="qv-number">Q330</span>六種 Reservation 差在哪裡？各擋得住誰？</a></li>
<li><a href="#q-331"><span class="qv-number">Q331</span>收到 Reservation Conflict，是誰擋住的？</a></li>
<li><a href="#q-332"><span class="qv-number">Q332</span>原本的 Host 當掉了，怎麼把占用權搶過來？</a></li>
<li><a href="#q-333"><span class="qv-number">Q333</span>斷電之後占用還在嗎？怎麼知道被別人改過？</a></li>
</ol></nav>
<article class="qv-question" id="q-329" data-question="329" data-merged=""><h2><span class="qv-number">Q329</span>兩台 Host 共用一個 namespace，怎麼避免互相蓋掉資料？</h2>
<h3>答案</h3><p>用 Reservation。每台 Host 先登記一把自己的 key，再由其中一台占用 namespace。之後沒有權限的 Host 來寫，controller 會直接擋下。</p>
<h3>原因</h3><p>只靠 Host 之間說好誰能寫並不夠。其中一台出了問題，不照約定做，就可能把資料寫壞。改由 controller 檢查每一筆命令，就不必靠每台 Host 都守規矩。</p>
<h3>容易搞混</h3><p>Reservation 只負責擋，誰該占用、什麼時候交接，還是要由 Host 的軟體決定。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.25（701 頁）、Figure 767（702 頁）、§8.1.25.3（706 頁）、§8.1.25.5（707 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b346">Figure 346</a>（392 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-329">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-330" data-question="330" data-merged=""><h2><span class="qv-number">Q330</span>六種 Reservation 差在哪裡？各擋得住誰？</h2>
<h3>答案</h3><p>看兩件事：擋寫入，還是讀寫都擋；以及誰可以不受限制。</p>
<h3>原因</h3><p>Write Exclusive 只擋寫入，Exclusive Access 連讀取也擋。名稱沒有後綴的，只有占用者不受限制；Registrants Only 讓登記過的 Host 都不受限制。</p>
<h3>容易搞混</h3><p>All Registrants 的權限和 Registrants Only 相同，差別在每個登記過的 Host 都算占用者，其中一台離開，占用也不會消失。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 768（703–704 頁）、Figure 769（704–705 頁）、§8.1.25.4（707 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-330">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-331" data-question="331" data-merged=""><h2><span class="qv-number">Q331</span>收到 Reservation Conflict，是誰擋住的？</h2>
<h3>答案</h3><p>是 controller 照著目前的占用狀態擋下的。占用者是別的 Host，不是裝置故障。</p>
<h3>原因</h3><p>用 Reservation Report 可以看到現在是哪一種占用、誰登記過、誰是占用者，對照六種方式的權限就知道原因。</p>
<h3>容易搞混</h3><p>Reservation 自己的命令也可能得到這個 Status，這時多半是 key 填錯，或這台 Host 還沒有登記。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.25（701 頁）、Figure 769（704–705 頁）、§8.1.25.5（707 頁）、Figure 673（577 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-331">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-332" data-question="332" data-merged=""><h2><span class="qv-number">Q332</span>原本的 Host 當掉了，怎麼把占用權搶過來？</h2>
<h3>答案</h3><p>用 Reservation Acquire 的 Preempt。先確定自己登記過，再指出目前占用者的 key，controller 會把對方除名、解除原來的占用，並換成新的占用者。</p>
<h3>原因</h3><p>這些動作一次完成，中間不會有空檔讓第三者插進來。</p>
<h3>容易搞混</h3><p>原來那台 Host 的命令可能還在執行。選 Preempt and Abort，會一併要求中止它們，並等它們都結束才回報完成。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.25.7（708–709 頁）、§8.1.25.8（709 頁）、Figure 659（571–572 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-332">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-333" data-question="333" data-merged=""><h2><span class="qv-number">Q333</span>斷電之後占用還在嗎？怎麼知道被別人改過？</h2>
<h3>答案</h3><p>重設不會影響占用和登記，斷電則看 PTPL：設為 1 會保留，設為 0 就全部消失。</p>
<h3>原因</h3><p>每個 namespace 各有自己的 PTPL，所以不能假設上電之後還在，要用 Reservation Report 確認。</p>
<h3>容易搞混</h3><p>占用被搶走、被釋放或登記被取消時，controller 會留下通知，並可以用非同步事件提醒受影響的 Host。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.25.1（704 頁）、Figure 540（512 頁）、§8.1.25.2（705–706 頁）、Figure 311（312–313 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/reservations.html#q-333">看詳細版的圖表和解說</a></p>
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
