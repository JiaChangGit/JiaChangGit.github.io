---
layout: post
title: "NVMe 自問自答題庫 · 自我測試：讓裝置檢查自己"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/self-test/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/self-test.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/self-test.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/self-test/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">Device Self-test 讓 controller 在背景檢查自己和儲存媒體。命令只負責開始，結果要另外去 log 裡看。這一冊每題只講一件事。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-149"><span class="qv-number">Q149</span>自我測試會測到哪些東西？</a></li>
<li><a href="#q-150"><span class="qv-number">Q150</span>短測試和完整測試，該選哪一種？</a></li>
<li><a href="#q-151"><span class="qv-number">Q151</span>測試還在進行，又送一次會怎樣？</a></li>
<li><a href="#q-152"><span class="qv-number">Q152</span>怎麼知道測試做到哪裡了？</a></li>
<li><a href="#q-153"><span class="qv-number">Q153</span>測試結束了，怎麼分辨通過、失敗和中止？</a></li>
<li><a href="#q-155"><span class="qv-number">Q155</span>測試失敗了，怎麼知道壞在哪裡？</a></li>
<li><a href="#q-156"><span class="qv-number">Q156</span>測試做完了，清單裡卻找不到這次的結果，為什麼？</a></li>
<li><a href="#q-356"><span class="qv-number">Q356</span>Host-Initiated Refresh 是測試嗎？什麼時候用？</a></li>
</ol></nav>
<article class="qv-question" id="q-149" data-question="149" data-merged=""><h2><span class="qv-number">Q149</span>自我測試會測到哪些東西？</h2>
<h3>答案</h3><p>由 NSID 決定。填 0 只測 controller；填某個 namespace 就多測那一個；填廣播值，會測這個 controller 看得到的所有 namespace。</p>
<h3>原因</h3><p>測試的內容由廠商設計，規格只規定能選哪些範圍。</p>
<h3>容易搞混</h3><p>先看 Identify 的 DSTS 位元，它說明支不支援這個命令。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 176（199–200 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（353 頁）、§8.1.8（614 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-149">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-150" data-question="150" data-merged=""><h2><span class="qv-number">Q150</span>短測試和完整測試，該選哪一種？</h2>
<h3>答案</h3><p>想很快知道有沒有明顯問題，選短測試，建議在兩分鐘內做完。想檢查得更仔細，選完整測試，時間看 EDSTT。</p>
<h3>原因</h3><p>兩者最實際的差別在重設。短測試遇到重設就中止，完整測試會接著做。</p>
<h3>容易搞混</h3><p>時間都是建議值。測試在背景進行，遇到需要暫停它的命令，會先讓出來。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.8（615–616 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（358 頁）、Figure 700（615 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-150">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-151" data-question="151" data-merged=""><h2><span class="qv-number">Q151</span>測試還在進行，又送一次會怎樣？</h2>
<h3>答案</h3><p>要開始新的測試，會被拒絕，得到 Device Self-test in Progress，原來的測試不受影響。</p>
<h3>原因</h3><p>同一時間只能有一個測試。想換另一種，要先用中止的選項停掉，再重新開始。</p>
<h3>容易搞混</h3><p>「同一時間」的範圍不一定是這個 controller。SDSO 是 1 時，整個 subsystem 只能有一個。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 179（200–201 頁）、Figure 179（200–201 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（359 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-151">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-152" data-question="152" data-merged=""><h2><span class="qv-number">Q152</span>怎麼知道測試做到哪裡了？</h2>
<h3>答案</h3><p>讀 Device Self-test log 的開頭。DSTOS 說明正在做哪一種測試，DSTCS 說明做了百分之幾。</p>
<h3>原因</h3><p>要先看 DSTOS。它是 0 就表示沒有測試在進行，這時的百分比沒有意義。</p>
<h3>容易搞混</h3><p>命令的 CQE 很早就回來了，它只代表測試已經開始。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b218">Figure 218</a>（230 頁）、Figure 179（200–201 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-152">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-153" data-question="153" data-merged=""><h2><span class="qv-number">Q153</span>測試結束了，怎麼分辨通過、失敗和中止？</h2>
<h3>答案</h3><p>看結果清單第一筆的 DSTR。0 表示做完而且沒有錯誤。6 和 7 表示做完了，但有段落失敗。其他大多是沒做完，也就是中止。</p>
<h3>原因</h3><p>中止不等於失敗。重設、Format、Sanitize、移除 namespace 或使用者要求，都會中止測試，各有自己的代碼。</p>
<h3>容易搞混</h3><p>代碼是 5 時要特別注意，表示測試途中發生嚴重錯誤，所以沒有做完。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b219">Figure 219</a>（231 頁）、§5.2.13.1.7（229 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-153">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-155" data-question="155" data-merged=""><h2><span class="qv-number">Q155</span>測試失敗了，怎麼知道壞在哪裡？</h2>
<h3>答案</h3><p>先看 VDINFO。它用四個位元說明哪些診斷欄位可以相信，包括 namespace、出錯的 LBA 和錯誤代碼。</p>
<h3>原因</h3><p>controller 不一定查得到位置，所以用這種方式分開標示「有查到」和「沒查到」。</p>
<h3>容易搞混</h3><p>SEGN 說明第一個失敗的段落，但只有 DSTR 是 7 的時候才有意義。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b219">Figure 219</a>（231 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b219">Figure 219</a>（232 頁）、Figure 700（615 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-155">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-156" data-question="156" data-merged="307"><h2><span class="qv-number">Q156 · Q307</span>測試做完了，清單裡卻找不到這次的結果，為什麼？</h2>
<h3>答案</h3><p>先確認它真的開始過。規格要求 controller 先寫好結果，才能把 DSTOS 改回 0，所以真的做過就一定有紀錄，而且排在第一筆。</p>
<h3>原因</h3><p>清單只留最近 20 次，新的排最前面，舊的往後推，超過就消失。</p>
<h3>容易搞混</h3><p>常見的誤會是拿第一筆當成這次的結果，其實那是上一次的，因為這次根本沒有開始。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b218">Figure 218</a>（230 頁）、§5.2.13.1.7（229 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b219">Figure 219</a>（232 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-156">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-356" data-question="356" data-merged=""><h2><span class="qv-number">Q356</span>Host-Initiated Refresh 是測試嗎？什麼時候用？</h2>
<h3>答案</h3><p>它借用自我測試的命令，但目的是保養。controller 會檢查媒體，把容易出錯的資料重新寫好，不會改變使用者的資料。</p>
<h3>原因</h3><p>適合放了很久沒通電，或經歷過高溫低溫的裝置。</p>
<h3>容易搞混</h3><p>它一定處理整個 subsystem 的媒體，不管 NSID 填什麼。遇到重設會中止，要重新開始。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.13（652 頁）、§8.1.13（652–653 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（359 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/self-test.html#q-356">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-154">Q154 → <a href="/nvme/question-bank/asynchronous-events/zh-tw/#q-089">Q89</a></li></ul></section>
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
