---
layout: post
title: "NVMe 自問自答題庫 · Namespace：建立、附加、刪除"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/namespace-management/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/namespace-management.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/namespace-management.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/namespace-management/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">namespace 的一生分成幾步：建立、附加到 controller、分離、刪除。每一步由不同的命令負責，Host 看到的結果也不同，所以最常見的問題都是「做了，卻看不到」。這一冊從現場會遇到的狀況開始，說明怎麼確認支援、建立時怎麼填大小、失敗時怎麼讀 Status，以及附加、分離、刪除之後，Host 和其他 controller 會看到什麼。最後談重設之後還在不在，和私有、共享 namespace 的差別。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-157"><span class="qv-number">Q157</span>要做 namespace 管理之前，怎麼確認支援？</a></li>
<li><a href="#q-158"><span class="qv-number">Q158</span>建立 namespace 時，大小和容量為什麼要分開填？</a></li>
<li><a href="#q-159"><span class="qv-number">Q159</span>建立失敗，怎麼從 Status 看出原因？</a></li>
<li><a href="#q-160"><span class="qv-number">Q160</span>建立成功了，Host 為什麼看不到它？</a></li>
<li><a href="#q-161"><span class="qv-number">Q161</span>附加和分離時，怎麼指定 controller？重複附加會怎樣？</a></li>
<li><a href="#q-164"><span class="qv-number">Q164</span>分離之後，為什麼還有命令成功？</a></li>
<li><a href="#q-166"><span class="qv-number">Q166</span>刪除 namespace，要先分離嗎？</a></li>
<li><a href="#q-167"><span class="qv-number">Q167</span>namespace 變了，其他 controller 上的 Host 怎麼知道？清單放不下怎麼辦？</a></li>
<li><a href="#q-169"><span class="qv-number">Q169</span>重設或斷電之後，namespace 和附加關係還在嗎？</a></li>
<li><a href="#q-170"><span class="qv-number">Q170</span>私有和共享的 namespace 差在哪裡？</a></li>
</ol></nav>
<article class="qv-question" id="q-157" data-question="157" data-merged=""><h2><span class="qv-number">Q157</span>要做 namespace 管理之前，怎麼確認支援？</h2>
<h3>答案</h3><p>看 Identify Controller 的 OACS，NMS 是 1 就支援 Namespace Management。有支援的 controller 必須同時支援 Namespace Attachment。還原預設配置是選配，看 RDNCS。</p>
<h3>原因</h3><p>Management 負責建立和刪除，Attachment 負責接上和移除，兩個一起才完整。</p>
<h3>容易搞混</h3><p>NMS 是 0 不代表不能附加或分離。只有 Attachment 的 controller 也是允許的。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（353 頁）、§8.1.17（660 頁）、§8.1.17（660 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（365 頁）、§8.1.17（663 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-157">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-158" data-question="158" data-merged=""><h2><span class="qv-number">Q158</span>建立 namespace 時，大小和容量為什麼要分開填？</h2>
<h3>答案</h3><p>NSZE 是 namespace 一共有幾個 logical block，NCAP 是同一時間最多可以配置幾個。NSZE 不會小於 NCAP，NCAP 不會小於 NUSE。</p>
<h3>原因</h3><p>NSFEAT 的 THINP 是 1，NCAP 才可以比 NSZE 小，controller 也必須記錄 NUSE。THINP 是 0 時，NCAP 必須等於 NSZE。</p>
<h3>容易搞混</h3><p>這兩個欄位的單位是 logical block，不是位元組。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 §2.1（13 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（85 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-n134">Figure 134</a>（112 頁）、§5.8（165 頁）；Base 2.4 Figure 449（448 頁）、§8.1.17（661 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-158">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-159" data-question="159" data-merged=""><h2><span class="qv-number">Q159</span>建立失敗，怎麼從 Status 看出原因？</h2>
<h3>答案</h3><p>先看 Status。Insufficient Capacity 是空間不夠；Identifier Unavailable 是 namespace 的數量到了上限；Invalid Format 是指定的格式不能用；Thin Provisioning Not Supported 是不支援 thin provisioning。</p>
<h3>原因</h3><p>規格另外說明，容量不夠時，Error Information 的 Command Specific Information 會記下建立需要多少未分配容量。</p>
<h3>容易搞混</h3><p>ANA Group Identifier Invalid 時，改填 0 重試可能成功。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 449（448 頁）、Figure 449（448 頁）、§8.1.17（661 頁）、§5.2.25（446 頁）；NVM Command Set 1.3 §4.1.6.2（110 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-159">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-160" data-question="160" data-merged="162 248"><span class="qv-anchor" id="q-162"></span><h2><span class="qv-number">Q160 · Q162 · Q248</span>建立成功了，Host 為什麼看不到它？</h2>
<h3>答案</h3><p>因為 Create 只是建立，不會附加到任何 controller。這時它出現在 Allocated 清單，不在任何 controller 的 Active 清單。</p>
<h3>原因</h3><p>要送 Controller Attach，再看 Active 清單，並用 Namespace Attached Controller list 確認接到哪幾個 controller。</p>
<h3>容易搞混</h3><p>用一般的 Identify Namespace 查還沒接上的 NSID，回傳的是全 0 的資料，不是錯誤。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.17（662 頁）、Figure 65–66（78–79 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b336">Figure 336</a>（338 頁）、§5.2.14.2.11（395 頁）；NVM Command Set 1.3 §4.1.5.1（84 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-160">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-161" data-question="161" data-merged="163"><span class="qv-anchor" id="q-163"></span><h2><span class="qv-number">Q161 · Q163</span>附加和分離時，怎麼指定 controller？重複附加會怎樣？</h2>
<h3>答案</h3><p>用一個 Controller List 指定，裡面放 controller 的識別碼。SEL 選 Attach 或 Detach。</p>
<h3>原因</h3><p>處理清單時遇到錯誤就停下來，不處理後面的項目，Error Information 會記下第一個失敗項目的位置。</p>
<h3>容易搞混</h3><p>重複附加會得到 Namespace Already Attached，分離沒接上的會得到 Namespace Not Attached。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.24（444 頁）、Figure 139（172 頁）、Figure 444（445 頁）、§5.2.24（445 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（378 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-161">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-164" data-question="164" data-merged="165 315"><span class="qv-anchor" id="q-165"></span><h2><span class="qv-number">Q164 · Q165 · Q315</span>分離之後，為什麼還有命令成功？</h2>
<h3>答案</h3><p>分離之後，那個 NSID 對這個 controller 變成 inactive。之前送出還沒完成的，和之後才送的命令，都照 inactive NSID 的規則處理。</p>
<h3>原因</h3><p>一般的規則是回 Invalid Field in Command，但規格寫了「除非另有規定」。例如 Identify Namespace 對 inactive NSID 會回全 0 的資料。</p>
<h3>容易搞混</h3><p>在分離之前已經完成的命令，當然是成功的。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.17（660 頁）、§3.2.1（78 頁）、§5.2.27（452 頁）；NVM Command Set 1.3 §4.1.5.1（84 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-164">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-166" data-question="166" data-merged=""><h2><span class="qv-number">Q166</span>刪除 namespace，要先分離嗎？</h2>
<h3>答案</h3><p>規格建議先分離，不是必須。刪除本身會讓 namespace 從所有 controller 上消失，沒有先分離，仍然會刪成功，只是接著的 controller 會收到事件。</p>
<h3>原因</h3><p>刪除後，NSID 對整個 NVM subsystem 變成 unallocated。</p>
<h3>容易搞混</h3><p>NSID 填廣播值，代表刪除所有 namespace。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.25（446 頁）、§8.1.17（662 頁）、§8.1.17（663 頁）、§8.1.17（660 頁）、§5.2.25（446 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-166">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-167" data-question="167" data-merged="168 251"><span class="qv-anchor" id="q-168"></span><h2><span class="qv-number">Q167 · Q168 · Q251</span>namespace 變了，其他 controller 上的 Host 怎麼知道？清單放不下怎麼辦？</h2>
<h3>答案</h3><p>controller 用非同步事件通知。接上、分離、屬性改變會有 Attached Namespace Attribute Changed。這幾種再加上建立、刪除，也會有 Allocated Namespace Attribute Changed。事件只說有變，哪幾個要讀對應的 log。</p>
<h3>原因</h3><p>log 最多列 1024 個。超過時，第一個項目是廣播值，後面都是 0。</p>
<h3>容易搞混</h3><p>這個事件要先開啟才會送。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 155（186 頁）、Figure 155（188 頁）、§5.2.13.1.5（226 頁）、§5.2.13.1.27（290–291 頁）、§8.1.17（663 頁）、Figure 474（467–468 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-167">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-169" data-question="169" data-merged=""><h2><span class="qv-number">Q169</span>重設或斷電之後，namespace 和附加關係還在嗎？</h2>
<h3>答案</h3><p>附加和分離的結果，規格寫明在所有重設事件之後都會保留，Virtualization Management 把 secondary controller 設成 offline 時也一樣。</p>
<h3>原因</h3><p>namespace 本身在斷電之後的狀態，這幾節沒有逐句寫。有明確寫的是 NSID 可能在斷電後改變，但建議保持不變。</p>
<h3>容易搞混</h3><p>識別碼要看 UUID、NGUID 或 EUI64。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.24（444 頁）、§3.2.1（80 頁）、§3.2.1（80 頁）、§5.2.14.2.3（387 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-169">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-170" data-question="170" data-merged="247"><h2><span class="qv-number">Q170 · Q247</span>私有和共享的 namespace 差在哪裡？</h2>
<h3>答案</h3><p>私有 namespace 一次只能接到一個 controller。共享 namespace 可以同時接到兩個以上。建立時由 NMIC 決定，SHRNS 是 1 就是共享。</p>
<h3>原因</h3><p>共享 namespace 在所有接著的 controller 上，NSID 必須相同，回傳的 Identify 內容也一樣。</p>
<h3>容易搞混</h3><p>私有 namespace 已經接在一個 controller 上，再接第二個，會得到 Namespace Is Private。</p>
<p class="qv-source">答案來自：Base 2.4 §1.5.86（13 頁）、§1.5.96（14 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b346">Figure 346</a>（391 頁）、Figure 20（35 頁）、§2.4.1（35–36 頁）、Figure 444（445 頁）；NVM Command Set 1.3 <a href="/nvme/figure-reference/maintenance/zh-tw/#figure-n134">Figure 134</a>（112 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/namespace-management.html#q-170">看詳細版的圖表和解說</a></p>
</article>
<section class="qv-moved"><h2>併到其他冊的題目</h2><ul><li id="q-171">Q171 → <a href="/nvme/question-bank/features/zh-tw/#q-065">Q65</a></li><li id="q-172">Q172 → <a href="/nvme/question-bank/features/zh-tw/#q-065">Q65</a></li><li id="q-173">Q173 → <a href="/nvme/question-bank/features/zh-tw/#q-065">Q65</a></li></ul></section>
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
