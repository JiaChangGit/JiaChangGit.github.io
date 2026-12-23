---
layout: post
title: "NVMe 自問自答題庫 · Feature：讀取和修改 controller 的設定"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/features/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/features.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/features.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/features/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">Feature 是 controller 可以調整的設定，用 Get Features 讀、用 Set Features 改。前半冊講所有 Feature 共通的規則：一個設定有哪幾種值、作用在誰身上、什麼時候改不了、重設之後會變成什麼。後半冊挑幾個容易混在一起的 Feature 來比較。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-054"><span class="qv-number">Q54</span>同一個 Feature，為什麼可以讀出四種不同的內容？</a></li>
<li><a href="#q-057"><span class="qv-number">Q57</span>設定 Feature 時，什麼時候要填 NSID？</a></li>
<li><a href="#q-056"><span class="qv-number">Q56</span>Set Features 被拒絕，可能是哪幾種原因？</a></li>
<li><a href="#q-066"><span class="qv-number">Q66</span>Set Features 成功了，讀回來的值為什麼可能不一樣？</a></li>
<li><a href="#q-055"><span class="qv-number">Q55</span>重設或斷電之後，Feature 會變成什麼值？</a></li>
<li><a href="#q-058"><span class="qv-number">Q58</span>為什麼有些 Feature 要在初始化時就設定好？</a></li>
<li><a href="#q-059"><span class="qv-number">Q59</span>中斷合併是什麼？設定了就一定會照做嗎？</a></li>
<li><a href="#q-060"><span class="qv-number">Q60</span>關掉寫入快取，和寫入的原子性有什麼關係？</a></li>
<li><a href="#q-062"><span class="qv-number">Q62</span>三種省電和控溫的 Feature，差別在哪裡？</a></li>
<li><a href="#q-342"><span class="qv-number">Q342</span>怎麼在指定的溫度收到通知？hysteresis 有什麼用？</a></li>
<li><a href="#q-064"><span class="qv-number">Q64</span>遇到讀寫錯誤時，Host 可以先交代 controller 怎麼做嗎？</a></li>
<li><a href="#q-341"><span class="qv-number">Q341</span>Host Behavior Support 是做什麼的？不設定會怎樣？</a></li>
<li><a href="#q-065"><span class="qv-number">Q65</span>Namespace 的寫入保護有哪幾種？重設後還在嗎？</a></li>
</ol></nav>
<article class="qv-question" id="q-054" data-question="54" data-merged=""><h2><span class="qv-number">Q54</span>同一個 Feature，為什麼可以讀出四種不同的內容？</h2>
<h3>答案</h3><p>Get Features 的 SEL 欄位決定要讀哪一種：Current 是正在使用的值，Default 是出廠的預設值，Saved 是存起來的值，Supported Capabilities 則說明這個 Feature 能不能改、能不能存。</p>
<h3>原因</h3><p>分成這幾種，Host 才能先試用一個設定，再決定要不要讓它在重設後繼續有效。</p>
<h3>容易搞混</h3><p>前三種是設定的值，第四種是能力，不能拿來互相比較。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b198">Figure 198</a>（209–210 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b201">Figure 201</a>（212 頁）、§4.4（166–167 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（372–373 頁）、Figure 271（277–278 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-054">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-057" data-question="57" data-merged=""><h2><span class="qv-number">Q57</span>設定 Feature 時，什麼時候要填 NSID？</h2>
<h3>答案</h3><p>看 Feature 作用在誰身上。屬於 namespace 的，要用 NSID 指定是哪一個；屬於 controller 的，NSID 填 0 就好。屬於 NVM Set 或 Endurance Group 的，NSID 也填 0，另外用那個 Feature 自己的欄位指定。</p>
<h3>原因</h3><p>每個 Feature 的範圍寫在規格的表裡，controller 也會在 log 裡回報。</p>
<h3>容易搞混</h3><p>NSID 填錯時，Set 和 Get 的反應不一定相同。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b466">Figure 466</a>（457–459 頁）、§4.4（168–169 頁）、Figure 271（277 頁）；NVM Command Set 1.3 Figure 92（64 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-057">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-056" data-question="56" data-merged=""><h2><span class="qv-number">Q56</span>Set Features 被拒絕，可能是哪幾種原因？</h2>
<h3>答案</h3><p>常見的有五種：不支援這個 Feature、值不合法、不能保存、目前不能改、NSID 用錯。另外，有些 Feature 只能在特定時機設定，太晚送也會失敗。</p>
<h3>原因</h3><p>Status 大多能直接分辨：不支援和值不合法都是 Invalid Field in Command，其他幾種各有自己的名稱。</p>
<h3>容易搞混</h3><p>「不能保存」不等於「不能改」。只改目前的值，可能就會成功。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 554（519 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b464">Figure 464</a>（457 頁）、§5.2.30.1（460 頁）、§4.4（169 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-056">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-066" data-question="66" data-merged="63 68 299"><span class="qv-anchor" id="q-063"></span><span class="qv-anchor" id="q-068"></span><h2><span class="qv-number">Q66 · Q63 · Q68 · Q299</span>Set Features 成功了，讀回來的值為什麼可能不一樣？</h2>
<h3>答案</h3><p>有三種正常的原因：controller 把值調整成它能做到的，例如 Keep Alive 的時間會進位；值自己會變，例如 Timestamp 一直往前走；實際給的和要求的不同，例如 queue 的數量。</p>
<h3>原因</h3><p>成功只表示設定已經套用，不保證和要求的數字完全相同。</p>
<h3>容易搞混</h3><p>比較之前，先確認兩次用的是同一個 Feature、同一個對象，而且讀的是 Current。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.30.4（519 頁）、§5.2.30.1（459 頁）、Figure 481（471 頁）、Figure 480（470–471 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b473">Figure 473</a>（466 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-066">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-055" data-question="55" data-merged="67 303"><span class="qv-anchor" id="q-067"></span><h2><span class="qv-number">Q55 · Q67 · Q303</span>重設或斷電之後，Feature 會變成什麼值？</h2>
<h3>答案</h3><p>可以保存的 Feature 回到 Saved，沒存過就回到 Default。不能保存的，要看 Figure 466 的 Persists 欄：標示會保留的維持原值，其他回到 Default。</p>
<h3>原因</h3><p>Set Features 沒有要求保存時，只改了 Current，所以重設後會消失。</p>
<h3>容易搞混</h3><p>好幾個 controller 共用的設定，不會因為其中一個重設就改變。另外，有些 Feature 有自己的規則，例如 Host Memory Buffer。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 126（167 頁）、Figure 127（168 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b466">Figure 466</a>（457–459 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b464">Figure 464</a>（457 頁）、§4.4（167 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-055">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-058" data-question="58" data-merged=""><h2><span class="qv-number">Q58</span>為什麼有些 Feature 要在初始化時就設定好？</h2>
<h3>答案</h3><p>因為後面的步驟要靠它們決定。Number of Queues 決定能建立幾個 queue；I/O Command Set Profile 決定能用哪幾種命令集。</p>
<h3>原因</h3><p>Number of Queues 有嚴格的順序：建立任何 I/O queue 之後才設定，會得到 Command Sequence Error。</p>
<h3>容易搞混</h3><p>Arbitration 沒有這種限制，但命令已經在跑的時候才改，新舊設定會混在一起，所以也適合先設好。</p>
<p class="qv-source">答案來自：Base 2.4 §3.5.1（106 頁）、§5.2.30.1.5（465 頁）、§5.2.30.1.18（478–479 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b467">Figure 467</a>（460 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-058">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-059" data-question="59" data-merged="288 289"><h2><span class="qv-number">Q59 · Q288 · Q289</span>中斷合併是什麼？設定了就一定會照做嗎？</h2>
<h3>答案</h3><p>多筆命令完成後，controller 可以累積幾筆再發一次中斷，減少 Host 被打斷的次數。代價是 Host 可能晚一點才知道。</p>
<h3>原因</h3><p>Interrupt Coalescing 設定「累積幾筆」和「最多等多久」；Interrupt Vector Configuration 決定某個 vector 要不要合併。</p>
<h3>容易搞混</h3><p>兩個數字只是建議，controller 可以不照做。延後的只有中斷，CQE 還是會照常寫入。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b543">Figure 543</a>（514–515 頁）、Figure 544（515 頁）；PCIe Transport 1.4 §3.5（13–14 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-059">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-060" data-question="60" data-merged=""><h2><span class="qv-number">Q60</span>關掉寫入快取，和寫入的原子性有什麼關係？</h2>
<h3>答案</h3><p>沒有關係，它們回答兩個不同的問題。Volatile Write Cache 管的是「回報完成時，資料斷電後還在不在」。Write Atomicity Normal 管的是「兩筆寫入重疊時，會不會混在一起」。</p>
<h3>原因</h3><p>快取關掉之後，完成的寫入就不怕斷電，但比較大的寫入仍然可能和別筆交錯。</p>
<h3>容易搞混</h3><p>有快取不等於正在使用，要看目前的 WCE。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b471">Figure 471</a>（464–465 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（374 頁）；NVM Command Set 1.3 Figure 98（66–67 頁）、Figure 5（17 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-060">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-062" data-question="62" data-merged=""><h2><span class="qv-number">Q62</span>三種省電和控溫的 Feature，差別在哪裡？</h2>
<h3>答案</h3><p>差在誰決定、看什麼決定。Power Management 由 Host 直接指定 power state。Autonomous Power State Transition（APST）由 controller 依閒置時間，自己換到更省電的狀態。Host Controlled Thermal Management（HCTM）在溫度超過 Host 設定的門檻時，讓 controller 採取降溫的措施。</p>
<h3>原因</h3><p>三個可以同時使用，所以看到狀態改變時，不一定是 Host 下的命令。</p>
<h3>容易搞混</h3><p>HCTM 是為了降溫，不是為了省電。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/features/zh-tw/#figure-b468">Figure 468</a>（460–461 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b475">Figure 475–477</a>（468–469 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b482">Figure 482</a>（472 頁）、Figure 741（670–671 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-062">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-342" data-question="342" data-merged=""><h2><span class="qv-number">Q342</span>怎麼在指定的溫度收到通知？hysteresis 有什麼用？</h2>
<h3>答案</h3><p>用 Temperature Threshold 設定門檻，可以設過熱，也可以設過冷。溫度碰到門檻，SMART 的警告就會亮起，也可能送出非同步事件。</p>
<h3>原因</h3><p>溫度在門檻附近上下跳動時，警告會一直亮了又滅。hysteresis 讓溫度多降幾度才算結束，警告就不會反覆。</p>
<h3>容易搞混</h3><p>它只負責通知，不會讓 controller 降溫。要自動降溫，用的是 HCTM。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.30.1.3（462–463 頁）、Figure 470（463–464 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-342">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-064" data-question="64" data-merged=""><h2><span class="qv-number">Q64</span>遇到讀寫錯誤時，Host 可以先交代 controller 怎麼做嗎？</h2>
<h3>答案</h3><p>可以，用三個 Feature。Error Recovery 設定重試最多花多久。Read Recovery Level 決定要多努力把資料救回來。Host Behavior Support 告訴 controller，Host 看得懂哪些比較新的回應。</p>
<h3>原因</h3><p>有備份的系統，通常寧可早點收到失敗，改讀另一份；只有一份資料時，則希望 controller 盡力救。</p>
<h3>容易搞混</h3><p>時間限制從開始救資料時算起，不是從送出命令算起。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 Figure 97（66 頁）；Base 2.4 Figure 755（689–690 頁）、Figure 484–485（473 頁）、Figure 491（475–476 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-064">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-341" data-question="341" data-merged=""><h2><span class="qv-number">Q341</span>Host Behavior Support 是做什麼的？不設定會怎樣？</h2>
<h3>答案</h3><p>Host 用它告訴 controller：「這些比較新的做法，我看得懂。」controller 要收到這個訊息，才可以使用。</p>
<h3>原因</h3><p>有些新功能需要 Host 配合。舊的 Host 看不懂新的回應，可能當成一般錯誤處理，所以預設全部關閉。</p>
<h3>容易搞混</h3><p>不設定，裝置仍然能用，只是用不到這些功能。它不能保存，每次重設之後都要再設一次。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.30.1.15（475 頁）、Figure 491（475–477 頁）；NVM Command Set 1.3 §4.1.3.7（68–69 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-341">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-065" data-question="65" data-merged="171 172 173"><h2><span class="qv-number">Q65 · Q171 · Q172 · Q173</span>Namespace 的寫入保護有哪幾種？重設後還在嗎？</h2>
<h3>答案</h3><p>有三種保護：可以解除的、到斷電為止的，以及永久的。重設 controller 都不會解除；斷電只會解除「到斷電為止」那一種。</p>
<h3>原因</h3><p>保護跟著 namespace 走。所有接上它的 controller 都要遵守，不只是設定的那一個。</p>
<h3>容易搞混</h3><p>保護期間仍然可以讀取。會改變內容的命令會失敗，就算命令指定的是別的 namespace，只要會影響到它，一樣會被擋下。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 735（664 頁）、Figure 736（664 頁）、Figure 737（665–666 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b541">Figure 541</a>（512–513 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（375 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/features.html#q-065">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-061">Q61 → <a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-088">Q88</a></li></ul></section>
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
