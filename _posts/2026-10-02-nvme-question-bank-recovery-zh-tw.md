---
layout: post
title: "NVMe 自問自答題庫 · 恢復：命令沒有回應時怎麼辦"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/recovery/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/recovery.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/recovery.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/recovery/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">命令遲遲沒有完成，有可能只是比較慢，也可能是哪裡壞了。這一冊先教怎麼看出卡在哪一段、該等多久，再講 Abort 命令能做到什麼、不能保證什麼，最後是恢復的方法有哪些，以及重設之後哪些命令可以重送。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-117"><span class="qv-number">Q117</span>命令一直沒有完成，怎麼看出卡在哪一段？</a></li>
<li><a href="#q-116"><span class="qv-number">Q116</span>該等多久才算逾時？規格有沒有規定？</a></li>
<li><a href="#q-107"><span class="qv-number">Q107</span>Abort 怎麼指定要中止的命令？一次可以送幾筆？</a></li>
<li><a href="#q-110"><span class="qv-number">Q110</span>Abort 成功完成，目標命令就一定停了嗎？</a></li>
<li><a href="#q-112"><span class="qv-number">Q112</span>送出 Abort 之後，會收到幾筆 CQE？順序是什麼？</a></li>
<li><a href="#q-113"><span class="qv-number">Q113</span>命令逾時之後，有哪些恢復方法？要照順序做嗎？</a></li>
<li><a href="#q-115"><span class="qv-number">Q115</span>重設之後，還沒完成的命令怎麼辦？可以直接重送嗎？</a></li>
<li><a href="#q-347"><span class="qv-number">Q347</span>失去聯繫之後，要等多久才能從另一條路徑重送寫入？</a></li>
</ol></nav>
<article class="qv-question" id="q-117" data-question="117" data-merged=""><h2><span class="qv-number">Q117</span>命令一直沒有完成，怎麼看出卡在哪一段？</h2>
<h3>答案</h3><p>沿著命令走的路，一段一段找證據：Doorbell 寫了沒有、SQHD 有沒有越過它、CQ 裡有沒有它的新 CQE、Host 有沒有去處理。</p>
<h3>原因</h3><p>Host 看不到 controller 內部，只能從這幾個交接的地方判斷。</p>
<h3>容易搞混</h3><p>SQHD 越過了某筆命令，只表示 controller 已經取走它，不表示做完了。沒有收到中斷，也不表示沒有 CQE。</p>
<p class="qv-source">答案來自：PCIe Transport 1.4 Figure 8（12–13 頁）；Base 2.4 §3.3.1.2（89–90 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b98">Figure 98</a>（144 頁）、§3.3.1.2.1（90 頁）、<a href="/nvme/figure-reference/init/zh-tw/#figure-b42">Figure 42</a>（64–65 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-117">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-116" data-question="116" data-merged=""><h2><span class="qv-number">Q116</span>該等多久才算逾時？規格有沒有規定？</h2>
<h3>答案</h3><p>規格沒有替一般命令訂統一的期限，要等多久由 Host 決定。</p>
<h3>原因</h3><p>規格給的時間都有特定用途。例如 CAP.TO 和 CRTO，只用在等 controller 啟用或停用完成，不能拿來當讀寫命令的期限。</p>
<h3>容易搞混</h3><p>欄位的性質也不同：有的是最壞情況，有的只是預估。超過預估時間，不代表出錯。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/init/zh-tw/#figure-b36">Figure 36</a>（57 頁）、§3.5.4（111–112 頁）、§3.6.1（114 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（357–358 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（317 頁）、§5.2.2（183 頁）；NVM Command Set 1.3 Figure 97（66 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-116">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-107" data-question="107" data-merged="109"><span class="qv-anchor" id="q-109"></span><h2><span class="qv-number">Q107 · Q109</span>Abort 怎麼指定要中止的命令？一次可以送幾筆？</h2>
<h3>答案</h3><p>用目標命令的 SQID 加 CID 指定。同時等待的 Abort 數量有上限，寫在 Identify 的 ACL 欄位，超過的可能得到 Abort Command Limit Exceeded。</p>
<h3>原因</h3><p>Abort 本身也是一筆命令，有自己的 CID 和 CQE，要和目標分開記。</p>
<h3>容易搞混</h3><p>它是「請求」中止，不保證一定成功。要中止一大批命令，規格建議改用 Cancel，或刪除再重建 SQ。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.1（181 頁）、Figure 147（182 頁）、Figure 149（182 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（353 頁）、Figure 647（566 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-107">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-110" data-question="110" data-merged="108 111"><span class="qv-anchor" id="q-108"></span><span class="qv-anchor" id="q-111"></span><h2><span class="qv-number">Q110 · Q108 · Q111</span>Abort 成功完成，目標命令就一定停了嗎？</h2>
<h3>答案</h3><p>不一定，要看 Abort 的 CQE 裡的 IANP。0 表示目標已經停下，之後不會再有任何作用。1 表示當下沒有中止，可能稍後才中止，也可能正常做完，甚至根本找不到。</p>
<h3>原因</h3><p>IANP 是 1 時，最後的結果要看目標自己的 CQE。</p>
<h3>容易搞混</h3><p>停下來不等於沒做過。中止之前已經寫進去的資料，不會恢復原狀。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 148（182 頁）、§5.2.1.1（182 頁）、§5.2.1（181 頁）、§5.2.1.2（182 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-110">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-112" data-question="112" data-merged="312"><h2><span class="qv-number">Q112 · Q312</span>送出 Abort 之後，會收到幾筆 CQE？順序是什麼？</h2>
<h3>答案</h3><p>正常是兩筆：Abort 一筆，目標一筆。SQID 加 CID 的組合不同，所以不是重複。</p>
<h3>原因</h3><p>先後順序沒有規定。即使是立即中止，目標的 CQE 也可能比 Abort 的晚到。</p>
<h3>容易搞混</h3><p>同一筆命令只會完成一次。看到兩筆 CID 相同的 CQE，先確認是不是同一個 SQ，以及 CID 是否已經分給新的命令。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.1（181 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b99">Figure 99</a>（145 頁）、§3.4.5（105 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-112">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-113" data-question="113" data-merged="114"><span class="qv-anchor" id="q-114"></span><h2><span class="qv-number">Q113 · Q114</span>命令逾時之後，有哪些恢復方法？要照順序做嗎？</h2>
<h3>答案</h3><p>由小到大有：Abort 一筆命令、刪除並重建 queue、Controller Reset、NVM Subsystem Reset。規格沒有規定一定要從第一個做起。</p>
<h3>原因</h3><p>選擇的原則是：用還能運作的部分，處理壞掉的部分。一筆命令太慢，用 Abort；queue 不動，重建 queue；Admin Queue 也沒有回應，前兩種都送不出去，就要重設。</p>
<h3>容易搞混</h3><p>Abort 自己也逾時，不要一直重送，要改用重設。</p>
<p class="qv-source">答案來自：Base 2.4 §9.1（825 頁）、§3.3.1.3（90 頁）、§3.7.3（124 頁）、§9.5（826 頁）、§3.7.2（122 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-113">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-115" data-question="115" data-merged="179"><h2><span class="qv-number">Q115 · Q179</span>重設之後，還沒完成的命令怎麼辦？可以直接重送嗎？</h2>
<h3>答案</h3><p>CSTS.RDY 變成 0 之後，舊的命令不會再處理，也不用再等它們的 CQE。但 Host 不知道它們做了多少，重設也不會把做過的部分還原。</p>
<h3>原因</h3><p>能不能重送看命令的性質。讀取可以。寫入要先確定舊的那筆不會再有作用。建立 namespace 這類命令，重送可能多做一次，要先查清楚。</p>
<h3>容易搞混</h3><p>背景的清除不受影響，要另外查進度。</p>
<p class="qv-source">答案來自：Base 2.4 §3.7.2（122–123 頁）、§3.4.5（105 頁）、§9.6.3（829–831 頁）、Figure 891（838–839 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-115">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-347" data-question="347" data-merged=""><h2><span class="qv-number">Q347</span>失去聯繫之後，要等多久才能從另一條路徑重送寫入？</h2>
<h3>答案</h3><p>等兩段時間。先等到能確定 controller 也發現失聯了，再等它把手上的命令停下來。</p>
<h3>原因</h3><p>第一段和 Keep Alive 的時間有關，依種類是兩倍或三倍。第二段看 CQT 欄位；沒有提供時，由 Host 自己決定，規格舉的例子是 10 秒。</p>
<h3>容易搞混</h3><p>讀取不用等，因為重做不會改變任何東西。</p>
<p class="qv-source">答案來自：Base 2.4 §9.6.2.1（827–828 頁）、§9.6.3（829–831 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（366 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/recovery.html#q-347">看詳細版的圖表和解說</a></p>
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
