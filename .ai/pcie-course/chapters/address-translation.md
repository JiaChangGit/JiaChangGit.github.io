slug: address-translation
number: 19
old: 27
title: 虛擬機的位址，怎麼變成真正的位址
title-en: Turning a virtual machine's address into the real one

--- before
第 18 章把 SSD 分給好幾台虛擬機，留下一個問題：虛擬機給 SSD 的位址，不是主機記憶體真正的位址。這一章看誰來轉換、怎麼轉得快，以及轉換的答案過期時怎麼辦。

先記得兩件事：每個 VF 送出的要求都帶著自己的編號（Routing ID，第 18 章）；SSD 會自己讀寫主機的記憶體（第 5 章）。

--- story
虛擬機甲要 SSD 讀一筆資料，說：「放到我的第 1000 號位置。」同一時間，虛擬機乙也說：「放到我的第 1000 號位置。」

兩台都以為整台機器是自己的，所以會用到一樣的號碼。可是主機真正的記憶體只有一份。SSD 照著 1000 號寫下去，至少有一台的資料會出錯，還可能蓋掉管理軟體自己的記憶體。

```draw 760 316 | 兩個 VF 都寫 1000 號，主機依照編號查不同的表，寫到不同的地方
box a 10 40 150 64 "VF 1（甲）\n寫到 1000 號" accent
box b 10 200 150 64 "VF 2（乙）\n寫到 1000 號" soft
box t 270 40 210 224 ""
text 375 64 "主機的轉換硬體" middle strong
box ta 290 84 170 56 "2 甲的表\n1000 變成 5000" accent over
box tb 290 184 170 56 "2 乙的表\n1000 變成 8000" soft over
line 160 78 288 108 arrow accent
line 160 226 288 214 arrow
text 212 74 "1" middle strong
text 212 208 "1" middle strong
box m 590 20 160 264 ""
text 670 42 "主機記憶體" middle strong
box m1 606 88 128 48 "5000 號\n甲的資料" accent over
box m2 606 188 128 48 "8000 號\n乙的資料" soft over
line 460 112 604 112 arrow accent
line 460 212 604 212 arrow
text 534 102 "3" middle strong
text 534 202 "3" middle strong
caption 圖 1：1 要求帶著編號和虛擬機以為的位址。2 主機照編號選表，轉換，也檢查能不能存取。3 才寫到真正的位置。號碼是舉例。
```

=== 主機先轉換，再放行
主機裡做轉換的硬體，PCIe 規格叫 Translation Agent，一般叫 IOMMU。它有一份表，記著每個 Function 的哪個位址對應到哪裡，可不可以讀、可不可以寫。表由管理軟體填；表長什麼樣子、怎麼查，由平台決定，PCIe 沒有規定。

它做的不只是轉換。查不到，或是沒有權限，要求就不會放行。所以沒有虛擬機時也有用：裝置壞掉或設定錯誤時，最多寫壞分給它的那一塊。

中斷也會經過這裡，因為 MSI-X 的中斷就是一次記憶體寫入（第 6 章）。主機可以把中斷改送到別的地方，不用通知裝置。

代價是時間。表通常放在主記憶體，查一次可能要讀好幾次。主機會把最近的答案記起來，但是很多裝置一起用時，記得的地方可能不夠。

@ B §10.1 1469 | 為什麼要轉換
@ B §10.1 1469 | 順便檢查權限
@ B §10.1 1469 | 為什麼會變慢
@ B §9.1 1437 | 中斷也是記憶體寫入

=== 裝置自己記答案：ATS
既然常用的位址會一直重複，裝置可以先問好，自己記下來。這個功能叫 Address Translation Services（ATS），裝置裡放答案的地方叫 Address Translation Cache（ATC）。

```draw 760 300 | 裝置先問位址，記下答案，之後送出已經轉換好的位址
text 100 22 "SSD 的 VF" middle strong
text 660 22 "主機的轉換硬體" middle strong
line 100 34 100 280 muted
line 660 34 660 280 muted
line 100 56 658 76 arrow
text 380 54 "1 問：我的 1000 號在哪裡？" middle
line 660 106 102 126 arrow accent
text 380 104 "2 答：在 5000 號，可以讀寫" middle accent
text 114 156 "3 記在自己的 ATC 裡" strong
line 100 186 658 206 arrow
text 380 184 "4 寫到 5000 號，標明「已經轉換」" middle
line 100 230 658 250 arrow
text 380 228 "5 下一次直接用，不必再問" middle
caption 圖 2：第 4 步的要求多帶一個記號，說明位址已經轉換過，主機可以不再查表。
```

ATS 是選用的。沒有 ATS 的裝置照樣能用，每次都由主機轉換。就算裝置有 ATS，也可以有時候問、有時候不問。

「已經轉換」這個記號要小心：主機准許這個裝置使用它時，可能就不再轉換，直接照裝置給的位址讀寫。這時會不會再檢查一次權限，規格沒有說，要看平台。平台不檢查，裝置又亂標，就能碰到不該碰的記憶體。所以這裡的建議是：**只替信得過的裝置打開 ATS。**不打算開的時候，可以在上面的埠打開 ACS 的 Translation Blocking，帶著記號的要求一來就擋下，當作錯誤回報。

@ B §10.1.1 1471 | 裝置怎麼問
@ B §10.1.1 1472 | 可以混用兩種位址
@ B §10.2.1 T10-1 1480 | 主機看到記號之後
@ B §6.12.1.1 753 | 在埠上擋下帶記號的要求

=== 答案過期了：先收回，才能給別人
裝置自己記答案，就會有過期的問題。管理軟體把 5000 號收回來，準備給虛擬機丙。表改好了，SSD 的 ATC 裡卻還寫著「1000 號在 5000 號」。這時 SSD 再寫一次，就寫進丙的記憶體。

所以主機要通知裝置把舊答案作廢，而且要等它說完成：

```draw 760 330 | 改表之後通知裝置作廢舊答案，等它說完成，記憶體才能給別人
text 100 22 "主機" middle strong
text 660 22 "SSD 的 VF" middle strong
line 100 34 100 310 muted
line 660 34 660 310 muted
text 114 60 "1 改表：1000 號不再是 5000 號"
line 100 84 658 104 arrow
text 380 82 "2 作廢你記的 1000 號" middle
text 646 136 "3 刪掉舊答案" end
text 646 158 "等用到舊位址的要求都結束" end
line 660 188 102 208 arrow accent
text 380 186 "4 完成" middle accent
text 114 248 "5 這時才能把 5000 號給別人" strong
text 114 276 "在 4 之前，SSD 還可能讀寫 5000 號" muted
caption 圖 3：第 3 步要等的，是已經送出去、還在路上的讀寫。第 4 步的回覆不會跑到那些寫入的前面。
```

**改好表，不等於可以把記憶體給別人。** 要等到第 4 步。

這一步可能很久：規格建議裝置在 1 分鐘左右之內回答。一直等不到時怎麼處理，由平台決定。

做 FLR 或讓裝置離開 D0 之前，也要先處理好。重設中的裝置可能直接丟掉作廢的通知，主機就永遠等不到回覆。規格的建議是先確定沒有還沒回覆的通知，關掉 ATS，再做重設。

@ B §10.3.1 1497 | 改表之後一定要通知
@ B §10.1.1 1474-1475 | 作廢的三個步驟
@ B §10.3.1 1498 | 多久之內要回答
@ B §10.3.1 1499 | 重設之前要先關 ATS

=== 記憶體不在的時候：PRI
作業系統會把少用的記憶體先搬到磁碟，要用再搬回來。處理器碰到這種情況會停下來等，裝置通常不會。所以平常的做法是把裝置要用的記憶體全部固定住，不准搬走。虛擬機一多，固定住的記憶體就很可觀。

Page Request Interface（PRI）讓裝置也可以等：

1. 裝置用 ATS 問位址，發現這一頁現在不能用。
2. 裝置送出 Page Request，請主機準備這一頁。
3. 主機處理這個要求，通常是把那一頁搬回記憶體，再回覆裝置。
4. 裝置再用 ATS 問一次，拿到位址，開始讀寫。

第 3 步的回覆只說「處理好了」，沒有附上位址，所以第 4 步不能省。PRI 要靠 ATS 才能用；有 ATS 的裝置不一定有 PRI。

@ B §10.1.2 1476 | 為什麼要固定住記憶體
@ B §10.1.2 1476 | PRI 和 ATS 的關係
@ B §10.4 1505-1506 | 四個步驟

=== 同一個 VF，分給好幾個程式：PASID
編號只認得出是哪個 Function。如果一個 VF 由好幾個程式一起用，每個程式又有自己的位址，光看編號就分不出來。

PASID 是加在要求上的第二個標籤，說明是哪個程式的位址。主機用「編號加 PASID」認出是哪一個程式的位址。兩個 Function 用了同一個 PASID 也沒有關係，它們互不相干。

所以主機收到一個讀寫的要求時，會看三樣東西：

| 看什麼 | 回答的問題 |
|---|---|
| 編號（Routing ID） | 哪一個 Function 送的？ |
| PASID，有的要求沒有 | 是它裡面哪一個程式的位址？ |
| 位址的種類 | 要我轉換，還是已經轉換過？ |

打開的順序有講究。ATS 打開的時候，不能改 PASID 的開關，所以要先設好 PASID，再打開 ATS。PRI 要靠 ATS，也排在後面。

NVMe Base 2.4 和 NVMe over PCIe Transport 1.4 的內文都沒有提到 ATS 和 PASID（這是用關鍵字搜尋的結果）。一顆 SSD 有沒有這些功能，要看它的 PCIe 設定空間。

@ B §6.20 791 | 用兩個標籤認出位址屬於誰
@ B §6.20 791 | 不同 Function 的 PASID 互不相干
@ B §10.3.7 1505 | ATS 打開時不能改 PASID

--- confuse
要有 ATS，主機才能轉換位址 | 主機自己就能轉換。ATS 只是讓裝置先問好，少查幾次
有 IOMMU，裝置就不可能寫錯地方 | 標著「已經轉換」的要求可能不再轉換；會不會再檢查，要看平台
主機改好表，舊的位址就不會再被用到 | 裝置可能還記著舊答案，要等它回覆作廢完成
PRI 的回覆會附上位址 | 只說處理好了。裝置要再用 ATS 問一次
PASID 可以代替編號 | 要兩個一起看。不同 Function 可以用同一個 PASID

--- check
SSD 沒有 ATS。虛擬機可以直接使用它的 VF 嗎？ | 可以。每個要求都由主機轉換和檢查，只是查表的次數比較多。
管理軟體改完表，馬上把那塊記憶體給另一台虛擬機。SSD 有打開 ATS，會發生什麼事？ | SSD 可能還用舊的答案讀寫，碰到新主人的資料。要先送出作廢的要求，等它回覆完成。
要對一個打開 ATS 的 VF 做 FLR，之前要先做什麼？ | 等作廢的通知都有回覆，關掉 ATS，再做 FLR。重設中的裝置可能丟掉通知。

--- next
這一章的主機開始懷疑裝置：它說「已經轉換」，可以相信嗎？第 20 章從這裡接下去：怎麼確認裝置的身分、怎麼讓路上的人看不到也改不了資料。

--- zh
虛擬機給裝置的位址，不是主機真正的位址。主機的轉換硬體（IOMMU）用要求裡的編號選表，轉換位址，也檢查權限。沒有虛擬機時，它也能限制壞掉的裝置。

- ATS：裝置先問好位址，記在自己的 ATC，之後送出標明「已經轉換」的要求。主機可能直接使用這個位址，會不會再檢查要看平台，所以建議只替信得過的裝置打開。
- 作廢：主機改表之後，要通知裝置刪掉舊答案，等它回覆完成，才能把記憶體給別人。做 FLR 之前，先等通知都有回覆，關掉 ATS。
- PRI：記憶體不在時，裝置請主機搬回來，再用 ATS 問一次位址。它要靠 ATS。
- PASID：同一個 Function 由好幾個程式使用時，多一個標籤說明是哪個程式的位址。要在打開 ATS 之前設好。

沒有 ATS 的裝置也能分給虛擬機，每次都由主機轉換。

--- en
The address a virtual machine gives to a device is not the real address in the host. The host's translation hardware (IOMMU) picks a table by the number of the sender, translates the address, and checks the access rights. Even without virtual machines it limits what a broken device can damage.

- ATS: the device asks for the address in advance, keeps the answer in its own cache (ATC), and then sends requests marked as translated. The host may use such an address as it is; whether it checks the access rights again depends on the platform, so our advice is to enable ATS only for devices you trust.
- Invalidation: after changing a table, the host tells the device to drop the old answer and waits for the completion. Only then may the memory go to someone else. Before an FLR, wait for all these replies and turn ATS off.
- PRI: when a page is not in memory, the device asks the host to bring it back, and then asks for the address again through ATS. It depends on ATS.
- PASID: when several programs use the same function, a second label says whose address it is. Set it up before enabling ATS.

A device without ATS can still be given to a virtual machine; the host then translates every request.
