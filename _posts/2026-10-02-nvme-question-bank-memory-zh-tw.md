---
layout: post
title: "NVMe 自問自答題庫 · HMB、CMB 與 PMR：記憶體借來借去"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/memory/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/memory.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/memory.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/memory/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">命令、資料和 queue 通常放在 Host 的記憶體。NVMe 另外有三種選配的安排，有的讓 controller 借用 Host 的記憶體，有的讓 Host 使用 controller 的記憶體。這一冊每題用一張主圖說明，文字照著圖上的編號走。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-223"><span class="qv-number">Q223</span>HMB、CMB 和 PMR，到底是誰的記憶體、給誰用？</a></li>
<li><a href="#q-224"><span class="qv-number">Q224</span>Host 要怎麼把記憶體借給 controller？給得不合要求會怎樣？</a></li>
<li><a href="#q-226"><span class="qv-number">Q226</span>借出去的 HMB，什麼時候才能拿回來？重設之後呢？</a></li>
<li><a href="#q-228"><span class="qv-number">Q228</span>把 queue 或資料放進 CMB 有什麼好處？放錯會怎樣？</a></li>
<li><a href="#q-231"><span class="qv-number">Q231</span>重設之後，CMB 的設定和內容還在嗎？</a></li>
<li><a href="#q-232"><span class="qv-number">Q232</span>PMR 什麼時候才能讀寫？太早寫進去會怎樣？</a></li>
<li><a href="#q-235"><span class="qv-number">Q235</span>斷電之後，怎麼知道 PMR 的資料真的還在？</a></li>
</ol></nav>
<article class="qv-question" id="q-223" data-question="223" data-merged="236"><span class="qv-anchor" id="q-236"></span><h2><span class="qv-number">Q223 · Q236</span>HMB、CMB 和 PMR，到底是誰的記憶體、給誰用？</h2>
<h3>答案</h3><p>HMB 是 Host 的記憶體，借給 controller 獨用。CMB 和 PMR 都在 controller 這一邊，開放給 Host 和命令使用，差別是 PMR 斷電後內容還在。</p>
<h3>原因</h3><p>會有三種，是因為要解決的問題不同。HMB 補 controller 的記憶體不足，CMB 減少來回搬運，PMR 提供斷電也不會消失的記憶體。</p>
<h3>容易搞混</h3><p>名稱的第一個字就是線索。H 是 Host 的，C 是 controller 的，P 是 persistent，也就是會保留。</p>
<p class="qv-source">答案來自：Base 2.4 §8.2.4（744 頁）、§8.2.1（742 頁）、§8.2.5（745 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（55–56 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（357 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-223">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-224" data-question="224" data-merged="225"><span class="qv-anchor" id="q-225"></span><h2><span class="qv-number">Q224 · Q225</span>Host 要怎麼把記憶體借給 controller？給得不合要求會怎樣？</h2>
<h3>答案</h3><p>Host 把零散的記憶體寫成一張清單，每一列是一個位址和長度，再用 Set Features 把清單的位置交給 controller。</p>
<h3>原因</h3><p>想要多少看 HMPRE，最少希望有多少看 HMMIN。用清單是因為 Host 不一定找得到一整塊連續的空間。</p>
<h3>容易搞混</h3><p>太零碎或列數太多，不一定會失敗，controller 可能只是用不到那些部分。清單的列數填 0 才會被拒絕。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（357 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（362 頁）、Figure 546–551（517–518 頁）、§8.2.4（744 頁）、§5.2.30.2.3（515 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-224">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-226" data-question="226" data-merged="227"><span class="qv-anchor" id="q-227"></span><h2><span class="qv-number">Q226 · Q227</span>借出去的 HMB，什麼時候才能拿回來？重設之後呢？</h2>
<h3>答案</h3><p>送出停用 HMB 的 Set Features，等它的 CQE 回來，才能動那塊記憶體。在那之前，controller 可能還在裡面讀寫。</p>
<h3>原因</h3><p>controller 可能把需要的資料放在 HMB，收到停用的要求後，要先拿回來才回覆。</p>
<h3>容易搞混</h3><p>重設之後 HMB 就不再有效，Host 要重新提供。如果內容完全沒有動過，可以把 MR 設成 1，告訴 controller 這是原來那一塊。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.30.2.3（515 頁）、<a href="/nvme/figure-reference/features/zh-tw/#figure-b545">Figure 545</a>（516 頁）、§8.2.4（744–745 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-226">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-228" data-question="228" data-merged="229 230"><span class="qv-anchor" id="q-229"></span><span class="qv-anchor" id="q-230"></span><h2><span class="qv-number">Q228 · Q229 · Q230</span>把 queue 或資料放進 CMB 有什麼好處？放錯會怎樣？</h2>
<h3>答案</h3><p>好處是少跨一次 PCIe。SQ 放在 CMB 時，Host 直接把命令寫到 controller 身邊，它不用再來 Host 的記憶體讀。</p>
<h3>原因</h3><p>能放什麼看 CMBSZ，queue、PRP List 或 SGL、讀取的資料、寫入的資料，各用一個位元宣告。位置看 CMBLOC，兩者要先設定 CMBMSC 的 CRE 才看得到。</p>
<h3>容易搞混</h3><p>違反使用規則時，相關的命令會得到 Invalid Use of Controller Memory Buffer。</p>
<p class="qv-source">答案來自：Base 2.4 §8.2.1（742–743 頁）、Figure 48（68–69 頁）、Figure 47（67–68 頁）、Figure 52（70–71 頁）、§8.2.1（744 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-228">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-231" data-question="231" data-merged=""><h2><span class="qv-number">Q231</span>重設之後，CMB 的設定和內容還在嗎？</h2>
<h3>答案</h3><p>設定和內容要分開看。Controller Reset 和 FLR 之後，CMBMSC 的設定會保留，CMB 裡的內容卻是 undefined。</p>
<h3>原因</h3><p>設定會保留，是為了虛擬機。裡面的舊版驅動程式不認識這個暫存器，重設時不能讓它被清掉。</p>
<h3>容易搞混</h3><p>所以重設後不能接著使用舊的內容。要放 queue，就要重新初始化，尤其是 CQ 的 Phase Tag。</p>
<p class="qv-source">答案來自：Base 2.4 §8.2.1（742 頁）、§8.2.1（743 頁）、Figure 52（70–71 頁）、§3.7.2（122–123 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-231">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-232" data-question="232" data-merged="233 234"><span class="qv-anchor" id="q-233"></span><span class="qv-anchor" id="q-234"></span><h2><span class="qv-number">Q232 · Q233 · Q234</span>PMR 什麼時候才能讀寫？太早寫進去會怎樣？</h2>
<h3>答案</h3><p>先把 PMRCTL 的 EN 設成 1，等 PMRSTS 的 NRDY 變成 0，才可以讀寫。停用時反過來，清除 EN 之後等 NRDY 變成 1。</p>
<h3>原因</h3><p>要等，是因為裝置需要時間把上次保存的內容拿回來，或在停用時把內容存好。</p>
<h3>容易搞混</h3><p>太早寫最危險。PCIe 的寫入看起來成功，內容卻沒有改變，而且沒有任何錯誤回報。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 59（74 頁）、Figure 60（75 頁）、Figure 58（73–74 頁）、§8.2.5（746 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-232">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-235" data-question="235" data-merged=""><h2><span class="qv-number">Q235</span>斷電之後，怎麼知道 PMR 的資料真的還在？</h2>
<h3>答案</h3><p>重新啟用 PMR，等它就緒，再看 PMRSTS 的 HSTS。它會說明正常、還原可能有問題、變成唯讀，或已經不可靠。</p>
<h3>原因</h3><p>規格保證的是「就緒期間寫入的資料」會保留。斷電前還沒確認保存的最後幾筆，不能假設都在。</p>
<h3>容易搞混</h3><p>沒有就緒時 HSTS 固定是 0，看起來像正常，所以一定要先等就緒再看。</p>
<p class="qv-source">答案來自：Base 2.4 §8.2.5（745–746 頁）、Figure 60（75 頁）、Figure 58（74 頁）、§8.2.5（746 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/memory.html#q-235">看詳細版的圖表和解說</a></p>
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
