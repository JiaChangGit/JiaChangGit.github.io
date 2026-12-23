---
layout: post
title: "NVMe 自問自答題庫 · Log Page：查詢狀態、記錄和支援能力"
date: 2026-10-02 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/logs/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/logs.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/logs.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/logs/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">Log Page 是 controller 整理好的資料，用 Get Log Page 命令讀取。這一冊先講怎麼知道有哪些 Log、一件事該查哪一份，再講怎麼指定對象、怎麼把很大的 Log 分段讀完整。最後談記錄滿了或重設之後，還剩下什麼。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-069"><span class="qv-number">Q69</span>怎麼知道 controller 有哪些 Log？讀不到代表不支援嗎？</a></li>
<li><a href="#q-071"><span class="qv-number">Q71</span>想查一件事，該看哪一份 Log？</a></li>
<li><a href="#q-070"><span class="qv-number">Q70</span>Error Information 和 SMART 差在哪裡？</a></li>
<li><a href="#q-074"><span class="qv-number">Q74</span>讀 Log 時，怎麼指定要看誰的資料？</a></li>
<li><a href="#q-075"><span class="qv-number">Q75</span>很大的 Log 怎麼分段讀？</a></li>
<li><a href="#q-077"><span class="qv-number">Q77</span>讀到一半，Log 的內容變了怎麼辦？</a></li>
<li><a href="#q-343"><span class="qv-number">Q343</span>要交給廠商分析時，兩種 Telemetry 差在哪裡？</a></li>
<li><a href="#q-344"><span class="qv-number">Q344</span>Telemetry 分成好幾個資料區，要收哪一個？</a></li>
<li><a href="#q-078"><span class="qv-number">Q78</span>記錄滿了，舊的會不會不見？</a></li>
<li><a href="#q-079"><span class="qv-number">Q79</span>重設或斷電之後，哪些 Log 還在？</a></li>
<li><a href="#q-081"><span class="qv-number">Q81</span>執行命令之前，怎麼知道它會影響什麼？</a></li>
</ol></nav>
<article class="qv-question" id="q-069" data-question="69" data-merged="80"><span class="qv-anchor" id="q-080"></span><h2><span class="qv-number">Q69 · Q80</span>怎麼知道 controller 有哪些 Log？讀不到代表不支援嗎？</h2>
<h3>答案</h3><p>讀 Supported Log Pages。它逐一列出每種 Log，LSUPP 位元說明支不支援。</p>
<h3>原因</h3><p>讀取失敗不一定是不支援，要看 Status：Invalid Log Page 是沒有這種 Log；Invalid Field in Command 是有這種 Log，但指定的方式不對，例如 NSID 或起始位置。</p>
<h3>容易搞混</h3><p>支援的清單不是固定的。從不同的介面讀，或選用不同的命令集，結果都可能不同。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 210（217 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b211">Figure 211</a>（217–218 頁）、§5.2.13（213 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（355–356 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-069">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-071" data-question="71" data-merged="72 73"><span class="qv-anchor" id="q-072"></span><span class="qv-anchor" id="q-073"></span><h2><span class="qv-number">Q71 · Q72 · Q73</span>想查一件事，該看哪一份 Log？</h2>
<h3>答案</h3><p>先想清楚要查的是哪一種事：現在的狀態、過去的記錄、最近的變動，還是支援的能力。不同的 Log 各回答其中一種。</p>
<h3>原因</h3><p>例如清除進行到哪裡，看 Sanitize Status；以前發生過什麼大事，看 Persistent Event；哪些 namespace 變了，看 Changed Attached Namespace List。</p>
<h3>容易搞混</h3><p>讀取 Log 成功，只表示資料拿到了。操作有沒有成功，要看 Log 的內容。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 209（215–216 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b215">Figure 215</a>（226 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b218">Figure 218</a>（230 頁）、<a href="/nvme/figure-reference/maintenance/zh-tw/#figure-b312">Figure 312</a>（314–316 頁）、§5.2.13.1.5（226 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-071">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-070" data-question="70" data-merged="203"><h2><span class="qv-number">Q70 · Q203</span>Error Information 和 SMART 差在哪裡？</h2>
<h3>答案</h3><p>Error Information 說明某一次錯誤：哪筆命令、哪個欄位、什麼 Status。SMART / Health 說明整個裝置：現在有沒有警告，到目前為止用了多少。</p>
<h3>原因</h3><p>一個用來追查原因，一個用來判斷健康。命令填錯會留下錯誤記錄，裝置卻很健康；裝置快用完壽命，命令也可能全部成功。</p>
<h3>容易搞混</h3><p>SMART 的警告是讀取當時的狀態，不是曾經發生過的記錄。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b212">Figure 212</a>（218–219 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b213">Figure 213</a>（221–223 頁）、§5.2.13.1.3（220 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-070">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-074" data-question="74" data-merged="76"><span class="qv-anchor" id="q-076"></span><h2><span class="qv-number">Q74 · Q76</span>讀 Log 時，怎麼指定要看誰的資料？</h2>
<h3>答案</h3><p>看 Log 描述的是誰。描述 controller 或整個 subsystem 的，NSID 填 0 或廣播值；描述 Endurance Group 這類資源的，用 LSI 欄位指定編號。</p>
<h3>原因</h3><p>NSID 在每個命令裡都有，但多數 Log 和 namespace 無關。對這些 Log 指定 namespace，會得到 Invalid Field in Command。</p>
<h3>容易搞混</h3><p>廠商自訂的 Log，同一個編號可能有好幾種定義，這時用 UUID Index 選是哪一種。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 209（215–216 頁）、§5.2.13.1（216–217 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b205">Figure 205</a>（214 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b208">Figure 208</a>（214–215 頁）、§8.1.31（737–738 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-074">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-075" data-question="75" data-merged=""><h2><span class="qv-number">Q75</span>很大的 Log 怎麼分段讀？</h2>
<h3>答案</h3><p>每次指定「從哪裡開始」和「讀多長」，下一段從上一段的結尾接著讀，直到讀完整份。</p>
<h3>原因</h3><p>Log 可能比一筆命令能傳的資料還大，Host 也不一定有那麼大的記憶體，所以要分段。</p>
<h3>容易搞混</h3><p>controller 不會檢查各段有沒有接好。每段都成功，也可能中間漏了一塊。讀的長度超過 Log 的結尾，多出來的內容沒有意義，不能當成資料。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b204">Figure 204</a>（213 頁）、Figure 206（214 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b208">Figure 208</a>（215 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（355–356 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-075">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-077" data-question="77" data-merged=""><h2><span class="qv-number">Q77</span>讀到一半，Log 的內容變了怎麼辦？</h2>
<h3>答案</h3><p>有些 Log 附了一個版本編號。讀之前記下來，讀完再看一次，兩次相同才表示內容是同一份；不同就要重讀。</p>
<h3>原因</h3><p>分段讀取需要好幾筆命令，controller 在這段時間可能更新了內容，前半和後半就會來自不同的時間。</p>
<h3>容易搞混</h3><p>內容改變時，命令不會失敗，所以看 Status 看不出來。沒有版本編號的 Log，不能假設各段屬於同一刻。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b223">Figure 223</a>（237 頁）、§8.1.30（734 頁）、§5.2.13.1.14（245 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b233">Figure 233</a>（247 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b232">Figure 232</a>（246 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-077">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-343" data-question="343" data-merged=""><h2><span class="qv-number">Q343</span>要交給廠商分析時，兩種 Telemetry 差在哪裡？</h2>
<h3>答案</h3><p>差在由誰決定擷取。Host-Initiated 是 Host 覺得有問題，請 controller 當下拍一張快照；Controller-Initiated 是 controller 自己發現異常，先拍下來，再通知 Host。</p>
<h3>原因</h3><p>內容都是 controller 的內部狀態，格式由廠商決定，Host 只負責完整收下來交給廠商。</p>
<h3>容易搞混</h3><p>Controller-Initiated 只有一組，新的會蓋掉舊的，所以收到通知後要盡快讀走。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.30（733–735 頁）、Figure 220（232–233 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b223">Figure 223</a>（235–237 頁）、Figure 155（186 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-343">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-344" data-question="344" data-merged=""><h2><span class="qv-number">Q344</span>Telemetry 分成好幾個資料區，要收哪一個？</h2>
<h3>答案</h3><p>盡量收到最大的那一區。每一區都從同一個起點開始，大的包含小的，內容也比較完整。</p>
<h3>原因</h3><p>分區是為了先用小的判斷是不是同一種問題，需要深入時再看大的，不必每次都傳一大份。</p>
<h3>容易搞混</h3><p>第四區最大，但 Host 要先用 Host Behavior Support 表示看得懂，controller 才會準備。</p>
<p class="qv-source">答案來自：Base 2.4 §8.1.30（733–734 頁）、Figure 220（232 頁）、Figure 491（476 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-344">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-078" data-question="78" data-merged="210"><h2><span class="qv-number">Q78 · Q210</span>記錄滿了，舊的會不會不見？</h2>
<h3>答案</h3><p>會，但每種 Log 丟掉的方式不同。Error Information 建議丟掉最舊的一筆。Persistent Event 由廠商決定，重要的事件可能留下來，反而丟掉比較新的。</p>
<h3>原因</h3><p>所以找不到某筆記錄，不能證明事情沒發生。</p>
<h3>容易搞混</h3><p>累計的數字和記錄是分開的。記錄被擠掉之後，錯誤的編號仍然往上加，從編號可以看出少了幾筆。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.13.1.2（218 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b212">Figure 212</a>（218 頁）、§5.2.13.1.14（244 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（356 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（364 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-078">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-079" data-question="79" data-merged=""><h2><span class="qv-number">Q79</span>重設或斷電之後，哪些 Log 還在？</h2>
<h3>答案</h3><p>壽命和歷史類的會保留：SMART 的累計值、Persistent Event。Error Information 的內容則建議在重設和斷電時清空，但錯誤的編號會接著往上加。</p>
<h3>原因</h3><p>Log 的用途不同，保留的方式就不同。追蹤壽命的資料不能因為重開機就歸零。</p>
<h3>容易搞混</h3><p>目前狀態類的欄位不算保留或消失，它只反映讀取的那一刻。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b212">Figure 212</a>（218 頁）、§5.2.13.1.3（220 頁）、§5.2.13.1.14（244–245 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b223">Figure 223</a>（235–237 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-079">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-081" data-question="81" data-merged="319"><h2><span class="qv-number">Q81 · Q319</span>執行命令之前，怎麼知道它會影響什麼？</h2>
<h3>答案</h3><p>查 Commands Supported and Effects。每個 Opcode 有一筆，說明支不支援、會不會改變資料、會不會改變 namespace 或 controller 的能力，以及影響的範圍。</p>
<h3>原因</h3><p>Host 可以先停下會受影響的工作，執行完再重新查詢改變的部分。</p>
<h3>容易搞混</h3><p>它描述的是「可能」的影響，包含所有選項在內，不代表每次執行都會發生。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 216（227 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（228–229 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（229 頁）、§5.2.13.1.6（227 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/logs.html#q-081">看詳細版的圖表和解說</a></p>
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
