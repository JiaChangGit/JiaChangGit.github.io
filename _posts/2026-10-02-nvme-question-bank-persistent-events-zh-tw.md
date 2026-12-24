---
layout: post
title: "NVMe 自問自答題庫 · Persistent Event Log：事後還原發生過什麼"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/persistent-events/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/persistent-events.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/persistent-events.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/persistent-events/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">裝置送回來分析時，最想知道的是它經歷過什麼。Persistent Event Log 把重大事件留在裝置裡，斷電和重設都不會消失。這一冊說明它記了哪些事、怎麼完整讀出來，以及時間看起來不對時該怎麼想。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-205"><span class="qv-number">Q205</span>這顆碟有記錄溫度過高，那顆沒有，是壞了嗎？</a></li>
<li><a href="#q-206"><span class="qv-number">Q206</span>讀到一半出現 Command Sequence Error，做錯了什麼？</a></li>
<li><a href="#q-208"><span class="qv-number">Q208</span>想查一件過去的事，該找哪一種事件？</a></li>
<li><a href="#q-213"><span class="qv-number">Q213</span>怎麼確定這份 log 有完整讀完？</a></li>
<li><a href="#q-214"><span class="qv-number">Q214</span>設定了時間，過一陣子讀回來卻慢了，為什麼？</a></li>
<li><a href="#q-216"><span class="qv-number">Q216</span>兩筆事件的時間前後顛倒，是紀錄錯了嗎？</a></li>
</ol></nav>
<article class="qv-question" id="q-205" data-question="205" data-merged=""><h2><span class="qv-number">Q205</span>這顆碟有記錄溫度過高，那顆沒有，是壞了嗎？</h2>
<h3>答案</h3><p>不一定，先看它支援記哪些事。Identify 的 PES 說明有沒有這份 log，log 開頭的 SEB 再逐項說明支援哪些事件。</p>
<h3>原因</h3><p>有些事件是必須記的，例如更新韌體、上電和重設。溫度過高和設定變更則是選配。</p>
<h3>容易搞混</h3><p>有支援、也真的發生了，仍可能沒有紀錄，因為太頻繁的事件可以不再記。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（355–356 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b233">Figure 233</a>（249 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b236">Figure 236</a>（251 頁）、§5.2.13.1.14（244 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-205">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-206" data-question="206" data-merged="207 212"><span class="qv-anchor" id="q-207"></span><span class="qv-anchor" id="q-212"></span><h2><span class="qv-number">Q206 · Q207 · Q212</span>讀到一半出現 Command Sequence Error，做錯了什麼？</h2>
<h3>答案</h3><p>順序不對。要先請 controller 建立一份讀取用的內容，也就是 reporting context，才能分段讀。沒有建立就讀，或已經有了又建立，都會得到這個錯誤。</p>
<h3>原因</h3><p>分段讀的時候，新的事件可能還在發生。先固定一份，前後才對得起來。</p>
<h3>容易搞混</h3><p>重設會讓這份內容消失，事件本身還在。重設之後要重新建立，從頭再讀。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b232">Figure 232</a>（246 頁）、§5.2.13.1.14（245 頁）、§5.2.13.1.14（245 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-206">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-208" data-question="208" data-merged="209"><span class="qv-anchor" id="q-209"></span><h2><span class="qv-number">Q208 · Q209</span>想查一件過去的事，該找哪一種事件？</h2>
<h3>答案</h3><p>先想那件事是誰引起的。Host 下過的命令，找 Firmware Commit、Change Namespace、Format 和 Sanitize 這幾種。裝置自己遇到的狀況，找上電、硬體錯誤和溫度。</p>
<h3>原因</h3><p>Format 和 Sanitize 各有開始和完成兩種事件，只有開始沒有完成，可能還在進行，也可能中途出了事。</p>
<h3>容易搞混</h3><p>更新韌體的事件連失敗的也會記，而且附上當時的 Status。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b236">Figure 236</a>（251 頁）、Figure 238（252 頁）、§5.2.13.1.14.2.6（258 頁）、§5.2.13.1.14.2.1（251–252 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-208">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-213" data-question="213" data-merged=""><h2><span class="qv-number">Q213</span>怎麼確定這份 log 有完整讀完？</h2>
<h3>答案</h3><p>比對兩件事。讀到的總長度要等於 TLL，事件的筆數要等於 TNEV。</p>
<h3>原因</h3><p>每一筆事件長度不同，只能靠它自己開頭的 EHL 和 EL 算出下一筆在哪裡。任何一筆算錯，後面就全部錯位。</p>
<h3>容易搞混</h3><p>分段讀的時候還要看 GNUM。讀之前和讀之後不一樣，表示中間換了一份，這次讀到的不能用。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b233">Figure 233</a>（247 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b234">Figure 234</a>（249–250 頁）、§5.2.13.1.14（245 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-213">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-214" data-question="214" data-merged="215"><span class="qv-anchor" id="q-215"></span><h2><span class="qv-number">Q214 · Q215</span>設定了時間，過一陣子讀回來卻慢了，為什麼？</h2>
<h3>答案</h3><p>controller 可能在省電時停止計時。SYNC 說明有沒有這種可能，0 表示一直連續在算，1 表示可能停過。</p>
<h3>原因</h3><p>Timestamp 是 Host 給的起點，加上 controller 自己數的時間。它不會自己對時，所以數得不準或停過，就會落後。</p>
<h3>容易搞混</h3><p>TSTMPO 說明起點從哪裡來。如果不是 Host 設定的，讀到的就只是重設之後過了多久，不是日期。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.30.1.8（469–470 頁）、Figure 480（470–471 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-214">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-216" data-question="216" data-merged="310"><h2><span class="qv-number">Q216 · Q310</span>兩筆事件的時間前後顛倒，是紀錄錯了嗎？</h2>
<h3>答案</h3><p>不一定。事件上的時間來自當時的 Timestamp，中間只要有人改過時間，或重設後回到舊的值，後發生的事件就可能寫著較早的時間。</p>
<h3>原因</h3><p>要找出轉折點。時間被改掉會留下 Timestamp Change 事件，裡面有舊的時間；上電和重設也各有事件。</p>
<h3>容易搞混</h3><p>事件的排列也只能參考。規格建議新的排前面，先後怎麼判斷由廠商決定。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 239（253 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b234">Figure 234</a>（250 頁）、§5.2.30.1.8（469 頁）、§5.2.13.1.14（244 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/persistent-events.html#q-216">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-210">Q210 → <a href="/nvme/question-bank/logs/zh-tw/#q-078">Q78</a></li><li id="q-211">Q211 → <a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-089">Q89</a></li></ul></section>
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
